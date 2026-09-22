"""
vector_store_service.py — Service Vector Database (FAISS)

Menyediakan fungsi untuk:
- Memuat FAISS index dari disk (file .faiss dan .pkl)
- Melakukan pencarian similarity (Cosine Similarity, Top-K=5)
- Mengembalikan dokumen paling relevan berdasarkan query

FAISS index dibuat oleh script offline build_index.py dan
di-load saat server pertama kali menerima request.
"""

import logging
from functools import lru_cache
from langchain_community.vectorstores import FAISS
from app.config import settings
from app.services.embedding_service import get_embedding_model

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def load_vector_store() -> FAISS:
    """
    Memuat FAISS index dari disk (singleton, di-cache).

    Returns:
        FAISS: Instance vector store siap digunakan untuk pencarian

    Raises:
        FileNotFoundError: Jika file index.faiss atau index.pkl tidak ditemukan
    """
    logger.info(f"📂 Memuat FAISS index dari: {settings.VECTOR_STORE_PATH}/{settings.FAISS_INDEX_NAME}")

    embedding_model = get_embedding_model()

    vector_store = FAISS.load_local(
        folder_path=settings.VECTOR_STORE_PATH,
        embeddings=embedding_model,
        index_name=settings.FAISS_INDEX_NAME,
        allow_dangerous_deserialization=True  # Diperlukan untuk load .pkl
    )

    logger.info(f"✅ FAISS index berhasil dimuat!")
    return vector_store


def search_similar_documents(query: str, top_k: int = None) -> list:
    """
    Mencari dokumen paling relevan di FAISS berdasarkan query.

    Args:
        query: Teks query yang sudah di-parse
        top_k: Jumlah dokumen yang diambil (default dari settings.TOP_K)

    Returns:
        list[Document]: Daftar dokumen relevan (LangChain Document objects)
    """
    if top_k is None:
        top_k = settings.TOP_K

    vector_store = load_vector_store()

    # Similarity search menggunakan Cosine Similarity
    results = vector_store.similarity_search(
        query=query,
        k=top_k
    )

    logger.info(f"🔍 Ditemukan {len(results)} dokumen relevan (Top-K={top_k})")
    return results
