# TUGAS UTAMA

Saya memiliki project bernama **EduPhish**, yaitu sistem deteksi dan edukasi phishing yang menggunakan kombinasi:

- Machine Learning lokal untuk klasifikasi phishing;
- RAG untuk mengambil informasi keamanan digital;
- FAISS sebagai vector store;
- `paraphrase-multilingual-mpnet-base-v2` sebagai embedding;
- Groq LLM sebagai generator jawaban;
- FastAPI sebagai backend.

Saya ingin Anda melakukan **evaluasi RAG secara nyata menggunakan framework RAGAS** terhadap sistem saya.

Jangan hanya memberikan contoh kode.

Anda harus memeriksa source code, memahami pipeline yang sudah ada, membuat dataset evaluasi, menjalankan RAG yang sebenarnya, mengambil retrieved contexts yang sebenarnya, kemudian menjalankan RAGAS.

---

# 1. PENTING — JANGAN MERUSAK SISTEM

Sebelum melakukan perubahan:

1. Audit source code terlebih dahulu.
2. Jangan mengubah pipeline RAG utama.
3. Jangan mengganti embedding model.
4. Jangan mengganti vector database.
5. Jangan mengganti LLM utama.
6. Jangan mengubah TOP_K.
7. Jangan membangun ulang FAISS index.
8. Jangan menghapus file evaluasi yang lama.

Buat file evaluasi baru jika diperlukan.

Tujuan tugas ini adalah **mengukur performa sistem yang sekarang**, bukan mengoptimalkannya terlebih dahulu.

---

# 2. ARSITEKTUR RAG YANG HARUS DIEVALUASI

Gunakan implementasi RAG yang benar-benar ada di project.

Pipeline yang harus dievaluasi:

User Query
↓
`search_similar_documents()`
↓
FAISS
↓
Top-K = 5
↓
Retrieved Contexts
↓
`build_chat_prompt()`
↓
Groq LLM
↓
Answer

Jangan membuat retriever baru.

Gunakan retriever dan FAISS yang sudah digunakan oleh sistem.

---

# 3. FILE UTAMA YANG HARUS DIPERIKSA

Periksa minimal file berikut:

backend/app/core/rag_pipeline.py

backend/app/core/prompt_templates.py

backend/app/services/vector_store_service.py

backend/app/services/embedding_service.py

backend/app/services/llm_service.py

backend/app/config.py

backend/scripts/build_index.py

backend/data/knowledge_base/data_bersih_rag.json

backend/evaluation/evaluate_ragas.py

backend/evaluation/run_eval.py

backend/evaluation/ragas_results.json

backend/eval_results.json

backend/requirements.txt

Juga periksa file lain jika dibutuhkan.

---

# 4. TEMUAN ARSITEKTUR YANG HARUS DIPERTAHANKAN

Sistem menggunakan:

Embedding:
`paraphrase-multilingual-mpnet-base-v2`

Vector store:
FAISS

Retriever:
Similarity Search

TOP_K:
5

Chunking:
RecursiveCharacterTextSplitter

Knowledge base:
`data/knowledge_base/`

LLM:
Groq

Chat model:
gunakan model yang benar-benar dikonfigurasi pada `.env` / `config.py`.

Jangan mengasumsikan model jika dapat membacanya dari konfigurasi.

---

# 5. PERBEDAAN EVALUASI RAG DENGAN ML CLASSIFICATION

Sangat penting:

Jangan mengevaluasi model phishing `.pkl` menggunakan RAGAS.

Model:

`model_phising.pkl`

dan:

`vectorizer.pkl`

merupakan bagian Machine Learning classification.

RAGAS hanya digunakan untuk mengevaluasi pipeline RAG:

retrieval
+
context
+
LLM answer

Jika perlu, pisahkan:

A. Evaluasi Machine Learning
- Accuracy
- Precision
- Recall
- F1-score
- Confusion Matrix

B. Evaluasi RAG
- Faithfulness
- Answer Relevancy
- Context Precision
- Context Recall

Jangan mencampurkan kedua evaluasi tersebut.

---

# 6. BUAT DATASET EVALUASI 20 PERTANYAAN

Buat 20 pertanyaan yang relevan dengan knowledge base EduPhish.

PENTING:

Pertanyaan harus berasal dari topik yang benar-benar tersedia di:

`data/knowledge_base/data_bersih_rag.json`

Jangan membuat pertanyaan yang jawabannya tidak tersedia dalam knowledge base.

Sebelum membuat dataset, analisis isi knowledge base terlebih dahulu.

Dataset harus mencakup variasi topik seperti:

- phishing;
- spam;
- penipuan digital;
- keamanan akun;
- OTP/PIN;
- transaksi digital;
- keamanan perangkat;
- URL/link mencurigakan;
- social engineering;
- perlindungan data pribadi;
- autentikasi;
- pelaporan penipuan;
- keamanan media sosial;
- literasi digital.

Namun gunakan hanya topik yang benar-benar terdapat dalam knowledge base.

---

# 7. FORMAT DATASET

Buat:

`backend/evaluation/eval_dataset.json`

Format:

[
  {
    "id": 1,
    "question": "...",
    "reference": "..."
  }
]

`reference` harus dibuat berdasarkan informasi knowledge base.

Jangan menggunakan pengetahuan umum jika informasi tersebut tidak didukung knowledge base.

Reference harus merupakan jawaban ideal berdasarkan knowledge base.

---

# 8. 20 PERTANYAAN AWAL

Gunakan pertanyaan berikut sebagai kandidat awal.

Tetapi VERIFIKASI terlebih dahulu apakah jawabannya tersedia di knowledge base.

Jika tidak tersedia, ganti pertanyaan tersebut dengan pertanyaan lain yang jawabannya memang ada di knowledge base.

## Q1
Apa yang dimaksud dengan phishing?

## Q2
Apa ciri-ciri atau modus yang umum digunakan dalam phishing?

## Q3
Apa perbedaan spam dan phishing?

## Q4
Mengapa pelaku phishing menggunakan situs atau tautan palsu?

## Q5
Mengapa pengguna tidak boleh memberikan PIN atau OTP kepada orang lain?

## Q6
Apa yang harus dilakukan ketika menerima SMS yang mencurigakan?

## Q7
Bagaimana cara melaporkan penipuan digital?

## Q8
Apa yang dimaksud dengan social engineering?

## Q9
Bagaimana cara menjaga keamanan data pribadi di ruang digital?

## Q10
Apa yang dimaksud dengan autentikasi dua faktor atau 2FA?

## Q11
Mengapa penggunaan 2FA dapat membantu keamanan akun?

## Q12
Apa risiko membuka tautan yang dikirim melalui pesan mencurigakan?

## Q13
Bagaimana modus penipuan yang menggunakan hadiah palsu?

## Q14
Bagaimana penipuan digital dapat terjadi ketika melakukan transaksi online?

## Q15
Apa yang harus dilakukan jika seseorang meminta kode OTP?

## Q16
Bagaimana cara melindungi perangkat digital dari kehilangan atau pencurian?

## Q17
Apa yang dimaksud dengan backup data dan mengapa penting?

## Q18
Apa langkah yang dapat dilakukan ketika menjadi korban penipuan digital?

## Q19
Bagaimana cara mengenali pesan SMS yang berpotensi menjadi penipuan?

## Q20
Apa langkah yang dapat dilakukan untuk meningkatkan keamanan saat beraktivitas di internet?

---

# 9. JANGAN MEMBUAT REFERENCE SECARA ASAL

Untuk setiap pertanyaan:

1. Cari informasi pendukung dari knowledge base.
2. Identifikasi chunk yang relevan.
3. Buat reference answer berdasarkan chunk tersebut.
4. Simpan reference.
5. Jika informasi tidak cukup, jangan mengarang.

Reference harus menjadi ground truth yang dapat dipertanggungjawabkan.

---

# 10. JALANKAN RAG YANG SEBENARNYA

Untuk setiap 20 pertanyaan:

1. Kirim pertanyaan ke fungsi RAG yang sebenarnya.
2. Jangan memberikan reference answer kepada RAG.
3. Jalankan:

`search_similar_documents(question)`

4. Ambil 5 context hasil FAISS.
5. Simpan seluruh context.
6. Bangun prompt menggunakan fungsi RAG yang sebenarnya.
7. Jalankan LLM.
8. Simpan jawaban aktual.

Format dataset hasil inference:

[
  {
    "question": "...",
    "reference": "...",
    "answer": "...",
    "contexts": [
      "...",
      "...",
      "...",
      "...",
      "..."
    ]
  }
]

---

# 11. PERHATIKAN CHAT HISTORY

Karena sistem `/chat` menggunakan windowed memory, evaluasi utama harus menggunakan:

**single-turn question**

Artinya setiap pertanyaan dijalankan sebagai percakapan baru.

Contoh:

Question 1:
Apa itu phishing?

Jangan kemudian Question 2 menggunakan history Question 1.

Alasannya agar setiap test case dapat dievaluasi secara independen.

Setelah evaluasi utama selesai, jika memungkinkan buat evaluasi tambahan untuk follow-up conversation.

Tetapi jangan mencampurkan hasilnya dengan evaluasi single-turn utama.

---

# 12. IMPLEMENTASI RAGAS

Gunakan framework RAGAS yang benar-benar terinstall pada environment.

Periksa:

```bash
python --version
pip show ragas
pip show datasets
pip show langchain
pip show langchain-groq
```

Jika RAGAS belum terinstall, jangan langsung mengubah requirements production.

Buat/ubah dependency evaluation secara terpisah jika memungkinkan.

Gunakan API RAGAS yang sesuai dengan versi yang terinstall.

Jangan menggunakan API RAGAS versi lama jika package yang digunakan adalah versi baru.

---

# 13. METRIC YANG WAJIB

Evaluasi menggunakan empat metric:

1. Faithfulness
2. Answer Relevancy
3. Context Precision
4. Context Recall

Jangan mengganti metric tersebut dengan penilaian manual.

Jangan menggunakan `run_eval.py` sebagai pengganti RAGAS.

Jika `run_eval.py` menggunakan LLM-as-a-Judge custom, pertahankan file tersebut sebagai evaluasi lama tetapi jangan mengklaim hasilnya sebagai hasil RAGAS.

---

# 14. RAGAS DATASET

Dataset harus memiliki:

question

answer

contexts

reference

Contoh:

{
    "question": "Apa yang dimaksud dengan phishing?",
    "answer": "Jawaban aktual dari RAG",
    "contexts": [
        "Context FAISS 1",
        "Context FAISS 2",
        "Context FAISS 3",
        "Context FAISS 4",
        "Context FAISS 5"
    ],
    "reference": "Jawaban ideal berdasarkan knowledge base"
}

---

# 15. EVALUATOR LLM

Gunakan evaluator LLM yang sesuai dengan environment.

Evaluator LLM harus dipisahkan dari LLM RAG jika memungkinkan.

Catat:

- model RAG;
- model evaluator;
- embedding evaluator;
- versi RAGAS.

Jangan hard-code API key.

Gunakan `.env`.

Jangan pernah menampilkan API key di output atau laporan.

---

# 16. HASIL PER PERTANYAAN

Simpan hasil ke:

`backend/evaluation/ragas_results.json`

Format minimal:

[
  {
    "id": 1,
    "question": "...",
    "reference": "...",
    "answer": "...",
    "contexts": [...],
    "faithfulness": 0.0,
    "answer_relevancy": 0.0,
    "context_precision": 0.0,
    "context_recall": 0.0
  }
]

Gunakan nilai asli hasil RAGAS.

Jangan mengubah nilai menjadi nilai buatan.

---

# 17. BUAT CSV

Buat:

`backend/evaluation/ragas_results.csv`

Kolom:

id

question

faithfulness

answer_relevancy

context_precision

context_recall

---

# 18. HITUNG RATA-RATA

Hitung:

Average Faithfulness

Average Answer Relevancy

Average Context Precision

Average Context Recall

Gunakan:

mean dari 20 test case.

Jika ada test case gagal dievaluasi, jangan diam-diam menghapusnya.

Laporkan:

- jumlah berhasil;
- jumlah gagal;
- alasan gagal.

---

# 19. BUAT LAPORAN

Buat:

`backend/evaluation/RAGAS_REPORT.md`

Isi:

# Evaluasi RAG EduPhish Menggunakan RAGAS

## 1. Konfigurasi Sistem

- Embedding:
- Vector Store:
- Retriever:
- Top-K:
- Chunk Size:
- Chunk Overlap:
- RAG LLM:
- Evaluator LLM:
- RAGAS Version:

## 2. Dataset

Jumlah:
20 pertanyaan

## 3. Metric

### Faithfulness
Jelaskan apa yang diukur.

### Answer Relevancy
Jelaskan apa yang diukur.

### Context Precision
Jelaskan apa yang diukur.

### Context Recall
Jelaskan apa yang diukur.

## 4. Hasil

| Metric | Average |
|---|---:|
| Faithfulness | ... |
| Answer Relevancy | ... |
| Context Precision | ... |
| Context Recall | ... |

## 5. Hasil per Pertanyaan

Buat tabel:

| No | Pertanyaan | Faithfulness | Answer Relevancy | Context Precision | Context Recall |
|---:|---|---:|---:|---:|---:|

## 6. Analisis

Identifikasi:

- metric tertinggi;
- metric terendah;
- pertanyaan dengan skor terendah;
- masalah retrieval;
- masalah generation;
- kemungkinan hallucination.

## 7. Analisis Retrieval

Jika Context Precision rendah:

analisis apakah Top-K = 5 menghasilkan terlalu banyak context yang tidak relevan.

Jika Context Recall rendah:

analisis apakah informasi yang dibutuhkan tidak berhasil ditemukan FAISS.

## 8. Analisis Generation

Jika Faithfulness rendah:

periksa apakah LLM memberikan informasi yang tidak didukung context.

Jika Answer Relevancy rendah:

periksa apakah jawaban tidak menjawab pertanyaan.

## 9. Kesimpulan

Berikan kesimpulan berdasarkan data aktual.

Jangan mengatakan sistem "baik" atau "buruk" tanpa memberikan alasan berdasarkan hasil metric.

---

# 20. BUAT ANALISIS ERROR

Buat:

`backend/evaluation/error_analysis.md`

Identifikasi minimal:

### Top 5 test case dengan Faithfulness terendah

Untuk masing-masing:

- question;
- answer;
- contexts;
- score;
- dugaan penyebab.

### Top 5 test case dengan Context Precision terendah

Analisis apakah retrieval mengambil context yang tidak relevan.

### Top 5 test case dengan Context Recall terendah

Analisis apakah knowledge base atau retrieval tidak menemukan informasi yang diperlukan.

---

# 21. SANGAT PENTING: JANGAN MEMPERBAIKI RAG DULU

Tahap pertama hanya:

AUDIT
↓
DATASET
↓
INFERENCE
↓
RAGAS
↓
REPORT

Jangan melakukan optimasi seperti:

- mengganti embedding;
- mengganti chunk size;
- mengganti Top-K;
- mengganti vector database;
- mengubah prompt;
- mengganti model LLM;

sebelum hasil baseline selesai.

---

# 22. SETELAH BASELINE SELESAI

Setelah hasil baseline tersedia, baru berikan rekomendasi.

Misalnya:

Jika Context Precision rendah:

kemungkinan masalah:
- Top-K terlalu besar;
- embedding;
- chunking;
- query formulation.

Jika Context Recall rendah:

kemungkinan:
- knowledge base kurang lengkap;
- chunk terlalu kecil;
- retrieval tidak menemukan chunk yang tepat.

Jika Faithfulness rendah:

kemungkinan:
- prompt terlalu permisif;
- LLM menggunakan pengetahuan di luar context;
- context tidak cukup.

Jika Answer Relevancy rendah:

kemungkinan:
- prompt;
- model;
- query understanding.

Jangan langsung melakukan perubahan.

---

# 23. VALIDASI HASIL

Sebelum menyatakan selesai:

Pastikan:

[ ] Ada 20 pertanyaan.

[ ] Semua reference berasal dari knowledge base.

[ ] Semua answer berasal dari RAG aktual.

[ ] Semua contexts berasal dari FAISS aktual.

[ ] Tidak ada context yang dibuat manual.

[ ] RAGAS benar-benar dijalankan.

[ ] Empat metric tersedia.

[ ] Hasil per pertanyaan tersedia.

[ ] Nilai rata-rata tersedia.

[ ] Tidak ada nilai yang di-hard-code.

[ ] API key tidak ditampilkan.

[ ] Laporan dibuat.

[ ] CSV dibuat.

[ ] JSON dibuat.

---

# 24. OUTPUT AKHIR YANG SAYA INGINKAN

Setelah eksekusi selesai, tampilkan:

## Status

Berhasil / gagal

## Jumlah test case

20

## Rata-rata RAGAS

Faithfulness: ...

Answer Relevancy: ...

Context Precision: ...

Context Recall: ...

## File yang dibuat

- `evaluation/eval_dataset.json`
- `evaluation/ragas_results.json`
- `evaluation/ragas_results.csv`
- `evaluation/RAGAS_REPORT.md`
- `evaluation/error_analysis.md`

## Temuan utama

1. ...
2. ...
3. ...

## Masalah utama

1. ...
2. ...

## Rekomendasi

1. ...
2. ...
3. ...

Jika terdapat error, jangan menyembunyikannya. Tampilkan error sebenarnya dan jelaskan cara memperbaikinya.

JANGAN memberikan nilai evaluasi palsu.

Saya membutuhkan hasil evaluasi aktual dari sistem EduPhish saya.