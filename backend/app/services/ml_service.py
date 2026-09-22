import os
import joblib
import logging

logger = logging.getLogger(__name__)

# Tentukan path relatif ke file model di root project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
VECTORIZER_PATH = os.path.join(BASE_DIR, "vectorizer.pkl")
MODEL_PATH = os.path.join(BASE_DIR, "model_phising.pkl")

# Variabel global untuk menampung model di memori
vectorizer = None
ml_model = None

# Peta Label: Sesuai dengan dataset pelatihan (0=Normal, 1=Fraud, 2=Promo)
LABEL_MAPPING = {
    0: "Normal",
    1: "Fraud atau Penipuan",
    2: "Promosi"
}

def load_models():
    """Memuat model ML ke dalam memori saat aplikasi pertama kali dijalankan."""
    global vectorizer, ml_model
    try:
        if os.path.exists(VECTORIZER_PATH) and os.path.exists(MODEL_PATH):
            logger.info("Memuat model ML lokal (TfidfVectorizer & MultinomialNB)...")
            vectorizer = joblib.load(VECTORIZER_PATH)
            ml_model = joblib.load(MODEL_PATH)
            logger.info("Model ML berhasil dimuat!")
        else:
            logger.warning(f"File model tidak ditemukan di: {VECTORIZER_PATH} atau {MODEL_PATH}")
    except Exception as e:
        logger.error(f"Gagal memuat model ML: {str(e)}")

def predict_phishing_ml(text: str) -> tuple[str, float]:
    """
    Melakukan prediksi menggunakan model Naive Bayes.
    
    Args:
        text (str): Teks yang akan dianalisis
        
    Returns:
        tuple[str, float]: (Label Prediksi, Nilai Keyakinan / Confidence)
    """
    if vectorizer is None or ml_model is None:
        logger.warning("Model ML belum dimuat. Menggunakan fallback fallback.")
        return "Tidak Tersedia", 0.0
        
    try:
        # 1. Ubah teks menjadi vektor TF-IDF
        vec_text = vectorizer.transform([text])
        
        # 2. Lakukan Prediksi
        prediction = ml_model.predict(vec_text)[0] # Ambil angka label prediksi (misal: 1)
        
        # 3. Dapatkan probabilitas / confidence score
        confidence = 0.0
        if hasattr(ml_model, "predict_proba"):
            proba = ml_model.predict_proba(vec_text)[0]
            confidence = proba.max() * 100 # Konversi ke persentase
            
        # 4. Terapkan logika Threshold (Batas Keyakinan)
        if confidence < 50.0:
            logger.info(f"⚖️ Model ML ragu-ragu (Confidence: {confidence:.2f}%). Mengabaikan prediksi ML.")
            return "Tidak Tersedia", round(confidence, 2)
            
        # 5. Petakan angka ke label string
        label_string = LABEL_MAPPING.get(prediction, f"Kelas {prediction}")
        
        logger.info(f"🔮 Hasil Prediksi ML: {label_string} (Confidence: {confidence:.2f}%)")
        return label_string, round(confidence, 2)
        
    except Exception as e:
        logger.error(f"Error saat melakukan prediksi ML: {str(e)}")
        return "Error", 0.0
