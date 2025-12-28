from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class UserBase(BaseModel):
    username: str
    email: Optional[str] = None

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class ChatMessageBase(BaseModel):
    session_id: str
    sender: str
    message: str
    is_flagged: Optional[bool] = False

class ChatMessageCreate(ChatMessageBase):
    pass

class ChatMessage(ChatMessageBase):
    id: int
    user_id: int
    timestamp: datetime

    class Config:
        from_attributes = True

# Document Schemas
class DocumentBase(BaseModel):
    filename: str
    original_name: str
    file_size: int
    file_type: str
    category: Optional[str] = 'General'

class DocumentCreate(DocumentBase):
    pass

class DocumentUpdate(BaseModel):
    status: Optional[str] = None
    vector_count: Optional[int] = None
    error_message: Optional[str] = None

class Document(DocumentBase):
    id: int
    user_id: Optional[int] = None
    upload_time: datetime
    status: str
    vector_count: int

    class Config:
        from_attributes = True
