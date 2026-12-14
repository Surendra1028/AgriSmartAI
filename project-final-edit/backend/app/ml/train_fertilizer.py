"""Train fertilizer NPK target & soil suitability models from the crop recommendation dataset."""
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "crop_recommendation.csv"
OUT = ROOT / "artifacts"

CLIMATE_FEATURES = ["temperature", "humidity", "ph", "rainfall"]
NPK_FEATURES = ["N", "P", "K"]


def main():
    if not DATA.exists():
        raise FileNotFoundError(f"Trained dataset not found at {DATA}.")

    df = pd.read_csv(DATA)
    required = NPK_FEATURES + CLIMATE_FEATURES + ["label"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing dataset columns: {missing}")

    df = df.dropna(subset=required).copy()
    df["label"] = df["label"].astype(str).str.strip().str.lower()

    if df["label"].nunique() < 2 or df["label"].value_counts().min() < 2:
        raise ValueError("Dataset must contain at least 2 crops with at least 2 rows each.")

    # Stratified split for honest evaluation of both regressor & classifier
    train_df, test_df = train_test_split(
        df, test_size=0.2, random_state=42, stratify=df["label"]
    )

    # 1. Target NPK Regressor: learns (crop, climate) -> (N, P, K) from the trained dataset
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
            ("reg", RandomForestRegressor(n_estimators=150, max_depth=12, min_samples_leaf=2, random_state=42, n_jobs=-1)),
        ]
    )
    npk_regressor.fit(train_df[reg_features], train_df[NPK_FEATURES])
    reg_preds = npk_regressor.predict(test_df[reg_features])

    # 2. Soil NPK Suitability Classifier: learns (N, P, K) -> crop probability from the trained dataset
    npk_classifier = RandomForestClassifier(
        n_estimators=150, max_depth=12, min_samples_leaf=2, random_state=42, class_weight="balanced", n_jobs=-1
    )
    npk_classifier.fit(train_df[NPK_FEATURES], train_df["label"])
    clf_preds = npk_classifier.predict(test_df[NPK_FEATURES])

    # Evaluation metrics on held-out test split
    mae_per_nutrient = {
        nut: round(float(mean_absolute_error(test_df[nut], reg_preds[:, idx])), 2)
        for idx, nut in enumerate(NPK_FEATURES)
    }
    r2_per_nutrient = {
        nut: round(float(r2_score(test_df[nut], reg_preds[:, idx])), 4)
        for idx, nut in enumerate(NPK_FEATURES)
    }
    clf_acc = round(float(accuracy_score(test_df["label"], clf_preds)), 4)

    # Re-fit final production models on full validated dataset and compute per-crop dataset summaries
    npk_regressor.fit(df[reg_features], df[NPK_FEATURES])
    npk_classifier.fit(df[NPK_FEATURES], df["label"])

    crop_profiles = {}
    for crop_name, grp in df.groupby("label"):
        crop_profiles[crop_name] = {
            "sample_count": int(len(grp)),
            "median_climate": {col: round(float(grp[col].median()), 2) for col in CLIMATE_FEATURES},
            "median_npk": {col: round(float(grp[col].median()), 1) for col in NPK_FEATURES},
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
        "dataset_source": str(DATA.name),
        "dataset_rows": int(len(df)),
    }

    OUT.mkdir(parents=True, exist_ok=True)
    model_path = OUT / "fertilizer_model.joblib"
    metrics_path = OUT / "fertilizer_metrics.json"
    joblib.dump(artifact, model_path, compress=3)

    metrics = {
        "dataset": str(DATA.name),
        "rows": int(len(df)),
        "crops_count": len(crop_profiles),
        "npk_regressor_mae": mae_per_nutrient,
        "npk_regressor_r2": r2_per_nutrient,
        "npk_classifier_accuracy": clf_acc,
    }
    metrics_path.write_text(json.dumps(metrics, indent=2))
    print(json.dumps({"saved": str(model_path), "metrics": metrics}, indent=2))


if __name__ == "__main__":
    main()
