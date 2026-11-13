from typing import List

def generate_recommendation(classification: str, risk_score: int) -> str:
    """Generate recommended mitigation actions based on findings."""
    if classification == "phishing" or risk_score > 60:
        return "Do not click links or provide credentials. Report immediately."
    elif classification == "suspicious" or risk_score > 30:
        return "Exercise caution. Verify the sender's identity through other channels."
    else:
        return "No significant threats detected."
