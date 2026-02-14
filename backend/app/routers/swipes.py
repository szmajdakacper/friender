from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.dependencies import get_db, get_current_user
from app.models import User, Swipe, Match, user_interests
from app.schemas import SwipeCreate, SwipeOut, DiscoverUserOut

router = APIRouter(prefix="/api", tags=["swipes"])


@router.get("/discover", response_model=list[DiscoverUserOut])
def discover(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # IDs already swiped by current user
    swiped_ids = (
        db.query(Swipe.swiped_id)
        .filter(Swipe.swiper_id == current_user.id)
        .scalar_subquery()
    )

    # All candidates (not self, not already swiped)
    candidates = (
        db.query(User)
        .filter(User.id != current_user.id)
        .filter(User.id.notin_(swiped_ids))
        .all()
    )

    my_interest_ids = {i.id for i in current_user.interests}

    result = []
    for candidate in candidates:
        candidate_interest_ids = {i.id for i in candidate.interests}
        common_count = len(my_interest_ids & candidate_interest_ids)
        result.append(
            DiscoverUserOut(
                id=candidate.id,
                username=candidate.username,
                bio=candidate.bio or "",
                age=candidate.age,
                avatar_url=candidate.avatar_url or "",
                interests=[
                    {"id": i.id, "name": i.name, "category": i.category}
                    for i in candidate.interests
                ],
                common_interests_count=common_count,
            )
        )

    result.sort(key=lambda u: u.common_interests_count, reverse=True)
    return result


@router.post("/swipes", response_model=SwipeOut)
def create_swipe(
    data: SwipeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if data.user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot swipe yourself")

    target = db.query(User).filter(User.id == data.user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    existing = (
        db.query(Swipe)
        .filter(Swipe.swiper_id == current_user.id, Swipe.swiped_id == data.user_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Already swiped this user")

    swipe = Swipe(
        swiper_id=current_user.id,
        swiped_id=data.user_id,
        is_right=data.is_right,
    )
    db.add(swipe)
    db.commit()
    db.refresh(swipe)

    is_match = False
    if data.is_right:
        # Check for mutual right swipe
        mutual = (
            db.query(Swipe)
            .filter(
                Swipe.swiper_id == data.user_id,
                Swipe.swiped_id == current_user.id,
                Swipe.is_right == True,
            )
            .first()
        )
        if mutual:
            match = Match(
                user1_id=min(current_user.id, data.user_id),
                user2_id=max(current_user.id, data.user_id),
            )
            db.add(match)
            db.commit()
            is_match = True

    return SwipeOut(
        id=swipe.id,
        swiped_id=swipe.swiped_id,
        is_right=swipe.is_right,
        is_match=is_match,
    )
