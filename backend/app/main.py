import os
import uuid
import shutil
import json
import logging
from fastapi import FastAPI, Depends, UploadFile, File, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from app.config import HOST, PORT, STORAGE_DIR, GEMINI_API_KEY
from app.database import engine, Base, get_db
from app.models import Document, ActionItem, ChatMessage
from app.schemas import (
    DocumentListItemResponse, 
    DocumentDetailResponse, 
    ActionItemUpdate, 
    ActionItemResponse,
    ChatRequest, 
    ChatResponse,
    ChatMessageResponse
)
from app.services.document_processor import DocumentProcessor
from app.services.gemini_service import GeminiService
from app.services.database_service import DatabaseService

# Setup logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize database tables
try:
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized successfully.")
except Exception as e:
    logger.error(f"Failed to initialize database tables: {e}")

app = FastAPI(
    title="DocuLens API", 
    description="Backend for AI-Powered Universal Document Understanding System",
    version="1.0.0"
)

# Enable CORS for frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI Service
gemini_service = GeminiService()

@app.get("/api/health")
def health_check():
    """
    Diagnostics endpoint to check system status.
    """
    return {
        "status": "healthy",
        "gemini_configured": gemini_service.is_configured(),
        "storage_dir": STORAGE_DIR
    }

@app.get("/api/documents", response_model=List[DocumentListItemResponse])
def list_documents(db: Session = Depends(get_db)):
    """
    Retrieve all processed documents.
    """
    try:
        docs = DatabaseService.get_documents_list(db)
        return docs
    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch documents: {str(e)}"
        )

@app.get("/api/documents/{doc_id}", response_model=DocumentDetailResponse)
def get_document_details(doc_id: str, db: Session = Depends(get_db)):
    """
    Retrieve full details for a single document, including structured analysis,
    action checklist, and message history.
    """
    db_doc = DatabaseService.get_document(db, doc_id)
    if not db_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document with ID {doc_id} not found."
        )
    
    # Deserialize analysis_json string back to dictionary
    analysis_dict = {}
    if db_doc.analysis_json:
        try:
            analysis_dict = json.loads(db_doc.analysis_json)
        except Exception as e:
            logger.error(f"Failed to decode analysis JSON for document {doc_id}: {e}")

    # Build Response
    return DocumentDetailResponse(
        id=db_doc.id,
        filename=db_doc.filename,
        file_size=db_doc.file_size,
        file_type=db_doc.file_type,
        category=db_doc.category,
        extracted_text=db_doc.extracted_text,
        summary=db_doc.summary,
        analysis_json=analysis_dict,
        created_at=db_doc.created_at,
        action_items=db_doc.action_items,
        chat_messages=db_doc.chat_messages
    )

@app.post("/api/documents/upload", response_model=DocumentDetailResponse)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Uploads a document (PDF or image), performs OCR if needed, runs classification,
    extracts structured data and action checklists, and stores results in the database.
    """
    # 1. Generate unique file IDs and paths
    doc_id = str(uuid.uuid4())
    safe_filename = "".join(c for c in file.filename if c.isalnum() or c in "._-").strip()
    if not safe_filename:
        safe_filename = f"upload_{doc_id}"
        
    temp_path = os.path.join(STORAGE_DIR, f"{doc_id}_{safe_filename}")
    
    try:
        # Save temporary file on disk to validate and process
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 2. File size and extension validation
        file_ext = DocumentProcessor.validate_file(temp_path, file.filename)
        file_size = os.path.getsize(temp_path)
        
        extracted_text = ""
        is_scanned = False
        images_to_process = None

        # 3. Document Processing Branch (PDF vs. Image)
        if file_ext == "pdf":
            extracted_text, is_scanned = DocumentProcessor.extract_text_from_pdf(temp_path)
            if is_scanned:
                logger.info(f"PDF is scanned. Running rendering pipeline for OCR.")
                # Render PDF pages to images for Gemini Multimodal OCR
                images_to_process = DocumentProcessor.render_pdf_to_images(temp_path)
                # Run OCR
                extracted_text = gemini_service.extract_text_via_ocr(images_to_process)
        else:
            # It's an image (PNG, JPG, JPEG)
            logger.info(f"Uploaded file is an image. Running OCR.")
            with open(temp_path, "rb") as img_f:
                img_bytes = img_f.read()
            images_to_process = [(img_bytes, f"image/{file_ext}")]
            extracted_text = gemini_service.extract_text_via_ocr(images_to_process)

        # Ensure we have extracted text content before proceeding
        if not extracted_text.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Unable to extract any readable text from the document. The document may be empty or corrupt."
            )

        # 4. LLM Classification & Analysis
        # If the file is scanned/image, we pass both text and images to Gemini for full context accuracy.
        # If it is a text-based PDF, sending the text is more than sufficient and saves bandwidth.
        analysis_data = gemini_service.analyze_document(
            text=extracted_text, 
            images=images_to_process if is_scanned or file_ext != "pdf" else None
        )

        category = analysis_data.get("category", "General/Other")
        summary = analysis_data.get("summary", "")

        # 5. Save results to the Database
        db_doc = DatabaseService.create_document(
            db=db,
            doc_id=doc_id,
            filename=file.filename,
            file_path=temp_path,
            file_size=file_size,
            file_type=file_ext.upper(),
            category=category,
            extracted_text=extracted_text,
            summary=summary,
            analysis_dict=analysis_data
        )

        # Return full document details
        return get_document_details(doc_id, db)

    except ValueError as val_err:
        # Clean up files on validation errors
        if os.path.exists(temp_path):
            os.remove(temp_path)
        logger.warning(f"Validation error during upload: {val_err}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(val_err)
        )
    except Exception as e:
        # Clean up files on server errors
        if os.path.exists(temp_path):
            os.remove(temp_path)
        logger.error(f"Unexpected error uploading document: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred during processing: {str(e)}"
        )

@app.put("/api/action-items/{item_id}", response_model=ActionItemResponse)
def update_action_item(item_id: int, payload: ActionItemUpdate, db: Session = Depends(get_db)):
    """
    Updates the checkbox completion state for a task.
    """
    updated_item = DatabaseService.update_action_item_status(db, item_id, payload.status)
    if not updated_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Action item with ID {item_id} not found."
        )
    return updated_item

@app.post("/api/documents/{doc_id}/chat", response_model=ChatResponse)
def chat_with_doc(doc_id: str, payload: ChatRequest, db: Session = Depends(get_db)):
    """
    Answers a question about the document using context-grounded RAG.
    """
    db_doc = DatabaseService.get_document(db, doc_id)
    if not db_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document with ID {doc_id} not found."
        )

    # 1. Fetch conversation history for context
    db_history = DatabaseService.get_chat_history(db, doc_id)
    history_tuples = [(msg.role, msg.message) for msg in db_history]

    # 2. Execute RAG query via Gemini Service
    try:
        answer = gemini_service.chat_with_document(
            document_text=db_doc.extracted_text,
            chat_history=history_tuples,
            question=payload.question
        )

        # 3. Save exchange in Chat history database
        DatabaseService.add_chat_message(db, doc_id, "user", payload.question)
        DatabaseService.add_chat_message(db, doc_id, "assistant", answer)

        # Note: In single document RAG, citation source is the document itself.
        citations = [db_doc.filename]

        return ChatResponse(answer=answer, citations=citations)
    except Exception as e:
        logger.error(f"Error in chat service: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate response from chat service: {str(e)}"
        )

@app.delete("/api/documents/{doc_id}")
def delete_document(doc_id: str, db: Session = Depends(get_db)):
    """
    Deletes the document and all associated tables from database and disk storage.
    """
    success = DatabaseService.delete_document(db, doc_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document with ID {doc_id} not found."
        )
    return {"message": "Document deleted successfully.", "id": doc_id}
