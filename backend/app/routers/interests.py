from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.dependencies import get_db, get_current_user
from app.models import User, Interest
from app.schemas import InterestOut, InterestIds

router = APIRouter(prefix="/api", tags=["interests"])


@router.get("/interests", response_model=list[InterestOut])
def list_interests(db: Session = Depends(get_db)):
    return db.query(Interest).order_by(Interest.category, Interest.name).all()


@router.put("/me/interests", response_model=list[InterestOut])
def set_my_interests(
    data: InterestIds,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    interests = db.query(Interest).filter(Interest.id.in_(data.interest_ids)).all()
    if len(interests) != len(data.interest_ids):
        raise HTTPException(status_code=400, detail="Some interest IDs are invalid")
    current_user.interests = interests
    db.commit()
    db.refresh(current_user)
    return current_user.interests
