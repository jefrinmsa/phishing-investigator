from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    print("✅ Health check passed")

def test_analyze():
    raw_eml = (
        "From: security@paypal-security.com\n"
        "To: victim@example.com\n"
        "Subject: Action Required: Verify your PayPal account\n"
        "Date: Fri, 28 Aug 2026 08:00:00 +0530\n"
        "Authentication-Results: mx.google.com; spf=fail; dmarc=fail\n"
        "Received: from mail-relay.cloudflare.com (104.16.0.1) by receiver.com; Fri, 28 Aug 2026 08:05:00 +0530\n"
        "Received: from suspicious-mailserver.com (185.112.144.1) by mail-relay.cloudflare.com; Fri, 28 Aug 2026 08:01:00 +0530\n\n"
        "Dear user,\n"
        "Please click here http://paypal-security.com/login to verify your credentials."
    )
    payload = {
        "raw_email": raw_eml
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "analysis_id" in data
    assert data["classification"] == "phishing"
    assert data["header_score"] > 0
    assert len(data["hop_chain"]) > 0
    print("✅ Analyze endpoint passed with EML parsing and hop tracing")
    return data["analysis_id"]


def test_get_analysis(analysis_id):
    response = client.get(f"/api/analysis/{analysis_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["analysis_id"] == analysis_id
    assert "ml_analysis" in data
    assert "email_authentication" in data
    assert "geolocation" in data
    print("✅ Get Analysis details endpoint passed")

def test_report(analysis_id):
    response = client.get(f"/api/analysis/{analysis_id}/report")
    assert response.status_code == 200
    data = response.json()
    assert data["analysis_id"] == analysis_id
    assert "summary" in data
    assert "findings" in data
    print("✅ Forensic Report endpoint passed")

def test_history():
    response = client.get("/api/history")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    print("✅ History endpoint passed")

if __name__ == "__main__":
    test_health()
    aid = test_analyze()
    test_get_analysis(aid)
    test_report(aid)
    test_history()
    print("🎉 All MVP tests passed!")

