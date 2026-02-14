import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.dependencies import get_db, get_current_user
from app.auth import decode_access_token
from app.models import User, Match, Message
from app.schemas import MessageOut

router = APIRouter(prefix="/api", tags=["chat"])

# In-memory store of active WebSocket connections per match
# match_id -> {user_id: WebSocket}
active_connections: dict[int, dict[int, WebSocket]] = {}


def get_match_or_403(match_id: int, user_id: int, db: Session) -> Match:
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    if user_id not in (match.user1_id, match.user2_id):
        raise HTTPException(status_code=403, detail="Not part of this match")
    return match


@router.get("/matches/{match_id}/messages", response_model=list[MessageOut])
def get_messages(
    match_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_match_or_403(match_id, current_user.id, db)
    messages = (
        db.query(Message)
        .filter(Message.match_id == match_id)
        .order_by(Message.created_at.asc())
        .all()
    )
    return messages


@router.websocket("/ws/chat/{match_id}")
async def websocket_chat(websocket: WebSocket, match_id: int):
    # Authenticate via query param: ?token=...
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4001, reason="Missing token")
        return

    payload = decode_access_token(token)
    if not payload:
        await websocket.close(code=4001, reason="Invalid token")
        return

    sub = payload.get("sub")
    if not sub:
        await websocket.close(code=4001, reason="Invalid token")
        return
    user_id = int(sub)

    db = next(get_db_for_ws())
    try:
        # Verify match membership
        match = db.query(Match).filter(Match.id == match_id).first()
        if not match or user_id not in (match.user1_id, match.user2_id):
            await websocket.close(code=4003, reason="Not part of this match")
            return

        await websocket.accept()

        # Register connection
        if match_id not in active_connections:
            active_connections[match_id] = {}
        active_connections[match_id][user_id] = websocket

        try:
            while True:
                data = await websocket.receive_text()
                body = json.loads(data)
                content = body.get("content", "").strip()
                if not content:
                    continue

                # Save message to DB
                message = Message(
                    match_id=match_id,
                    sender_id=user_id,
                    content=content,
                )
                db.add(message)
                db.commit()
                db.refresh(message)

                # Broadcast to all connected users in this match
                out = json.dumps({
                    "id": message.id,
                    "match_id": match_id,
                    "sender_id": user_id,
                    "content": content,
                    "created_at": message.created_at.isoformat(),
                })
                for uid, ws in active_connections.get(match_id, {}).items():
                    try:
                        await ws.send_text(out)
                    except Exception:
                        pass

        except WebSocketDisconnect:
            pass
        finally:
            # Unregister connection
            if match_id in active_connections:
                active_connections[match_id].pop(user_id, None)
                if not active_connections[match_id]:
                    del active_connections[match_id]
    finally:
        db.close()


def get_db_for_ws():
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        yield db
    finally:
        pass  # closed manually in the websocket handler
