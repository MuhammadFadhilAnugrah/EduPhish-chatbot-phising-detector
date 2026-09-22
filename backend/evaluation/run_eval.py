"""
run_eval.py — Evaluator RAG Pipeline EduPhish menggunakan Groq LLM (LLM-as-a-Judge)

Mengukur 4 metrik standar RAGAS:
1. Faithfulness      (Kesetiaan jawaban terhadap konteks FAISS)
2. Answer Relevancy  (Relevansi jawaban terhadap pertanyaan/input)
3. Context Precision (Presisi dokumen yang diambil dari FAISS)
4. Context Recall    (Kecukupan konteks FAISS untuk menjawab pertanyaan)
"""

import os
import sys
import json
import re
import logging
from pathlib import Path

# Setup path agar bisa import modul app
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from app.config import settings
from app.services.llm_service import generate_response

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


EVAL_PROMPT_TEMPLATE = """
Anda adalah juri pakar evaluasi RAG (LLM-as-a-Judge) menggunakan framework RAGAS.
Tugas Anda adalah mengevaluasi hasil RAG berdasarkan 4 metrik berikut:

1. **Faithfulness** (0-100): Seberapa setia penjelasan RAG pada konteks FAISS yang diberikan? Kurangi poin jika ada halusinasi / klaim tanpa dasar konteks.
2. **Answer Relevancy** (0-100): Seberapa relevan dan tepat penjelasan RAG terhadap input pengguna?
3. **Context Precision** (0-100): Seberapa presisi teks dalam konteks FAISS yang diambil (apakah konteks yang diambil benar-benar berguna)?
4. **Context Recall** (0-100): Seberapa lengkap konteks FAISS yang diambil mencakup aspek penting dari input pengguna?

**Data yang Dievaluasi:**
- Input Pengguna: "{input_text}"
- Tipe/Mode Input: {mode}
- Penjelasan RAG System: "{rag_explanation}"
- Konteks dari FAISS Vector Store:
{contexts_str}

Berikan output DALAM FORMAT JSON RIGID HANYA seperti ini (tanpa teks ekstra di luar JSON):
{{
    "faithfulness": <skor 0-100>,
    "answer_relevancy": <skor 0-100>,
    "context_precision": <skor 0-100>,
    "context_recall": <skor 0-100>,
    "catatan": "<catatan evaluasi singkat>"
}}
"""


def evaluate_dataset():
    input_file = BASE_DIR / "eval_results.json"
    if not input_file.exists():
        logger.error(f"File {input_file} tidak ditemukan.")
        return

    with open(input_file, "r", encoding="utf-8") as f:
        items = json.load(f)

    logger.info(f"🚀 Memulai Evaluasi RAG untuk {len(items)} test case...")

    results = []

    for idx, item in enumerate(items, start=1):
        test_case = item.get("test_case", {})
        input_text = test_case.get("content", "")
        mode = test_case.get("mode", "general")
        rag_explanation = item.get("rag_explanation", "")
        retrieved_contexts = item.get("retrieved_contexts", [])

        contexts_str = "\n".join([f"[{i+1}] {c[:300]}..." for i, c in enumerate(retrieved_contexts)])

        prompt = EVAL_PROMPT_TEMPLATE.format(
            input_text=input_text,
            mode=mode,
            rag_explanation=rag_explanation,
            contexts_str=contexts_str
        )

        try:
            logger.info(f"⏳ Evaluasi Case #{idx}: '{input_text[:35]}...'")
            eval_raw = generate_response(
                prompt=prompt + "\n\nKembalikan HANYA JSON persis seperti berikut (tanpa blok berpikir atau markdown):\n{\"faithfulness\": 90, \"answer_relevancy\": 95, \"context_precision\": 80, \"context_recall\": 85, \"catatan\": \"singkat\"}",
                system_prompt="Anda adalah parser JSON otomatis. Tugas Anda HANYA mengembalikan objek JSON valid murni tanpa teks lain.",
                model_name="openai/gpt-oss-20b"
            )

            # Strip thinking tags if model outputs them
            eval_clean = re.sub(r'<think>.*?</think>', '', eval_raw, flags=re.DOTALL)

            # Match JSON object containing faithfulness key
            json_match = re.search(r"\{[^{}]*\"faithfulness\"[^{}]*\}", eval_clean, flags=re.DOTALL)
            if not json_match:
                json_match = re.search(r"\{[\s\S]*?\"faithfulness\"[\s\S]*?\}", eval_clean)

            if json_match:
                clean_json_str = json_match.group(0)
            else:
                clean_json_str = eval_clean.strip()

            try:
                eval_scores = json.loads(clean_json_str)
            except Exception as parse_err:
                logger.error(f"RAW RESP: {eval_raw!r}")
                raise parse_err

            result_entry = {
                "id": idx,
                "mode": mode,
                "input": input_text,
                "faithfulness": float(eval_scores.get("faithfulness", 0)),
                "answer_relevancy": float(eval_scores.get("answer_relevancy", 0)),
                "context_precision": float(eval_scores.get("context_precision", 0)),
                "context_recall": float(eval_scores.get("context_recall", 0)),
                "catatan": eval_scores.get("catatan", "")
            }
            results.append(result_entry)
            logger.info(f"Done Case #{idx} -> F:{result_entry['faithfulness']} | R:{result_entry['answer_relevancy']} | P:{result_entry['context_precision']} | Rec:{result_entry['context_recall']}")

        except Exception as e:
            logger.error(f"❌ Error evaluasi case #{idx}: {e}")

    # Output Ringkasan JSON
    output_dir = BASE_DIR / "evaluation"
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "ragas_results.json"

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)

    logger.info(f"\n💾 Hasil evaluasi tersimpan di: {output_file}\n")

    # Cetak Rata-rata Skor
    if results:
        avg_f = sum(r["faithfulness"] for r in results) / len(results)
        avg_r = sum(r["answer_relevancy"] for r in results) / len(results)
        avg_p = sum(r["context_precision"] for r in results) / len(results)
        avg_rec = sum(r["context_recall"] for r in results) / len(results)

        print("\n" + "=" * 60)
        print("TABEL RINGKASAN HASIL EVALUASI RAG (RAGAS METRICS)")
        print("=" * 60)
        print(f"Faithfulness (Kesetiaan Jawaban)   : {avg_f:.2f}%")
        print(f"Answer Relevancy (Relevansi)       : {avg_r:.2f}%")
        print(f"Context Precision (Presisi FAISS)  : {avg_p:.2f}%")
        print(f"Context Recall (Kecukupan Konteks) : {avg_rec:.2f}%")
        print("=" * 60)


if __name__ == "__main__":
    evaluate_dataset()
