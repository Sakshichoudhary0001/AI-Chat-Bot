from pydantic import BaseModel


class AdminUserOut(BaseModel):
    id: int
    name: str
    email: str
