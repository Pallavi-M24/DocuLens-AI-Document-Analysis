# DocuLens – AI-Powered Universal Document Understanding and Assistance System

DocuLens is a production-grade document intelligence platform designed to extract, classify, simplify, and analyze complex documents (Medical, Education, Finance, Legal, etc.). It automates text extraction, performs native multimodal OCR fallback, generates structured insights (summaries, key facts, action checklist timeline), and enables grounded RAG-based conversations.

---

## 1. Project Overview

### Problem Statement
Modern life involves interacting with highly complex documents—such as medical test reports, banking statements, rental agreements, and educational notices. These documents are often filled with domain-specific jargon, hidden clauses, and scattered deadlines. Reading them thoroughly and understanding their implications takes time and can result in missed appointments, payment penalties, or legal pitfalls.

### Proposed Solution
DocuLens simplifies complex documents. When a user uploads a document (PDF or image):
1. **Understands it**: Identifies document type and translates jargon.
2. **Simplifies it**: Generates simple, plain-language summaries and explanations.
3. **Extracts data**: Pinpoints key dates, amounts, and metadata.
4. **Tracks items**: Detects deadlines and generates interactive action checklists.
5. **Assists interactively**: Restricts a RAG-based chatbot to answers grounded solely in the document.

---

## 2. Key Features

- **Multimodal Upload Validation**: Supports selectable PDFs, scanned PDFs, PNG, JPG, and JPEG. Enforces size constraints (<15MB).
- **Multimodal AI OCR**: Uses PyMuPDF to extract text from PDFs. If the PDF is scanned (image-only), it renders pages to high-res images and passes them to Gemini for character recognition, avoiding external binary installations (Tesseract, Poppler).
- **Category-Specific Analysis**: Performs custom extractions for:
  - *Medical*: Patient name, test names, values, ranges, follow-ups + strict diagnosis/advice disclaimers.
  - *Rental/Legal*: Parties, deposit, notice periods, terms + strict legal disclaimer.
  - *Finance, Education, Government, and General*.
- **Interactive Checklists**: Extracts deadlines and allows tracking item completion states, syncing states with SQLite database.
- **RAG-based Chat**: Maintains chat memory. Context is injected into Gemini, forcing the model to reply *"I could not find this information in the uploaded document."* if the user's question is not grounded, preventing hallucinations.
- **History Viewer**: Lists past documents, sizes, dates, and badges with options to reload dashboards or delete records (disk + db cascading).
- **Premium Glassmorphic UI**: Beautiful dark-mode-first styling, custom timelines, and smooth animation transitions.

---

## 3. System Architecture & RAG Pipeline

```mermaid
graph TD
    User([User]) -->|Uploads PDF/Image| FE[React Frontend]
    FE -->|API Request| BE[FastAPI Backend]
    BE -->|Validate size/ext| Processor{Document Processor}
    
    Processor -->|Has Selectable Text| PDF[PyMuPDF Text Extract]
    Processor -->|Scanned PDF / Image| OCR[PyMuPDF Page Renderer]
    
    OCR -->|Send Image Bytes| GeminiOCR[Gemini Multimodal OCR]
    GeminiOCR -->|Extracted Text| DBStorage[Save Text in SQLite]
    PDF -->|Extracted Text| DBStorage
    
    DBStorage -->|Analyze Text + Image Context| GeminiAI[Gemini Intelligence Engine]
    GeminiAI -->|Generate Structured JSON| DBWrite[Write Document, Actions, & Summary to DB]
    DBWrite -->|Returns Details| FE
    
    FE -->|Chat Question| ChatBE[FastAPI Chat Endpoint]
    ChatBE -->|Fetch Extracted Text & Chat History| DBRead[SQLite Query]
    DBRead -->|Provide Context| GeminiChat[Gemini Grounded QA]
    GeminiChat -->|Context-restricted Answer| FE
```

---

## 4. Technology Stack

### Frontend
- **Framework**: React 19 + TypeScript + Vite 8
- **Styling**: Vanilla CSS (Modern CSS modules with variables and glassmorphism)
- **Icons**: Lucide React

### Backend
- **Framework**: FastAPI (Python 3.11)
- **Database**: SQLite (SQLAlchemy ORM)
- **PDF Processor**: PyMuPDF (`fitz`)
- **AI Integration**: Google Generative AI SDK (`gemini-1.5-flash`)

---

## 5. Project Folder Structure

```
report/
├── backend/
│   ├── app/
│   │   ├── services/
│   │   │   ├── document_processor.py   # PyMuPDF + Gemini Image extraction
│   │   │   ├── gemini_service.py       # Classification, structured data, QA
│   │   │   └── database_service.py     # SQLite DB interaction
│   │   ├── config.py                   # Environment settings
│   │   ├── database.py                 # SQLite engine & sessionmaker
│   │   ├── main.py                     # FastAPI server & route handlers
│   │   ├── models.py                   # SQLAlchemy ORM models
│   │   └── schemas.py                  # Pydantic schemas
│   ├── storage/                        # Physical storage for PDF/Image uploads
│   ├── tests/
│   │   └── test_backend.py             # Integration & Unit test suite
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ActionList.tsx          # Checklist panel
│   │   │   ├── ChatPanel.tsx           # Context RAG chat panel
│   │   │   ├── Dashboard.tsx           # Multi-section analysis cards
│   │   │   ├── DocumentHistory.tsx     # Past uploads list
│   │   │   └── LandingPage.tsx         # Welcome page
│   │   ├── App.css                     # Premium styling modules
│   │   ├── App.tsx                     # Main layout & router/view toggles
│   │   ├── index.css                   # Theme variables and animations
│   │   └── main.tsx                    # Root mount
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── README.md                           # Operations Manual
└── PROJECT_REPORT.md                   # Capstone Report
```

---

## 6. Installation & Execution Guide

### Prerequisite
Ensure **Python 3.10+** and **Node.js 18+** are installed.

### Step A: Configure the Backend

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure the environment variables:
   - Copy `.env.example` to a new file named `.env`:
     ```bash
     cp .env.example .env
     ```
   - Open `.env` and fill in your Google Gemini API key:
     ```env
     GEMINI_API_KEY=your_actual_api_key_here
     ```
5. Run the FastAPI development server:
   ```bash
   uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```
   The backend API will run at `http://127.0.0.1:8000` and API documentation will be available at `http://127.0.0.1:8000/docs`.

### Step B: Configure the Frontend

1. Open a new terminal window and navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install npm packages:
   ```bash
   npm install
   ```
3. Start the Vite React development server:
   ```bash
   npm run dev
   ```
   The frontend application will compile and start running at `http://localhost:5173`. Open your browser and navigate to this address.

### Step C: Running Tests

To verify that document validation, OCR flow, API routing, and SQLite transactions function correctly, execute the test suite:
```bash
cd backend
.\venv\Scripts\python -m pytest tests/test_backend.py
```

---

## 7. Security and Privacy Design

1. **Local Isolation**: Documents and SQLite metadata are stored entirely locally (`backend/storage/` and `doculens.db`).
2. **Explicit Data Cascading**: If you delete a document from the History view, the backend deletes the SQLite row, checklist items, chat history, and removes the physical file from disk.
3. **Key Safety**: API keys are loaded via server-side environment variables and are never exposed to the client.
4. **Sanitized Storage**: Filenames are sanitized on upload to prevent directory traversal or remote injection.
