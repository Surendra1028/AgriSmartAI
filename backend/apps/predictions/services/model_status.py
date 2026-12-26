"""Utility to report readiness, artifact sizes, class counts, and metrics for all ML/DL models."""
import json
from pathlib import Path
from typing import Any, Dict, Optional

from django.conf import settings


def _read_json(path: Path) -> Optional[Any]:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _file_size_mb(path: Path) -> Optional[float]:
    if not path.exists():
        return None
    return round(path.stat().st_size / (1024 * 1024), 2)


def get_models_status() -> Dict[str, Dict[str, Any]]:
    crop_model = Path(settings.CROP_MODEL_PATH)
    crop_metrics = Path(settings.CROP_METRICS_PATH)

    fert_model = Path(settings.FERTILIZER_MODEL_PATH)
    fert_metrics = Path(settings.FERTILIZER_METRICS_PATH)

    leaf_model = Path(settings.DISEASE_MODEL_PATH)
    leaf_classes = Path(settings.DISEASE_CLASSES_PATH)
    leaf_class_list = _read_json(leaf_classes)

    fruit_model = Path(settings.FRUIT_DISEASE_MODEL_PATH)
    fruit_classes = Path(settings.FRUIT_DISEASE_CLASSES_PATH)
    fruit_class_list = _read_json(fruit_classes)

    return {
        "crop_recommendation": {
            "type": "ML (Scikit-learn RandomForestClassifier)",
            "artifact": crop_model.name,
            "ready": crop_model.exists(),
            "size_mb": _file_size_mb(crop_model),
            "metrics": _read_json(crop_metrics),
        },
        "fertilizer_guidance": {
            "type": "ML (Scikit-learn RandomForestRegressor + RandomForestClassifier)",
            "artifact": fert_model.name,
            "ready": fert_model.exists(),
            "size_mb": _file_size_mb(fert_model),
            "metrics": _read_json(fert_metrics),
        },
        "leaf_disease": {
            "type": "DL (TensorFlow/Keras CNN)",
            "artifact": leaf_model.name,
            "ready": leaf_model.exists() and isinstance(leaf_class_list, list) and len(leaf_class_list) > 0,
            "size_mb": _file_size_mb(leaf_model),
            "classes_count": len(leaf_class_list) if isinstance(leaf_class_list, list) else 0,
        },
        "fruit_disease": {
            "type": "DL (TensorFlow Lite)",
            "artifact": fruit_model.name,
            "ready": fruit_model.exists() and isinstance(fruit_class_list, list) and len(fruit_class_list) > 0,
            "size_mb": _file_size_mb(fruit_model),
            "classes_count": len(fruit_class_list) if isinstance(fruit_class_list, list) else 0,
        },
    }
