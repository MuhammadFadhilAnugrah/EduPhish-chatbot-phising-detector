"""
config.py — Konfigurasi Aplikasi EduPhish

Memuat seluruh variabel environment dari file .env terpusat (root proyek)
dan menyediakannya sebagai konstanta yang bisa diimport oleh modul lain.

Penggunaan:
    from app.config import settings
    print(settings.GROQ_API_KEY)
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env dari root proyek (satu level di atas folder backend/)
ROOT_DIR = Path(__file__).resolve().parent.parent.parent  # Project-TA/
ENV_PATH = ROOT_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)


class Settings:
    """Kelas konfigurasi yang membaca variabel dari environment."""

    # --- 1. Groq API ---
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL_ANALYZE: str = os.getenv("GROQ_MODEL_ANALYZE", "llama-3.3-70b-versatile")
    GROQ_MODEL_CHAT: str = os.getenv("GROQ_MODEL_CHAT", "llama-3.1-8b-instant")
    GROQ_TEMPERATURE: float = float(os.getenv("GROQ_TEMPERATURE", "0.3"))
    GROQ_MAX_TOKENS: int = int(os.getenv("GROQ_MAX_TOKENS", "1024"))

    # --- 1b. Local LLM (Ollama) ---
    LOCAL_LLM_URL: str = os.getenv("LOCAL_LLM_URL", "http://localhost:11434")
    LOCAL_LLM_MODEL: str = os.getenv("LOCAL_LLM_MODEL", "qwen:1.8b")

    # --- 2. Embedding Model ---
    EMBEDDING_MODEL_NAME: str = os.getenv("EMBEDDING_MODEL_NAME", "paraphrase-multilingual-mpnet-base-v2")
    EMBEDDING_DEVICE: str = os.getenv("EMBEDDING_DEVICE", "cpu")

    # --- 3. Vector Store (FAISS) ---
    VECTOR_STORE_PATH: str = os.getenv("VECTOR_STORE_PATH", "./vector_store")
    FAISS_INDEX_NAME: str = os.getenv("FAISS_INDEX_NAME", "index")
    TOP_K: int = int(os.getenv("TOP_K", "5"))

    # --- 4. Chunking ---
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "750"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "100"))

    # --- 5. Data Paths ---
    KNOWLEDGE_BASE_DIR: str = os.getenv("KNOWLEDGE_BASE_DIR", "./data/knowledge_base")
    TRAINING_DATA_DIR: str = os.getenv("TRAINING_DATA_DIR", "./data/training_data")
    PROCESSED_DATA_PATH: str = os.getenv("PROCESSED_DATA_PATH", "./data/processed")

    # --- 6. Server ---
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

    # --- 7. Logging ---
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # --- 8. RAGAS Evaluation ---
    EVAL_DATASET_PATH: str = os.getenv("EVAL_DATASET_PATH", "../evaluation/eval_dataset.json")
    EVAL_RESULTS_PATH: str = os.getenv("EVAL_RESULTS_PATH", "../evaluation/eval_results")
    RAGAS_LLM_API_KEY: str = os.getenv("RAGAS_LLM_API_KEY", "")
    RAGAS_LLM_PROVIDER: str = os.getenv("RAGAS_LLM_PROVIDER", "groq")


# Singleton instance — import ini dari modul lain
settings = Settings()
