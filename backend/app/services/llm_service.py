"""
llm_service.py — Service Koneksi ke Groq API via LangChain (Model Routing)

Menginisialisasi koneksi ke Groq API menggunakan LangChain (ChatGroq),
mengirim prompt final, dan mengembalikan teks respons dari LLM.

Fitur Model Routing:
    - GROQ_MODEL_ANALYZE (llama-3.3-70b-versatile): Untuk analisis phishing terstruktur
    - GROQ_MODEL_CHAT (llama-3.1-8b-instant): Untuk chatbot Q&A (hemat token)

Fitur Error Handling:
    - Menangkap error 429 (Rate Limit Exceeded) dan melempar RateLimitError
"""

import logging
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from app.config import settings
from app.core.prompt_templates import SYSTEM_PROMPT_ANALYZE

logger = logging.getLogger(__name__)

# Cache instance LLM per model name agar tidak membuat koneksi berulang
_llm_cache: dict[str, ChatGroq] = {}

# Pesan error ramah untuk ditampilkan ke pengguna saat rate limit tercapai
RATE_LIMIT_MESSAGE = (
    "Maaf, sistem AI sedang mencapai batas limit penggunaan (Too Many Requests). "
    "Mohon tunggu beberapa saat atau hubungi admin."
)


class RateLimitError(Exception):
    """Custom exception untuk error 429 Rate Limit dari Groq API."""
    def __init__(self, message: str = RATE_LIMIT_MESSAGE):
        self.message = message
        super().__init__(self.message)


def _is_rate_limit_error(error: Exception) -> bool:
    """Mendeteksi apakah exception merupakan error 429 Rate Limit."""
    error_str = str(error)
    return (
        "429" in error_str
        or "rate_limit" in error_str.lower()
        or "Too Many Requests" in error_str
    )


def get_llm(model_name: str = None) -> ChatGroq:
    """
    Inisialisasi koneksi ke Groq API berdasarkan nama model.
    Instance di-cache per model untuk menghindari pembuatan ulang.

    Args:
        model_name: Nama model Groq yang digunakan.
                    Default: settings.GROQ_MODEL_ANALYZE

    Returns:
        ChatGroq: Instance LLM siap digunakan
    """
    if model_name is None:
        model_name = settings.GROQ_MODEL_ANALYZE

    if model_name not in _llm_cache:
        logger.info(f"🤖 Menginisialisasi Groq LLM: {model_name}")
        _llm_cache[model_name] = ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model_name=model_name,
            temperature=settings.GROQ_TEMPERATURE,
            max_tokens=settings.GROQ_MAX_TOKENS,
        )
        logger.info(f"✅ Groq LLM [{model_name}] berhasil diinisialisasi!")

    return _llm_cache[model_name]


def generate_response(prompt: str, system_prompt: str = None, model_name: str = None) -> str:
    """
    Mengirim prompt ke Groq API dan mengembalikan respons teks.

    Args:
        prompt: Prompt final yang sudah dirakit (termasuk konteks FAISS + input user)
        system_prompt: Instruksi sistem/persona LLM (opsional)
        model_name: Nama model Groq (opsional, default: GROQ_MODEL_ANALYZE)

    Returns:
        str: Teks respons edukatif dari LLM

    Raises:
        RateLimitError: Jika terjadi error 429 rate limit
    """
    llm = get_llm(model_name)

    if system_prompt is None:
        system_prompt = SYSTEM_PROMPT_ANALYZE

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=prompt),
    ]

    try:
        logger.info(f"📤 Mengirim prompt ke Groq API [{model_name or 'default'}]...")
        response = llm.invoke(messages)
        logger.info("📥 Respons diterima dari Groq API")
        return response.content
    except Exception as e:
        if _is_rate_limit_error(e):
            logger.warning(f"⚠️ Rate limit tercapai pada model {model_name}: {str(e)[:100]}")
            raise RateLimitError()
        logger.error(f"❌ Error saat memanggil Groq API: {str(e)}")
        raise e


def generate_structured_analysis(prompt: str, system_prompt: str = None, model_name: str = None):
    """
    Mengirim prompt ke Groq API dan mengembalikan output terstruktur
    sesuai dengan skema LLMAnalysisResult menggunakan capability native tool-calling.

    Args:
        prompt: Prompt final (termasuk konteks FAISS + input user)
        system_prompt: Instruksi sistem/persona LLM (opsional)
        model_name: Nama model Groq (opsional, default: GROQ_MODEL_ANALYZE)

    Returns:
        LLMAnalysisResult: Objek terstruktur berisi hasil analisis

    Raises:
        RateLimitError: Jika terjadi error 429 rate limit
    """
    from app.models.schemas import LLMAnalysisResult

    llm = get_llm(model_name)
    structured_llm = llm.with_structured_output(LLMAnalysisResult)

    if system_prompt is None:
        system_prompt = SYSTEM_PROMPT_ANALYZE

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=prompt),
    ]

    try:
        logger.info(f"📤 Mengirim prompt analisis terstruktur ke Groq API [{model_name or 'default'}]...")
        result = structured_llm.invoke(messages)
        logger.info("📥 Analisis terstruktur diterima dari Groq API")
        return result
    except Exception as e:
        if _is_rate_limit_error(e):
            logger.warning(f"⚠️ Rate limit tercapai pada model {model_name}: {str(e)[:100]}")
            raise RateLimitError()
        logger.error(f"❌ Error saat memanggil Groq API: {str(e)}")
        raise e


async def generate_grok_explanation(mode: str, content: str, ml_label: str, contexts: list[str] = None) -> str:
    """
    Mengirim prompt ke API Grok untuk mendapatkan penjelasan edukatif murni secara mandiri
    mengapa pesan ini terindikasi sesuai label Naive Bayes (Normal/Promosi/Fraud).
    """
    prompt = (
        f"### ANALISIS MACHINE LEARNING ###\n"
        f"Model Naive Bayes Lokal mengklasifikasikan pesan ({mode.upper()}) berikut sebagai: **{ml_label}**\n\n"
        f"### TEKS INPUT PENGGUNA ###\n\"\"\"{content}\"\"\"\n\n"
        f"### INSTRUKSI ###\n"
        f"Sebagai Pakar Keamanan Siber Indonesia, gunakan kecerdasan analisis Anda secara langsung untuk memberikan penjelasan EDUKATIF yang jelas dan mudah dipahami mengapa pesan di atas diklasifikasikan sebagai **{ml_label}**.\n"
        f"Sebutkan indikator ancaman/kejanggalan utama yang ada pada teks (jika ada) dan berikan saran tips tindakan keamanan yang berguna untuk pengguna. Gunakan format Markdown."
    )
    
    try:
        explanation = generate_response(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPT_ANALYZE,
            model_name=settings.GROQ_MODEL_ANALYZE
        )
        return explanation
    except RateLimitError:
        return "⚠️ **(API Grok Rate Limit)**: Limit penggunaan API Grok tercapai. Silakan coba beberapa saat lagi."
    except Exception as e:
        logger.error(f"❌ Gagal memanggil Grok API: {e}")
        return f"Terjadi kesalahan saat memproses penjelasan dari API Grok: {str(e)}"


async def generate_local_qwen_explanation(mode: str, content: str, ml_label: str, contexts: list[str] = None) -> str:
    """
    Mengirim prompt ke Model Lokal Qwen (via Ollama API http://localhost:11434/api/generate)
    untuk mendapatkan penjelasan edukatif murni secara mandiri versi model lokal.
    """
    prompt = (
        f"### KLASIFIKASI ML ###\n"
        f"Hasil model Naive Bayes: **{ml_label}**\n\n"
        f"### PESAN PENGGUNA ({mode.upper()}) ###\n\"\"\"{content}\"\"\"\n\n"
        f"### TUGAS ###\n"
        f"Analisis teks pesan di atas secara langsung. Jelaskan secara singkat dan edukatif dalam Bahasa Indonesia mengapa pesan di atas dikategori sebagai **{ml_label}**, sebutkan ciri kejanggalannya jika ada, serta berikan himbauan tindakan keamanan bagi pengguna."
    )

    url = f"{settings.LOCAL_LLM_URL}/api/generate"
    payload = {
        "model": settings.LOCAL_LLM_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.3
        }
    }

    try:
        import httpx
        async with httpx.AsyncClient(timeout=25.0) as client:
            resp = await client.post(url, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                return data.get("response", "").strip()
            elif resp.status_code == 404:
                return (
                    f"⚠️ **Model Lokal ({settings.LOCAL_LLM_MODEL}) Belum Selesai Diunduh**\n\n"
                    f"Proses download model `{settings.LOCAL_LLM_MODEL}` di Ollama masih berjalan / belum selesai.\n"
                    f"Mohon tunggu 1-2 menit hingga proses pengunduhan selesai."
                )
            else:
                return f"⚠️ **Model Lokal Error**: Ollama merespons status code {resp.status_code}."
    except Exception as e:
        logger.warning(f"⚠️ Model lokal Qwen ({settings.LOCAL_LLM_MODEL}) di {url} tidak dapat dihubungi: {e}")
        return (
            "⚠️ **Model Lokal (Qwen 1.8b) Tidak Aktif**\n\n"
            "Model AI lokal belum dapat dihubungi di komputer Anda.\n\n"
            "**Petunjuk Mengaktifkan:**\n"
            "1. Pastikan aplikasi **Ollama** sudah terpasang.\n"
            "2. Jalankan perintah berikut di Command Prompt / Terminal:\n"
            "   ```bash\n"
            "   ollama run qwen:1.8b\n"
            "   ```"
        )

