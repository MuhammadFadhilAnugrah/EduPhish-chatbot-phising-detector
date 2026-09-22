"""
embedding_service.py — Service Embedding Model

Memuat dan menyediakan akses ke model embedding
'paraphrase-multilingual-mpnet-base-v2' dari SentenceTransformers.

Model ini digunakan untuk:
- OFFLINE: Mengubah chunk teks menjadi vektor saat build index (build_index.py)
- ONLINE: Mengubah query pengguna menjadi vektor untuk pencarian FAISS

Model di-load sekali (singleton) dan di-cache di memori untuk efisiensi.
"""

import logging
from functools import lru_cache
from langchain_huggingface import HuggingFaceEmbeddings
from app.config import settings

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_embedding_model() -> HuggingFaceEmbeddings:
    """
    Memuat model embedding (singleton, di-cache).

    Returns:
        HuggingFaceEmbeddings: Instance model embedding siap pakai

    Note:
        Pemanggilan pertama akan men-download model (~400MB) jika belum ada.
        Pemanggilan berikutnya menggunakan cache.
    """
    logger.info(f"📥 Memuat model embedding: {settings.EMBEDDING_MODEL_NAME}...")
    logger.info(f"💻 Device: {settings.EMBEDDING_DEVICE}")

    model = HuggingFaceEmbeddings(
        model_name=settings.EMBEDDING_MODEL_NAME,
        model_kwargs={"device": settings.EMBEDDING_DEVICE},
        encode_kwargs={"normalize_embeddings": True}  # Untuk Cosine Similarity
    )

    logger.info("✅ Model embedding berhasil dimuat!")
    return model
