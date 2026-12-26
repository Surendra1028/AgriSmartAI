"""Trained-dataset fertilizer guidance service.

Uses `artifacts/fertilizer_model.joblib` (trained on `data/crop_recommendation.csv`)
to predict crop-specific target N, P, K requirements and soil NPK suitability,
compute nutrient deficits, and calculate commercial fertilizer equivalents in
English, Telugu, and Hindi.
"""
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import numpy as np
import pandas as pd
from django.conf import settings

CLIMATE_FEATURES = ["temperature", "humidity", "ph", "rainfall"]
NPK_FEATURES = ["N", "P", "K"]

_artifact_cache: Dict[str, Any] = {"path": None, "mtime": None, "data": None}
_cache_lock = threading.Lock()


def load_fertilizer_artifact(path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    model_path = Path(path or settings.FERTILIZER_MODEL_PATH)
    if not model_path.exists():
        return None
    mtime = model_path.stat().st_mtime
    with _cache_lock:
        if (
            _artifact_cache["data"] is not None
            and _artifact_cache["path"] == str(model_path)
            and _artifact_cache["mtime"] == mtime
        ):
            return _artifact_cache["data"]
        data = joblib.load(model_path)
        _artifact_cache.update({"path": str(model_path), "mtime": mtime, "data": data})
        return data


def clear_fertilizer_model_cache() -> None:
    with _cache_lock:
        _artifact_cache.update({"path": None, "mtime": None, "data": None})


def get_supported_fertilizer_crops() -> List[str]:
    artifact = load_fertilizer_artifact()
    if artifact is None:
        return []
    return list(artifact.get("crops", []))


def generate_fertilizer_guidance(
    crop: str,
    n_val: float,
    p_val: float,
    k_val: float,
    temperature: Optional[float] = None,
    humidity: Optional[float] = None,
    ph: Optional[float] = None,
    rainfall: Optional[float] = None,
) -> Dict[str, Any]:
    artifact = load_fertilizer_artifact()
    if artifact is None:
        return {
            "prediction": None,
            "mode": "setup_required",
            "message": "Train the fertilizer model using `python manage.py train_fertilizer`.",
        }

    crop_key = crop.strip().lower()
    crop_profiles = artifact["crop_profiles"]
    if crop_key not in crop_profiles:
        supported = ", ".join(artifact["crops"])
        raise ValueError(
            f"Crop '{crop}' is not in the trained dataset. Supported trained crops: {supported}."
        )

    profile = crop_profiles[crop_key]
    med_climate = profile["median_climate"]
    climate_used = {
        "temperature": float(temperature if temperature is not None else med_climate["temperature"]),
        "humidity": float(humidity if humidity is not None else med_climate["humidity"]),
        "ph": float(ph if ph is not None else med_climate["ph"]),
        "rainfall": float(rainfall if rainfall is not None else med_climate["rainfall"]),
    }

    reg_row = pd.DataFrame(
        [{"label": crop_key, **climate_used}],
        columns=["label"] + CLIMATE_FEATURES,
    )
    pred_npk = artifact["npk_regressor"].predict(reg_row)[0]
    t_n = max(0.0, round(float(pred_npk[0]), 1))
    t_p = max(0.0, round(float(pred_npk[1]), 1))
    t_k = max(0.0, round(float(pred_npk[2]), 1))

    clf_row = pd.DataFrame(
        [{"N": float(n_val), "P": float(p_val), "K": float(k_val)}],
        columns=NPK_FEATURES,
    )
    npk_clf = artifact["npk_classifier"]
    probs = npk_clf.predict_proba(clf_row)[0]
    classes = list(npk_clf.classes_)
    suitability_pct = (
        round(float(probs[classes.index(crop_key)]) * 100, 2)
        if crop_key in classes
        else 0.0
    )
    best_matching_crop = str(classes[int(np.argmax(probs))])

    def_n = max(0.0, round(t_n - float(n_val), 1))
    def_p = max(0.0, round(t_p - float(p_val), 1))
    def_k = max(0.0, round(t_k - float(k_val), 1))

    # Commercial fertilizer stoichiometry: Urea (46% N), DAP (46% P2O5), SSP (16% P2O5), MOP (60% K2O)
    urea_kg = round(def_n / 0.46, 1) if def_n > 0 else 0.0
    dap_kg = round(def_p / 0.46, 1) if def_p > 0 else 0.0
    ssp_kg = round(def_p / 0.16, 1) if def_p > 0 else 0.0
    mop_kg = round(def_k / 0.60, 1) if def_k > 0 else 0.0

    urea_bags_45kg = round(urea_kg / 45, 1) if urea_kg > 0 else 0.0
    dap_bags_50kg = round(dap_kg / 50, 1) if dap_kg > 0 else 0.0
    mop_bags_50kg = round(mop_kg / 50, 1) if mop_kg > 0 else 0.0

    ratios = {
        "N": float(n_val) / max(t_n, 1.0),
        "P": float(p_val) / max(t_p, 1.0),
        "K": float(k_val) / max(t_k, 1.0),
    }
    lowest_nut = min(ratios, key=ratios.get)
    crop_display = crop_key.title()

    return {
        "crop": crop_display,
        "crop_key": crop_key,
        "entered_npk": {"N": n_val, "P": p_val, "K": k_val},
        "target_npk": {"N": t_n, "P": t_p, "K": t_k},
        "dataset_iqr_npk": profile["iqr_npk"],
        "climate_used": climate_used,
        "deficits": {"N": def_n, "P": def_p, "K": def_k},
        "lowest_reported_nutrient": lowest_nut,
        "soil_suitability_percent": suitability_pct,
        "best_matching_npk_crop": best_matching_crop.title(),
        "dataset_source": artifact.get("dataset_source", "crop_recommendation.csv"),
        "dataset_rows": artifact.get("dataset_rows"),
        "mode": "trained_model",
        "model_used": "fertilizer_model.joblib",
        "advisory": {
            "en": {
                "title": f"Trained Dataset Fertilizer Plan for {crop_display}",
                "status_summary": (
                    f"Based on the trained crop dataset ({artifact.get('dataset_source', 'crop_recommendation.csv')}), "
                    f"target NPK for {crop_display} is N={t_n}, P={t_p}, K={t_k} kg/ha. "
                    f"Relative to your entered soil values (N={n_val}, P={p_val}, K={k_val}), "
                    f"{lowest_nut} is the lowest nutrient (NPK match for {crop_display}: {suitability_pct}%)."
                ),
                "fertilizers_needed": [
                    {
                        "name": "Urea (46% N)",
                        "amount": f"{urea_kg} kg/ha ({urea_bags_45kg} bags of 45 kg)",
                        "note": "Primary nitrogen source for vegetative growth.",
                    },
                    {
                        "name": "DAP (18-46-0) OR SSP (16% P)",
                        "amount": f"{dap_kg} kg/ha DAP ({dap_bags_50kg} bags) OR {ssp_kg} kg/ha SSP",
                        "note": "Primary phosphorus source for strong root establishment.",
                    },
                    {
                        "name": "MOP - Potash (60% K2O)",
                        "amount": f"{mop_kg} kg/ha ({mop_bags_50kg} bags of 50 kg)",
                        "note": "Primary potassium source for stress tolerance and grain/fruit quality.",
                    },
                ],
                "application_schedule": [
                    {
                        "stage": "Basal Dose (At Sowing / Transplanting)",
                        "action": "Apply 100% of required Phosphorus (DAP or SSP), 50% of Potash (MOP), and 25% of Nitrogen (Urea) into the soil before final harrowing.",
                    },
                    {
                        "stage": "First Top Dressing (20–25 Days / Active Vegetative Stage)",
                        "action": "Broadcast 50% of the remaining Nitrogen (Urea) when soil moisture is adequate.",
                    },
                    {
                        "stage": "Second Top Dressing (40–45 Days / Reproductive Stage)",
                        "action": "Apply the remaining 25% of Nitrogen (Urea) together with the remaining 50% of Potash (MOP).",
                    },
                ],
                "organic_and_micronutrient_tips": (
                    "Incorporate 5–10 tonnes/ha of well-rotted Farmyard Manure (FYM) or 2 tonnes/ha of Vermicompost during land preparation, "
                    "and address regional micronutrient gaps (such as Zinc or Boron) based on your Soil Health Card."
                ),
                "safety_disclaimer": (
                    "Targets are predicted from the trained dataset (crop_recommendation.csv). "
                    "Verify final dosage with a local Agriculture Officer or Soil Testing Laboratory before applying fertilizers."
                ),
            },
            "te": {
                "title": f"{crop_display} పంటకు శిక్షణ పొందిన డేటాసెట్ ఆధారిత ఎరువుల ప్రణాళిక",
                "status_summary": (
                    f"శిక్షణ పొందిన పంట డేటాసెట్ ప్రకారం {crop_display} పంటకు సిఫార్సు NPK విలువలు N={t_n}, P={t_p}, K={t_k} కి.గ్రా/హెక్టారు. "
                    f"మీరు నమోదు చేసిన నేల విలువల్లో (N={n_val}, P={p_val}, K={k_val}) {lowest_nut} పోషకం అత్యల్పంగా ఉంది "
                    f"({crop_display} పంటకు ప్రస్తుత NPK సరిపోలిక: {suitability_pct}%)."
                ),
                "fertilizers_needed": [
                    {
                        "name": "యూరియా (46% నత్రజని)",
                        "amount": f"హెక్టారుకు {urea_kg} కిలోలు (సుమారు {urea_bags_45kg} బస్తాలు - 45 కేజీలు)",
                        "note": "పైరు శాఖీయ ఎదుగుదలకు, పచ్చదనానికి ముఖ్యమైనది.",
                    },
                    {
                        "name": "DAP లేదా SSP (భాస్వరం)",
                        "amount": f"DAP {dap_kg} కిలోలు ({dap_bags_50kg} బస్తాలు) లేదా SSP {ssp_kg} కిలోలు",
                        "note": "వేరు వ్యవస్థ బలంగా విస్తరించడానికి తోడ్పడుతుంది.",
                    },
                    {
                        "name": "MOP - పొటాష్ (60% K2O)",
                        "amount": f"హెక్టారుకు {mop_kg} కిలోలు (సుమారు {mop_bags_50kg} బస్తాలు - 50 కేజీలు)",
                        "note": "కాయ/గింజ నాణ్యతకు, తెగుళ్లను తట్టుకోవడానికి అవసరం.",
                    },
                ],
                "application_schedule": [
                    {
                        "stage": "మొదటి దఫా / ఆఖరి దుక్కిలో (బేసల్ డోస్)",
                        "action": "సిఫార్సు చేసిన మొత్తం భాస్వరం (DAP/SSP), 50% పొటాష్ (MOP) మరియు 25% యూరియాను ఆఖరి దుక్కిలో మట్టిలో కలపండి.",
                    },
                    {
                        "stage": "రెండవ దఫా (20–25 రోజులకు / పెరుగుదల దశ)",
                        "action": "పొలంలో తగినంత తేమ ఉన్నప్పుడు 50% యూరియాను పైపాటుగా వేయండి.",
                    },
                    {
                        "stage": "మూడవ దఫా (40–45 రోజులకు / పూత, పిందె దశ)",
                        "action": "మిగిలిన 25% యూరియాతో పాటు మిగిలిన 50% పొటాష్ (MOP) ను అందించండి.",
                    },
                ],
                "organic_and_micronutrient_tips": (
                    "ఆఖరి దుక్కిలో హెక్టారుకు 5–10 టన్నుల పశువుల ఎరువు లేదా 2 టన్నుల వర్మీకంపోస్ట్ వేయండి. "
                    "నేల ఆరోగ్య కార్డు ఆధారంగా సూక్ష్మపోషక లోపాలను సరిదిద్దండి."
                ),
                "safety_disclaimer": (
                    "ఈ లక్ష్య విలువలు శిక్షణ పొందిన డేటాసెట్ నుండి అంచనా వేయబడినవి. "
                    "ఎరువులు వేసే ముందు స్థానిక వ్యవసాయ అధికారి లేదా RBK/KVK లో నిర్ధారించుకోండి."
                ),
            },
            "hi": {
                "title": f"{crop_display} के लिए प्रशिक्षित डेटासेट आधारित उर्वरक योजना",
                "status_summary": (
                    f"प्रशिक्षित फसल डेटासेट के अनुसार {crop_display} के लिए मानक NPK लक्ष्य N={t_n}, P={t_p}, K={t_k} किग्रा/हेक्टेयर है। "
                    f"आपके दर्ज मिट्टी मानों (N={n_val}, P={p_val}, K={k_val}) में {lowest_nut} सबसे कम है "
                    f"({crop_display} के लिए वर्तमान NPK उपयुक्तता: {suitability_pct}%)।"
                ),
                "fertilizers_needed": [
                    {
                        "name": "यूरिया (46% नाइट्रोजन)",
                        "amount": f"{urea_kg} किग्रा/हेक्टेयर ({urea_bags_45kg} बैग - 45 किग्रा)",
                        "note": "फसल के वानस्पतिक विकास और हरियाली के लिए आवश्यक।",
                    },
                    {
                        "name": "DAP या SSP (फास्फोरस)",
                        "amount": f"DAP {dap_kg} किग्रा ({dap_bags_50kg} बैग) या SSP {ssp_kg} किग्रा",
                        "note": "जड़ों के मजबूत विकास के लिए प्रारंभिक अवस्था में जरूरी।",
                    },
                    {
                        "name": "MOP - पोटाश (60% K2O)",
                        "amount": f"{mop_kg} किग्रा/हेक्टेयर ({mop_bags_50kg} बैग - 50 किग्रा)",
                        "note": "दाने/फल के भराव और रोग प्रतिरोधक क्षमता बढ़ाने हेतु।",
                    },
                ],
                "application_schedule": [
                    {
                        "stage": "बुवाई/रोपाई के समय (बेसल खुराक)",
                        "action": "फास्फोरस की पूरी मात्रा (DAP/SSP), पोटाश का 50% और यूरिया का 25% हिस्सा अंतिम जुताई में मिट्टी में मिलाएँ।",
                    },
                    {
                        "stage": "पहला टॉप ड्रेसिंग (20–25 दिन / वानस्पतिक अवस्था)",
                        "action": "खेत में पर्याप्त नमी होने पर बची हुई यूरिया का 50% हिस्सा छिड़कें।",
                    },
                    {
                        "stage": "दूसरा टॉप ड्रेसिंग (40–45 दिन / फूल व दाना अवस्था)",
                        "action": "बचा हुआ 25% यूरिया और बचा हुआ 50% पोटाश एक साथ डालें।",
                    },
                ],
                "organic_and_micronutrient_tips": (
                    "खेत की तैयारी के समय 5–10 टन/हेक्टेयर सड़ी गोबर खाद या 2 टन/हेक्टेयर केंचुआ खाद मिलाएँ, "
                    "और मृदा स्वास्थ्य कार्ड के अनुसार सूक्ष्म पोषक तत्व दें।"
                ),
                "safety_disclaimer": (
                    "ये लक्ष्य मान प्रशिक्षित डेटासेट (crop_recommendation.csv) के मॉडल द्वारा अनुमानित हैं। "
                    "उर्वरक उपयोग से पहले स्थानीय कृषि अधिकारी (KVK) से परामर्श अवश्य करें।"
                ),
            },
        },
    }
