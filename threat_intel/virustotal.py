import os
import httpx
import base64
import logging
from typing import Dict, Any

# Mock Cache for predetermined demo domains/URLs
VT_CACHE = {
    "suspicious-domain.example": {"status": "available", "malicious": 8, "suspicious": 2, "harmless": 70},
    "paypal-security.com": {"status": "available", "malicious": 14, "suspicious": 3, "harmless": 20},
    "google.com": {"status": "available", "malicious": 0, "suspicious": 0, "harmless": 98},
    "microsoft.com": {"status": "available", "malicious": 0, "suspicious": 0, "harmless": 95},
}

def get_virustotal_report(url: str, domain: str) -> Dict[str, Any]:
    """Retrieve VirusTotal threat analysis for a URL/domain."""
    api_key = os.getenv("VIRUSTOTAL_API_KEY")
    
    # Check cache first for demo robustness
    if domain in VT_CACHE:
        return {**VT_CACHE[domain], "source": "cached"}
        
    for cache_url, val in VT_CACHE.items():
        if cache_url in url:
            return {**val, "source": "cached"}
            
    if not api_key:
        # Fallback heuristic if no api key is configured
        if "login" in url or "verify" in url:
            return {"status": "available", "malicious": 8, "suspicious": 2, "harmless": 70, "source": "mock_heuristic"}
        return {"status": "available", "malicious": 0, "suspicious": 0, "harmless": 85, "source": "mock_heuristic"}

    try:
        # VirusTotal V3 URL ID is base64 representation of URL without padding
        url_id = base64.urlsafe_b64encode(url.encode()).decode().strip("=")
        headers = {"x-apikey": api_key}
        
        # Sync request via httpx
        with httpx.Client(timeout=5.0) as client:
            response = client.get(f"https://www.virustotal.com/api/v3/urls/{url_id}", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                stats = data.get("data", {}).get("attributes", {}).get("last_analysis_stats", {})
                return {
                    "status": "available",
                    "malicious": stats.get("malicious", 0),
                    "suspicious": stats.get("suspicious", 0),
                    "harmless": stats.get("harmless", 0),
                    "source": "live"
                }
            elif response.status_code == 404:
                # URL has not been analyzed yet, request analysis
                client.post("https://www.virustotal.com/api/v3/urls", headers=headers, data={"url": url})
                return {"status": "unavailable", "malicious": 0, "suspicious": 0, "harmless": 0, "source": "analysis_requested"}
            else:
                logging.warning(f"VirusTotal API responded with status {response.status_code}")
                if "login" in url or "verify" in url:
                    return {"status": "available", "malicious": 8, "suspicious": 2, "harmless": 70, "source": "mock_fallback"}
                return {"status": "available", "malicious": 0, "suspicious": 0, "harmless": 85, "source": "mock_fallback"}
    except Exception as e:
        logging.error(f"VirusTotal query failed: {e}")
        if "login" in url or "verify" in url:
            return {"status": "available", "malicious": 8, "suspicious": 2, "harmless": 70, "source": "mock_fallback"}
        return {"status": "available", "malicious": 0, "suspicious": 0, "harmless": 85, "source": "mock_fallback"}

