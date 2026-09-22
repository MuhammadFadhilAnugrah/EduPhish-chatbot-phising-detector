# 🛡️ EduPhish Backend — FastAPI + RAG Pipeline

## Deskripsi
Backend EduPhish menggunakan FastAPI sebagai API server dan LangChain untuk orkestrasi pipeline RAG.

## Setup

### 1. Buat Virtual Environment
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1    # Windows PowerShell
# atau: venv\Scripts\activate.bat  # Windows CMD
```

### 2. Install Dependensi
```bash
pip install -r requirements.txt
```

### 3. Konfigurasi Environment
Pastikan file `.env` sudah ada di **root proyek** (`Project-TA/.env`) dan `GROQ_API_KEY` sudah diisi.

### 4. Build FAISS Index (Jalankan Sekali)
Letakkan dataset di `data/raw/`, lalu:
```bash
python scripts/build_index.py
```

### 5. Jalankan Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Server akan berjalan di `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Struktur

```
backend/
├── app/
│   ├── main.py              # Entry point FastAPI
│   ├── config.py            # Konfigurasi dari .env
│   ├── api/routes.py        # Endpoint /api/analyze
│   ├── core/
│   │   ├── rag_pipeline.py  # Orkestrasi RAG
│   │   ├── prompt_templates.py
│   │   └── input_parser.py
│   ├── models/schemas.py    # Pydantic schemas
│   └── services/
│       ├── embedding_service.py
│       ├── vector_store_service.py
│       └── llm_service.py
├── scripts/
│   ├── build_index.py       # Indexing offline
│   └── test_query.py        # Testing manual
├── data/raw/                # Dataset sumber
├── vector_store/            # Output FAISS index
└── requirements.txt
```
