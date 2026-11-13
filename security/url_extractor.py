import re
from typing import List, Dict

def extract_urls(text: str) -> List[str]:
    """Extract all URLs from raw email body or text."""
    if not text:
        return []
    # Regular expression for extracting URLs
    url_pattern = re.compile(r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+[^\s\)\],]*')
    urls = url_pattern.findall(text)
    # Return unique URLs
    return list(set(urls))

def normalize_url(url: str) -> Dict[str, str]:
    """Normalize a URL and extract its domain."""
    domain = ""
    try:
        domain = url.split("//")[-1].split("/")[0]
        # Remove port if present
        if ":" in domain:
            domain = domain.split(":")[0]
    except Exception:
        pass
    return {
        "url": url,
        "domain": domain.lower()
    }
