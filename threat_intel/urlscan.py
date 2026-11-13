import os
import httpx
import logging
from typing import Dict, Any

# Mock Cache for predetermined demo domains/URLs
URLSCAN_CACHE = {
    "suspicious-domain.example": {"status": "available", "malicious": True},
    "paypal-security.com": {"status": "available", "malicious": True},
    "google.com": {"status": "available", "malicious": False},
    "microsoft.com": {"status": "available", "malicious": False},
}

def get_urlscan_report(url: str, domain: str) -> Dict[str, Any]:
    """Retrieve urlscan.io threat classification for a URL/domain."""
    api_key = os.getenv("URLSCAN_API_KEY")
    
    # Check cache first for demo robustness
    if domain in URLSCAN_CACHE:
        return {**URLSCAN_CACHE[domain], "source": "cached"}
        
    for cache_url, val in URLSCAN_CACHE.items():
        if cache_url in url:
            return {**val, "source": "cached"}

    if not api_key:
        if "login" in url or "verify" in url:
            return {"status": "available", "malicious": True, "source": "mock_heuristic"}
        return {"status": "available", "malicious": False, "source": "mock_heuristic"}

    try:
        headers = {
            "API-Key": api_key,
            "Content-Type": "application/json"
        }
        # We can run a search query which is faster and doesn't submit a new scan
        with httpx.Client(timeout=5.0) as client:
            response = client.get(f"https://urlscan.io/api/v1/search/?q=domain:{domain}", headers=headers)
            
            if response.status_code == 200:
                res_data = response.json()
                results = res_data.get("results", [])
                
                # Check if there are any historical scans marked as malicious
                malicious = False
                for result in results[:5]: # Check recent 5 results
                    verdict = result.get("verdicts", {}).get("overall", {})
                    if verdict.get("malicious", False):
                        malicious = True
                        break
                return {
                    "status": "available",
                    "malicious": malicious,
                    "source": "live"
                }
            else:
                logging.warning(f"urlscan.io API responded with status {response.status_code}")
                if "login" in url or "verify" in url:
                    return {"status": "available", "malicious": True, "source": "mock_fallback"}
                return {"status": "available", "malicious": False, "source": "mock_fallback"}
    except Exception as e:
        logging.error(f"urlscan.io query failed: {e}")
        if "login" in url or "verify" in url:
            return {"status": "available", "malicious": True, "source": "mock_fallback"}
        return {"status": "available", "malicious": False, "source": "mock_fallback"}

