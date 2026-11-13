import httpx
import logging
from typing import Dict, Any
from security.dns_analyzer import query_a_record

# Mock Cache for predetermined demo domains/IPs to guarantee offline/demo reliability
GEO_CACHE = {
    "suspicious-domain.example": {
        "ip": "185.112.144.1",
        "country": "Russia",
        "city": "Moscow",
        "isp": "CJSC The Regional Network Information Center",
        "latitude": 55.7558,
        "longitude": 37.6173,
        "status": "success",
        "provider": "cached"
    },
    "paypal-security.com": {
        "ip": "104.21.43.120",
        "country": "Netherlands",
        "city": "Amsterdam",
        "isp": "Cloudflare Inc. / Hostinger",
        "latitude": 52.3676,
        "longitude": 4.9041,
        "status": "success",
        "provider": "cached"
    },
    "google.com": {
        "ip": "142.250.190.46",
        "country": "United States",
        "city": "Mountain View",
        "isp": "Google LLC",
        "latitude": 37.422,
        "longitude": -122.084,
        "status": "success",
        "provider": "cached"
    },
    "microsoft.com": {
        "ip": "20.112.52.29",
        "country": "United States",
        "city": "Redmond",
        "isp": "Microsoft Corporation",
        "latitude": 47.6783,
        "longitude": -122.1216,
        "status": "success",
        "provider": "cached"
    }
}

def get_geoip_data(domain: str) -> Dict[str, Any]:
    """Resolve domain to IP and retrieve its geolocation (using IP-API or cache fallback)."""
    if not domain or domain == "unknown":
        return {
            "ip": "0.0.0.0",
            "country": "Unknown",
            "city": "Unknown",
            "isp": "Unknown",
            "latitude": 0.0,
            "longitude": 0.0,
            "status": "fail",
            "provider": "none"
        }
        
    # Check cache first
    if domain in GEO_CACHE:
        return GEO_CACHE[domain]
        
    # Resolve IP
    ip = query_a_record(domain)
    if not ip:
        # Fallback to general mock if resolution fails
        return {
            "ip": "192.0.2.1",
            "country": "Internal Network",
            "city": "Unknown",
            "isp": "Private Resolving",
            "latitude": 0.0,
            "longitude": 0.0,
            "status": "fail",
            "provider": "mock"
        }
        
    # Check if IP is in cache
    for item in GEO_CACHE.values():
        if item["ip"] == ip:
            return item

    # Query public IP-API (free, no key required)
    try:
        with httpx.Client(timeout=4.0) as client:
            response = client.get(f"http://ip-api.com/json/{ip}")
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "success":
                    return {
                        "ip": ip,
                        "country": data.get("country", "Unknown"),
                        "city": data.get("city", "Unknown"),
                        "isp": data.get("isp", "Unknown"),
                        "latitude": float(data.get("lat", 0.0)),
                        "longitude": float(data.get("lon", 0.0)),
                        "status": "success",
                        "provider": "ip-api"
                    }
    except Exception as e:
        logging.warning(f"GeoIP API request failed for {ip}: {e}")
        
    # General fallback if API fails
    return {
        "ip": ip,
        "country": "Unknown Country",
        "city": "Unknown City",
        "isp": "Unknown ISP",
        "latitude": 0.0,
        "longitude": 0.0,
        "status": "fail",
        "provider": "fallback"
    }

def get_ip_geoip_data(ip: str) -> Dict[str, Any]:
    """Retrieve geolocation for a specific IP address (using IP-API or cache fallback)."""
    if not ip or ip == "0.0.0.0" or ip == "unknown":
        return {
            "ip": ip or "0.0.0.0",
            "country": "Unknown",
            "city": "Unknown",
            "isp": "Unknown",
            "latitude": 0.0,
            "longitude": 0.0,
            "status": "fail",
            "provider": "none"
        }
        
    # Check if IP is in cache values
    for item in GEO_CACHE.values():
        if item["ip"] == ip:
            return item.copy()

    # Query public IP-API
    try:
        with httpx.Client(timeout=4.0) as client:
            response = client.get(f"http://ip-api.com/json/{ip}")
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "success":
                    return {
                        "ip": ip,
                        "country": data.get("country", "Unknown"),
                        "city": data.get("city", "Unknown"),
                        "isp": data.get("isp", "Unknown"),
                        "latitude": float(data.get("lat", 0.0)),
                        "longitude": float(data.get("lon", 0.0)),
                        "status": "success",
                        "provider": "ip-api"
                    }
    except Exception as e:
        logging.warning(f"GeoIP API request failed for {ip}: {e}")
        
    return {
        "ip": ip,
        "country": "Unknown Country",
        "city": "Unknown City",
        "isp": "Unknown ISP",
        "latitude": 0.0,
        "longitude": 0.0,
        "status": "fail",
        "provider": "fallback"
    }

