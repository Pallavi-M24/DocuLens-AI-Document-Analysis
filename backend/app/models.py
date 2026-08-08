import datetime
from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String, nullable=False)
    category = Column(String, nullable=False)
    extracted_text = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    analysis_json = Column(Text, nullable=True)  # Detailed JSON payload
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    action_items = relationship(
        "ActionItem", 
        back_populates="document", 
        cascade="all, delete-orphan"
    )
    chat_messages = relationship(
        "ChatMessage", 
        back_populates="document", 
        cascade="all, delete-orphan"
    )

class ActionItem(Base):
    __tablename__ = "action_items"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    document_id = Column(String, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    action_text = Column(Text, nullable=False)
    deadline = Column(String, nullable=True)
    status = Column(String, default="Pending")  # 'Pending' or 'Completed'

    # Relationships
    document = relationship("Document", back_populates="action_items")

class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    document_id = Column(String, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    role = Column(String, nullable=False)  # 'user' or 'assistant'
    message = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    document = relationship("Document", back_populates="chat_messages")
