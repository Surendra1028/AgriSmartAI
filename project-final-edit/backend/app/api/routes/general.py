from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.db.database import get_db
from app.db.models import Prediction
from app.core.security import get_current_user
from app.db.models import User
router = APIRouter(tags=["Platform"])
@router.get("/api/v1/history")
def history(limit: int = 50, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Prediction).filter(Prediction.user_id == user.id).order_by(desc(Prediction.created_at)).limit(min(max(limit,1),200)).all()
    return [{"id": r.id, "module": r.module, "input": r.input_json, "result": r.result_json,
             "created_at": r.created_at.isoformat() if r.created_at else None} for r in rows]
