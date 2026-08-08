import pytest
import os
import json
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.services.document_processor import DocumentProcessor

from sqlalchemy.pool import StaticPool

# Setup in-memory SQLite for testing
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Override get_db dependency in app
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()

# --- Validation Tests ---

def test_file_validation_valid():
    # Make a temporary file
    temp_name = "test_valid.pdf"
    with open(temp_name, "w") as f:
        f.write("Some dummy content")
    
    ext = DocumentProcessor.validate_file(temp_name, temp_name)
    os.remove(temp_name)
    assert ext == "pdf"

def test_file_validation_invalid_ext():
    temp_name = "test_invalid.txt"
    with open(temp_name, "w") as f:
        f.write("Some dummy content")
        
    with pytest.raises(ValueError) as exc_info:
        DocumentProcessor.validate_file(temp_name, temp_name)
    os.remove(temp_name)
    assert "Unsupported file format" in str(exc_info.value)

def test_file_validation_oversized():
    temp_name = "test_oversized.pdf"
    # Write a large dummy file > 15MB
    with open(temp_name, "wb") as f:
        f.seek(16 * 1024 * 1024)
        f.write(b"\0")
        
    with pytest.raises(ValueError) as exc_info:
        DocumentProcessor.validate_file(temp_name, temp_name)
    os.remove(temp_name)
    assert "File size exceeds" in str(exc_info.value)

# --- Endpoint Routing and Mocked AI Pipeline Tests ---

@patch("app.main.gemini_service")
@patch("app.main.DocumentProcessor.extract_text_from_pdf")
def test_upload_and_analyze_pdf(mock_extract, mock_gemini, tmp_path):
    # Setup mock PDF extraction
    mock_extract.return_value = ("This is standard selectable text in a medical document report.", False)
    
    # Setup mock Gemini service returns
    mock_gemini.is_configured.return_value = True
    
    analysis_mock = {
        "category": "Medical",
        "summary": "Medical report of John Doe",
        "key_information": {"Patient Name": "John Doe", "Doctor": "Dr. Smith"},
        "important_dates": [{"date": "2026-08-10", "description": "Next follow-up appointment"}],
        "action_items": [{"action_text": "Buy prescribed medicine", "deadline": "2026-08-01"}],
        "important_points_clauses": ["Follow diet instructions strictly"],
        "simplified_explanation": "General wellness checkup report.",
        "category_specific_insights": {"patient_name": "John Doe", "doctor": "Dr. Smith"},
        "questions_to_consider": ["What are my cholesterol level implications?"],
        "disclaimer": "This information is provided for educational purposes..."
    }
    mock_gemini.analyze_document.return_value = analysis_mock

    # Create dummy PDF file
    pdf_file = tmp_path / "report.pdf"
    pdf_file.write_text("This is standard selectable text.")

    with open(pdf_file, "rb") as f:
        response = client.post(
            "/api/documents/upload",
            files={"file": ("report.pdf", f, "application/pdf")}
        )

    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "report.pdf"
    assert data["category"] == "Medical"
    assert data["summary"] == "Medical report of John Doe"
    assert len(data["action_items"]) == 1
    assert data["action_items"][0]["action_text"] == "Buy prescribed medicine"
    
    # Store ID for subsequent test
    doc_id = data["id"]
    
    # Test GET Details
    detail_resp = client.get(f"/api/documents/{doc_id}")
    assert detail_resp.status_code == 200
    assert detail_resp.json()["id"] == doc_id
    
    # Test GET List
    list_resp = client.get("/api/documents")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1
    assert list_resp.json()[0]["id"] == doc_id

    # Test Toggle Action Item
    action_item_id = data["action_items"][0]["id"]
    toggle_resp = client.put(
        f"/api/action-items/{action_item_id}",
        json={"status": "Completed"}
    )
    assert toggle_resp.status_code == 200
    assert toggle_resp.json()["status"] == "Completed"

    # Test Chat with Document
    mock_gemini.chat_with_document.return_value = "The doctor name is Dr. Smith."
    chat_resp = client.post(
        f"/api/documents/{doc_id}/chat",
        json={"question": "Who is the doctor?"}
    )
    assert chat_resp.status_code == 200
    assert chat_resp.json()["answer"] == "The doctor name is Dr. Smith."
    
    # Verify message was logged in DB details
    updated_detail = client.get(f"/api/documents/{doc_id}").json()
    assert len(updated_detail["chat_messages"]) == 2  # user + assistant

    # Test Delete
    del_resp = client.delete(f"/api/documents/{doc_id}")
    assert del_resp.status_code == 200
    
    # Verify no documents left
    list_empty = client.get("/api/documents").json()
    assert len(list_empty) == 0
