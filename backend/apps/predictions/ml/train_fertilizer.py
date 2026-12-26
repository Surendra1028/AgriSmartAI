"""Train fertilizer NPK target regressor & soil suitability classifier."""
import json
from pathlib import Path
from typing import Any, Dict, Optional

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

BACKEND_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATA = BACKEND_ROOT / "data" / "crop_recommendation.csv"
DEFAULT_OUT = BACKEND_ROOT / "artifacts"

CLIMATE_FEATURES = ["temperature", "humidity", "ph", "rainfall"]
NPK_FEATURES = ["N", "P", "K"]


def train_fertilizer_model(
    data_path: Optional[Path | str] = None,
    output_dir: Optional[Path | str] = None,
    n_estimators: int = 150,
) -> Dict[str, Any]:
    data = Path(data_path) if data_path else DEFAULT_DATA
    out = Path(output_dir) if output_dir else DEFAULT_OUT

    if not data.exists():
        raise FileNotFoundError(f"Trained dataset not found at {data}.")

    df = pd.read_csv(data)
    required = NPK_FEATURES + CLIMATE_FEATURES + ["label"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing dataset columns: {missing}")

    df = df.dropna(subset=required).copy()
    df["label"] = df["label"].astype(str).str.strip().str.lower()

    if df["label"].nunique() < 2 or df["label"].value_counts().min() < 2:
        raise ValueError(
            "Dataset must contain at least 2 crops with at least 2 rows each."
        )

    train_df, test_df = train_test_split(
        df, test_size=0.2, random_state=42, stratify=df["label"]
    )

    # 1. Target NPK Regressor: (crop, climate) -> (N, P, K)
    reg_features = ["label"] + CLIMATE_FEATURES
    preprocessor = ColumnTransformer(
        [
            ("crop", OneHotEncoder(handle_unknown="ignore"), ["label"]),
            ("climate", "passthrough", CLIMATE_FEATURES),
        ]
    )
    npk_regressor = Pipeline(
        [
            ("prep", preprocessor),
            (
                "reg",
                RandomForestRegressor(
                    n_estimators=n_estimators,
                    max_depth=12,
                    min_samples_leaf=2,
                    random_state=42,
                    n_jobs=-1,
                ),
            ),
        ]
    )
    npk_regressor.fit(train_df[reg_features], train_df[NPK_FEATURES])
    reg_preds = npk_regressor.predict(test_df[reg_features])

    # 2. Soil NPK Suitability Classifier: (N, P, K) -> crop probabilities
    npk_classifier = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=12,
        min_samples_leaf=2,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1,
    )
    npk_classifier.fit(train_df[NPK_FEATURES], train_df["label"])
    clf_preds = npk_classifier.predict(test_df[NPK_FEATURES])

    mae_per_nutrient = {
        nut: round(float(mean_absolute_error(test_df[nut], reg_preds[:, idx])), 2)
        for idx, nut in enumerate(NPK_FEATURES)
    }
    r2_per_nutrient = {
        nut: round(float(r2_score(test_df[nut], reg_preds[:, idx])), 4)
        for idx, nut in enumerate(NPK_FEATURES)
    }
    clf_acc = round(float(accuracy_score(test_df["label"], clf_preds)), 4)

    # Re-fit final models on the full validated dataset
    npk_regressor.fit(df[reg_features], df[NPK_FEATURES])
    npk_classifier.fit(df[NPK_FEATURES], df["label"])

    crop_profiles = {}
    for crop_name, grp in df.groupby("label"):
        crop_profiles[crop_name] = {
            "sample_count": int(len(grp)),
            "median_climate": {
                col: round(float(grp[col].median()), 2) for col in CLIMATE_FEATURES
            },
            "median_npk": {
                col: round(float(grp[col].median()), 1) for col in NPK_FEATURES
            },
            "iqr_npk": {
                col: {
                    "p25": round(float(grp[col].quantile(0.25)), 1),
                    "p75": round(float(grp[col].quantile(0.75)), 1),
                }
                for col in NPK_FEATURES
            },
        }

    artifact = {
        "npk_regressor": npk_regressor,
        "npk_classifier": npk_classifier,
        "crops": sorted(crop_profiles.keys()),
        "crop_profiles": crop_profiles,
        "dataset_source": data.name,
        "dataset_rows": int(len(df)),
    }

    out.mkdir(parents=True, exist_ok=True)
    model_path = out / "fertilizer_model.joblib"
    metrics_path = out / "fertilizer_metrics.json"
    joblib.dump(artifact, model_path, compress=3)

    metrics = {
        "dataset": data.name,
        "rows": int(len(df)),
        "crops_count": len(crop_profiles),
        "npk_regressor_mae": mae_per_nutrient,
        "npk_regressor_r2": r2_per_nutrient,
        "npk_classifier_accuracy": clf_acc,
    }
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    return {
        "saved": str(model_path),
        "metrics_path": str(metrics_path),
        "metrics": metrics,
    }


def main():
    result = train_fertilizer_model()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
