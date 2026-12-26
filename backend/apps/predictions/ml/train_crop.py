"""Train crop recommendation Random Forest classifier from CSV dataset."""
import json
from pathlib import Path
from typing import Any, Dict, Optional

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

BACKEND_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATA = BACKEND_ROOT / "data" / "crop_recommendation.csv"
DEFAULT_OUT = BACKEND_ROOT / "artifacts"
FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


def train_crop_model(
    data_path: Optional[Path | str] = None,
    output_dir: Optional[Path | str] = None,
    n_estimators: int = 300,
) -> Dict[str, Any]:
    data = Path(data_path) if data_path else DEFAULT_DATA
    out = Path(output_dir) if output_dir else DEFAULT_OUT

    if not data.exists():
        raise FileNotFoundError(
            f"Crop dataset not found at {data}. See docs/DATASETS.md."
        )

    df = pd.read_csv(data)
    missing = [c for c in FEATURES + ["label"] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing dataset columns: {missing}")

    X = df[FEATURES]
    y = df["label"].astype(str)
    if y.nunique() < 2 or y.value_counts().min() < 2:
        raise ValueError(
            "Each crop label must have at least 2 rows and the dataset must contain at least 2 crop classes."
        )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=n_estimators,
                    random_state=42,
                    class_weight="balanced",
                    n_jobs=-1,
                ),
            ),
        ]
    )
    model.fit(X_train, y_train)
    preds = model.predict(X_test)

    acc = round(float(accuracy_score(y_test, preds)), 4)
    metrics = {
        "accuracy": acc,
        "rows": int(len(df)),
        "crops_count": int(y.nunique()),
        "report": classification_report(y_test, preds, output_dict=True),
    }

    out.mkdir(parents=True, exist_ok=True)
    model_path = out / "crop_recommendation.joblib"
    metrics_path = out / "crop_metrics.json"
    joblib.dump(model, model_path)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    return {
        "accuracy": acc,
        "rows": int(len(df)),
        "crops_count": int(y.nunique()),
        "saved": str(model_path),
        "metrics_path": str(metrics_path),
    }


def main():
    result = train_crop_model()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
