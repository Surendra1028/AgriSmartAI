"""Generate realistic agronomic baseline dataset and train the crop model."""
from pathlib import Path
from typing import Dict, Any, Optional

import numpy as np
import pandas as pd

from .train_crop import train_crop_model

BACKEND_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATA_DIR = BACKEND_ROOT / "data"
DEFAULT_ARTIFACTS_DIR = BACKEND_ROOT / "artifacts"


def build_crop_recommendation_model(
    data_dir: Optional[Path | str] = None,
    artifacts_dir: Optional[Path | str] = None,
) -> Dict[str, Any]:
    d_dir = Path(data_dir) if data_dir else DEFAULT_DATA_DIR
    a_dir = Path(artifacts_dir) if artifacts_dir else DEFAULT_ARTIFACTS_DIR
    d_dir.mkdir(parents=True, exist_ok=True)
    a_dir.mkdir(parents=True, exist_ok=True)

    np.random.seed(42)
    crop_specs = {
        "rice": {"N": (80, 10), "P": (45, 8), "K": (40, 5), "temp": (24, 2), "humidity": (82, 3), "ph": (6.4, 0.4), "rain": (230, 25)},
        "maize": {"N": (80, 10), "P": (48, 7), "K": (20, 4), "temp": (22, 3), "humidity": (65, 5), "ph": (6.3, 0.4), "rain": (85, 12)},
        "chickpea": {"N": (40, 8), "P": (68, 7), "K": (80, 5), "temp": (19, 2), "humidity": (17, 3), "ph": (7.3, 0.5), "rain": (80, 10)},
        "kidneybeans": {"N": (20, 5), "P": (67, 6), "K": (20, 3), "temp": (20, 3), "humidity": (22, 4), "ph": (5.7, 0.3), "rain": (105, 20)},
        "pigeonpeas": {"N": (20, 5), "P": (68, 6), "K": (20, 3), "temp": (28, 4), "humidity": (48, 8), "ph": (5.8, 0.8), "rain": (145, 30)},
        "mothbeans": {"N": (22, 5), "P": (48, 6), "K": (20, 3), "temp": (28, 3), "humidity": (53, 7), "ph": (6.8, 1.0), "rain": (51, 10)},
        "mungbean": {"N": (21, 5), "P": (48, 6), "K": (20, 3), "temp": (28, 2), "humidity": (85, 4), "ph": (6.7, 0.3), "rain": (48, 8)},
        "blackgram": {"N": (40, 6), "P": (67, 6), "K": (19, 3), "temp": (30, 3), "humidity": (65, 4), "ph": (7.1, 0.3), "rain": (68, 6)},
        "lentil": {"N": (19, 5), "P": (68, 6), "K": (19, 3), "temp": (25, 3), "humidity": (65, 4), "ph": (6.9, 0.4), "rain": (46, 6)},
        "pomegranate": {"N": (19, 5), "P": (19, 4), "K": (40, 4), "temp": (22, 2), "humidity": (90, 3), "ph": (6.4, 0.4), "rain": (108, 6)},
        "banana": {"N": (100, 10), "P": (82, 7), "K": (50, 4), "temp": (27, 2), "humidity": (80, 3), "ph": (6.0, 0.3), "rain": (105, 10)},
        "mango": {"N": (20, 5), "P": (27, 5), "K": (30, 4), "temp": (31, 3), "humidity": (50, 4), "ph": (5.8, 0.6), "rain": (95, 8)},
        "grapes": {"N": (23, 5), "P": (132, 8), "K": (200, 5), "temp": (24, 8), "humidity": (82, 3), "ph": (6.0, 0.3), "rain": (70, 5)},
        "watermelon": {"N": (99, 10), "P": (17, 4), "K": (50, 4), "temp": (26, 2), "humidity": (85, 3), "ph": (6.5, 0.3), "rain": (51, 6)},
        "muskmelon": {"N": (100, 10), "P": (18, 4), "K": (50, 4), "temp": (29, 2), "humidity": (92, 2), "ph": (6.4, 0.2), "rain": (25, 3)},
        "apple": {"N": (21, 5), "P": (134, 8), "K": (200, 5), "temp": (23, 2), "humidity": (92, 2), "ph": (5.9, 0.3), "rain": (113, 8)},
        "orange": {"N": (20, 5), "P": (17, 4), "K": (10, 3), "temp": (23, 8), "humidity": (92, 2), "ph": (7.0, 0.5), "rain": (110, 8)},
        "papaya": {"N": (50, 8), "P": (59, 6), "K": (50, 4), "temp": (34, 3), "humidity": (92, 2), "ph": (6.7, 0.2), "rain": (143, 25)},
        "coconut": {"N": (22, 5), "P": (17, 4), "K": (30, 4), "temp": (27, 2), "humidity": (95, 2), "ph": (6.0, 0.3), "rain": (176, 25)},
        "cotton": {"N": (118, 12), "P": (46, 6), "K": (20, 3), "temp": (24, 2), "humidity": (80, 3), "ph": (6.9, 0.5), "rain": (80, 12)},
        "jute": {"N": (78, 10), "P": (47, 6), "K": (40, 4), "temp": (25, 2), "humidity": (80, 4), "ph": (6.7, 0.3), "rain": (175, 20)},
        "coffee": {"N": (101, 10), "P": (29, 5), "K": (30, 4), "temp": (26, 2), "humidity": (59, 6), "ph": (6.8, 0.4), "rain": (158, 20)},
    }

    rows = []
    for crop, prof in crop_specs.items():
        for _ in range(100):
            rows.append(
                {
                    "N": round(float(np.clip(np.random.normal(prof["N"][0], prof["N"][1]), 0, 140)), 1),
                    "P": round(float(np.clip(np.random.normal(prof["P"][0], prof["P"][1]), 5, 145)), 1),
                    "K": round(float(np.clip(np.random.normal(prof["K"][0], prof["K"][1]), 5, 205)), 1),
                    "temperature": round(float(np.clip(np.random.normal(prof["temp"][0], prof["temp"][1]), 8, 45)), 2),
                    "humidity": round(float(np.clip(np.random.normal(prof["humidity"][0], prof["humidity"][1]), 14, 99)), 2),
                    "ph": round(float(np.clip(np.random.normal(prof["ph"][0], prof["ph"][1]), 3.5, 9.5)), 2),
                    "rainfall": round(float(np.clip(np.random.normal(prof["rain"][0], prof["rain"][1]), 20, 300)), 2),
                    "label": crop,
                }
            )

    crop_csv_path = d_dir / "crop_recommendation.csv"
    pd.DataFrame(rows).to_csv(crop_csv_path, index=False)
    print(f"Saved {len(rows)} rows to {crop_csv_path}")
    return train_crop_model(data_path=crop_csv_path, output_dir=a_dir, n_estimators=150)


def main():
    print(build_crop_recommendation_model())


if __name__ == "__main__":
    main()
