"""Train MobileNetV2 transfer-learning CNN for plant leaf disease detection."""
import argparse
import json
from pathlib import Path
from typing import Any, Dict, Optional

BACKEND_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_OUT = BACKEND_ROOT / "artifacts"


def train_disease_model(
    data_dir: Path | str,
    epochs: int = 8,
    batch_size: int = 32,
    image_size: int = 224,
    output_dir: Optional[Path | str] = None,
    weights: Optional[str] = "imagenet",
) -> Dict[str, Any]:
    import tensorflow as tf

    data = Path(data_dir)
    if not data.exists() or not data.is_dir():
        raise FileNotFoundError(f"Dataset directory not found: {data}")

    out = Path(output_dir) if output_dir else DEFAULT_OUT
    out.mkdir(parents=True, exist_ok=True)

    train_ds = tf.keras.utils.image_dataset_from_directory(
        data,
        validation_split=0.2,
        subset="training",
        seed=42,
        image_size=(image_size, image_size),
        batch_size=batch_size,
    )
    valid_ds = tf.keras.utils.image_dataset_from_directory(
        data,
        validation_split=0.2,
        subset="validation",
        seed=42,
        image_size=(image_size, image_size),
        batch_size=batch_size,
    )
    class_names = train_ds.class_names
    autotune = tf.data.AUTOTUNE
    train_ds = train_ds.prefetch(autotune)
    valid_ds = valid_ds.prefetch(autotune)

    base = tf.keras.applications.MobileNetV2(
        input_shape=(image_size, image_size, 3),
        include_top=False,
        weights=weights,
    )
    base.trainable = False

    inputs = tf.keras.Input((image_size, image_size, 3))
    x = tf.keras.applications.mobilenet_v2.preprocess_input(inputs)
    x = base(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dropout(0.25)(x)
    outputs = tf.keras.layers.Dense(len(class_names), activation="softmax")(x)

    model = tf.keras.Model(inputs, outputs)
    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    history = model.fit(train_ds, validation_data=valid_ds, epochs=epochs)

    model_path = out / "disease_model.keras"
    classes_path = out / "disease_classes.json"
    model.save(model_path)
    classes_path.write_text(json.dumps(class_names, indent=2), encoding="utf-8")

    return {
        "saved_model": str(model_path),
        "saved_classes": str(classes_path),
        "classes_count": len(class_names),
        "epochs": epochs,
        "final_accuracy": round(float(history.history["accuracy"][-1]), 4),
        "final_val_accuracy": round(float(history.history["val_accuracy"][-1]), 4),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--epochs", type=int, default=8)
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()
    result = train_disease_model(
        data_dir=args.data_dir,
        epochs=args.epochs,
        batch_size=args.batch_size,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
