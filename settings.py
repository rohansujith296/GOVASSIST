import os
from pathlib import Path
from dotenv import load_dotenv

# Force reload environment variables
load_dotenv(override=True)

# Project paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
VECTOR_STORE_DIR = DATA_DIR / "vector_store"

# Ensure directories exist
for dir_path in [RAW_DATA_DIR, PROCESSED_DATA_DIR, VECTOR_STORE_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
HUGGINGFACE_API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN")

# Check Groq API Key
if not GROQ_API_KEY:
    raise ValueError("❌ GROQ_API_KEY not found in .env file!")
if not GROQ_API_KEY.startswith("gsk_"):
    raise ValueError("❌ Invalid Groq API key format. Must start with 'gsk_'")

print(f"✅ Groq API Key loaded: {GROQ_API_KEY[:20]}...")

# Groq Model Configuration
GROQ_MODEL = "llama-3.1-8b-instant"  # RECOMMENDED - Fast, high quality

print(f"✅ Using Groq model: {GROQ_MODEL}")

# Embedding model (uses HuggingFace)
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# RAG configurations
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TOP_K_RETRIEVAL = 5
TEMPERATURE = 0.7
MAX_NEW_TOKENS = 512

# ⭐ UPDATED Department categories - INCLUDING YOUR 3 NEW FOLDERS
DEPARTMENTS = {
    "HR": "Human Resources",
    "IT": "Information Technology",
    "IT_Resources": "IT Resources & Documentation",  # NEW
    "Finance": "Finance & Accounting",
    "Legal": "Legal & Compliance",
    "General": "General Queries",
    "Pay_Slip": "Payroll & Pay Slip",  # NEW
    "Leave": "Leave Management & Policies"  # NEW
}

# Streamlit configurations
PAGE_TITLE = "GovAssist AI - Government Employee Helpdesk"
PAGE_ICON = "🏛️"
LAYOUT = "wide"

# Voice settings
VOICE_LANGUAGE = "en"
AUDIO_FORMAT = "wav"

# Database
DB_PATH = BASE_DIR / "database" / "chat_history.db"