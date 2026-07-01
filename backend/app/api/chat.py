from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.user import User
from app.schemas.chat import ChatRequest, ConversationOut, MessageOut
from app.services.agent_workflow import run_agent_workflow
from app.services.rag_service import RAGService

router = APIRouter(prefix="/chat", tags=["chat"])
rag_service = RAGService()


@router.post("/send")
def send_message(payload: ChatRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict[str, object]:
    conversation = None
    if payload.conversation_id:
        conversation = db.query(Conversation).filter(Conversation.id == payload.conversation_id, Conversation.user_id == current_user.id).first()
    if conversation is None:
        conversation = Conversation(user_id=current_user.id, title=payload.message[:40] or "New Chat")
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    user_message = Message(conversation_id=conversation.id, role="user", content=payload.message)
    db.add(user_message)
    db.commit()

    history = db.query(Message).filter(Message.conversation_id == conversation.id).order_by(Message.timestamp.asc()).all()
    history_payload = [{"role": item.role, "content": item.content} for item in history]
    context = rag_service.get_context_for_user(db, current_user.id, payload.message)
    reply_text = run_agent_workflow(payload.message, history_payload, context=context, system_prompt=payload.system_prompt or "")

    assistant_message = Message(conversation_id=conversation.id, role="assistant", content=reply_text)
    db.add(assistant_message)
    db.commit()
    db.refresh(assistant_message)

    conversation.title = conversation.title if conversation.title != "New Chat" else (payload.message[:40] or "New Chat")
    db.add(conversation)
    db.commit()

    return {"conversation_id": conversation.id, "reply": reply_text}


@router.get("/history", response_model=list[MessageOut])
def get_history(conversation_id: int = Query(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[MessageOut]:
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = db.query(Message).filter(Message.conversation_id == conversation.id).order_by(Message.timestamp.asc()).all()
    return [MessageOut(id=item.id, conversation_id=item.conversation_id, role=item.role, content=item.content) for item in messages]


@router.get("/conversations", response_model=list[ConversationOut])
def get_conversations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[ConversationOut]:
    conversations = db.query(Conversation).filter(Conversation.user_id == current_user.id).order_by(Conversation.updated_at.desc()).all()
    return [ConversationOut(id=item.id, title=item.title) for item in conversations]


@router.delete("/conversation/{conversation_id}")
def delete_conversation(conversation_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict[str, str]:
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    db.query(Message).filter(Message.conversation_id == conversation.id).delete()
    db.delete(conversation)
    db.commit()
    return {"status": "deleted"}
