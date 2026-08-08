import os
from pathlib import Path
from dotenv import load_dotenv

# Base Directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(dotenv_path=BASE_DIR / ".env")

HOST = os.getenv("HOST", "127.0.0.1")
try:
    PORT = int(os.getenv("PORT", "8000"))
except ValueError:
    PORT = 8000

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./doculens.db")
STORAGE_DIR = os.getenv("STORAGE_DIR", "./storage")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Ensure storage directory exists
storage_path = Path(STORAGE_DIR)
if not storage_path.is_absolute():
    storage_path = BASE_DIR / storage_path
storage_path.mkdir(parents=True, exist_ok=True)
STORAGE_DIR = str(storage_path)
