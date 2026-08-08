from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

# --- Action Item Schemas ---
class ActionItemBase(BaseModel):
    action_text: str
    deadline: Optional[str] = None
    status: str = "Pending"

class ActionItemUpdate(BaseModel):
    status: str  # 'Pending' or 'Completed'

class ActionItemResponse(ActionItemBase):
    id: int
    document_id: str

    class Config:
        from_attributes = True

# --- Chat Message Schemas ---
class ChatMessageBase(BaseModel):
    role: str
    message: str

class ChatMessageCreate(BaseModel):
    message: str

class ChatMessageResponse(ChatMessageBase):
    id: int
    document_id: str
    created_at: datetime

    class Config:
        from_attributes = True

# --- Document Schemas ---
class DocumentListItemResponse(BaseModel):
    id: str
    filename: str
    file_size: int
    file_type: str
    category: str
    created_at: datetime

    class Config:
        from_attributes = True

class DocumentDetailResponse(BaseModel):
    id: str
    filename: str
    file_size: int
    file_type: str
    category: str
    extracted_text: str
    summary: Optional[str] = None
    analysis_json: Optional[Dict[str, Any]] = None  # Deserialized JSON dict
    created_at: datetime
    action_items: List[ActionItemResponse] = []
    chat_messages: List[ChatMessageResponse] = []

    class Config:
        from_attributes = True

# --- Chat Request/Response Schemas ---
class ChatRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    answer: str
    citations: Optional[List[str]] = None
