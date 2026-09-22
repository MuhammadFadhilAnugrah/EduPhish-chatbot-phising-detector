import joblib
import sys

def check_model():
    try:
        vectorizer = joblib.load('D:/KAMPUS/TA - Skripsi/Project-TA/vectorizer.pkl')
        model = joblib.load('D:/KAMPUS/TA - Skripsi/Project-TA/model_phising.pkl')

        test_text = ["INDOMARCOCELL Menawarkan jdi agenPULSA MKIOS 1CHIP ke semua Oprator harga; V.5=4000, V.10=8000, V.20=16000, Cara gabung ketik:DAFTAR kirim ke 08977628977 #Melukiskan rasa ku tentang kita.."]
        
        vec_text = vectorizer.transform(test_text)
        prediction = model.predict(vec_text)[0]
        
        if hasattr(model, "predict_proba"):
            proba = model.predict_proba(vec_text)[0]
            print(f"Prediction: {prediction}, Probabilities: {proba}")
        else:
            print(f"Prediction: {prediction} (predict_proba not available)")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    check_model()
