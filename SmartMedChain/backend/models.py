from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from database import Base
import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    chat_history = relationship("ChatHistory", back_populates="user")
    documents = relationship("Document", back_populates="user")

class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    session_id = Column(String, index=True) # To group chats if needed
    sender = Column(String) # 'user' or 'ai'
    message = Column(Text)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    is_flagged = Column(Boolean, default=False)

    user = relationship("User", back_populates="chat_history")

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # nullable for guest uploads
    filename = Column(String, unique=True, index=True)
    original_name = Column(String)
    file_size = Column(Integer)
    file_type = Column(String)
    upload_time = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(String, default='pending')  # 'pending', 'processing', 'completed', 'error'
    vector_count = Column(Integer, default=0)
    category = Column(String, default='General')
    error_message = Column(Text, nullable=True)

    user = relationship("User", back_populates="documents")
