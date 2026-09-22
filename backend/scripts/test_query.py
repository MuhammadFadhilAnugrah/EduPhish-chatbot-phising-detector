"""
test_query.py — Script Helper untuk Testing Pipeline RAG Secara Manual

Script ini digunakan untuk menguji pipeline RAG tanpa perlu menjalankan
server FastAPI. Berguna untuk debugging dan validasi.

Cara menjalankan:
    cd backend
    python scripts/test_query.py
"""

import sys
import os
import asyncio

# Tambahkan parent directory ke path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.core.rag_pipeline import analyze


async def main():
    """Testing pipeline RAG dengan contoh query."""
    print("=" * 60)
    print("EduPhish - Test Query Pipeline RAG")
    print("=" * 60)

    # --- Contoh Test Cases ---
    test_cases = [
        {
            "mode": "sms",
            "content": "Selamat! Anda terpilih mendapatkan hadiah Rp 10.000.000. Klik link berikut untuk klaim: http://bit.ly/hadiah-gratis"
        },
        {
            "mode": "email",
            "content": "Dear customer, your account has been compromised. Please verify your identity by clicking here: http://secure-bank-login.com/verify"
        },
        {
            "mode": "url",
            "content": "http://www.faceb00k-login.com/security/verify.php"
        },
    ]

    for i, test in enumerate(test_cases, 1):
        print(f"\n{'-' * 60}")
        print(f"Test Case #{i}")
        print(f"   Mode: {test['mode']}")
        print(f"   Input: {test['content'][:80]}...")
        print(f"{'-' * 60}")

        try:
            result = await analyze(test["mode"], test["content"])
            print(f"   Klasifikasi: {result.classification}")
            print(f"   Confidence: {result.confidence_score}")
            print(f"   Konteks: {len(result.retrieved_contexts)} dokumen")
            print(f"   Penjelasan: {result.explanation[:200]}...")
        except Exception as e:
            print(f"   Error: {str(e)}")

    print(f"\n{'=' * 60}")
    print("Testing selesai!")


if __name__ == "__main__":
    asyncio.run(main())
