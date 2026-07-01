from pydantic import BaseModel


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    conversation_id: int | None = None
    message: str
    system_prompt: str | None = None
    temperature: float = 0.7


class ConversationOut(BaseModel):
    id: int
    title: str


class MessageOut(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
