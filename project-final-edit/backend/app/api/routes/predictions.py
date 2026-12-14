from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from pathlib import Path
from app.db.database import get_db
from app.db.models import Prediction, User
from app.schemas import CropInput, FertilizerInput
from app.services.prediction_service import predict_crop, fertilizer_guidance
from app.services.fertilizer_service import get_supported_fertilizer_crops
from app.core.config import (
    DISEASE_MODEL_PATH,
    DISEASE_CLASSES_PATH,
    FRUIT_DISEASE_MODEL_PATH,
    FRUIT_DISEASE_CLASSES_PATH,
)
from app.services.crop_disease_service import predict_produce_disease
from app.core.security import get_current_user

router = APIRouter(prefix="/api/v1", tags=["Predictions"])


def save(db, module, inputs, result, user_id):
    row = Prediction(user_id=user_id, module=module, input_json=inputs, result_json=result)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row.id


@router.post("/predict/crop")
def crop(payload: CropInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    data = payload.model_dump()
    result = predict_crop(data)
    result["history_id"] = save(db, "crop_recommendation", data, result, user.id)
    return result


@router.get("/fertilizer/crops")
def fertilizer_crops():
    crops = get_supported_fertilizer_crops()
    return {"crops": crops, "model_used": "fertilizer_model.joblib"}


@router.post("/predict/fertilizer")
def fertilizer(
    payload: FertilizerInput | None = None,
    crop: str | None = None,
    nitrogen: float | None = None,
    phosphorus: float | None = None,
    potassium: float | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if payload is not None:
        c, n, p, k = payload.crop, payload.nitrogen, payload.phosphorus, payload.potassium
        temp, hum, ph_val, rain = payload.temperature, payload.humidity, payload.ph, payload.rainfall
    elif crop is not None and nitrogen is not None and phosphorus is not None and potassium is not None:
        c, n, p, k = crop, nitrogen, phosphorus, potassium
        temp = hum = ph_val = rain = None
    else:
        raise HTTPException(
            status_code=422,
            detail="Missing required fertilizer parameters (crop, nitrogen, phosphorus, potassium).",
        )

    data = {
        "crop": c,
        "nitrogen": n,
        "phosphorus": p,
        "potassium": k,
        "temperature": temp,
        "humidity": hum,
        "ph": ph_val,
        "rainfall": rain,
    }
    try:
        result = fertilizer_guidance(
            c, n, p, k, temperature=temp, humidity=hum, ph=ph_val, rainfall=rain
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    result["history_id"] = save(db, "fertilizer_guidance", data, result, user.id)
    return result


@router.post("/predict/disease")
async def disease(
    file: UploadFile = File(...),
    scan_type: str = Form("auto"),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if scan_type not in {"auto", "leaf", "fruit"}:
        raise HTTPException(422, "scan_type must be 'auto', 'leaf', or 'fruit'.")
    if file.content_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise HTTPException(415, "Upload a JPEG, PNG or WebP image.")
    content = await file.read(8 * 1024 * 1024 + 1)
    if len(content) > 8 * 1024 * 1024:
        raise HTTPException(413, "Image must be 8 MB or smaller.")

    leaf_ready = Path(DISEASE_MODEL_PATH).exists() and Path(DISEASE_CLASSES_PATH).exists()
    fruit_ready = Path(FRUIT_DISEASE_MODEL_PATH).exists() and Path(FRUIT_DISEASE_CLASSES_PATH).exists()
    if scan_type == "leaf" and not leaf_ready:
        raise HTTPException(503, "Leaf disease model not trained. Follow docs/DATASETS.md and app/ml/train_disease.py.")
    if scan_type == "fruit" and not fruit_ready:
        raise HTTPException(503, "Fruit disease model not trained.")
    if not leaf_ready and not fruit_ready:
        raise HTTPException(503, "Disease model not trained. Follow docs/DATASETS.md and app/ml/train_disease.py.")

    try:
        import io
        from PIL import Image, UnidentifiedImageError

        try:
            with Image.open(io.BytesIO(content)) as check_image:
                check_image.verify()
            image = Image.open(io.BytesIO(content)).convert("RGB")
        except (UnidentifiedImageError, OSError, ValueError):
            raise HTTPException(400, "The uploaded file is not a valid supported image.")

        try:
            result = predict_produce_disease(image, scan_type=scan_type)
        except ValueError as e:
            raise HTTPException(400, str(e))

        result["history_id"] = save(
            db,
            "crop_disease",
            {"filename": file.filename, "scan_type": scan_type},
            result,
            user.id,
        )
        return result
    except HTTPException:
        raise
    except ImportError:
        raise HTTPException(
            503,
            "TensorFlow is not installed in this environment. Install the optional disease-model dependencies.",
        )
    except Exception as exc:
        raise HTTPException(500, f"Image processing failed: {exc}")
