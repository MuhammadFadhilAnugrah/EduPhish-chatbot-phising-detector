# 🛡️ EduPhish — Dokumentasi Proyek

> **Sistem Edukasi Deteksi Phishing Berbasis Hybrid Machine Learning & Retrieval-Augmented Generation (RAG)**  
> Tugas Akhir / Skripsi

---

## 1. Gambaran Umum

EduPhish adalah aplikasi web yang mendeteksi serangan phishing (Email, SMS, URL) sekaligus memberikan **edukasi** kepada pengguna awam. Sistem ini menggunakan pendekatan **Hybrid**:
- **Machine Learning (Naive Bayes)**: Memproses klasifikasi cepat & deterministik untuk mendeteksi pesan aman, mencurigakan, atau phishing.
- **RAG (Retrieval-Augmented Generation)**: Memperkuat jawaban chatbot edukasi dengan konteks referensi dari modul Kominfo & knowledge base via database vektor FAISS agar akurat dan anti-halusinasi.

### Arsitektur Tingkat Tinggi

```
┌──────────────┐     HTTP/REST      ┌──────────────────┐      Groq API       ┌─────────────┐
│   Frontend   │ ◄────────────────► │   Backend (API)  │ ◄──────────────────► │  LLM (Groq) │
│  React + Vite│                    │  FastAPI + Python │                     │ LLaMA 3.1 8B│
└──────────────┘                    └────────┬───┬─────┘                     └─────────────┘
                                             │   │
                                    ┌────────▼─┐ └─────────┐
                                    │  FAISS   │           │
                                    │Vector DB │    ┌──────▼──────┐
                                    └──────────┘    │ Model ML    │
                                                    │ Naive Bayes │
                                                    └─────────────┘
```

---

## 2. Tech Stack

| Komponen | Teknologi | Keterangan |
|----------|-----------|------------|
| **Frontend** | React 19 + Vite 8 | SPA dengan axios, react-markdown, react-icons, react-router-dom |
| **Backend** | Python + FastAPI | ASGI server via Uvicorn |
| **Model ML Lokal** | Naive Bayes (`MultinomialNB`) | TfidfVectorizer + joblib (`model_phising.pkl`) untuk deteksi phishing |
| **LLM API** | Groq API | Model: `llama-3.1-8b-instant` (Chatbot Edukasi Q&A) |
| **Vector DB** | FAISS (`IndexFlatIP`) | Exact search dengan Cosine Similarity |
| **Embedding** | `paraphrase-multilingual-mpnet-base-v2` | Lokal, 768 dimensi, multilingual |
| **Orchestration** | LangChain | Integrasi RAG pipeline untuk Chatbot Q&A |
| **Evaluasi** | RAGAS Framework | Faithfulness, Answer Relevancy, Context Precision/Recall (Selesai dievaluasi) |

---

## 3. Struktur Direktori

```
Project-TA/
├── .env                          # Variabel environment terpusat
├── .gitignore
├── README.md
├── DOKUMENTASI_PROYEK.md         # ← File ini
├── FLOWCHART.md
├── model_phising.pkl             # Model ML MultinomialNB lokal
├── vectorizer.pkl                # TfidfVectorizer lokal
│
├── backend/                      # ══════ BACKEND (FastAPI) ══════
│   ├── requirements.txt          # Dependensi Python
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py               # Entry point FastAPI + CORS + Router + Startup Event
│   │   ├── config.py             # Konfigurasi (baca .env) — Singleton
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── routes.py         # Endpoint: /api/analyze & /api/chat
│   │   │
│   │   ├── core/                 # Logika inti RAG & Analisis
│   │   │   ├── __init__.py
│   │   │   ├── input_parser.py   # Parser & normalisasi input (Email/SMS/URL)
│   │   │   ├── prompt_templates.py  # Template prompt Chat & System Message
│   │   │   └── rag_pipeline.py   # Pipeline deteksi ML & RAG Chat
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── schemas.py        # Pydantic schemas (Request & Response)
│   │   │
│   │   └── services/             # Service layer
│   │       ├── __init__.py
│   │       ├── embedding_service.py    # Load model embedding (singleton)
│   │       ├── llm_service.py          # Koneksi Groq API + error handling
│   │       ├── ml_service.py           # Load & prediksi Model ML Naive Bayes (lokal)
│   │       └── vector_store_service.py # Load FAISS + similarity search
│   │
│   ├── data/
│   │   ├── Aman Bermedia Digital Final-2.pdf  # Modul Kominfo (sumber PDF)
│   │   ├── knowledge_base/
│   │   │   └── data_bersih_rag.json           # Dataset edukasi (JSON)
│   │   ├── training_data/
│   │   │   └── dataset_sms_spam_v1.csv        # Dataset SMS spam (1.143 baris)
│   │   └── processed/                         # Data olahan (jika ada)
│   │
│   ├── evaluation/               # ══════ EVALUASI (RAGAS) ══════
│   │   ├── evaluate_ragas.py     # Script evaluasi RAGAS utama
│   │   ├── run_ragas_evaluation.py # Script eksekusi evaluasi RAGAS
│   │   ├── run_eval.py           # Script runner evaluasi
│   │   ├── eval_dataset.json     # Dataset pertanyaan evaluasi (JSON)
│   │   ├── ragas_results.json    # Hasil metrik evaluasi RAGAS (JSON)
│   │   ├── ragas_results.csv     # Hasil metrik evaluasi RAGAS (CSV)
│   │   └── RAGAS_EVALUATION_REPORT.md # Laporan komprehensif evaluasi RAGAS
│   │
│   ├── scripts/
│   │   ├── build_index.py        # Script offline: build FAISS index
│   │   └── test_query.py         # Script testing query FAISS
│   │
│   └── vector_store/
│       ├── index.faiss           # FAISS index (vektor) — ~740KB
│       └── index.pkl             # FAISS metadata — ~342KB
│
└── frontend/                     # ══════ FRONTEND (React) ══════
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── main.jsx              # Entry point React
        ├── App.jsx               # Komponen utama aplikasi
        ├── App.css               # Styling utama
        ├── index.css             # Global styles
        └── assets/               # Aset statis
```

---

## 4. Sumber Data (Knowledge Base)

| Dataset | Format | Jumlah | Keterangan |
|---------|--------|--------|------------|
| **Modul Kominfo** | PDF | ~12.8 MB | "Aman Bermedia Digital" — dipotong chunk 750 char, overlap 100 |
| **Data Edukasi RAG** | JSON | `data_bersih_rag.json` (344KB) | Chunk siap pakai dengan field: `id`, `topik`, `teks` |
| **Dataset SMS Spam** | CSV | 1.143 baris | Kategori: Normal, Spam/Phishing, Promo (digunakan untuk pelatihan model ML) |

### Proses Indexing FAISS (Offline)

```bash
cd backend
python scripts/build_index.py
```

Script `build_index.py` melakukan:
1. Memuat file PDF → dipecah chunk (`RecursiveCharacterTextSplitter`, size=750, overlap=100)
2. Memuat file JSON → langsung digunakan sebagai chunk (sudah ter-chunk)
3. Semua chunk di-embedding → disimpan ke `vector_store/index.faiss` + `index.pkl`
4. File CSV **ditolak secara eksplisit** dari vector store agar knowledge base tidak tercemar data training ML

---

## 5. Fitur Utama & Endpoint API

### A. `POST /api/analyze` — Deteksi Phishing

**Fungsi**: Menerima input (Email/SMS/URL), mendeteksi klasifikasi keamanan via Model ML Lokal Naive Bayes, serta menyertakan konteks referensi edukatif dari FAISS.

**Request:**
```json
{
  "mode": "email",
  "content": "Selamat! Anda memenangkan hadiah 1 Miliar. Klik link ini untuk klaim..."
}
```

**Response:**
```json
{
  "classification": "phishing",
  "explanation": "⚠️ **Peringatan!** Model machine learning kami mendeteksi teks ini sebagai **Fraud atau Penipuan (Phishing)**. Mohon abaikan pesan ini, jangan klik tautan apa pun, dan jangan berikan informasi pribadi Anda.",
  "indicators": ["Pola teks terdeteksi sebagai penipuan (ML Detection)"],
  "confidence_score": 0.95,
  "retrieved_contexts": ["...konteks dari FAISS..."],
  "ml_prediction": "Fraud atau Penipuan",
  "ml_confidence": 95.0
}
```

**Model Pendeteksi**: Naive Bayes (`MultinomialNB`) + `TfidfVectorizer` (Inference Lokal)

**Alur Pipeline:**

| Step | Modul | Aksi |
|------|-------|------|
| 1 | `input_parser.py` | Parsing & normalisasi input berdasarkan mode |
| 2 | `vector_store_service.py` | FAISS Cosine Similarity Search (Top-K=5) mengambil dokumen edukasi relevan |
| 3 | `ml_service.py` | Prediksi klasifikasi & confidence score menggunakan Naive Bayes (`model_phising.pkl`) |
| 4 | `rag_pipeline.py` | Mapping label ML ke kelas (`aman`, `mencurigakan`, `phishing`) & pembentukan penjelasan terstruktur |
| 5 | `schemas.py` | Parse response → `AnalyzeResponse` (Pydantic) dikirim ke frontend |

---

### B. `POST /api/chat` — Chatbot Edukasi Q&A

**Fungsi**: Tanya jawab lanjutan seputar keamanan siber dengan dukungan memori percakapan dan RAG context dari FAISS.

**Request:**
```json
{
  "messages": [
    {"role": "user", "content": "Apa itu phishing?"},
    {"role": "assistant", "content": "Phishing adalah teknik penipuan..."},
    {"role": "user", "content": "Bagaimana cara menghindarinya?"}
  ]
}
```

**Response:**
```json
{
  "content": "Ada beberapa langkah yang bisa kamu lakukan...",
  "retrieved_contexts": ["...konteks dari FAISS..."]
}
```

**Model LLM**: `llama-3.1-8b-instant` (via Groq API — ringan & cepat)

**Fitur Khusus:**
- **Windowed Memory**: Hanya 4 pesan terakhir yang dikirim ke LLM (hemat token)
- **Chat History**: Riwayat percakapan disertakan dalam prompt agar LLM memahami konteks follow-up
- **Anti Prompt Leakage**: AI dilarang menyebutkan "Dokumen", "Konteks", "Referensi" internal

---

## 6. Mekanisme Deteksi Phishing

> EduPhish menggunakan pendekatan **Hybrid (ML Klasik + RAG)**:
> - **Klasifikasi Keamanan**: Ditangani oleh **Model ML Lokal Naive Bayes** yang cepat & deterministik.
> - **Konteks Referensi Edukasi**: Didukung oleh **FAISS Vector DB** dari modul Kominfo dan knowledge base.
> - **Chatbot Edukasi Interaktif**: Ditangani oleh **LLM Groq (LLaMA 3.1 8B)** via RAG Pipeline.

### Bagaimana Sistem Memutuskan Klasifikasi?

1. **Input Parsing**: Teks di-normalisasi dan dibersihkan dari whitespace berlebih.
2. **Retrieval**: FAISS mengambil 5 dokumen edukasi paling mirip dari knowledge base Kominfo/JSON.
3. **ML Inference**: `ml_service.py` mengubah teks ke vektor TF-IDF dan memprediksi dengan `MultinomialNB` (Label: Normal, Promosi, atau Fraud/Penipuan).
4. **Thresholding & Mapping**:
   - Label `Normal` ➔ `aman`
   - Label `Promosi` ➔ `mencurigakan`
   - Label `Fraud atau Penipuan` ➔ `phishing`
   - Jika confidence < 50%, sistem memberikan peringatan kehati-hatian.
5. **Response Construction**: Menggabungkan hasil klasifikasi ML, indikator terdeteksi, penjelasan edukasi terstruktur, dan `retrieved_contexts` dari FAISS.

### Peran Masing-Masing Komponen

```
FAISS Vector DB = RETRIEVER (pengambil dokumen & modul edukasi relevan)
Naive Bayes ML  = CLASSIFIER (pendeteksi klasifikasi & confidence score cepat)
Groq LLM (8B)   = EDUCATOR & CHATBOT (menjawab pertanyaan interaktif pengguna)
RAG Pipeline    = ORKESTRATOR (mengintegrasikan seluruh komponen backend)
```

---

## 7. Konfigurasi Environment

File `.env` di root proyek berisi seluruh konfigurasi:

| Variabel | Default | Keterangan |
|----------|---------|------------|
| `GROQ_API_KEY` | — | API key dari console.groq.com |
| `GROQ_MODEL_ANALYZE` | `llama-3.3-70b-versatile` | Konfigurasi model analisis (opsional) |
| `GROQ_MODEL_CHAT` | `llama-3.1-8b-instant` | Model untuk chatbot Q&A |
| `GROQ_TEMPERATURE` | `0.3` | Kreativitas LLM (0=deterministik, 1=kreatif) |
| `GROQ_MAX_TOKENS` | `1024` | Batas token output LLM |
| `EMBEDDING_MODEL_NAME` | `paraphrase-multilingual-mpnet-base-v2` | Model embedding lokal |
| `EMBEDDING_DEVICE` | `cpu` | Device: `cpu` atau `cuda` |
| `VECTOR_STORE_PATH` | `./vector_store` | Lokasi FAISS index |
| `FAISS_INDEX_NAME` | `index` | Nama file index |
| `TOP_K` | `5` | Jumlah dokumen yang diambil dari FAISS |
| `CHUNK_SIZE` | `750` | Ukuran chunk (karakter) |
| `CHUNK_OVERLAP` | `100` | Overlap antar chunk |
| `CORS_ORIGINS` | `http://localhost:5173` | Allowed origins untuk CORS |

---

## 8. Optimasi yang Diterapkan

| Optimasi | Detail |
|----------|--------|
| **ML Local Inference** | Deteksi phishing cepat tanpa latensi API dan bebas kuota token LLM |
| **LLM Model Routing** | Chatbot menggunakan LLaMA 3.1 8B (ringan, cepat & hemat token) |
| **Windowed Memory** | Chat hanya mengirim 4 pesan terakhir ke LLM |
| **Singleton Caching** | Embedding model, FAISS index, dan ML model di-cache (`@lru_cache` & startup event) |
| **Rate Limit Handling** | Custom `RateLimitError` → HTTP 429 dengan pesan ramah pada API Chat |
| **Anti Prompt Leakage** | Konteks diformat tanpa label "Dokumen", larangan ketat di system prompt chat |

---

## 9. Cara Menjalankan

### Backend
```bash
cd backend
pip install -r requirements.txt          # Install dependensi
python scripts/build_index.py            # Build FAISS index (sekali saja)
uvicorn app.main:app --reload            # Jalankan server (port 8000)
```

### Frontend
```bash
cd frontend
npm install                              # Install dependensi
npm run dev                              # Jalankan dev server (port 5173)
```

### Akses
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 10. Evaluasi (RAGAS)

Framework evaluasi menggunakan **RAGAS** dengan 4 metrik utama:

| Metrik | Mengukur |
|--------|----------|
| **Faithfulness** | Seberapa setia jawaban terhadap konteks yang diambil dari FAISS |
| **Answer Relevancy** | Seberapa relevan jawaban asisten terhadap pertanyaan pengguna |
| **Context Precision** | Seberapa presisi dokumen/konteks yang diambil dari FAISS |
| **Context Recall** | Seberapa lengkap konteks yang berhasil diambil |

```bash
cd backend/evaluation
python evaluate_ragas.py
```

> **Status**: Evaluasi RAGAS **telah selesai diimplementasikan & dijalankan**. Laporan lengkap hasil evaluasi dapat dilihat pada file [`RAGAS_EVALUATION_REPORT.md`](file:///d:/KAMPUS/TA%20-%20Skripsi/Project-TA%202%20%28ML%29/Project-TA/backend/evaluation/RAGAS_EVALUATION_REPORT.md), serta data mentah pada `ragas_results.csv` dan `ragas_results.json`.

---

## 11. Dependensi Utama

### Backend (Python)
| Package | Fungsi |
|---------|--------|
| `fastapi` + `uvicorn` | Web framework & ASGI server |
| `langchain` + `langchain-groq` | Orkestrasi RAG + koneksi Groq |
| `langchain-huggingface` | Integrasi embedding HuggingFace |
| `faiss-cpu` | Vector database |
| `sentence-transformers` | Load model embedding |
| `joblib` | Load model ML lokal & vectorizer |
| `pypdf` | Baca file PDF |
| `pandas` | Proses dataset CSV |
| `pydantic` | Validasi data |
| `python-dotenv` | Load `.env` |

### Frontend (JavaScript)
| Package | Fungsi |
|---------|--------|
| `react` 19 + `react-dom` | UI framework |
| `vite` 8 | Build tool & dev server |
| `axios` | HTTP client (koneksi ke API) |
| `react-markdown` | Render markdown dari respons LLM |
| `react-icons` | Icon library |
| `react-router-dom` | Routing SPA |
