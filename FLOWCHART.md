# Flowchart & Arsitektur Sistem EduPhish

Dokumen ini berisi visualisasi alur kerja (*flowchart*) dan arsitektur sistem dari aplikasi **EduPhish** yang mencakup klasifikasi Machine Learning lokal, pipeline RAG (*Retrieval-Augmented Generation*), Chatbot Edukasi Keamanan Siber, serta **Framework Evaluasi RAGAS**.

---

## 1. Arsitektur Sistem EduPhish

Diagram berikut menggambarkan arsitektur terintegrasi antara Frontend, Backend FastAPI, Model ML Lokal, FAISS Vector Store, Groq Cloud LLM, dan Engine Evaluasi RAGAS.

```mermaid
graph TD
    User(["Pengguna"]) --> |"Akses Web UI"| Frontend["Frontend (React + Vite)"]

    subgraph "Backend System (FastAPI)"
        Frontend --> |"HTTP POST /api/analyze"| RoutesAnalyze["Endpoint /api/analyze"]
        Frontend --> |"HTTP POST /api/chat"| RoutesChat["Endpoint /api/chat"]

        subgraph "Core Engines"
            InputParser["Input Parser (Email / SMS / URL)"]
            MLService["ML Service (TF-IDF + Naive Bayes)"]
            FAISSStore["FAISS Vector Store (SentenceTransformers)"]
            RAGPipeline["RAG Pipeline Orchestrator"]
        end

        subgraph "Evaluation Framework"
            RagasEval["RAGAS Evaluator Engine (run_eval.py)"]
            EvalData[("Dataset Evaluasi (eval_dataset.json)")]
        end
    end

    subgraph "External Models & Cloud Services"
        MLModel[("model_phising.pkl & vectorizer.pkl")]
        GroqAPI(("Groq Cloud LLM API"))
    end

    %% Flow connections
    RoutesAnalyze --> InputParser
    InputParser --> MLService
    MLService -.-> |"Load Model & Vectorizer"| MLModel
    MLService --> |"Klasifikasi & Confidence Score"| RAGPipeline

    RoutesChat --> RAGPipeline
    RAGPipeline --> |"Embedding & Search Query"| FAISSStore
    FAISSStore --> |"Top-5 Konteks Literasi Siber"| RAGPipeline

    RAGPipeline --> |"Invoke Prompt"| GroqAPI
    GroqAPI -.-> |"Generasi Jawaban Edukatif"| RAGPipeline

    %% Ragas Flow
    EvalData --> RagasEval
    RagasEval --> |"Test Query & Konteks"| RAGPipeline
    RagasEval --> |"LLM-as-a-Judge Prompt"| GroqAPI
    GroqAPI --> |"Evaluasi Metrik RAGAS"| RagasEval
```

---

## 2. Flowchart Operasional Analisis Phishing (`/api/analyze`)

Proses analisis deteksi phishing yang menggabungkan model ML lokal dan pencarian dokumen FAISS:

```mermaid
flowchart TD
    Start(["Mulai: Pengguna Input Teks & Klik 'Analyze'"]) --> InputData[/"Input: Mode (Email/SMS/URL) & Content Teks"/]
    InputData --> ParseStep["1. Input Parser (Normalisasi & Extraction)"]
    
    %% Branching Parallel
    ParseStep --> MLBranch["2. Memproses via Model ML Lokal (Naive Bayes)"]
    ParseStep --> RAGBranch["3. Embedding Teks & Search di FAISS Vector Store"]

    %% ML Processing
    MLBranch --> MLPredict["Klasifikasi Label: Normal / Promosi / Fraud"]
    MLPredict --> MapLabel["Mapping Status: Aman / Mencurigakan / Phishing + Confidence Score"]

    %% FAISS Processing
    RAGBranch --> FAISSSearch["Pencarian Cosine Similarity di FAISS Index"]
    FAISSSearch --> TopKDoc["Retrieval Top-K (5) Dokumen Literasi Siber Relevan"]

    %% Output Synthesis
    MapLabel --> CombineOutput["4. Konstruksi Response Akhir (AnalyzeResponse)"]
    TopKDoc --> CombineOutput

    CombineOutput --> ShowUI[/"Tampilkan Badge Klasifikasi, Indikator, & Referensi Konteks Literasi"/]
    ShowUI --> End(["Selesai"])
```

---

## 3. Flowchart Percakapan Chatbot Edukasi RAG (`/api/chat`)

Proses tanya-jawab interaktif mengenai literasi siber dengan fitur *Windowed Memory* (penghematan token):

```mermaid
flowchart TD
    StartChat(["Mulai: Pengguna Kirim Pesan Chat"]) --> ReadMsg[/"Input: Riwayat Pesan (ChatMessage[])"/]
    ReadMsg --> GetLastQuery["1. Ambil Query Pesan Terakhir Pengguna"]
    
    GetLastQuery --> EmbedQuery["2. Embedding Query (paraphrase-multilingual-mpnet-base-v2)"]
    EmbedQuery --> FAISSChat["3. Pencarian Dokumen Relevan di FAISS Store (Top-5)"]
    
    FAISSChat --> TrimMemory["4. Pangkas Riwayat Chat (Windowed Memory: Max 4 Pesan Terakhir)"]
    
    TrimMemory --> BuildPrompt["5. Rakit Prompt RAG (System Prompt + History + Contexts + Query)"]
    
    BuildPrompt --> CallGroq["6. Panggil Groq API (Model Ringan: Chat LLM)"]
    
    CallGroq --> LLMResp["7. Terima Jawaban Edukatif dari Groq LLM"]
    LLMResp --> SendClient[/"Tampilkan Jawaban Chatbot & Referensi Dokumen di Frontend"/]
    SendClient --> EndChat(["Selesai"])
```

---

## 4. Flowchart Framework Evaluasi Teknologis RAGAS (`run_eval.py`)

Proses pengujian otomatis kualitas RAG pipeline menggunakan 4 metrik standar RAGAS:

```mermaid
flowchart TD
    StartEval(["Mulai: Jalankan Evaluasi RAGAS (python run_eval.py)"]) --> LoadDataset["1. Memuat Dataset Evaluasi (eval_dataset.json / eval_results.json)"]
    
    LoadDataset --> LoopTest{"Untuk Setiap Test Case Data Uji"}
    
    LoopTest --> |"Ambil Query"| RunRAG["2. Eksekusi Query ke RAG Pipeline (Retrieve Context & Answer)"]
    
    RunRAG --> LLMJudge["3. Panggil Evaluator LLM (Groq API as LLM-as-a-Judge)"]
    
    LLMJudge --> ComputeMetrics["4. Hitung 4 Metrik RAGAS:\n- Faithfulness (Bebas Halusinasi)\n- Answer Relevancy (Relevansi Jawaban)\n- Context Precision (Presisi FAISS)\n- Context Recall (Kecukupan Konteks)"]
    
    ComputeMetrics --> NextTest["Simpan Hasil Evaluasi Test Case"]
    NextTest --> LoopTest
    
    LoopTest --> |"Selesai Semua Case"| Aggregate["5. Hitung Skor Rata-rata (Aggregated Score)"]
    
    Aggregate --> SaveJSON["6. Simpan Detail Skor ke File (ragas_results.json)"]
    SaveJSON --> PrintReport[/"Tampilkan Tabel Ringkasan Metrik RAGAS di Terminal"/]
    PrintReport --> EndEval(["Selesai"])
```
