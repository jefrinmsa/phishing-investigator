import os
import httpx
import logging
from typing import Dict, Any

# Mock Cache for predetermined demo domains/URLs
PHISHTANK_CACHE = {
    "suspicious-domain.example": {"status": "available", "is_phishing": True},
    "paypal-security.com": {"status": "available", "is_phishing": True},
    "google.com": {"status": "available", "is_phishing": False},
    "microsoft.com": {"status": "available", "is_phishing": False},
}

def get_phishtank_report(url: str, domain: str) -> Dict[str, Any]:
    """Retrieve PhishTank threat classification for a URL/domain."""
    api_key = os.getenv("PHISHTANK_API_KEY")
    
    # Check cache first for demo robustness
    if domain in PHISHTANK_CACHE:
        return {**PHISHTANK_CACHE[domain], "source": "cached"}
        
    for cache_url, val in PHISHTANK_CACHE.items():
        if cache_url in url:
            return {**val, "source": "cached"}

    # Heuristic fallback if rate-limit/key is missing
    if not api_key:
        if "login" in url or "verify" in url:
            return {"status": "available", "is_phishing": True, "source": "mock_heuristic"}
        return {"status": "available", "is_phishing": False, "source": "mock_heuristic"}

    try:
        headers = {
            "User-Agent": "phishtank/phishing-investigator-mvp"
        }
        data = {
            "url": url,
            "format": "json"
        }
        if api_key:
            data["app_key"] = api_key
            
        with httpx.Client(timeout=5.0) as client:
            response = client.post("https://checkurl.phishtank.com/checkurl/", headers=headers, data=data)
            
            if response.status_code == 200:
                res_data = response.json()
                results = res_data.get("results", {})
                return {
                    "status": "available",
                    "is_phishing": results.get("in_database", False) and results.get("valid", False),
                    "source": "live"
                }
            else:
                logging.warning(f"PhishTank API responded with status {response.status_code}")
                if "login" in url or "verify" in url:
                    return {"status": "available", "is_phishing": True, "source": "mock_fallback"}
                return {"status": "available", "is_phishing": False, "source": "mock_fallback"}
    except Exception as e:
        logging.error(f"PhishTank query failed: {e}")
        if "login" in url or "verify" in url:
            return {"status": "available", "is_phishing": True, "source": "mock_fallback"}
        return {"status": "available", "is_phishing": False, "source": "mock_fallback"}

