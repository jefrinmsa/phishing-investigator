import os
import joblib
import logging
from ml.preprocessing import clean_text

MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "phishing_model.pkl")

try:
    classifier_pipeline = joblib.load(MODEL_PATH)
    logging.info(f"Successfully loaded ML model from {MODEL_PATH}")
except Exception as e:
    logging.warning(f"Could not load ML model from {MODEL_PATH}: {e}. Falling back to heuristic.")
    classifier_pipeline = None

def predict_email(subject: str, body: str) -> dict:
    """Predict if an email is phishing, suspicious, or legitimate using the trained model or heuristic fallback."""
    raw_text = f"{subject} {body}"
    cleaned = clean_text(raw_text)
    
    if classifier_pipeline:
        try:
            # Predict (returns 0 for legitimate, 1 for phishing)
            prediction_idx = classifier_pipeline.predict([cleaned])[0]
            # Get probabilities
            proba = classifier_pipeline.predict_proba([cleaned])[0]
            
            prediction = "phishing" if prediction_idx == 1 else "legitimate"
            confidence = float(max(proba))
            
            # Add nuance if confidence is border-line
            if prediction == "legitimate" and confidence < 0.65:
                prediction = "suspicious"
                
            return {
                "prediction": prediction,
                "confidence": confidence
            }
        except Exception as e:
            logging.error(f"Prediction failed: {e}")
            
    # Heuristic Fallback
    phishing_keywords = ["urgent", "verify", "password", "login", "account", "suspended", "security alert"]
    match_count = sum(1 for keyword in phishing_keywords if keyword in raw_text.lower())
    
    if match_count > 1:
        return {"prediction": "phishing", "confidence": 0.85}
    elif match_count == 1:
        return {"prediction": "suspicious", "confidence": 0.65}
    else:
        return {"prediction": "legitimate", "confidence": 0.90}
