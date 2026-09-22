import sys
import os
import time
import asyncio
import json

# Add backend dir to sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from app.core.rag_pipeline import analyze
from app.services.ml_service import load_models, predict_phishing_ml

async def run_tests():
    print("Loading ML models...")
    load_models()
    print("ML models loaded.\n")

    test_cases = [
        {
            "mode": "sms",
            "content": "Plg Yth, sisa kuota Flash Anda 478KB. Download MyTelkomsel apps di http://tsel.me/tsel utk cek kuota&beli paket Flash atau hub *363#"
        },
        {
            "mode": "sms",
            "content": "Selamat! Nomor Anda terpilih mendapatkan hadiah Rp 50 Juta dari Shopee. Klik link berikut untuk klaim: http://bit.ly/shopee-hadiah-2023"
        },
        {
            "mode": "email",
            "content": "Akun PayPal Anda telah dibatasi karena aktivitas mencurigakan. Harap verifikasi identitas Anda segera dengan login ke link berikut: http://paypal-update-info.com"
        }
    ]

    results = []

    for idx, tc in enumerate(test_cases, 1):
        print(f"--- Test Case {idx} ---")
        print(f"Mode: {tc['mode']}")
        print(f"Content: {tc['content']}")
        
        start_time = time.time()
        
        # 1. ML Prediction
        ml_pred, ml_conf = predict_phishing_ml(tc['content'])
        print(f"ML Prediction: {ml_pred} (Conf: {ml_conf}%)")
        
        # 2. RAG Analyze
        print("Calling RAG Pipeline...")
        try:
            rag_result = await analyze(tc['mode'], tc['content'], ml_pred, ml_conf)
            end_time = time.time()
            elapsed = end_time - start_time
            
            print(f"RAG Classification: {rag_result.classification}")
            print(f"RAG Confidence: {rag_result.confidence_score}")
            print(f"Time Taken: {elapsed:.2f} seconds")
            
            results.append({
                "test_case": tc,
                "ml_prediction": ml_pred,
                "ml_confidence": ml_conf,
                "rag_classification": rag_result.classification,
                "rag_confidence": rag_result.confidence_score,
                "rag_explanation": rag_result.explanation,
                "indicators": rag_result.indicators,
                "time_taken_seconds": round(elapsed, 2)
            })
            
        except Exception as e:
            end_time = time.time()
            print(f"Error: {e}")
            results.append({
                "test_case": tc,
                "error": str(e),
                "time_taken_seconds": round(end_time - start_time, 2)
            })
        print("\n")

    with open(os.path.join(BASE_DIR, "test_results.json"), "w") as f:
        json.dump(results, f, indent=4)
        
    print("Testing complete. Results saved to backend/test_results.json.")

if __name__ == "__main__":
    asyncio.run(run_tests())
