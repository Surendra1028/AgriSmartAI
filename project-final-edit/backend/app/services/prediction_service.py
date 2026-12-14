from pathlib import Path
import joblib
import numpy as np
from app.core.config import CROP_MODEL_PATH
from app.services.fertilizer_service import generate_fertilizer_guidance

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


def load_model(path):
    return joblib.load(path) if Path(path).exists() else None


def predict_crop(data):
    model = load_model(CROP_MODEL_PATH)
    if model is None:
        return {
            "prediction": None,
            "mode": "setup_required",
            "message": "Train the crop model using docs/DATASETS.md and app/ml/train_crop.py.",
        }
    import pandas as pd

    row = pd.DataFrame([{k: data[k] for k in FEATURES}], columns=FEATURES)
    pred = str(model.predict(row)[0])
    confidence = (
        round(float(np.max(model.predict_proba(row)[0])) * 100, 2)
        if hasattr(model, "predict_proba")
        else None
    )
    return {
        "prediction": pred,
        "confidence_percent": confidence,
        "mode": "trained_model",
    }


def fertilizer_guidance(
    crop,
    nitrogen,
    phosphorus,
    potassium,
    temperature=None,
    humidity=None,
    ph=None,
    rainfall=None,
):
    result = generate_fertilizer_guidance(
        crop,
        nitrogen,
        phosphorus,
        potassium,
        temperature=temperature,
        humidity=humidity,
        ph=ph,
        rainfall=rainfall,
    )
    if result.get("mode") == "setup_required":
        return result
    lowest = result["lowest_reported_nutrient"]
    result["observation"] = (
        f"{lowest} is the lowest of the three entered NPK values relative to trained dataset crop requirements."
    )
    result["guidance"] = result["advisory"]["en"]["safety_disclaimer"]
    return result
