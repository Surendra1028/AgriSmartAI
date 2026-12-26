"""Trained crop recommendation ML service (Scikit-learn Random Forest)."""
import threading
from pathlib import Path
from typing import Any, Dict, Optional

import joblib
import numpy as np
import pandas as pd
from django.conf import settings

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

_model_cache: Dict[str, Any] = {"path": None, "mtime": None, "model": None}
_cache_lock = threading.Lock()


def load_crop_model(path: Optional[str] = None):
    model_path = Path(path or settings.CROP_MODEL_PATH)
    if not model_path.exists():
        return None
    mtime = model_path.stat().st_mtime
    with _cache_lock:
        if (
            _model_cache["model"] is not None
            and _model_cache["path"] == str(model_path)
            and _model_cache["mtime"] == mtime
        ):
            return _model_cache["model"]
        model = joblib.load(model_path)
        _model_cache.update({"path": str(model_path), "mtime": mtime, "model": model})
        return model


def clear_crop_model_cache() -> None:
    with _cache_lock:
        _model_cache.update({"path": None, "mtime": None, "model": None})


def predict_crop(data: Dict[str, Any], top_k: int = 1) -> Dict[str, Any]:
    model = load_crop_model()
    if model is None:
        return {
            "prediction": None,
            "mode": "setup_required",
            "message": "Train the crop model using `python manage.py train_crop`.",
        }

    row = pd.DataFrame([{k: data[k] for k in FEATURES}], columns=FEATURES)
    pred = str(model.predict(row)[0])
    confidence = None
    top_predictions = []
    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(row)[0]
        classes = [str(c) for c in model.classes_]
        order = np.argsort(probs)[::-1]
        confidence = round(float(probs[order[0]]) * 100, 2)
        pred = classes[int(order[0])]
        for idx in order[: max(1, top_k)]:
            top_predictions.append(
                {
                    "crop": classes[int(idx)],
                    "confidence_percent": round(float(probs[int(idx)]) * 100, 2),
                }
            )
    result = {
        "prediction": pred,
        "confidence_percent": confidence,
        "mode": "trained_model",
        "model_used": "crop_recommendation.joblib",
    }
    if top_k > 1:
        result["top_predictions"] = top_predictions
    return result
