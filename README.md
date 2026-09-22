# 🛡️ EduPhish — Sistem Edukasi Deteksi Phishing Berbasis RAG

> **Tugas Akhir** — Sistem Edukasi untuk Mendeteksi Serangan Phishing Berbasiskan RAG (Retrieval-Augmented Generation)

## 📋 Deskripsi

EduPhish adalah aplikasi web edukatif yang membantu pengguna mengenali dan memahami serangan phishing. Sistem ini menganalisis input berupa **Email**, **SMS**, atau **URL** menggunakan pipeline RAG dan memberikan penjelasan edukatif tentang potensi ancaman yang terdeteksi.

## 🏗️ Arsitektur

```
Three-Tier Architecture
├── Frontend  → React.js (Vite)
├── Backend   → Python FastAPI + LangChain
└── Data/Model Layer
    ├── Vector DB  → FAISS (lokal)
    ├── Embedding  → paraphrase-multilingual-mpnet-base-v2
    └── LLM        → Groq API
```

## 🚀 Quick Start

### 1. Clone & Setup Environment
```bash
# Clone repository
git clone <repo-url>
cd Project-TA

# Salin file environment
copy .env.example .env
# Edit .env dan isi GROQ_API_KEY
```

### 2. Backend
```bash
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Build FAISS index (jalankan sekali)
python scripts/build_index.py

# Jalankan server
uvicorn app.main:app --reload
```

### 3. Frontend
```bash
cd frontend
npm install
npm run dev
```

### 4. Evaluasi (Opsional)
```bash
cd evaluation
python ragas_eval.py
```

## 📁 Struktur Proyek

```
Project-TA/
├── backend/         # FastAPI + RAG Pipeline + FAISS
├── frontend/        # React.js (Vite)
├── evaluation/      # Evaluasi RAGAS
├── .env             # Variabel environment terpusat
└── .env.example     # Template environment
```

## 📊 Tech Stack

| Komponen | Teknologi |
|----------|-----------|
| Frontend | React.js + Vite |
| Backend API | Python FastAPI |
| Orkestrasi LLM | LangChain |
| LLM | Groq API (Llama 3.3 70B) |
| Vector Database | FAISS (lokal) |
| Embedding | paraphrase-multilingual-mpnet-base-v2 |
| Evaluasi | RAGAS Framework |

## 📄 Lisensi

Proyek Tugas Akhir — Hak Cipta Dilindungi.
