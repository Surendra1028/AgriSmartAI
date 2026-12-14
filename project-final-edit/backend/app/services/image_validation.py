"""Input sanity validation for uploaded plant leaf and fruit images.

Rejects obvious non-plant inputs (human portraits/skin-dominant photos and blank/non-botanical scenes)
before running inference on the trained leaf and fruit disease models.
"""
from typing import Tuple, Optional, Dict, Any
import numpy as np
from PIL import Image


def validate_produce_image(image: Image.Image) -> Dict[str, Any]:
    """Validate whether an uploaded image is plausible plant/fruit imagery for model inference.

    Returns dict with:
        is_valid: bool
        category: 'plant' | 'human' | 'non_plant'
        error_message: Optional[str]
    """
    arr = np.array(image.convert("RGB"), dtype=np.float32)
    R, G, B = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    hsv = np.array(image.convert("HSV"))
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    # Daylight skin tone cluster with natural skin saturation bounds
    skin_mask = (
        (R > 95)
        & (G > 40)
        & (B > 20)
        & ((np.maximum(np.maximum(R, G), B) - np.minimum(np.minimum(R, G), B)) > 15)
        & (np.abs(R - G) > 15)
        & (R > G)
        & (R > B)
        & (s >= 25)
        & (s <= 125)
    )
    skin_pct = float(np.mean(skin_mask) * 100)

    # Foliage / fruit color bands in PIL HSV (0..255 scale)
    leaf_mask = (h >= 50) & (h <= 120) & (s >= 25) & (v >= 25)
    red_mask = ((h <= 11) | (h >= 242)) & (s >= 100) & (v >= 30)
    orange_mask = (h >= 12) & (h <= 30) & (s >= 120) & (v >= 35)
    yellow_mask = (h >= 31) & (h <= 49) & (s >= 100) & (v >= 35)
    purple_mask = (h >= 180) & (h <= 235) & (s >= 35) & (v >= 20)

    produce_color_pct = float(
        np.mean(leaf_mask | red_mask | orange_mask | yellow_mask | purple_mask) * 100
    )

    if skin_pct > 8.0 and produce_color_pct < 28.0:
        return {
            "is_valid": False,
            "category": "human",
            "error_message": (
                "Irrelevant image detected: The uploaded image appears to be a human photo or portrait. "
                "Disease detection is designed exclusively for crop leaves and fruits. "
                "Please upload a clear photo of an affected plant leaf or fruit."
            ),
        }

    if produce_color_pct < 5.0:
        return {
            "is_valid": False,
            "category": "non_plant",
            "error_message": (
                "Irrelevant image detected: The uploaded image does not appear to be a crop leaf or fruit. "
                "Disease detection is designed exclusively for crop leaves and fruits. "
                "Please upload a clear photo of an affected plant leaf or fruit."
            ),
        }

    return {
        "is_valid": True,
        "category": "plant",
        "error_message": None,
    }


def validate_plant_image(image: Image.Image) -> Tuple[bool, str, Optional[str]]:
    """Backward-compatible helper function."""
    res = validate_produce_image(image)
    return res["is_valid"], res["category"], res["error_message"]
