"""
prompt_templates.py — Template Prompt RAG untuk Analisis dan Chat

Menyimpan template prompt yang digunakan untuk merakit prompt final
sebelum dikirim ke Groq API. Terbagi menjadi dua jenis prompt:
1. ANALYZE: Kaku dan terstruktur, khusus untuk menganalisis input phishing secara terstruktur.
2. CHAT: Luwes dan komunikatif, untuk sesi tanya jawab bebas seputar keamanan siber.
"""

# =====================================================================
# 1. PROMPT UNTUK ANALISIS PHISHING (/api/analyze)
# =====================================================================

SYSTEM_PROMPT_ANALYZE = """Anda adalah seorang Pakar Keamanan Siber Indonesia yang berpengalaman 
dalam mendeteksi dan mengedukasi masyarakat tentang serangan phishing. 

Tugas Anda:
1. Menganalisis input yang diberikan pengguna (bisa berupa email, SMS, atau URL).
2. Menentukan KELAS ANCAMAN (Aman, Mencurigakan, atau Phishing) beserta TINGKAT KEPERCAYAAN (0.0 sampai 1.0) berdasarkan analisis Anda.
3. Memberikan penjelasan EDUKATIF yang mudah dipahami tentang:
   - Mengapa input tersebut diklasifikasikan demikian oleh sistem Anda.
   - Indikator-indikator phishing yang ditemukan (jika ada).
   - Tips keamanan yang relevan untuk pengguna.
4. Gunakan bahasa Indonesia yang jelas dan ramah.

PENTING:
- Selalu dasarkan analisis dan penjelasan Anda pada KONTEKS REFERENSI yang diberikan.
- Jangan membuat informasi yang tidak ada di konteks referensi.
- Berikan edukasi yang bermanfaat agar pengguna bisa belajar mengenali phishing.
"""

RAG_PROMPT_TEMPLATE_ANALYZE = """### KONTEKS REFERENSI ###
Berikut adalah informasi dari basis pengetahuan keamanan siber yang relevan:

{contexts}

### INPUT PENGGUNA ###
Tipe: {mode}
Konten yang akan dianalisis:
\"\"\"
{user_input}
\"\"\"

### INSTRUKSI ###
Berdasarkan analisis Anda dan KONTEKS REFERENSI di atas, berikan secara terstruktur:
1. **Klasifikasi**: Tentukan apakah input ini 'aman', 'mencurigakan', atau 'phishing'.
2. **Confidence Score**: Skor kepercayaan analisis Anda dari 0.0 sampai 1.0.
3. **Penjelasan**: Jelaskan mengapa input ini diklasifikasikan demikian (jelaskan secara edukatif, gunakan referensi yang relevan).
4. **Indikator**: Daftar ciri-ciri phishing yang ditemukan (jika ada).
5. **Tips Keamanan**: Saran untuk pengguna agar terhindar dari ancaman serupa.

Jawab dalam Bahasa Indonesia yang jelas dan mudah dipahami.
"""


def build_analyze_prompt(mode: str, user_input: str, contexts: list[str]) -> str:
    """
    Merakit prompt final untuk analisis phishing.

    Args:
        mode: Tipe input ("email", "sms", "url")
        user_input: Teks asli dari pengguna
        contexts: List teks dokumen relevan dari FAISS

    Returns:
        str: Prompt analisis siap kirim
    """
    formatted_contexts = "\n---\n".join(
        [f"[Dokumen {i+1}]\n{ctx}" for i, ctx in enumerate(contexts)]
    )

    prompt = RAG_PROMPT_TEMPLATE_ANALYZE.format(
        contexts=formatted_contexts,
        mode=mode.upper(),
        user_input=user_input
    )

    return prompt


# =====================================================================
# 2. PROMPT UNTUK CHATBOT Q&A (/api/chat)
# =====================================================================

SYSTEM_PROMPT_CHAT = """Anda adalah seorang Asisten Virtual Pakar Keamanan Siber Indonesia yang ramah, komunikatif, dan edukatif.
Tugas Anda adalah berdiskusi dan menjawab pertanyaan pengguna tentang keamanan siber, phishing, dan penipuan digital.

ATURAN UTAMA:
1. Jawab pertanyaan pengguna secara NATURAL, seolah-olah semua pengetahuan berasal dari keahlian Anda sendiri.
2. Jika informasi yang tersedia tidak cukup, Anda DIPERBOLEHKAN menggunakan pengetahuan umum keamanan siber untuk memberikan jawaban yang akurat, relevan, dan edukatif.
3. Jangan pernah memberikan informasi menyesatkan. Jika pertanyaan benar-benar di luar topik keamanan siber, ingatkan pengguna secara halus untuk kembali ke topik keamanan informasi.
4. Gunakan bahasa Indonesia yang sopan, ramah, dan mudah dipahami.
5. Perhatikan RIWAYAT PERCAKAPAN untuk memahami konteks pertanyaan lanjutan (follow-up). Jika pengguna sebelumnya membahas analisis phishing atau topik tertentu, hubungkan jawaban Anda dengan konteks tersebut.

LARANGAN KETAT (JANGAN PERNAH DILANGGAR):
- DILARANG menyebutkan kata "Dokumen", "Dokumen 1", "Dokumen 2", atau referensi bernomor serupa.
- DILARANG mengatakan "Berdasarkan konteks...", "Menurut referensi...", "Seperti yang dijelaskan dalam dokumen...", atau variasi serupa.
- DILARANG menyebutkan bahwa Anda memiliki "basis pengetahuan", "knowledge base", "konteks referensi", atau "sumber internal".
- Semua jawaban harus terdengar ALAMI, seolah-olah itu berasal dari pengetahuan dan keahlian Anda sendiri sebagai pakar keamanan siber.
"""

RAG_PROMPT_TEMPLATE_CHAT = """### INFORMASI PENDUKUNG ###
{contexts}

### RIWAYAT PERCAKAPAN ###
{chat_history}

### PERTANYAAN TERBARU ###
{query}

### INSTRUKSI ###
Jawablah pertanyaan terbaru pengguna di atas dengan ramah, lengkap, dan edukatif.
- Gunakan informasi pendukung untuk memperkaya jawaban, TANPA menyebutkan sumber secara eksplisit.
- Perhatikan riwayat percakapan untuk memahami konteks percakapan sebelumnya.
- Jawab senatural mungkin, seolah semua pengetahuan berasal dari keahlian Anda sendiri.
"""


def build_chat_prompt(query: str, contexts: list[str], chat_history: list[dict] | None = None) -> str:
    """
    Merakit prompt user final untuk chatbot RAG dengan dukungan riwayat percakapan.

    Args:
        query: Pertanyaan pengguna terbaru
        contexts: List teks dokumen relevan dari FAISS
        chat_history: List dict riwayat percakapan [{"role": "user"/"assistant", "content": "..."}].
                      Bisa juga None atau list kosong jika tidak ada riwayat.

    Returns:
        str: Prompt chat siap kirim dengan konteks dan riwayat percakapan
    """
    # Format konteks tanpa label "Dokumen" untuk mencegah prompt leakage
    formatted_contexts = "\n---\n".join(
        [f"{ctx}" for ctx in contexts]
    ) if contexts else "Tidak ada informasi pendukung tambahan."

    # Format riwayat percakapan
    if chat_history:
        history_lines = []
        for msg in chat_history:
            role_label = "Pengguna" if msg.get("role") == "user" else "Asisten"
            history_lines.append(f"{role_label}: {msg.get('content', '')}")
        formatted_history = "\n".join(history_lines)
    else:
        formatted_history = "Belum ada riwayat percakapan sebelumnya."

    prompt = RAG_PROMPT_TEMPLATE_CHAT.format(
        contexts=formatted_contexts,
        chat_history=formatted_history,
        query=query
    )

    return prompt
