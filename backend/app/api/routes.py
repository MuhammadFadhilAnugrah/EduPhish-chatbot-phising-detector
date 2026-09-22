"""
routes.py — API Endpoints EduPhish

Mendefinisikan endpoint utama:
- POST /api/analyze : Menerima input (Email/SMS/URL) dari frontend,
  memprosesnya melalui pipeline RAG, dan mengembalikan hasil analisis
  phishing beserta penjelasan edukatif.
- POST /api/chat : Menerima riwayat percakapan dan mengembalikan jawaban
  asisten edukatif keamanan siber.

Alur:
    Frontend (InputForm.jsx) → POST /api/analyze → rag_pipeline.analyze()
    → Response (AnalyzeResponse) → Frontend (ChatPanel.jsx)
"""

import logging
from fastapi import APIRouter, HTTPException

from app.models.schemas import AnalyzeRequest, AnalyzeResponse, ChatRequest, ChatResponse
from app.core.rag_pipeline import analyze, chat
from app.services.llm_service import RateLimitError, RATE_LIMIT_MESSAGE

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_input(request: AnalyzeRequest):
    """
    Endpoint utama untuk menganalisis input phishing.

    Menerima:
        - mode: "email" | "sms" | "url"
        - content: teks input dari pengguna

    Mengembalikan:
        - classification: "aman" | "mencurigakan" | "phishing"
        - explanation: penjelasan edukatif dari LLM
        - indicators: daftar indikator yang terdeteksi
        - confidence_score: skor kepercayaan (0.0 - 1.0)
        - retrieved_contexts: konteks yang diambil dari FAISS
    """
    try:
        logger.info(f"📨 Menerima request analisis - Mode: {request.mode}")
        
        # 1. Analisis menggunakan RAG Pipeline (Groq LLM)
        result = await analyze(request.mode, request.content)
        
        logger.info(f"✅ Analisis selesai - Klasifikasi: {result.classification}")
        return result
    except RateLimitError:
        logger.warning("⚠️ Rate limit tercapai pada endpoint /api/analyze")
        raise HTTPException(
            status_code=429,
            detail=RATE_LIMIT_MESSAGE
        )
    except Exception as e:
        logger.error(f"❌ Error saat analisis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Gagal menganalisis input: {str(e)}")


@router.post("/chat", response_model=ChatResponse)
async def chat_handler(request: ChatRequest):
    """
    Endpoint untuk tanya jawab lanjutan seputar keamanan siber dan hasil analisis.

    Menerima:
        - messages: daftar riwayat percakapan bertipe ChatMessage

    Mengembalikan:
        - content: jawaban asisten dalam format markdown
        - retrieved_contexts: referensi dokumen relevan dari FAISS RAG
    """
    try:
        logger.info("📨 Menerima request chat Q&A lanjutan")
        result = await chat(request.messages)
        logger.info("✅ Respons chat selesai dihasilkan")
        return result
    except RateLimitError:
        logger.warning("⚠️ Rate limit tercapai pada endpoint /api/chat")
        raise HTTPException(
            status_code=429,
            detail=RATE_LIMIT_MESSAGE
        )
    except Exception as e:
        logger.error(f"❌ Error saat chat: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Gagal menghasilkan respon chat: {str(e)}")
