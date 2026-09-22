"""
main.py — Entry Point Server FastAPI EduPhish

File ini menginisialisasi aplikasi FastAPI, mengatur middleware CORS
agar frontend React bisa berkomunikasi, dan mendaftarkan router API.

Jalankan server:
    cd backend
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.routes import router as api_router

# --- Konfigurasi Logging ---
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# --- Inisialisasi FastAPI App ---
app = FastAPI(
    title="EduPhish API",
    description="API Sistem Edukasi untuk Mendeteksi Serangan Phishing Berbasiskan RAG",
    version="1.0.0",
    docs_url="/docs",        # Swagger UI
    redoc_url="/redoc",      # ReDoc UI
)

# --- Middleware CORS ---
# Mengizinkan frontend React (Vite) untuk mengakses API
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Register Routers ---
app.include_router(api_router, prefix="/api")


# --- Root Endpoint ---
@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "running",
        "app": "EduPhish API",
        "version": "1.0.0",
        "docs": "/docs"
    }


# --- Startup Event ---
@app.on_event("startup")
async def startup_event():
    """Event yang dijalankan saat server pertama kali dimulai."""
    logger.info("🛡️ EduPhish API server starting...")
    logger.info(f"📍 Environment: {settings.ENVIRONMENT}")
    logger.info(f"🤖 LLM Model Analyze: {settings.GROQ_MODEL_ANALYZE}")
    logger.info(f"💬 LLM Model Chat: {settings.GROQ_MODEL_CHAT}")
    logger.info(f"📊 Embedding Model: {settings.EMBEDDING_MODEL_NAME}")
    logger.info(f"🔍 FAISS Top-K: {settings.TOP_K}")
    
    # Load model ML lokal
    from app.services.ml_service import load_models
    load_models()
    
    logger.info("✅ Server ready!")
