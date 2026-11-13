import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from ml.preprocessing import clean_text

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
os.makedirs(MODEL_DIR, exist_ok=True)
MODEL_PATH = os.path.join(MODEL_DIR, "phishing_model.pkl")

# Synthetic Hackathon Dataset
# 1 = Phishing, 0 = Legitimate
DATA = [
    # Phishing Emails
    ("Urgent: Account Verification Required", "Dear user, your PayPal account has been suspended. Please click here to verify your identity.", 1),
    ("Action Required: Password Expiry", "Your Office365 password expires in 24 hours. Log in immediately to keep your current password.", 1),
    ("Invoice 4829 Overdue", "Please find attached the overdue invoice. Pay immediately to avoid legal action.", 1),
    ("Security Alert: New Login", "We detected a login from an unrecognized device. If this wasn't you, click this link to secure your account.", 1),
    ("You have won a gift card!", "Congratulations! You have been selected to receive a $500 Amazon gift card. Claim it here.", 1),
    ("IT Support: Mailbox Quota Full", "Your mailbox is full. You will stop receiving messages unless you click here to upgrade your storage.", 1),
    ("DocuSign: Please review document", "A document has been shared with you for signature. Click the link to review.", 1),
    ("Bitcoin Wallet Warning", "Your crypto wallet has been compromised. Transfer your funds to this secure address immediately.", 1),
    ("HR: Updated Company Policies", "Please review the attached employee handbook and sign the acknowledgement form by EOD.", 1),
    ("CEO Request", "Are you at your desk? I need you to purchase 5 Apple gift cards for a client immediately.", 1),
    
    # Legitimate Emails
    ("Team Meeting Agenda", "Hi team, please review the agenda for tomorrow's standup. We will discuss the new feature deployment.", 0),
    ("Your Amazon Order Confirmation", "Thank you for shopping with us. Your order #123-456 will be shipped tomorrow.", 0),
    ("GitHub: Password changed", "The password for your GitHub account has been successfully changed.", 0),
    ("Weekly Engineering Update", "Here are the release notes for version 1.4.2. All tests passed successfully.", 0),
    ("Lunch today?", "Hey, do you want to grab lunch at the new Thai place around noon?", 0),
    ("Project Deadline Extended", "Management has agreed to extend the deadline to Friday. Let me know if you need any help.", 0),
    ("Flight Itinerary", "Your flight to San Francisco departs at 8:00 AM from Gate B4. Have a safe trip!", 0),
    ("Welcome to Slack", "You've successfully joined the company workspace. Introduce yourself in the #general channel.", 0),
    ("Re: Question about API", "Yes, the endpoint expects a JSON payload. Check the documentation for the exact fields.", 0),
    ("Dentist Appointment Reminder", "This is a reminder for your dental cleaning tomorrow at 2 PM. Please call to cancel.", 0)
]

def train_model():
    print("Starting ML Model Training in ml/ package...")
    
    # Prepare Data
    X = [clean_text(f"{subject} {body}") for subject, body, label in DATA]
    y = [label for subject, body, label in DATA]
    
    # Create Pipeline (TF-IDF + Gradient Boosting)
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(stop_words='english', max_features=1000)),
        ('clf', GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, random_state=42))
    ])
    
    # Train
    print("Training TF-IDF and GradientBoostingClassifier...")
    pipeline.fit(X, y)
    
    # Evaluate (on training data for sanity check)
    predictions = pipeline.predict(X)
    print("\nModel Accuracy (on training data):", accuracy_score(y, predictions))
    print("\nClassification Report:\n", classification_report(y, predictions, target_names=["Legitimate", "Phishing"]))
    
    # Save Model
    joblib.dump(pipeline, MODEL_PATH)
    print(f"\nModel saved successfully to {MODEL_PATH}")

if __name__ == "__main__":
    train_model()
