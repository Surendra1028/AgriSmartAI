"""Disease detection DL service powered by trained leaf CNN (Keras) and fruit TFLite models."""
import json
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from django.conf import settings
from PIL import Image

from .disease_advisory import get_disease_advisory
from .image_validation import validate_produce_image

_leaf_cache: Dict[str, Any] = {
    "model_path": None,
    "model_mtime": None,
    "classes_path": None,
    "classes_mtime": None,
    "model": None,
    "classes": None,
}
_fruit_cache: Dict[str, Any] = {
    "model_path": None,
    "model_mtime": None,
    "classes_path": None,
    "classes_mtime": None,
    "interpreter": None,
    "classes": None,
}
_model_lock = threading.Lock()


def _create_tflite_interpreter(model_path: str):
    """Prefer LiteRT interpreter when installed, falling back to tf.lite.Interpreter."""
    try:
        from ai_edge_litert.interpreter import Interpreter

        interpreter = Interpreter(model_path=model_path)
    except ImportError:
        import tensorflow as tf

        interpreter = tf.lite.Interpreter(model_path=model_path)
    interpreter.allocate_tensors()
    return interpreter


def clear_disease_model_cache() -> None:
    with _model_lock:
        _leaf_cache.update(
            {
                "model_path": None,
                "model_mtime": None,
                "classes_path": None,
                "classes_mtime": None,
                "model": None,
                "classes": None,
            }
        )
        _fruit_cache.update(
            {
                "model_path": None,
                "model_mtime": None,
                "classes_path": None,
                "classes_mtime": None,
                "interpreter": None,
                "classes": None,
            }
        )


def get_leaf_model_and_classes() -> Tuple[Optional[Any], Optional[List[str]]]:
    mp, cp = Path(settings.DISEASE_MODEL_PATH), Path(settings.DISEASE_CLASSES_PATH)
    if not mp.exists() or not cp.exists():
        return None, None

    import tensorflow as tf

    m_mtime, c_mtime = mp.stat().st_mtime, cp.stat().st_mtime
    with _model_lock:
        if (
            _leaf_cache["model"] is None
            or _leaf_cache["model_path"] != str(mp)
            or _leaf_cache["model_mtime"] != m_mtime
        ):
            _leaf_cache["model"] = tf.keras.models.load_model(mp)
            _leaf_cache["model_path"] = str(mp)
            _leaf_cache["model_mtime"] = m_mtime

        if (
            _leaf_cache["classes"] is None
            or _leaf_cache["classes_path"] != str(cp)
            or _leaf_cache["classes_mtime"] != c_mtime
        ):
            _leaf_cache["classes"] = json.loads(cp.read_text(encoding="utf-8"))
            _leaf_cache["classes_path"] = str(cp)
            _leaf_cache["classes_mtime"] = c_mtime

        return _leaf_cache["model"], _leaf_cache["classes"]


def get_fruit_model_and_classes() -> Tuple[Optional[Any], Optional[List[str]]]:
    mp = Path(settings.FRUIT_DISEASE_MODEL_PATH)
    cp = Path(settings.FRUIT_DISEASE_CLASSES_PATH)
    if not mp.exists() or not cp.exists():
        return None, None

    m_mtime, c_mtime = mp.stat().st_mtime, cp.stat().st_mtime
    with _model_lock:
        if (
            _fruit_cache["interpreter"] is None
            or _fruit_cache["model_path"] != str(mp)
            or _fruit_cache["model_mtime"] != m_mtime
        ):
            _fruit_cache["interpreter"] = _create_tflite_interpreter(str(mp))
            _fruit_cache["model_path"] = str(mp)
            _fruit_cache["model_mtime"] = m_mtime

        if (
            _fruit_cache["classes"] is None
            or _fruit_cache["classes_path"] != str(cp)
            or _fruit_cache["classes_mtime"] != c_mtime
        ):
            _fruit_cache["classes"] = json.loads(cp.read_text(encoding="utf-8"))
            _fruit_cache["classes_path"] = str(cp)
            _fruit_cache["classes_mtime"] = c_mtime

        return _fruit_cache["interpreter"], _fruit_cache["classes"]


def clean_crop_name(class_key: str) -> str:
    """Extract clean human-readable crop name from a trained model class label."""
    prefix = class_key.split("___")[0] if "___" in class_key else class_key.split("_")[0]
    prefix_lower = prefix.lower()
    if "bell" in prefix_lower or "pepper" in prefix_lower:
        return "Bell Pepper"
    if "corn" in prefix_lower:
        return "Corn (Maize)"
    if "cherry" in prefix_lower:
        return "Cherry"
    return prefix.replace("_", " ").strip().title()


def _target_size_from_shape(shape, default: Tuple[int, int]) -> Tuple[int, int]:
    """Extract (width, height) from a Keras/TFLite NHWC tensor shape."""
    if shape is not None and len(shape) == 4:
        h, w = shape[1], shape[2]
        if isinstance(h, (int, np.integer)) and isinstance(w, (int, np.integer)) and h > 0 and w > 0:
            return (int(w), int(h))
    return default


def _predict_leaf(image: Image.Image) -> Optional[Tuple[str, float, str, str]]:
    leaf_model, leaf_classes = get_leaf_model_and_classes()
    if leaf_model is None or not leaf_classes:
        return None
    target_size = _target_size_from_shape(leaf_model.input_shape, (128, 128))
    resized = image.resize(target_size)
    arr = np.expand_dims(np.asarray(resized, dtype=np.float32), 0)
    with _model_lock:
        preds = leaf_model.predict(arr, verbose=0)[0]
    idx = int(np.argmax(preds))
    return leaf_classes[idx], round(float(preds[idx]) * 100, 2), "Leaf", "disease_model.keras"


def _predict_fruit(image: Image.Image) -> Optional[Tuple[str, float, str, str]]:
    fruit_interp, fruit_classes = get_fruit_model_and_classes()
    if fruit_interp is None or not fruit_classes:
        return None
    with _model_lock:
        in_details = fruit_interp.get_input_details()[0]
        out_details = fruit_interp.get_output_details()[0]
        target_size = _target_size_from_shape(in_details.get("shape"), (224, 224))
        resized = image.resize(target_size)
        arr = np.expand_dims(np.asarray(resized, dtype=np.float32), 0)
        fruit_interp.set_tensor(in_details["index"], arr)
        fruit_interp.invoke()
        preds = fruit_interp.get_tensor(out_details["index"])[0]
    idx = int(np.argmax(preds))
    return fruit_classes[idx], round(float(preds[idx]) * 100, 2), "Fruit", "fruit_disease_model.tflite"


def predict_produce_disease(image: Image.Image, scan_type: str = "auto") -> Dict[str, Any]:
    """Diagnose diseases using trained leaf CNN and fruit TFLite models.

    Raises:
        ValueError with user-facing message if scan_type/image is invalid or confidence is too low.
    """
    if scan_type not in {"auto", "leaf", "fruit"}:
        raise ValueError("scan_type must be 'auto', 'leaf', or 'fruit'.")

    val = validate_produce_image(image)
    if not val["is_valid"]:
        raise ValueError(val["error_message"])

    candidates = []
    if scan_type in {"auto", "leaf"}:
        leaf_res = _predict_leaf(image)
        if leaf_res is not None:
            candidates.append(leaf_res)
    if scan_type in {"auto", "fruit"}:
        fruit_res = _predict_fruit(image)
        if fruit_res is not None:
            candidates.append(fruit_res)

    if not candidates:
        raise ValueError("Trained disease model artifacts are not loaded.")

    predicted_class, confidence, organ_type, model_used = max(candidates, key=lambda c: c[1])

    if confidence < 35.0:
        raise ValueError(
            "Unable to identify disease with sufficient confidence. "
            "Please upload a clearer, well-lit close-up photo of a supported crop leaf or fruit."
        )

    crop_name = clean_crop_name(predicted_class)
    treatment = get_disease_advisory(predicted_class)

    return {
        "predicted_class": predicted_class,
        "crop": crop_name,
        "organ_type": organ_type,
        "confidence_percent": confidence,
        "mode": "trained_model",
        "model_used": model_used,
        "treatment": treatment,
        "disclaimer": "AI screening only; verify with local agriculture extension officer before chemical application.",
    }
