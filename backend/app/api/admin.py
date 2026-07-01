from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.user import User
from app.schemas.admin import AdminUserOut

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users", response_model=list[AdminUserOut])
def list_users(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[AdminUserOut]:
    users = db.query(User).all()
    return [AdminUserOut(id=item.id, name=item.name, email=item.email) for item in users]


@router.get("/analytics")
def analytics(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict[str, int]:
    user_count = db.query(User).count()
    conversation_count = db.query(Conversation).count()
    message_count = db.query(Message).count()
    return {"users": user_count, "conversations": conversation_count, "messages": message_count}
