import json
import os
import logging
from sqlalchemy.orm import Session
from app.models import Document, ActionItem, ChatMessage
from typing import List, Optional, Dict, Any

logger = logging.getLogger(__name__)

class DatabaseService:
    @staticmethod
    def create_document(
        db: Session, 
        doc_id: str,
        filename: str, 
        file_path: str, 
        file_size: int, 
        file_type: str, 
        category: str, 
        extracted_text: str, 
        summary: str, 
        analysis_dict: Dict[str, Any]
    ) -> Document:
        """
        Creates a new Document record and parses/creates its ActionItems.
        """
        # Serialize the analysis dictionary for SQLite storage
        analysis_json_str = json.dumps(analysis_dict)

        db_document = Document(
            id=doc_id,
            filename=filename,
            file_path=file_path,
            file_size=file_size,
            file_type=file_type,
            category=category,
            extracted_text=extracted_text,
            summary=summary,
            analysis_json=analysis_json_str
        )
        db.add(db_document)
        db.flush()  # Generate document mapping

        # Create action items if present in the analysis
        action_items = analysis_dict.get("action_items", [])
        for item in action_items:
            db_action = ActionItem(
                document_id=doc_id,
                action_text=item.get("action_text", ""),
                deadline=item.get("deadline"),
                status="Pending"
            )
            db.add(db_action)

        db.commit()
        db.refresh(db_document)
        return db_document

    @staticmethod
    def get_document(db: Session, doc_id: str) -> Optional[Document]:
        return db.query(Document).filter(Document.id == doc_id).first()

    @staticmethod
    def get_documents_list(db: Session) -> List[Document]:
        """
        Returns all documents sorted by creation date descending.
        """
        return db.query(Document).order_by(Document.created_at.desc()).all()

    @staticmethod
    def delete_document(db: Session, doc_id: str) -> bool:
        """
        Deletes a document from the database and removes the associated local file.
        """
        doc = db.query(Document).filter(Document.id == doc_id).first()
        if not doc:
            return False
        
        # Remove local file if it exists
        if os.path.exists(doc.file_path):
            try:
                os.remove(doc.file_path)
            except Exception as e:
                logger.error(f"Failed to delete local file {doc.file_path}: {e}")

        db.delete(doc)
        db.commit()
        return True

    @staticmethod
    def update_action_item_status(db: Session, item_id: int, status: str) -> Optional[ActionItem]:
        """
        Updates status of an ActionItem ('Pending' or 'Completed')
        """
        action_item = db.query(ActionItem).filter(ActionItem.id == item_id).first()
        if not action_item:
            return None
        
        action_item.status = status
        db.commit()
        db.refresh(action_item)
        return action_item

    @staticmethod
    def add_chat_message(db: Session, doc_id: str, role: str, message: str) -> ChatMessage:
        """
        Saves a chat message into history.
        """
        msg = ChatMessage(
            document_id=doc_id,
            role=role,
            message=message
        )
        db.add(msg)
        db.commit()
        db.refresh(msg)
        return msg

    @staticmethod
    def get_chat_history(db: Session, doc_id: str) -> List[ChatMessage]:
        return db.query(ChatMessage).filter(ChatMessage.document_id == doc_id).order_by(ChatMessage.created_at.asc()).all()
