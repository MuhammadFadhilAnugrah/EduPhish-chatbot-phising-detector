"""
input_parser.py — Parser & Normalisasi Input Pengguna

Memproses dan menormalisasi input berdasarkan mode:
- Email: Ekstrak subject, sender, body
- SMS: Normalisasi teks langsung
- URL: Ekstrak domain, path, parameter

Tujuan: Menyiapkan teks yang bersih dan terstruktur
sebelum diproses oleh pipeline RAG.
"""

import re
import logging
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


def parse_input(mode: str, content: str) -> str:
    """
    Fungsi utama untuk parsing input berdasarkan mode.

    Args:
        mode: "email", "sms", atau "url"
        content: Teks mentah dari pengguna

    Returns:
        str: Teks yang sudah dinormalisasi untuk embedding
    """
    mode = mode.lower().strip()

    if mode == "email":
        return _parse_email(content)
    elif mode == "sms":
        return _parse_sms(content)
    elif mode == "url":
        return _parse_url(content)
    else:
        logger.warning(f"⚠️ Mode tidak dikenali: {mode}, menggunakan parsing default")
        return _normalize_text(content)


def _parse_email(content: str) -> str:
    """
    Parsing input email — ekstrak dan normalisasi komponen email.
    """
    logger.info("📧 Parsing mode: EMAIL")
    # Normalisasi dasar
    cleaned = _normalize_text(content)
    # Tambahkan konteks mode
    return f"[EMAIL] {cleaned}"


def _parse_sms(content: str) -> str:
    """
    Parsing input SMS — normalisasi teks pesan singkat.
    """
    logger.info("📱 Parsing mode: SMS")
    cleaned = _normalize_text(content)
    return f"[SMS] {cleaned}"


def _parse_url(content: str) -> str:
    """
    Parsing input URL — ekstrak komponen URL untuk analisis.
    """
    logger.info("🔗 Parsing mode: URL")
    content = content.strip()

    # Tambahkan scheme jika belum ada
    if not content.startswith(("http://", "https://")):
        content = "http://" + content

    try:
        parsed = urlparse(content)
        components = [
            f"Domain: {parsed.netloc}",
            f"Path: {parsed.path}" if parsed.path and parsed.path != "/" else "",
            f"Parameters: {parsed.query}" if parsed.query else "",
            f"Full URL: {content}"
        ]
        result = " | ".join([c for c in components if c])
        return f"[URL] {result}"
    except Exception as e:
        logger.warning(f"⚠️ Gagal parsing URL: {e}")
        return f"[URL] {content}"


def _normalize_text(text: str) -> str:
    """
    Normalisasi teks dasar: hapus whitespace berlebih, lowercase-kan.
    """
    # Hapus whitespace berlebih
    text = re.sub(r'\s+', ' ', text).strip()
    return text
