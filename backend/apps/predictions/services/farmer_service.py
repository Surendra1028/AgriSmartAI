"""Farmer-friendly input estimator and simple English/Telugu advisory service.

Translates plain, non-technical field observations (soil type, land condition,
location, season, irrigation, crop name, and visible symptoms) into realistic
estimated feature vectors for the trained ML models (`crop_recommendation.joblib`
and `fertilizer_model.joblib`), and provides simple English and Telugu guidance.
"""
from typing import Any, Dict, List, Optional, Tuple

from .crop_service import predict_crop
from .fertilizer_service import generate_fertilizer_guidance

HECTARES_PER_ACRE = 0.404686

CROP_LABELS: Dict[str, Dict[str, str]] = {
    "apple": {"en": "Apple", "te": "ఆపిల్"},
    "banana": {"en": "Banana", "te": "అరటి"},
    "blackgram": {"en": "Black Gram (Urad)", "te": "మినుములు"},
    "chickpea": {"en": "Chickpea (Bengal Gram)", "te": "శనగలు"},
    "coconut": {"en": "Coconut", "te": "కొబ్బరి"},
    "coffee": {"en": "Coffee", "te": "కాఫీ"},
    "cotton": {"en": "Cotton", "te": "పత్తి"},
    "grapes": {"en": "Grapes", "te": "ద్రాక్ష"},
    "jute": {"en": "Jute", "te": "జనపనార"},
    "kidneybeans": {"en": "Kidney Beans (Rajma)", "te": "రాజ్మా"},
    "lentil": {"en": "Lentil (Masoor)", "te": "మసూర్ పప్పు"},
    "maize": {"en": "Maize (Corn)", "te": "మొక్కజొన్న"},
    "mango": {"en": "Mango", "te": "మామిడి"},
    "mothbeans": {"en": "Moth Beans", "te": "మోత్ గింజలు"},
    "mungbean": {"en": "Green Gram (Moong)", "te": "పెసలు"},
    "muskmelon": {"en": "Muskmelon", "te": "కర్బూజా"},
    "orange": {"en": "Orange", "te": "నారింజ"},
    "papaya": {"en": "Papaya", "te": "బొప్పాయి"},
    "pigeonpeas": {"en": "Pigeon Pea (Red Gram)", "te": "కందులు"},
    "pomegranate": {"en": "Pomegranate", "te": "దానిమ్మ"},
    "rice": {"en": "Rice (Paddy)", "te": "వరి"},
    "watermelon": {"en": "Watermelon", "te": "పుచ్చకాయ"},
}

SOIL_TYPES: Dict[str, Dict[str, Any]] = {
    "black": {
        "en": "Black Soil (Regur)",
        "te": "నల్లరేగడి నేల",
        "desc_en": "Dark, sticky soil that holds water well",
        "desc_te": "తేమను బాగా నిలుపుకునే నల్లటి మట్టి",
        "npk": {"N": 65.0, "P": 48.0, "K": 42.0},
        "ph": 7.1,
        "humidity_adj": 4.0,
        "rain_adj": 0.0,
    },
    "red": {
        "en": "Red Soil",
        "te": "ఎర్ర నేల",
        "desc_en": "Reddish, loose soil that drains quickly",
        "desc_te": "నీరు త్వరగా ఇంకిపోయే ఎర్రటి మట్టి",
        "npk": {"N": 38.0, "P": 40.0, "K": 32.0},
        "ph": 6.0,
        "humidity_adj": -4.0,
        "rain_adj": -10.0,
    },
    "alluvial": {
        "en": "River / Alluvial Soil",
        "te": "ఒండ్రు నేల",
        "desc_en": "Soft, fertile soil near rivers and canals",
        "desc_te": "నదులు, కాలువల దగ్గర సారవంతమైన మట్టి",
        "npk": {"N": 75.0, "P": 50.0, "K": 40.0},
        "ph": 6.6,
        "humidity_adj": 6.0,
        "rain_adj": 15.0,
    },
    "sandy": {
        "en": "Sandy Soil",
        "te": "ఇసుక నేల",
        "desc_en": "Light, grainy soil that dries out fast",
        "desc_te": "తేలికగా, త్వరగా ఎండిపోయే ఇసుక మట్టి",
        "npk": {"N": 28.0, "P": 25.0, "K": 24.0},
        "ph": 6.2,
        "humidity_adj": -6.0,
        "rain_adj": -20.0,
    },
    "clay": {
        "en": "Clay / Loamy Soil",
        "te": "బంకమట్టి / గర్ప నేల",
        "desc_en": "Smooth, heavy soil good for holding moisture",
        "desc_te": "తేమను ఎక్కువసేపు నిలుపుకునే బరువైన మట్టి",
        "npk": {"N": 60.0, "P": 52.0, "K": 38.0},
        "ph": 6.8,
        "humidity_adj": 5.0,
        "rain_adj": 10.0,
    },
    "laterite": {
        "en": "Hill / Laterite Soil",
        "te": "కొండ / లాటరైట్ నేల",
        "desc_en": "Stony reddish-brown soil in hilly or rainy areas",
        "desc_te": "వర్షాలు ఎక్కువ పడే కొండ ప్రాంతాల మట్టి",
        "npk": {"N": 34.0, "P": 32.0, "K": 26.0},
        "ph": 5.6,
        "humidity_adj": 8.0,
        "rain_adj": 35.0,
    },
    "unknown": {
        "en": "Not sure / Mixed Soil",
        "te": "తెలియదు / మిశ్రమ నేల",
        "desc_en": "Use a safe average if you are unsure",
        "desc_te": "ఖచ్చితంగా తెలియకపోతే దీన్ని ఎంచుకోండి",
        "npk": {"N": 50.0, "P": 45.0, "K": 34.0},
        "ph": 6.5,
        "humidity_adj": 0.0,
        "rain_adj": 0.0,
    },
}

LAND_CONDITIONS: Dict[str, Dict[str, Any]] = {
    "healthy": {
        "en": "Healthy & Fertile",
        "te": "మంచి సారవంతమైన భూమి",
        "desc_en": "Good crop yield in past seasons",
        "desc_te": "గత పంటలలో మంచి దిగుబడి వచ్చింది",
        "mult": {"N": 1.05, "P": 1.05, "K": 1.05},
        "ph_adj": 0.0,
        "humidity_adj": 0.0,
        "rain_adj": 0.0,
    },
    "dry": {
        "en": "Dry / Cracked",
        "te": "పొడిగా / పగుళ్లు ఉన్న భూమి",
        "desc_en": "Low moisture, cracks in summer",
        "desc_te": "నీటి తేమ తక్కువగా ఉంటుంది",
        "mult": {"N": 0.85, "P": 0.90, "K": 0.90},
        "ph_adj": 0.25,
        "humidity_adj": -12.0,
        "rain_adj": -25.0,
    },
    "wet": {
        "en": "Very Wet / Waterlogged",
        "te": "తేమ ఎక్కువ / నీరు నిలిచే భూమి",
        "desc_en": "Water stays on field after rain",
        "desc_te": "వర్షం పడిన తర్వాత నీరు నిలుస్తుంది",
        "mult": {"N": 0.90, "P": 0.95, "K": 0.90},
        "ph_adj": -0.25,
        "humidity_adj": 12.0,
        "rain_adj": 45.0,
    },
    "weak": {
        "en": "Weak / Low Yield",
        "te": "బలహీన నేల / దిగుబడి తక్కువ",
        "desc_en": "Plants grow slowly even with watering",
        "desc_te": "నీరు పెట్టినా పైరు సరిగ్గా పెరగడం లేదు",
        "mult": {"N": 0.60, "P": 0.65, "K": 0.70},
        "ph_adj": -0.1,
        "humidity_adj": -2.0,
        "rain_adj": 0.0,
    },
    "salty": {
        "en": "Salty / White Crust",
        "te": "చౌడు / ఉప్పు కనిపించే భూమి",
        "desc_en": "White salty patches on dry soil",
        "desc_te": "నేలపై తెల్లటి ఉప్పు మచ్చలు ఉంటాయి",
        "mult": {"N": 0.70, "P": 0.75, "K": 0.85},
        "ph_adj": 1.1,
        "humidity_adj": -5.0,
        "rain_adj": -10.0,
    },
    "recent_fertilizer": {
        "en": "Recently Fertilized",
        "te": "ఇటీవలే ఎరువు వేసిన భూమి",
        "desc_en": "Added manure or fertilizer in last 2–3 weeks",
        "desc_te": "గత 2–3 వారాలలో ఎరువు లేదా కంపోస్ట్ వేశారు",
        "mult": {"N": 1.35, "P": 1.20, "K": 1.15},
        "ph_adj": 0.0,
        "humidity_adj": 0.0,
        "rain_adj": 0.0,
    },
}

SEASONS: Dict[str, Dict[str, Any]] = {
    "kharif": {
        "en": "Rainy Season (Kharif)",
        "te": "వర్షాకాలం (ఖరీఫ్)",
        "months_en": "June – October",
        "months_te": "జూన్ – అక్టోబర్",
        "temp": 26.0,
        "humidity": 82.0,
        "rainfall": 175.0,
    },
    "rabi": {
        "en": "Winter Season (Rabi)",
        "te": "శీతాకాలం (రబీ)",
        "months_en": "November – March",
        "months_te": "నవంబర్ – మార్చి",
        "temp": 21.5,
        "humidity": 58.0,
        "rainfall": 65.0,
    },
    "summer": {
        "en": "Summer Season (Zaid)",
        "te": "వేసవి కాలం (జైద్)",
        "months_en": "March – June",
        "months_te": "మార్చి – జూన్",
        "temp": 30.0,
        "humidity": 65.0,
        "rainfall": 45.0,
    },
}

IRRIGATION_OPTIONS: Dict[str, Dict[str, Any]] = {
    "rainfed": {
        "en": "Rain only",
        "te": "వర్షాధారం మాత్రమే",
        "desc_en": "Depends mainly on rainfall",
        "desc_te": "ఎక్కువగా వర్షంపైనే ఆధారపడుతుంది",
        "rain_adj": -25.0,
        "humidity_adj": -6.0,
    },
    "borewell": {
        "en": "Borewell / Well",
        "te": "బోర్ / బావి నీరు",
        "desc_en": "Water available when needed",
        "desc_te": "అవసరమైనప్పుడు నీరు అందుబాటులో ఉంటుంది",
        "rain_adj": 0.0,
        "humidity_adj": 0.0,
    },
    "canal": {
        "en": "Canal / River / Tank",
        "te": "కాలువ / నది / చెరువు",
        "desc_en": "Steady, abundant water supply",
        "desc_te": "నిరంతర, సమృద్ధిగా నీటి వసతి",
        "rain_adj": 45.0,
        "humidity_adj": 8.0,
    },
    "drip": {
        "en": "Drip / Sprinkler",
        "te": "డ్రిప్ / తుంపర్ల నీరు",
        "desc_en": "Controlled water-saving irrigation",
        "desc_te": "తక్కువ నీటితో సమర్థవంతమైన సాగు",
        "rain_adj": 10.0,
        "humidity_adj": 4.0,
    },
}

CLIMATE_ZONES: Dict[str, Dict[str, Any]] = {
    "auto": {
        "en": "Detect from location",
        "te": "ప్రాంతం ఆధారంగా గుర్తించు",
        "temp_adj": 0.0,
        "humidity_adj": 0.0,
        "rain_adj": 0.0,
    },
    "coastal": {
        "en": "Coastal / Humid (e.g. Nellore, Vizag, Krishna)",
        "te": "తీర ప్రాంతం / తేమ ఎక్కువ (ఉదా: నెల్లూరు, వైజాగ్, కృష్ణా)",
        "temp_adj": 1.0,
        "humidity_adj": 10.0,
        "rain_adj": 45.0,
    },
    "dry_plains": {
        "en": "Dry Plains (e.g. Anantapur, Kurnool, Telangana)",
        "te": "మెట్ట / పొడి ప్రాంతం (ఉదా: అనంతపురం, కర్నూలు, తెలంగాణ)",
        "temp_adj": 2.5,
        "humidity_adj": -14.0,
        "rain_adj": -30.0,
    },
    "north_plains": {
        "en": "Northern Plains (e.g. Punjab, UP, Bihar, MP)",
        "te": "ఉత్తర మైదానాలు (ఉదా: పంజాబ్, యూపీ, బీహార్, ఎంపీ)",
        "temp_adj": -1.5,
        "humidity_adj": -5.0,
        "rain_adj": -10.0,
    },
    "high_rain": {
        "en": "High Rainfall (e.g. Kerala, Konkan, Assam)",
        "te": "అధిక వర్షపాతం (ఉదా: కేరళ, కొంకణ్, అసోం)",
        "temp_adj": 0.5,
        "humidity_adj": 12.0,
        "rain_adj": 75.0,
    },
    "hills": {
        "en": "Cool / Hilly Area (e.g. Araku, Ooty, Himachal)",
        "te": "చల్లని / కొండ ప్రాంతం (ఉదా: అరకు, ఊటీ, హిమాచల్)",
        "temp_adj": -6.5,
        "humidity_adj": 4.0,
        "rain_adj": 25.0,
    },
}

FERTILIZER_SYMPTOMS: Dict[str, Dict[str, Any]] = {
    "yellow_leaves": {
        "en": "Yellow or pale leaves",
        "te": "ఆకులు పసుపు / లేత ఆకుపచ్చ రంగు",
        "desc_en": "Lower leaves turn yellow; plant looks weak",
        "desc_te": "కింది ఆకులు పసుపుగా మారి పైరు బలహీనంగా ఉంది",
        "note_en": "Yellow or pale leaves often mean your crop needs more Nitrogen (found in Urea).",
        "note_te": "ఆకులు పసుపుగా మారడం సాధారణంగా నత్రజని (యూరియా) లోపాన్ని సూచిస్తుంది.",
        "mult": {"N": 0.50, "P": 1.0, "K": 1.0},
    },
    "purple_weak": {
        "en": "Purple edges / slow growth",
        "te": "ఊదా రంగు అంచులు / పెరుగుదల తక్కువ",
        "desc_en": "Stems look thin, roots weak, slow flowering",
        "desc_te": "కాండం సన్నగా, పూత ఆలస్యంగా వస్తోంది",
        "note_en": "Purple leaf edges and slow growth often mean the crop needs more Phosphorus (DAP / SSP).",
        "note_te": "ఊదా రంగు అంచులు, నెమ్మదిగా పెరుగుదల భాస్వరం (DAP / SSP) లోపాన్ని సూచిస్తుంది.",
        "mult": {"N": 1.0, "P": 0.50, "K": 1.0},
    },
    "brown_edges": {
        "en": "Dry brown leaf edges / small fruit",
        "te": "ఆకు అంచులు ఎండినవి / చిన్న కాయలు",
        "desc_en": "Tips look burnt/brown; grains or fruits stay small",
        "desc_te": "ఆకు చివర్లు మాడినట్లు కనిపిస్తాయి, కాయలు చిన్నగా ఉంటాయి",
        "note_en": "Scorched brown leaf edges and small grains often mean the crop needs more Potassium (MOP).",
        "note_te": "ఆకు అంచులు గోధుమ రంగులోకి మారి ఎండడం పొటాష్ (MOP) లోపాన్ని సూచిస్తుంది.",
        "mult": {"N": 1.0, "P": 1.0, "K": 0.50},
    },
    "healthy_green": {
        "en": "Leaves look green & healthy",
        "te": "ఆకులు పచ్చగా, ఆరోగ్యంగా ఉన్నాయి",
        "desc_en": "No major yellowing, spots, or drying",
        "desc_te": "పెద్దగా పసుపు లేదా ఎండడం కనిపించడం లేదు",
        "note_en": "Your plants look healthy — use only balanced maintenance feeding, avoid extra fertilizer.",
        "note_te": "మొక్కలు ఆరోగ్యంగా ఉన్నాయి — అవసరమైనంత సమతుల్య ఎరువు మాత్రమే వేయండి.",
        "mult": {"N": 1.15, "P": 1.10, "K": 1.10},
    },
    "unsure": {
        "en": "Not sure (General check)",
        "te": "తెలియదు (సాధారణ సలహా)",
        "desc_en": "Give me a safe starting plan for this crop",
        "desc_te": "ఈ పంటకు సురక్షితమైన ఎరువుల ప్రణాళిక ఇవ్వండి",
        "note_en": "Using a typical balanced soil baseline for your soil type. Adjust after checking plant growth.",
        "note_te": "మీ మట్టి రకం ఆధారంగా సాధారణ సమతుల్య అంచనా ఉపయోగించాం. పైరు పెరుగుదలను బట్టి సర్దుబాటు చేయండి.",
        "mult": {"N": 0.85, "P": 0.85, "K": 0.85},
    },
}

DISEASE_SYMPTOMS: Dict[str, Dict[str, Any]] = {
    "leaf_spots": {
        "en": "Spots or marks on leaves",
        "te": "ఆకులపై మచ్చలు / చుక్కలు",
        "likely_en": "Often caused by fungal or bacterial leaf spot diseases.",
        "likely_te": "ఇది సాధారణంగా ఫంగల్ లేదా బ్యాక్టీరియా ఆకు మచ్చ తెగుళ్ల వల్ల వస్తుంది.",
        "action_en": "Remove badly spotted lower leaves, avoid wetting leaves in the evening, and spray Neem oil (5 ml/L) as a safe first step.",
        "action_te": "ఎక్కువ మచ్చలు ఉన్న కింది ఆకులను తొలగించండి. సాయంత్రం వేళ ఆకులు తడపకండి. ముందుగా వేప నూనె (5 మి.లీ./లీటరు నీటికి) పిచికారీ చేయండి.",
        "caution_en": "If spots spread quickly, upload a leaf photo above or show one leaf to your local RBK / Agriculture Officer.",
        "caution_te": "మచ్చలు వేగంగా పెరిగితే పైన ఆకు ఫోటో అప్‌లోడ్ చేయండి లేదా స్థానిక RBK / వ్యవసాయ అధికారికి చూపించండి.",
    },
    "yellow_curling": {
        "en": "Yellowing or curling leaves",
        "te": "ఆకులు పసుపుపారి ముడుచుకోవడం",
        "likely_en": "Can happen due to sucking pests (whiteflies, aphids, mites), virus, or low nitrogen.",
        "likely_te": "తెల్లదోమ, పేనుబంక వంటి రసం పీల్చే పురుగులు, వైరస్ లేదా నత్రజని లోపం వల్ల ఇలా జరుగుతుంది.",
        "action_en": "Look under the leaves for tiny insects. Place yellow sticky traps (8–10 per acre) and spray Neem oil (3–5 ml/L) in the morning.",
        "action_te": "ఆకుల అడుగు భాగంలో చిన్న పురుగులు ఉన్నాయో చూడండి. ఎకరాకు 8–10 పసుపు జిగురు అట్టలు పెట్టి, ఉదయం వేప నూనె (3–5 మి.లీ./లీ) పిచికారీ చేయండి.",
        "caution_en": "If leaves stay tightly curled, keep heavily infected plants away from healthy ones and ask KVK experts.",
        "caution_te": "ఆకులు గట్టిగా ముడుచుకుపోతే ఆ మొక్కలను ఆరోగ్యకరమైన వాటికి దూరంగా ఉంచి KVK నిపుణులను సంప్రదించండి.",
    },
    "white_powder": {
        "en": "White powder or mold",
        "te": "ఆకులపై తెల్లని పొడి / బూజు",
        "likely_en": "Usually powdery mildew or downy mildew, common in damp or cool weather.",
        "likely_te": "సాధారణంగా బూడిద తెగులు లేదా మృదు బూజు; చల్లని, తేమ వాతావరణంలో ఎక్కువగా వస్తుంది.",
        "action_en": "Improve airflow by trimming crowded branches and water near the roots only. Try Wettable Sulphur (2.5 g/L) or Neem oil after checking crop safety.",
        "action_te": "గాలి తగిలేలా గుబురుగా ఉన్న కొమ్మలను కత్తిరించండి. నీరు వేర్ల వద్ద మాత్రమే పోయండి. పంటకు తగినట్లయితే సల్ఫర్ (2.5 గ్రా/లీ) లేదా వేప నూనె వాడండి.",
        "caution_en": "Do not spray sulphur during very hot midday sun (can burn leaves).",
        "caution_te": "ఎండ ఎక్కువగా ఉన్న మధ్యాహ్నం సమయంలో సల్ఫర్ పిచికారీ చేయకండి (ఆకులు కాలిపోతాయి).",
    },
    "rotting_fruit": {
        "en": "Dark, soft, or rotting fruit",
        "te": "పండ్లు నల్లబడటం / కుళ్లిపోవడం",
        "likely_en": "Commonly caused by fruit rot, anthracnose, or fruit fly damage.",
        "likely_te": "పండు కుళ్లు తెగులు, ఆంత్రాక్నోజ్ లేదా పండు ఈగ నష్టం వల్ల ఇది జరుగుతుంది.",
        "action_en": "Pick and safely bury/remove all rotten or fallen fruits immediately so the problem does not spread.",
        "action_te": "కుళ్లిన, రాలిన పండ్లను వెంటనే ఏరి భూమిలో పాతిపెట్టండి లేదా దూరంగా పారేయండి. దీనివల్ల తెగులు ఇతర పండ్లకు వ్యాపించదు.",
        "caution_en": "Upload a clear fruit photo above for AI screening before buying any chemical fungicide.",
        "caution_te": "రసాయన మందులు కొనే ముందు పైన పండు ఫోటో అప్‌లోడ్ చేసి AI పరీక్ష చేయించుకోండి.",
    },
    "insect_damage": {
        "en": "Holes, bites, or tiny webs",
        "te": "ఆకులకు రంధ్రాలు / పురుగుల నష్టం",
        "likely_en": "Chewing caterpillars, beetles, or spider mites feeding on leaves or stems.",
        "likely_te": "లద్దె పురుగులు, గొంగళి పురుగులు లేదా ఎర్ర నల్లి ఆకులను కొరికి తింటున్నాయి.",
        "action_en": "Check leaves early morning and hand-pick visible caterpillars. Spray Neem oil (5 ml/L) or Bacillus thuringiensis (Bt) for organic control.",
        "action_te": "ఉదయం పూట ఆకులను పరిశీలించి కనిపించే పురుగులను తీసివేయండి. సేంద్రీయ నియంత్రణకు వేప నూనె (5 మి.లీ./లీ) లేదా Bt మందు పిచికారీ చేయండి.",
        "caution_en": "Avoid spraying strong pesticides during flowering when honeybees visit.",
        "caution_te": "పూత దశలో తేనెటీగలు తిరిగే సమయంలో గట్టి పురుగుమందులు పిచికారీ చేయకండి.",
    },
    "dry_wilting": {
        "en": "Wilting or drying plants",
        "te": "మొక్కలు వాడిపోవడం / ఎండిపోవడం",
        "likely_en": "May be due to irregular watering, root rot in standing water, heat stress, or wilt disease.",
        "likely_te": "నీరు సరిగ్గా అందకపోవడం, నీరు నిలిచి వేరు కుళ్లు, ఎండ వేడి లేదా ఎండు తెగులు వల్ల రావచ్చు.",
        "action_en": "Check soil moisture near the roots first (5–10 cm deep). Ensure excess water drains out; apply Trichoderma viride near roots if soil stays damp.",
        "action_te": "ముందుగా వేర్ల దగ్గర (5–10 సెం.మీ. లోతులో) మట్టి తేమను చూడండి. నీరు నిలిచి ఉంటే బయటకు పంపండి. తేమ ఎక్కువగా ఉంటే ట్రైకోడెర్మా విరిడి వేర్ల దగ్గర వేయండి.",
        "caution_en": "If plants stay wilted even in moist soil, take one affected stem to your local KVK/RBK.",
        "caution_te": "మట్టిలో తేమ ఉన్నా మొక్క వాడిపోతూనే ఉంటే, ఒక మొక్కను స్థానిక KVK/RBK వద్దకు తీసుకెళ్లండి.",
    },
}

_CLIMATE_KEYWORDS: List[Tuple[str, Tuple[str, ...]]] = [
    ("coastal", (
        "nellore", "visakhapatnam", "vizag", "krishna", "vijayawada", "guntur",
        "kakinada", "east godavari", "west godavari", "godavari", "srikakulam",
        "vizianagaram", "prakasam", "bapatla", "machilipatnam", "chennai",
        "tamil nadu", "puducherry", "odisha", "puri", "cuttack", "coastal",
        "konaseema", "amalapuram", "eluru", "ongole", "bhimavaram",
    )),
    ("high_rain", (
        "kerala", "kochi", "wayanad", "goa", "konkan", "mangalore", "udupi",
        "assam", "meghalaya", "guwahati", "shillong", "tripura", "manipur",
        "cherrapunji", "rainforest", "heavy rain",
    )),
    ("hills", (
        "araku", "ooty", "munnar", "kodai", "himachal", "shimla", "kashmir",
        "srinagar", "uttarakhand", "nainital", "darjeeling", "coorg", "hill",
        "mountain", "lambasingi", "sikkim",
    )),
    ("dry_plains", (
        "anantapur", "kurnool", "kadapa", "cuddapah", "chittoor", "tirupati",
        "nandyal", "rayalaseema", "telangana", "hyderabad", "warangal", "karimnagar",
        "nizamabad", "khammam", "nalgonda", "mahbubnagar", "adilabad", "siddipet",
        "sangareddy", "rajasthan", "jaipur", "jodhpur", "gujarat", "maharashtra",
        "pune", "nagpur", "solapur", "karnataka", "bengaluru", "bellary", "raichur",
        "dry", "deccan", "arid",
    )),
    ("north_plains", (
        "punjab", "haryana", "uttar pradesh", "up", "lucknow", "varanasi",
        "bihar", "patna", "madhya pradesh", "mp", "bhopal", "indore", "delhi",
        "jharkhand", "chhattisgarh", "west bengal", "kolkata",
    )),
]


def _clamp(value: float, low: float, high: float) -> float:
    return round(max(low, min(high, float(value))), 1)


def _crop_name_pair(crop_key: str) -> Dict[str, str]:
    key = (crop_key or "").strip().lower()
    if key in CROP_LABELS:
        return CROP_LABELS[key]
    title = key.replace("_", " ").title()
    return {"en": title, "te": title}


def infer_climate_zone(location: str = "", explicit_zone: str = "auto") -> str:
    if explicit_zone and explicit_zone != "auto" and explicit_zone in CLIMATE_ZONES:
        return explicit_zone
    text = (location or "").strip().lower()
    if not text:
        return "dry_plains"
    for zone, keywords in _CLIMATE_KEYWORDS:
        if any(kw in text for kw in keywords):
            return zone
    return "dry_plains"


def estimate_model_inputs(
    soil_type: str = "unknown",
    land_condition: str = "healthy",
    season: str = "kharif",
    irrigation: str = "borewell",
    location: str = "",
    climate_zone: str = "auto",
    symptoms: Optional[List[str]] = None,
) -> Tuple[Dict[str, float], str]:
    soil = SOIL_TYPES.get(soil_type, SOIL_TYPES["unknown"])
    cond = LAND_CONDITIONS.get(land_condition, LAND_CONDITIONS["healthy"])
    seas = SEASONS.get(season, SEASONS["kharif"])
    irr = IRRIGATION_OPTIONS.get(irrigation, IRRIGATION_OPTIONS["borewell"])
    zone_key = infer_climate_zone(location, climate_zone)
    zone = CLIMATE_ZONES[zone_key]

    n_val = soil["npk"]["N"] * cond["mult"]["N"]
    p_val = soil["npk"]["P"] * cond["mult"]["P"]
    k_val = soil["npk"]["K"] * cond["mult"]["K"]

    applied_symptoms = symptoms or []
    for sym in applied_symptoms:
        info = FERTILIZER_SYMPTOMS.get(sym)
        if info:
            n_val *= info["mult"]["N"]
            p_val *= info["mult"]["P"]
            k_val *= info["mult"]["K"]

    temperature = seas["temp"] + zone["temp_adj"]
    humidity = seas["humidity"] + zone["humidity_adj"] + soil["humidity_adj"] + cond["humidity_adj"] + irr["humidity_adj"]
    rainfall = seas["rainfall"] + zone["rain_adj"] + soil["rain_adj"] + cond["rain_adj"] + irr["rain_adj"]
    ph = soil["ph"] + cond["ph_adj"]

    estimated = {
        "N": _clamp(n_val, 5.0, 140.0),
        "P": _clamp(p_val, 5.0, 145.0),
        "K": _clamp(k_val, 5.0, 205.0),
        "temperature": _clamp(temperature, 10.0, 42.0),
        "humidity": _clamp(humidity, 16.0, 96.0),
        "ph": _clamp(ph, 4.5, 8.8),
        "rainfall": _clamp(rainfall, 22.0, 290.0),
    }
    return estimated, zone_key


def _strip_calc(items: Dict[str, Dict[str, Any]], keys: List[str]) -> List[Dict[str, str]]:
    return [{k: item[k] for k in keys if k in item} for item in items.values()]


def get_farmer_options() -> Dict[str, Any]:
    return {
        "crops": [
            {"value": key, "en": val["en"], "te": val["te"]}
            for key, val in sorted(CROP_LABELS.items())
        ],
        "soil_types": [
            {"value": key, "en": v["en"], "te": v["te"], "desc_en": v["desc_en"], "desc_te": v["desc_te"]}
            for key, v in SOIL_TYPES.items()
        ],
        "land_conditions": [
            {"value": key, "en": v["en"], "te": v["te"], "desc_en": v["desc_en"], "desc_te": v["desc_te"]}
            for key, v in LAND_CONDITIONS.items()
        ],
        "seasons": [
            {"value": key, "en": v["en"], "te": v["te"], "months_en": v["months_en"], "months_te": v["months_te"]}
            for key, v in SEASONS.items()
        ],
        "irrigation_options": [
            {"value": key, "en": v["en"], "te": v["te"], "desc_en": v["desc_en"], "desc_te": v["desc_te"]}
            for key, v in IRRIGATION_OPTIONS.items()
        ],
        "climate_zones": [
            {"value": key, "en": v["en"], "te": v["te"]}
            for key, v in CLIMATE_ZONES.items()
        ],
        "fertilizer_symptoms": [
            {"value": key, "en": v["en"], "te": v["te"], "desc_en": v["desc_en"], "desc_te": v["desc_te"]}
            for key, v in FERTILIZER_SYMPTOMS.items()
        ],
        "disease_symptoms": [
            {"value": key, "en": v["en"], "te": v["te"]}
            for key, v in DISEASE_SYMPTOMS.items()
        ],
    }


def recommend_crop_farmer_mode(
    soil_type: str = "unknown",
    land_condition: str = "healthy",
    season: str = "kharif",
    irrigation: str = "borewell",
    location: str = "",
    climate_zone: str = "auto",
) -> Dict[str, Any]:
    estimated, resolved_zone = estimate_model_inputs(
        soil_type=soil_type,
        land_condition=land_condition,
        season=season,
        irrigation=irrigation,
        location=location,
        climate_zone=climate_zone,
    )
    ml_result = predict_crop(estimated, top_k=3)
    if ml_result.get("mode") == "setup_required":
        return ml_result

    best_key = str(ml_result["prediction"]).lower()
    best_labels = _crop_name_pair(best_key)
    top_options = []
    for item in ml_result.get("top_predictions", []):
        lbl = _crop_name_pair(item["crop"])
        top_options.append(
            {
                "crop": item["crop"],
                "name_en": lbl["en"],
                "name_te": lbl["te"],
                "match_percent": item["confidence_percent"],
            }
        )

    soil = SOIL_TYPES.get(soil_type, SOIL_TYPES["unknown"])
    cond = LAND_CONDITIONS.get(land_condition, LAND_CONDITIONS["healthy"])
    seas = SEASONS.get(season, SEASONS["kharif"])
    irr = IRRIGATION_OPTIONS.get(irrigation, IRRIGATION_OPTIONS["borewell"])
    loc_en = location.strip() or CLIMATE_ZONES[resolved_zone]["en"]
    loc_te = location.strip() or CLIMATE_ZONES[resolved_zone]["te"]

    return {
        "mode": "trained_model_farmer_friendly",
        "model_used": ml_result["model_used"],
        "prediction": best_key,
        "prediction_name": best_labels,
        "confidence_percent": ml_result["confidence_percent"],
        "top_options": top_options,
        "estimated_inputs": estimated,
        "resolved_climate_zone": resolved_zone,
        "friendly_summary": {
            "en": {
                "headline": f"Best Crop for Your Field: {best_labels['en']}",
                "why_it_fits": (
                    f"Based on your {soil['en'].lower()}, {cond['en'].lower()} land, "
                    f"{seas['en'].lower()} weather, {irr['en'].lower()} water supply, "
                    f"and area ({loc_en}), our AI model suggests {best_labels['en']} is a strong match."
                ),
                "practical_tips": [
                    "Buy good-quality certified seeds from a trusted store or Rythu Bharosa Kendra (RBK).",
                    "Add well-rotted cow dung (FYM) or compost before final ploughing to keep soil healthy.",
                    "Check local market price and expected water availability before sowing the whole field.",
                    "If you want exact numbers, get a free Soil Health Card test from your local agriculture office.",
                ],
                "disclaimer": (
                    "No soil report was needed — we estimated soil values from your simple answers and ran "
                    "the trained AI crop model. Always confirm the final crop and seed variety with your local Agriculture Officer / KVK."
                ),
            },
            "te": {
                "headline": f"మీ పొలానికి సరిపోయే ఉత్తమ పంట: {best_labels['te']}",
                "why_it_fits": (
                    f"మీ {soil['te']}, {cond['te']}, {seas['te']}, {irr['te']} నీటి వసతి "
                    f"మరియు మీ ప్రాంతం ({loc_te}) ఆధారంగా, మా AI మోడల్ {best_labels['te']} పంటను సూచిస్తోంది."
                ),
                "practical_tips": [
                    "మంచి నాణ్యత గల ధృవీకరించిన విత్తనాలను నమ్మకమైన దుకాణం లేదా రైతు భరోసా కేంద్రం (RBK) నుండి కొనండి.",
                    "ఆఖరి దుక్కిలో బాగా మగ్గిన పశువుల ఎరువు లేదా కంపోస్ట్ వేస్తే నేల బలంగా ఉంటుంది.",
                    "మొత్తం పొలంలో విత్తే ముందు స్థానిక మార్కెట్ ధర మరియు నీటి లభ్యతను ఒకసారి చూసుకోండి.",
                    "ఖచ్చితమైన ఫలితాల కోసం స్థానిక వ్యవసాయ కార్యాలయంలో ఉచిత మట్టి పరీక్ష (సాయిల్ హెల్త్ కార్డ్) చేయించుకోండి.",
                ],
                "disclaimer": (
                    "మట్టి రిపోర్ట్ లేకుండానే మీ సులభమైన సమాధానాల నుండి విలువలను అంచనా వేసి AI మోడల్‌తో ఫలితం ఇచ్చాము. "
                    "విత్తే ముందు స్థానిక వ్యవసాయ అధికారి / KVK వద్ద నిర్ధారించుకోండి."
                ),
            },
        },
    }


def fertilizer_guidance_farmer_mode(
    crop: str,
    soil_type: str = "unknown",
    land_condition: str = "healthy",
    symptoms: Optional[List[str]] = None,
    location: str = "",
    season: str = "kharif",
    climate_zone: str = "auto",
    land_acres: float = 1.0,
) -> Dict[str, Any]:
    safe_acres = max(0.1, min(1000.0, float(land_acres or 1.0)))
    ha_factor = safe_acres * HECTARES_PER_ACRE
    sym_list = [s for s in (symptoms or ["unsure"]) if s in FERTILIZER_SYMPTOMS]
    if not sym_list:
        sym_list = ["unsure"]

    estimated, resolved_zone = estimate_model_inputs(
        soil_type=soil_type,
        land_condition=land_condition,
        season=season,
        location=location,
        climate_zone=climate_zone,
        symptoms=sym_list,
    )

    result = generate_fertilizer_guidance(
        crop=crop,
        n_val=estimated["N"],
        p_val=estimated["P"],
        k_val=estimated["K"],
        temperature=estimated["temperature"],
        humidity=estimated["humidity"],
        ph=estimated["ph"],
        rainfall=estimated["rainfall"],
    )
    if result.get("mode") == "setup_required":
        return result

    def_n = result["deficits"]["N"]
    def_p = result["deficits"]["P"]
    def_k = result["deficits"]["K"]

    # Convert deficits from kg/ha to kg for the farmer's chosen field size in acres
    urea_ha = def_n / 0.46 if def_n > 0 else 0.0
    dap_ha = def_p / 0.46 if def_p > 0 else 0.0
    mop_ha = def_k / 0.60 if def_k > 0 else 0.0

    urea_field = round(urea_ha * ha_factor, 1)
    dap_field = round(dap_ha * ha_factor, 1)
    mop_field = round(mop_ha * ha_factor, 1)

    urea_bags = round(urea_field / 45.0, 1) if urea_field > 0 else 0.0
    dap_bags = round(dap_field / 50.0, 1) if dap_field > 0 else 0.0
    mop_bags = round(mop_field / 50.0, 1) if mop_field > 0 else 0.0

    crop_labels = _crop_name_pair(result["crop_key"])
    soil = SOIL_TYPES.get(soil_type, SOIL_TYPES["unknown"])
    cond = LAND_CONDITIONS.get(land_condition, LAND_CONDITIONS["healthy"])

    symptom_notes_en = [FERTILIZER_SYMPTOMS[s]["note_en"] for s in sym_list]
    symptom_notes_te = [FERTILIZER_SYMPTOMS[s]["note_te"] for s in sym_list]

    acres_label = int(safe_acres) if safe_acres.is_integer() else round(safe_acres, 2)

    return {
        **result,
        "mode": "trained_model_farmer_friendly",
        "crop_name": crop_labels,
        "land_acres": safe_acres,
        "estimated_inputs": estimated,
        "resolved_climate_zone": resolved_zone,
        "symptoms_selected": sym_list,
        "field_plan": {
            "urea_kg": urea_field,
            "urea_bags_45kg": urea_bags,
            "dap_kg": dap_field,
            "dap_bags_50kg": dap_bags,
            "mop_kg": mop_field,
            "mop_bags_50kg": mop_bags,
        },
        "friendly_summary": {
            "en": {
                "headline": f"Simple Fertilizer Plan for {crop_labels['en']} ({acres_label} acre{'s' if safe_acres != 1 else ''})",
                "what_we_noticed": " ".join(symptom_notes_en),
                "simple_steps": [
                    f"Before sowing / planting: Put all {dap_field} kg DAP, half of Potash ({round(mop_field / 2, 1)} kg), and a little Urea ({round(urea_field * 0.25, 1)} kg) into the soil.",
                    f"After 3 weeks: When soil is moist, spread half of Urea ({round(urea_field * 0.50, 1)} kg) evenly.",
                    f"At flowering (6 weeks): Add the last Urea ({round(urea_field * 0.25, 1)} kg) and remaining Potash ({round(mop_field / 2, 1)} kg).",
                ],
                "items": [
                    {
                        "name": "Urea (helps plants grow tall & green)",
                        "amount": f"{urea_field} kg (~{urea_bags} bag{'s' if urea_bags != 1 else ''} of 45 kg)" if urea_field > 0 else "None extra needed right now",
                        "why": "Gives green colour and leafy strength.",
                    },
                    {
                        "name": "DAP (helps strong roots & flowers)",
                        "amount": f"{dap_field} kg (~{dap_bags} bag{'s' if dap_bags != 1 else ''} of 50 kg)" if dap_field > 0 else "None extra needed right now",
                        "why": "Builds strong roots early in growth.",
                    },
                    {
                        "name": "Potash / MOP (helps bigger grains & fruits)",
                        "amount": f"{mop_field} kg (~{mop_bags} bag{'s' if mop_bags != 1 else ''} of 50 kg)" if mop_field > 0 else "None extra needed right now",
                        "why": "Helps plants fight heat and disease.",
                    },
                ],
                "organic_tip": (
                    f"For {acres_label} acre{'s' if safe_acres != 1 else ''} of {soil['en'].lower()}, "
                    f"mixing {round(2 * safe_acres, 1)}–{round(4 * safe_acres, 1)} tonnes of cow dung (FYM) "
                    "or vermicompost keeps the soil soft and lowers chemical fertilizer cost."
                ),
                "disclaimer": (
                    f"Estimated from your {soil['en'].lower()}, {cond['en'].lower()} land, and visible leaf clues "
                    "using the trained AI fertilizer model. Do not over-apply Urea; confirm dosage with your local RBK / Agriculture Officer."
                ),
            },
            "te": {
                "headline": f"{crop_labels['te']} పంటకు సులభ ఎరువుల ప్రణాళిక ({acres_label} {'ఎకరం' if safe_acres == 1 else 'ఎకరాలు'})",
                "what_we_noticed": " ".join(symptom_notes_te),
                "simple_steps": [
                    f"విత్తే ముందు (ఆఖరి దుక్కిలో): మొత్తం {dap_field} కిలోల DAP, సగం పొటాష్ ({round(mop_field / 2, 1)} కిలోలు), కొద్దిగా యూరియా ({round(urea_field * 0.25, 1)} కిలోలు) మట్టిలో కలపండి.",
                    f"3 వారాల తర్వాత: పొలంలో తేమ ఉన్నప్పుడు సగం యూరియా ({round(urea_field * 0.50, 1)} కిలోలు) సమానంగా చల్లండి.",
                    f"పూత దశలో (6 వారాలకు): మిగిలిన యూరియా ({round(urea_field * 0.25, 1)} కిలోలు) మరియు మిగిలిన పొటాష్ ({round(mop_field / 2, 1)} కిలోలు) వేయండి.",
                ],
                "items": [
                    {
                        "name": "యూరియా (మొక్క పచ్చగా పెరగడానికి)",
                        "amount": f"{urea_field} కిలోలు (సుమారు {urea_bags} బస్తాలు - 45 కేజీలు)" if urea_field > 0 else "ఇప్పుడు అదనంగా అవసరం లేదు",
                        "why": "పైరు పచ్చదనంగా, బలంగా పెరుగుతుంది.",
                    },
                    {
                        "name": "DAP (వేర్లు, పూత బలంగా రావడానికి)",
                        "amount": f"{dap_field} కిలోలు (సుమారు {dap_bags} బస్తాలు - 50 కేజీలు)" if dap_field > 0 else "ఇప్పుడు అదనంగా అవసరం లేదు",
                        "why": "మొదటి దశలో వేరు వ్యవస్థను బలపరుస్తుంది.",
                    },
                    {
                        "name": "పొటాష్ / MOP (గింజ / కాయ బరువుకు)",
                        "amount": f"{mop_field} కిలోలు (సుమారు {mop_bags} బస్తాలు - 50 కేజీలు)" if mop_field > 0 else "ఇప్పుడు అదనంగా అవసరం లేదు",
                        "why": "తెగుళ్లను, ఎండను తట్టుకునే శక్తి ఇస్తుంది.",
                    },
                ],
                "organic_tip": (
                    f"{acres_label} {'ఎకరం' if safe_acres == 1 else 'ఎకరాల'} {soil['te']} కు "
                    f"{round(2 * safe_acres, 1)}–{round(4 * safe_acres, 1)} టన్నుల పశువుల ఎరువు లేదా వర్మీకంపోస్ట్ వేస్తే "
                    "నేల సారవంతంగా ఉండి రసాయన ఎరువుల ఖర్చు తగ్గుతుంది."
                ),
                "disclaimer": (
                    f"మీ {soil['te']}, {cond['te']} మరియు ఆకుల లక్షణాల నుండి AI మోడల్‌తో ఈ అంచనా రూపొందించబడింది. "
                    "యూరియాను ఎక్కువగా వేయవద్దు; వాడే ముందు స్థానిక RBK / వ్యవసాయ అధికారి సలహా తీసుకోండి."
                ),
            },
        },
    }


def screen_symptoms_farmer_mode(
    crop: str = "",
    symptoms: Optional[List[str]] = None,
) -> Dict[str, Any]:
    chosen = [s for s in (symptoms or []) if s in DISEASE_SYMPTOMS]
    if not chosen:
        raise ValueError("Please select at least one visible plant problem.")

    crop_clean = (crop or "").strip().lower()
    crop_pair = _crop_name_pair(crop_clean) if crop_clean else {"en": "your crop", "te": "మీ పంట"}

    findings_en = []
    findings_te = []
    for key in chosen:
        info = DISEASE_SYMPTOMS[key]
        findings_en.append(
            {
                "symptom": info["en"],
                "possible_cause": info["likely_en"],
                "safe_first_step": info["action_en"],
                "when_to_get_help": info["caution_en"],
            }
        )
        findings_te.append(
            {
                "symptom": info["te"],
                "possible_cause": info["likely_te"],
                "safe_first_step": info["action_te"],
                "when_to_get_help": info["caution_te"],
            }
        )

    return {
        "mode": "symptom_screening",
        "crop": crop_clean or None,
        "crop_name": crop_pair,
        "symptoms": chosen,
        "friendly_summary": {
            "en": {
                "headline": f"Quick Symptom Check for {crop_pair['en']}",
                "findings": findings_en,
                "next_step": (
                    "For a sharper AI check, take a clear close-up photo of an affected leaf or fruit "
                    "in daylight and upload it using the Photo Check above."
                ),
                "disclaimer": (
                    "This symptom check is general farmer guidance (not an AI photo scan). "
                    "Always verify before spraying strong chemical pesticides."
                ),
            },
            "te": {
                "headline": f"{crop_pair['te']} పంటకు లక్షణాల ఆధారిత ప్రాథమిక పరీక్ష",
                "findings": findings_te,
                "next_step": (
                    "మరింత ఖచ్చితమైన AI పరీక్ష కోసం, పగటి వెలుతురులో తెగులు సోకిన ఆకు లేదా పండు ఫోటో తీసి "
                    "పైన ఉన్న ఫోటో పరీక్షలో అప్‌లోడ్ చేయండి."
                ),
                "disclaimer": (
                    "ఇది లక్షణాల ఆధారిత సాధారణ సూచన మాత్రమే (AI ఫోటో పరీక్ష కాదు). "
                    "రసాయన మందులు పిచికారీ చేసే ముందు వ్యవసాయ అధికారితో నిర్ధారించుకోండి."
                ),
            },
        },
    }
