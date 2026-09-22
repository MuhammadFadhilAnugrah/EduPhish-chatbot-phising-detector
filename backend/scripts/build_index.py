"""
build_index.py — Script Offline Indexing Pipeline RAG

Script ini dijalankan SEKALI (atau saat dataset diperbarui) untuk:
1. Membaca dataset PDF keamanan siber dari direktori knowledge base (data/knowledge_base/)
2. Memecah teks menjadi chunk (size=512, overlap=64)
3. Menghasilkan embedding menggunakan 'paraphrase-multilingual-mpnet-base-v2' (lokal)
4. Menyimpan vektor dan metadata ke FAISS (index.faiss + index.pkl)

Script ini secara eksplisit mengabaikan/menolak file CSV atau jenis berkas lainnya
agar basis pengetahuan RAG tidak tercemar oleh data latih/evaluasi.

Cara menjalankan:
    cd backend
    python scripts/build_index.py
"""

import sys
import os
import logging

# Tambahkan parent directory ke path agar bisa import modul app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from app.config import settings
from app.services.embedding_service import get_embedding_model

# --- Konfigurasi Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def load_knowledge_documents(knowledge_base_dir: str) -> tuple[list[Document], list[Document]]:
    """
    Memindai direktori knowledge base dan memuat seluruh dokumen PDF dan JSON.
    Mengabaikan file CSV secara eksplisit.

    Args:
        knowledge_base_dir: Path direktori basis pengetahuan

    Returns:
        tuple[list[Document], list[Document]]: (pdf_documents, json_chunks)
    """
    if not os.path.exists(knowledge_base_dir):
        logger.error(f"❌ Direktori basis pengetahuan tidak ditemukan: {knowledge_base_dir}")
        return [], []

    logger.info(f"📁 Memindai direktori basis pengetahuan: {knowledge_base_dir}")
    files = os.listdir(knowledge_base_dir)
    
    pdf_documents = []
    json_chunks = []
    
    for file in files:
        file_path = os.path.join(knowledge_base_dir, file)
        
        # Abaikan direktori jika ada
        if os.path.isdir(file_path):
            continue
            
        _, ext = os.path.splitext(file.lower())
        
        if ext == ".pdf":
            logger.info(f"📄 Memuat file PDF: {file}")
            try:
                loader = PyPDFLoader(file_path)
                docs = loader.load()
                # Tambahkan metadata source
                for doc in docs:
                    doc.metadata["source"] = file
                pdf_documents.extend(docs)
                logger.info(f"✅ Berhasil memuat {len(docs)} halaman dari {file}")
            except Exception as e:
                logger.error(f"❌ Gagal memuat file PDF {file}: {str(e)}")
        elif ext == ".json":
            logger.info(f"📋 Memuat file JSON: {file}")
            try:
                import json
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                
                if isinstance(data, list):
                    for item in data:
                        doc = Document(
                            page_content=item.get("teks", ""),
                            metadata={
                                "source": file,
                                "id": item.get("id", ""),
                                "topik": item.get("topik", "")
                            }
                        )
                        json_chunks.append(doc)
                    logger.info(f"✅ Berhasil memuat {len(data)} chunk dari {file}")
                else:
                    logger.warning(f"⚠️ Berkas JSON {file} tidak memiliki format list yang sesuai.")
            except Exception as e:
                logger.error(f"❌ Gagal memuat file JSON {file}: {str(e)}")
        elif ext == ".csv":
            logger.warning(f"🚫 MENOLAK file CSV: {file}. Dataset evaluasi tidak boleh dimasukkan ke FAISS!")
        else:
            logger.info(f"ℹ️ Mengabaikan berkas non-PDF/non-JSON: {file}")

    return pdf_documents, json_chunks


def chunk_documents(documents: list[Document]) -> list[Document]:
    """
    Memecah dokumen menjadi chunk dengan ukuran dan overlap tertentu.

    Args:
        documents: List dokumen yang akan di-chunk

    Returns:
        list[Document]: List chunk dokumen
    """
    logger.info(f"✂️ Chunking dokumen (size={settings.CHUNK_SIZE}, overlap={settings.CHUNK_OVERLAP})...")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = text_splitter.split_documents(documents)
    logger.info(f"✅ Dihasilkan {len(chunks)} chunk dari {len(documents)} halaman dokumen")
    return chunks


def build_faiss_index(chunks: list[Document]) -> None:
    """
    Membuat FAISS index dari chunk dokumen dan menyimpannya ke disk.

    Args:
        chunks: List chunk dokumen yang sudah di-split
    """
    logger.info("🔢 Membuat embedding dan FAISS index...")

    embedding_model = get_embedding_model()

    # Buat FAISS index dari dokumen
    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embedding_model
    )

    # Simpan ke disk
    os.makedirs(settings.VECTOR_STORE_PATH, exist_ok=True)
    vector_store.save_local(
        folder_path=settings.VECTOR_STORE_PATH,
        index_name=settings.FAISS_INDEX_NAME
    )

    logger.info(f"💾 FAISS index tersimpan di: {settings.VECTOR_STORE_PATH}/")
    logger.info(f"   - {settings.FAISS_INDEX_NAME}.faiss (vektor)")
    logger.info(f"   - {settings.FAISS_INDEX_NAME}.pkl (metadata)")


def main():
    """Fungsi utama untuk menjalankan seluruh pipeline indexing."""
    logger.info("=" * 60)
    logger.info("🛡️ EduPhish — Script Indexing RAG (PDF & JSON)")
    logger.info("=" * 60)

    # Load file PDF dan JSON dari direktori KNOWLEDGE_BASE_DIR
    pdf_docs, json_chunks = load_knowledge_documents(settings.KNOWLEDGE_BASE_DIR)

    if not pdf_docs and not json_chunks:
        logger.error("❌ Tidak ada dokumen PDF atau JSON yang dimuat! Pastikan ada file di folder data/knowledge_base/")
        return

    all_chunks = []

    # Pecah dokumen PDF jika ada
    if pdf_docs:
        logger.info(f"📊 Total dokumen PDF dimuat: {len(pdf_docs)} halaman")
        pdf_chunks = chunk_documents(pdf_docs)
        all_chunks.extend(pdf_chunks)

    # Masukkan chunk JSON secara langsung (karena sudah ter-chunk)
    if json_chunks:
        logger.info(f"📊 Total chunk JSON dimuat: {len(json_chunks)} chunk")
        all_chunks.extend(json_chunks)

    # Buat dan simpan FAISS index
    build_faiss_index(all_chunks)

    logger.info("=" * 60)
    logger.info("✅ INDEXING KNOWLEDGE BASE SELESAI!")
    logger.info(f"📊 Statistik:")
    logger.info(f"   - Total halaman PDF: {len(pdf_docs)}")
    logger.info(f"   - Total chunk JSON: {len(json_chunks)}")
    logger.info(f"   - Total chunk diindeks: {len(all_chunks)}")
    if pdf_docs:
        logger.info(f"   - PDF Chunk size: {settings.CHUNK_SIZE}")
        logger.info(f"   - PDF Chunk overlap: {settings.CHUNK_OVERLAP}")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
