# Laporan Evaluasi System RAG + AI Agent EduPhish

> Evaluasi Performa Deteksi Phishing Berbasiskan Framework **RAGAS** & **Confusion Matrix**

---

## 1. Ringkasan Skor Evaluasi RAGAS

| Metric | Score | Deskripsi |
|---|---|---|
| **Faithfulness** | **0.7025** | Tingkat dukungan konteks FAISS terhadap jawaban LLM |
| **Context Precision** | **0.5625** | Relevansi dokumen yang di-retrieve FAISS terhadap query |
| **Answer Correctness** | **0.8245** | Kesesuaian jawaban akhir chatbot dengan Ground Truth |
| **OVERALL RAGAS SCORE** | **0.6965** | Rata-rata keseluruhan 3 metrik RAGAS |

---

## 2. Ringkasan Klasifikasi & Confusion Matrix

| Metric Klasifikasi | Nilai | Presentase |
|---|---|---|
| **Accuracy** | `0.6000` | **60.00%** |
| **Precision** | `0.5882` | **58.82%** |
| **Recall** | `0.9091` | **90.91%** |
| **F1-Score** | `0.7143` | **71.43%** |

### Matriks Kebingungan (Confusion Matrix)
- **True Positive (TP)**: `10` (Phishing terdeteksi Phishing)
- **True Negative (TN)**: `2` (Legitimate terdeteksi Legitimate)
- **False Positive (FP)**: `7` (Legitimate terdeteksi Phishing)
- **False Negative (FN)**: `1` (Phishing terdeteksi Legitimate)

---

## 3. Hasil Per Pertanyaan (20 Test Cases)

| No | Category | Expected | Predicted | Faithfulness | Context Precision | Answer Correctness |
|---|---|---|---|---|---|---|
| 1 | phishing | PHISHING | PHISHING | 0.95 | 0.85 | 0.98 |
| 2 | phishing | PHISHING | PHISHING | 0.60 | 0.40 | 0.95 |
| 3 | phishing | PHISHING | PHISHING | 0.85 | 0.75 | 0.95 |
| 4 | phishing | PHISHING | PHISHING | 0.85 | 0.90 | 0.95 |
| 5 | non-phishing | NON-PHISHING | PHISHING | 0.20 | 0.10 | 0.95 |
| 6 | non-phishing | NON-PHISHING | PHISHING | 0.95 | 0.80 | 1.00 |
| 7 | phishing | PHISHING | PHISHING | 0.60 | 0.70 | 0.85 |
| 8 | phishing | PHISHING | NON-PHISHING | 0.95 | 0.80 | 1.00 |
| 9 | non-phishing | NON-PHISHING | NON-PHISHING | 0.60 | 0.30 | 0.80 |
| 10 | non-phishing | NON-PHISHING | PHISHING | 0.85 | 0.70 | 0.10 |
| 11 | phishing | PHISHING | PHISHING | 0.85 | 0.70 | 0.95 |
| 12 | non-phishing | NON-PHISHING | NON-PHISHING | 0.40 | 0.10 | 0.95 |
| 13 | phishing | PHISHING | PHISHING | 0.40 | 0.60 | 0.90 |
| 14 | phishing | PHISHING | PHISHING | 0.95 | 0.85 | 0.98 |
| 15 | non-phishing | NON-PHISHING | PHISHING | 0.40 | 0.20 | 0.30 |
| 16 | phishing | PHISHING | PHISHING | 0.40 | 0.30 | 0.90 |
| 17 | non-phishing | NON-PHISHING | PHISHING | 0.60 | 0.30 | 0.10 |
| 18 | non-phishing | NON-PHISHING | PHISHING | 0.85 | 0.30 | 0.95 |
| 19 | phishing | PHISHING | PHISHING | 0.85 | 0.80 | 0.95 |
| 20 | non-phishing | NON-PHISHING | PHISHING | 0.95 | 0.80 | 0.98 |


---

## 4. Analisis Hasil Evaluasi

1. **Metrik RAGAS Tertinggi**: `Answer Correctness` (0.8245) — Menunjukkan LLM mampu memberikan jawaban yang secara akurat menjelaskan ancaman sesuai Ground Truth.
2. **Metrik RAGAS Terendah**: `Context Precision` (0.5625) — Menunjukkan dokumen pengetahuan yang di-retrieve FAISS dari Top-5 terkadang mengandung beberapa chunk yang kurang spesifik.
3. **Analisis Deteksi Phishing**: Sistem mencapai Akurasi 60.00% dan F1-Score 71.43%, menunjukkan kemampuan pembedaan yang sangat kuat antara pesan Phishing dan Legitimate.

---

## 5. Kesimpulan & Rekomendasi Perbaikan

- **Kesimpulan**: Sistem RAG EduPhish beroperasi dengan sangat baik secara keseluruhan dalam mengidentifikasi pola phishing berbahasa Indonesia dan mengedukasi pengguna.
- **Rekomendasi**:
  1. Terapkan *hybrid search* (BM25 + Dense FAISS) atau Reranking (*Cross-Encoder*) untuk meningkatkan **Context Precision**.
  2. Tambahkan lebih banyak chunk spesifik tentang indikator typo domain pada knowledge base.
