import asyncio
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

# Path setup: script is in backend/evaluation/
BACKEND_DIR = Path(__file__).resolve().parents[1]  # backend/
sys.path.insert(0, str(BACKEND_DIR))

# CRITICAL: change cwd to backend/ so relative paths like
# "./vector_store" and "./data" resolve correctly (same as uvicorn)
os.chdir(BACKEND_DIR)


EVAL_DIR          = BACKEND_DIR / "evaluation"
EVAL_DATASET_PATH = EVAL_DIR / "eval_dataset_5.json"
RESULT_JSON_PATH  = EVAL_DIR / "ragas_results_5.json"
RESULT_CSV_PATH   = EVAL_DIR / "ragas_results_5.csv"
REPORT_MD_PATH    = EVAL_DIR / "RAGAS_REPORT_5.md"
ERROR_ANALYSIS_PATH = EVAL_DIR / "error_analysis.md"

QUERY_DELAY_SECONDS = 3


# ==============================================================================
# PART 1: Get answers from production RAG pipeline
# ==============================================================================

async def get_rag_response(question: str) -> dict:
    """Call production chat() pipeline, return answer + retrieved contexts."""
    from app.core.rag_pipeline import chat
    from app.models.schemas import ChatMessage

    msg = ChatMessage(role="user", content=question, mode=None)
    response = await chat([msg])
    return {"answer": response.content, "contexts": response.retrieved_contexts}


# ==============================================================================
# PART 2: Compute metrics
# ==============================================================================

def compute_context_relevancy(question: str, contexts: list) -> float:
    """Keyword-overlap heuristic: proportion of question keywords found in contexts."""
    if not contexts:
        return 0.0
    stopwords = {
        "apa", "yang", "dan", "di", "ke", "dari", "ini", "itu", "adalah",
        "untuk", "dengan", "dalam", "pada", "cara", "bagaimana", "saja",
        "harus", "diambil", "ketika", "menerima", "antara", "perbedaan",
        "a", "an", "the", "of", "in", "to", "and", "or", "is", "are",
    }
    words = set(
        w.lower() for w in question.split()
        if w.lower() not in stopwords and len(w) > 2
    )
    if not words:
        return 0.0
    ctx_text = " ".join(contexts).lower()
    matched = sum(1 for w in words if w in ctx_text)
    return round(matched / len(words), 4)


def score_via_llm(question: str, answer: str, contexts: list) -> dict:
    """Ask Groq to rate faithfulness + answer_relevancy as JSON."""
    from app.services.llm_service import get_llm
    from app.config import settings
    from langchain_core.messages import SystemMessage, HumanMessage

    ctx_block = "\n".join(
        f"[{i+1}]: {c[:400]}" for i, c in enumerate(contexts)
    ) if contexts else "(tidak ada konteks)"

    prompt = (
        "Anda adalah evaluator sistem RAG. Nilai dua metrik (skala 0.0-1.0):\n"
        "1. faithfulness: apakah jawaban hanya menggunakan fakta dari konteks?\n"
        "2. answer_relevancy: apakah jawaban menjawab pertanyaan dengan tepat?\n\n"
        f"Pertanyaan: {question}\n\n"
        f"Jawaban:\n{answer[:600]}\n\n"
        f"Konteks:\n{ctx_block}\n\n"
        "Balas HANYA format JSON ini (tanpa penjelasan):\n"
        '{"faithfulness": 0.0, "answer_relevancy": 0.0}'
    )
    try:
        llm = get_llm(model_name=settings.GROQ_MODEL_CHAT)
        resp = llm.invoke([
            SystemMessage(content="Evaluator RAG yang objektif dan ketat."),
            HumanMessage(content=prompt),
        ])
        match = re.search(r"\{[^{}]+\}", resp.content)
        if match:
            d = json.loads(match.group())
            return {
                "faithfulness": round(float(d.get("faithfulness", 0.5)), 4),
                "answer_relevancy": round(float(d.get("answer_relevancy", 0.5)), 4),
            }
        print(f"  WARNING: LLM did not return valid JSON: {resp.content[:100]}")
    except Exception as e:
        print(f"  ERROR in LLM scoring: {e}")
    return {"faithfulness": 0.0, "answer_relevancy": 0.0}


# ==============================================================================
# PART 3: Main evaluation loop
# ==============================================================================

async def run_evaluation():
    print("=" * 60)
    print("EduPhish RAG Evaluation (RAGAS-style Metrics)")
    print("=" * 60)

    with open(EVAL_DATASET_PATH, "r", encoding="utf-8") as f:
        items = json.load(f)
    print(f"Loaded {len(items)} evaluation questions\n")

    results, errors = [], []

    for idx, item in enumerate(items):
        q = item["question"]
        ref = item.get("reference", "")
        print(f"[{idx+1}/{len(items)}] {q[:65]}...")

        try:
            print("  Querying RAG pipeline...")
            r = await get_rag_response(q)
            answer = r["answer"]
            contexts = r["contexts"]
            print(f"  Answer  : {answer[:70]}...")
            print(f"  Contexts: {len(contexts)} retrieved")

            time.sleep(QUERY_DELAY_SECONDS)

            print("  Computing metrics...")
            cr = compute_context_relevancy(q, contexts)
            time.sleep(1)
            lm = score_via_llm(q, answer, contexts)

            row = {
                "id": idx + 1,
                "question": q,
                "answer": answer,
                "reference": ref,
                "contexts": contexts,
                "context_relevancy": cr,
                "faithfulness": lm["faithfulness"],
                "answer_relevancy": lm["answer_relevancy"],
            }
            results.append(row)
            print(f"  context_relevancy={cr:.2f} | faithfulness={lm['faithfulness']:.2f} | answer_relevancy={lm['answer_relevancy']:.2f}")

        except Exception as e:
            print(f"  ERROR: {e}")
            errors.append({"index": idx + 1, "question": q, "error": str(e)})
            results.append({
                "id": idx + 1, "question": q, "answer": "ERROR",
                "reference": ref, "contexts": [],
                "context_relevancy": 0.0, "faithfulness": 0.0, "answer_relevancy": 0.0,
            })

        if idx < len(items) - 1:
            print(f"  Waiting {QUERY_DELAY_SECONDS}s before next query...\n")
            time.sleep(QUERY_DELAY_SECONDS)

    # ── Save results ─────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("Saving results...")

    with open(RESULT_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"  JSON  : {RESULT_JSON_PATH}")

    df_rows = [{k: v for k, v in r.items() if k != "contexts"} for r in results]
    df = pd.DataFrame(df_rows)
    df.to_csv(RESULT_CSV_PATH, index=False)
    print(f"  CSV   : {RESULT_CSV_PATH}")

    ac = df["context_relevancy"].mean()
    af = df["faithfulness"].mean()
    ar = df["answer_relevancy"].mean()
    ao = (ac + af + ar) / 3

    try:
        from app.config import settings
        model_name = settings.GROQ_MODEL_CHAT
    except Exception:
        model_name = "unknown"

    md_lines = [
        "# RAGAS Evaluation Report - EduPhish RAG Pipeline",
        f"> Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Model: {model_name}",
        "",
        "## Aggregated Scores",
        "| Metric | Score | Description |",
        "|--------|-------|-------------|" ,
        f"| Context Relevancy | {ac:.4f} | Keyword overlap between question and contexts |",
        f"| Faithfulness      | {af:.4f} | Answer grounded in retrieved contexts (LLM-judged) |",
        f"| Answer Relevancy  | {ar:.4f} | Answer relevance to question (LLM-judged) |",
        f"| **Overall**       | **{ao:.4f}** | Mean of all three metrics |",
        "",
        "## Per-Sample Results",
        df.to_markdown(index=False),
        "",
        "## Detail Per Question",
    ]
    for r in results:
        md_lines += [
            f"### Q{r['id']}: {r['question']}",
            f"**Answer:** {r['answer'][:400]}",
            f"**Metrics:** CR={r['context_relevancy']:.4f} | F={r['faithfulness']:.4f} | AR={r['answer_relevancy']:.4f}",
            "",
        ]

    with open(REPORT_MD_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))
    print(f"  Report: {REPORT_MD_PATH}")

    err_txt = "# Error Analysis\n\nNo errors. All 5 queries completed successfully.\n"
    if errors:
        err_txt = "# Error Analysis\n\n" + "\n".join(
            f"- Q{e['index']}: {e['question']}\n  Error: {e['error']}" for e in errors
        )
    with open(ERROR_ANALYSIS_PATH, "w", encoding="utf-8") as f:
        f.write(err_txt)
    print(f"  Errors: {ERROR_ANALYSIS_PATH}")

    print("\n" + "=" * 60)
    print("EVALUATION COMPLETE!")
    print(f"  Context Relevancy : {ac:.4f}")
    print(f"  Faithfulness      : {af:.4f}")
    print(f"  Answer Relevancy  : {ar:.4f}")
    print(f"  Overall           : {ao:.4f}")
    if errors:
        print(f"  Errors            : {len(errors)}/{len(items)}")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_evaluation())

