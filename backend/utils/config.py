import os
from dotenv import load_dotenv

# Load env vars
load_dotenv()

class Config:
    # --- OpenAI / Models ---
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

    # --- Storage / Paths ---
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
    DATA_DIR = os.path.join(BASE_DIR, "data")
    DOCS_PATH = os.getenv("DOCS_PATH", os.path.join(BASE_DIR, "docs", "corpus"))
    QA_STORE_DIR = os.getenv("QA_STORE_DIR", os.path.join(DATA_DIR, "qa_store"))
    CHROMA_PATH = os.getenv("CHROMA_PATH", os.path.join(DATA_DIR, "chroma_db"))
    CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION", "default_collection")

    # --- Ingestion / Chunking ---
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 700))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 120))

    # --- Retrieval / Fallback ---
    DISTANCE_FALLBACK_THRESHOLD = float(os.getenv("DISTANCE_FALLBACK_THRESHOLD", 0.35))

    # --- Cache ---
    CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", 300))

    # --- API Meta ---
    API_TITLE = os.getenv("API_TITLE", "Mini RAG Assistant")
    API_DESC = os.getenv("API_DESC", "RAG-powered assistant with Chroma + OpenAI + smart fallback")
    API_VERSION = os.getenv("API_VERSION", "1.1.0")

    # --- Flags ---
    AUTO_INGEST_ON_STARTUP = os.getenv("AUTO_INGEST_ON_STARTUP", "false").lower() in ("1", "true", "yes")
