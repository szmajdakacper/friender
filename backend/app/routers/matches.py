from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.dependencies import get_db, get_current_user
from app.models import User, Match
from app.schemas import MatchOut, MatchUserOut, InterestOut

router = APIRouter(prefix="/api", tags=["matches"])


@router.get("/matches", response_model=list[MatchOut])
def list_matches(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    matches = (
        db.query(Match)
        .filter(
            or_(
                Match.user1_id == current_user.id,
                Match.user2_id == current_user.id,
            )
        )
        .order_by(Match.created_at.desc())
        .all()
    )

    result = []
    for match in matches:
        other_id = match.user2_id if match.user1_id == current_user.id else match.user1_id
        other = db.query(User).filter(User.id == other_id).first()
        result.append(
            MatchOut(
                id=match.id,
                created_at=match.created_at,
                user=MatchUserOut(
                    id=other.id,
                    username=other.username,
                    bio=other.bio or "",
                    age=other.age,
                    avatar_url=other.avatar_url or "",
                    interests=[
                        InterestOut(id=i.id, name=i.name, category=i.category)
                        for i in other.interests
                    ],
                ),
            )
        )
    return result
