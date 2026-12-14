"""Disease detection service powered exclusively by trained leaf CNN and fruit TFLite models."""
import json
import threading
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
import numpy as np
from PIL import Image

from app.core.config import (
    DISEASE_MODEL_PATH,
    DISEASE_CLASSES_PATH,
    FRUIT_DISEASE_MODEL_PATH,
    FRUIT_DISEASE_CLASSES_PATH,
)
from app.services.image_validation import validate_produce_image
from app.services.disease_advisory import get_disease_advisory

_leaf_model = None
_leaf_classes = None
_fruit_interpreter = None
_fruit_classes = None
_model_lock = threading.Lock()


def get_leaf_model_and_classes():
    global _leaf_model, _leaf_classes
    import tensorflow as tf

    mp, cp = Path(DISEASE_MODEL_PATH), Path(DISEASE_CLASSES_PATH)
    if not mp.exists() or not cp.exists():
        return None, None
    with _model_lock:
        if _leaf_model is None:
            _leaf_model = tf.keras.models.load_model(mp)
        if _leaf_classes is None:
            _leaf_classes = json.loads(cp.read_text())
    return _leaf_model, _leaf_classes


def get_fruit_model_and_classes():
    global _fruit_interpreter, _fruit_classes
    import tensorflow as tf

    mp, cp = Path(FRUIT_DISEASE_MODEL_PATH), Path(FRUIT_DISEASE_CLASSES_PATH)
    if not mp.exists() or not cp.exists():
        return None, None
    with _model_lock:
        if _fruit_interpreter is None:
            _fruit_interpreter = tf.lite.Interpreter(model_path=str(mp))
            _fruit_interpreter.allocate_tensors()
        if _fruit_classes is None:
            _fruit_classes = json.loads(cp.read_text())
    return _fruit_interpreter, _fruit_classes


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


def _predict_leaf(image: Image.Image) -> Optional[Tuple[str, float, str, str]]:
    leaf_model, leaf_classes = get_leaf_model_and_classes()
    if leaf_model is None or not leaf_classes:
        return None
    resized = image.resize((128, 128))
    arr = np.expand_dims(np.asarray(resized, dtype=np.float32), 0)
    with _model_lock:
        preds = leaf_model.predict(arr, verbose=0)[0]
    idx = int(np.argmax(preds))
    return leaf_classes[idx], round(float(preds[idx]) * 100, 2), "Leaf", "disease_model.keras"


def _predict_fruit(image: Image.Image) -> Optional[Tuple[str, float, str, str]]:
    fruit_interp, fruit_classes = get_fruit_model_and_classes()
    if fruit_interp is None or not fruit_classes:
        return None
    resized = image.resize((224, 224))
    arr = np.expand_dims(np.asarray(resized, dtype=np.float32), 0)
    with _model_lock:
        in_idx = fruit_interp.get_input_details()[0]["index"]
        out_idx = fruit_interp.get_output_details()[0]["index"]
        fruit_interp.set_tensor(in_idx, arr)
        fruit_interp.invoke()
        preds = fruit_interp.get_tensor(out_idx)[0]
    idx = int(np.argmax(preds))
    return fruit_classes[idx], round(float(preds[idx]) * 100, 2), "Fruit", "fruit_disease_model.tflite"


def predict_produce_disease(image: Image.Image, scan_type: str = "auto") -> Dict[str, Any]:
    """Diagnose diseases using only trained leaf and fruit disease models.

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
