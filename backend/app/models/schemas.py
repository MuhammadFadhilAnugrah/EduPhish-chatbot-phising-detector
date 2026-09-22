"""
schemas.py — Pydantic Schemas (Request & Response Models)

Mendefinisikan struktur data untuk validasi input dan output API:
- AnalyzeRequest: Data yang dikirim frontend ke POST /api/analyze
- AnalyzeResponse: Data yang dikembalikan API ke frontend
"""

from pydantic import BaseModel, Field
from typing import Literal, Optional


class AnalyzeRequest(BaseModel):
    """
    Schema request untuk endpoint POST /api/analyze.

    Contoh payload JSON:
    {
        "mode": "email",
        "content": "Selamat! Anda memenangkan hadiah 1 Miliar..."
    }
    """
    mode: Literal["email", "sms", "url"] = Field(
        ...,
        description="Mode analisis: 'email', 'sms', atau 'url'"
    )
    content: str = Field(
        ...,
        min_length=1,
        description="Teks input yang akan dianalisis"
    )


class LLMAnalysisResult(BaseModel):
    """
    Schema internal untuk menampung hasil penjelasan dari LLM (Groq).
    """
    classification: Literal["aman", "mencurigakan", "phishing"] = Field(
        ...,
        description="Hasil klasifikasi: 'aman', 'mencurigakan', atau 'phishing'"
    )
    confidence_score: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Skor kepercayaan analisis (0.0 - 1.0)"
    )
    explanation: str = Field(
        ...,
        description="Penjelasan edukatif komprehensif dalam format markdown tentang klasifikasi tersebut"
    )
    indicators: list[str] = Field(
        default=[],
        description="Daftar indikator phishing yang ditemukan dalam teks"
    )


class AnalyzeResponse(BaseModel):
    """
    Schema response dari endpoint POST /api/analyze.

    Dikembalikan ke frontend untuk ditampilkan di ChatPanel & ResultBadge.
    """
    classification: Literal["aman", "mencurigakan", "phishing"] = Field(
        ...,
        description="Hasil klasifikasi: 'aman', 'mencurigakan', atau 'phishing'"
    )
    explanation: str = Field(
        ...,
        description="Penjelasan edukatif utama tentang hasil analisis"
    )
    explanation_grok: Optional[str] = Field(
        default="",
        description="Penjelasan edukatif dari API Grok"
    )
    explanation_local: Optional[str] = Field(
        default="",
        description="Penjelasan edukatif dari Model Lokal (Qwen 1.8b)"
    )
    indicators: list[str] = Field(
        default=[],
        description="Daftar indikator phishing yang terdeteksi"
    )
    confidence_score: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Skor kepercayaan analisis (0.0 - 1.0)"
    )
    retrieved_contexts: list[str] = Field(
        default=[],
        description="Konteks dokumen relevan yang diambil dari FAISS"
    )
    ml_prediction: Optional[str] = Field(
        default=None,
        description="Hasil prediksi dari model ML lokal"
    )
    ml_confidence: Optional[float] = Field(
        default=None,
        description="Confidence score dari prediksi ML lokal (0-100)"
    )



class ChatMessage(BaseModel):
    """Schema untuk pesan dalam panel chat (opsional, untuk fitur chat interaktif)."""
    role: Literal["user", "assistant"] = Field(
        ...,
        description="Peran pengirim: 'user' atau 'assistant'"
    )
    content: str = Field(
        ...,
        description="Isi pesan"
    )
    mode: Optional[str] = Field(
        default=None,
        description="Mode analisis (jika pesan dari user)"
    )


class ChatRequest(BaseModel):
    """Schema request untuk endpoint POST /api/chat."""
    messages: list[ChatMessage] = Field(
        ...,
        description="Daftar riwayat percakapan antara pengguna dan asisten"
    )


class ChatResponse(BaseModel):
    """Schema response dari endpoint POST /api/chat."""
    content: str = Field(
        ...,
        description="Jawaban dari asisten dalam format markdown"
    )
    retrieved_contexts: list[str] = Field(
        default=[],
        description="Konteks dokumen relevan yang diambil dari FAISS"
    )

