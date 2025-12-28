from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import models, schemas, database, auth

router = APIRouter(
    prefix="/api/chat",
    tags=["chat"]
)

@router.post("/history", response_model=schemas.ChatMessage)
def save_chat_message(
    message: schemas.ChatMessageCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    db_message = models.ChatHistory(
        user_id=current_user.id,
        session_id=message.session_id,
        sender=message.sender,
        message=message.message,
        is_flagged=message.is_flagged
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message

@router.get("/history", response_model=List[schemas.ChatMessage])
def get_chat_history(
    session_id: str = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    query = db.query(models.ChatHistory).filter(models.ChatHistory.user_id == current_user.id)
    if session_id:
        query = query.filter(models.ChatHistory.session_id == session_id)
    
    messages = query.order_by(models.ChatHistory.timestamp.asc()).offset(skip).limit(limit).all()
    return messages

@router.put("/history/{msg_id}/flag", response_model=schemas.ChatMessage)
def flag_message(
    msg_id: int,
    is_flagged: bool,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    message = db.query(models.ChatHistory).filter(
        models.ChatHistory.id == msg_id,
        models.ChatHistory.user_id == current_user.id
    ).first()
    
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    
    message.is_flagged = is_flagged
    db.commit()
    db.refresh(message)
    return message

@router.post("/sync", response_model=List[schemas.ChatMessage])
def sync_chat_history(
    messages: List[schemas.ChatMessageCreate],
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Sync local chat history to the database
    """
    synced_messages = []
    for msg in messages:
        # Check if message already exists (optional de-duplication)
        # For simplicity, we assume we just append for now, or check exact content/timestamp match if possible
        # Since timestamp might differ slightly, checking content + sender + user_id might be good enough for basic dedup
        
        # Simple implementation: just add them
        db_message = models.ChatHistory(
            user_id=current_user.id,
            session_id=msg.session_id,
            sender=msg.sender,
            message=msg.message,
            is_flagged=msg.is_flagged
        )
        db.add(db_message)
        synced_messages.append(db_message)
    
    db.commit()
    for msg in synced_messages:
        db.refresh(msg)
        
    return synced_messages
