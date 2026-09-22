"""
rag_pipeline.py — Orkestrasi Pipeline RAG Online (Optimasi Token)

File ini adalah jantung dari sistem EduPhish. Terdapat dua fungsi utama:
- analyze(): Deteksi phishing terstruktur menggunakan model besar (70B)
- chat(): Tanya jawab edukatif menggunakan model ringan (8B) dengan windowed memory

Fitur Optimasi Token:
    - Model Routing: analyze → llama-3.3-70b, chat → llama-3.1-8b
    - Windowed Memory: Hanya 4 pesan riwayat terakhir yang dikirim ke LLM
    - TOP_K: Dikembalikan ke default (5) untuk kedua endpoint
"""

import logging
import asyncio
from app.config import settings
from app.models.schemas import AnalyzeResponse, ChatMessage, ChatResponse
from app.core.input_parser import parse_input
from app.core.prompt_templates import (
    SYSTEM_PROMPT_CHAT,
    build_chat_prompt
)
from app.services.embedding_service import get_embedding_model
from app.services.vector_store_service import search_similar_documents
from app.services.llm_service import (
    get_llm,
    generate_grok_explanation,
    generate_local_qwen_explanation,
    RateLimitError,
    RATE_LIMIT_MESSAGE
)
from app.services.ml_service import predict_phishing_ml
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

logger = logging.getLogger(__name__)

# Jumlah maksimum pesan riwayat yang dikirim ke LLM (hemat token)
MAX_CHAT_HISTORY = 4  # 2 user + 2 assistant


async def analyze(mode: str, content: str) -> AnalyzeResponse:
    """
    Fungsi utama untuk deteksi phishing menggunakan model ML lokal (Naive Bayes).
    Penjelasan edukatif dihasilkan secara paralel dari 2 sumber:
    1. API Grok (Cloud AI)
    2. Model Lokal Qwen 1.8b (Local AI via Ollama)

    Args:
        mode: Tipe input - "email", "sms", atau "url"
        content: Teks input dari pengguna

    Returns:
        AnalyzeResponse: Hasil analisis lengkap dengan klasifikasi ML & penjelasan dual-source
    """
    # --- Step 1: Parsing & Normalisasi Input ---
    logger.info("🔄 Step 1: Parsing input...")
    parsed_input = parse_input(mode, content)

    # --- Step 2: Prediksi menggunakan Model ML Lokal (Naive Bayes) ---
    logger.info("🤖 Step 2: Memproses menggunakan model ML Lokal (Naive Bayes)...")
    ml_label, ml_confidence = predict_phishing_ml(parsed_input)

    # Mapping label ML ke literal "aman" | "mencurigakan" | "phishing"
    classification_map = {
        "Normal": "aman",
        "Promosi": "mencurigakan",
        "Fraud atau Penipuan": "phishing"
    }
    # Fallback ke mencurigakan jika label tidak dikenali
    classification = classification_map.get(ml_label, "mencurigakan")

    # --- Step 3: Generasi Penjelasan Edukatif Murni dari 2 Sumber (Paralel: Grok API & Qwen) ---
    logger.info("🧠 Step 3: Memanggil penjelasan murni dari API Grok dan Local Qwen secara paralel (Tanpa FAISS)...")
    explanation_grok, explanation_local = await asyncio.gather(
        generate_grok_explanation(mode, content, ml_label),
        generate_local_qwen_explanation(mode, content, ml_label)
    )

    # Indikator bawaan jika terdeteksi phishing
    indicators = []
    if classification == "phishing":
        indicators.append("Pola teks terdeteksi sebagai penipuan (ML Naive Bayes)")
    elif classification == "mencurigakan":
        indicators.append("Pola teks menyerupai promosi spam/mencurigakan (ML Naive Bayes)")

    # --- Step 5: Konstruksi Response Akhir ---
    result = AnalyzeResponse(
        classification=classification,
        explanation=explanation_grok,
        explanation_grok=explanation_grok,
        explanation_local=explanation_local,
        indicators=indicators,
        confidence_score=ml_confidence / 100.0,
        retrieved_contexts=[],
        ml_prediction=ml_label,
        ml_confidence=ml_confidence
    )

    return result


def _trim_chat_history(messages: list[ChatMessage], max_messages: int = MAX_CHAT_HISTORY) -> list[ChatMessage]:
    """
    Memangkas riwayat pesan chat agar hanya menyimpan N pesan terakhir (Windowed Memory).
    Pesan terakhir dari user SELALU disertakan.

    Args:
        messages: Seluruh riwayat pesan dari frontend
        max_messages: Jumlah maksimum pesan riwayat yang dikirim (default: 4)

    Returns:
        list[ChatMessage]: Pesan yang sudah dipangkas
    """
    if len(messages) <= max_messages:
        return messages

    # Selalu pertahankan pesan terakhir + (max_messages - 1) pesan sebelumnya
    trimmed = messages[-(max_messages):]
    logger.info(
        f"✂️ Riwayat chat dipangkas: {len(messages)} → {len(trimmed)} pesan "
        f"(hemat ~{len(messages) - len(trimmed)} pesan token)"
    )
    return trimmed


async def chat(messages: list[ChatMessage]) -> ChatResponse:
    """
    Menangani percakapan tanya jawab lanjutan RAG seputar keamanan siber.
    Menggunakan model ringan (GROQ_MODEL_CHAT = llama-3.1-8b-instant)
    dengan windowed memory untuk menghemat konsumsi token.

    Args:
        messages: Daftar pesan riwayat percakapan

    Returns:
        ChatResponse: Jawaban dari LLM beserta konteks referensi FAISS
    """
    try:
        # 1. Ambil pesan terakhir dari user sebagai query pencarian FAISS
        user_messages = [msg for msg in messages if msg.role == "user"]
        if not user_messages:
            raise ValueError("Tidak ada pesan dari user dalam riwayat.")
        
        last_query = user_messages[-1].content
        logger.info(f"💬 Step 1: Mengambil konteks untuk query chat: '{last_query[:40]}...'")

        # 2. Cari dokumen relevan di FAISS (Top-K = 5, default)
        retrieved_docs = search_similar_documents(last_query)
        contexts = [doc.page_content for doc in retrieved_docs]
        logger.info(f"📄 Ditemukan {len(contexts)} dokumen relevan untuk chat")

        # 3. Bangun riwayat percakapan untuk konteks follow-up
        trimmed_messages = _trim_chat_history(messages)

        # Pisahkan riwayat (semua pesan kecuali pesan user terakhir)
        chat_history_for_prompt = []
        trimmed_user_msgs = [msg for msg in trimmed_messages if msg.role == "user"]
        total_trimmed_user = len(trimmed_user_msgs)
        user_count = 0

        for msg in trimmed_messages:
            if msg.role == "user":
                user_count += 1
                if user_count == total_trimmed_user:
                    # Pesan user terakhir akan menjadi query utama, bukan bagian history
                    continue
            chat_history_for_prompt.append({"role": msg.role, "content": msg.content})

        # 4. Rakit prompt user akhir dengan konteks RAG + riwayat percakapan
        system_instruction = SYSTEM_PROMPT_CHAT
        user_prompt = build_chat_prompt(
            query=last_query,
            contexts=contexts,
            chat_history=chat_history_for_prompt
        )

        # 5. Susun pesan LLM: System + riwayat percakapan + prompt RAG terakhir
        llm_messages = [SystemMessage(content=system_instruction)]

        user_count = 0
        for msg in trimmed_messages:
            if msg.role == "user":
                user_count += 1
                if user_count == total_trimmed_user:
                    continue
                llm_messages.append(HumanMessage(content=msg.content))
            elif msg.role == "assistant":
                llm_messages.append(AIMessage(content=msg.content))

        # Tambahkan pesan user terakhir yang sudah dilengkapi konteks RAG
        llm_messages.append(HumanMessage(content=user_prompt))

        # 6. Panggil Groq LLM menggunakan model ringan (8B)
        logger.info(f"📤 Mengirim pesan chat ke Groq API [{settings.GROQ_MODEL_CHAT}]...")
        llm = get_llm(model_name=settings.GROQ_MODEL_CHAT)

        try:
            response = llm.invoke(llm_messages)
            logger.info("📥 Respons chat diterima dari Groq API")
            response_content = response.content
        except Exception as e:
            if "429" in str(e) or "rate_limit" in str(e).lower() or "Too Many Requests" in str(e):
                logger.warning(f"⚠️ Rate limit tercapai pada chat: {str(e)[:100]}")
                raise RateLimitError()
            raise e

        return ChatResponse(
            content=response_content,
            retrieved_contexts=contexts
        )
    except RateLimitError:
        # Biarkan RateLimitError naik ke routes.py untuk ditangani sebagai HTTP 429
        raise
    except Exception as e:
        logger.error(f"❌ Error saat pemrosesan chat: {str(e)}")
        raise e

