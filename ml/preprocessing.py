import re

def clean_text(text: str) -> str:
    """Preprocess email subject and body for vectorization"""
    if not text:
        return ""
    # Lowercase
    text = text.lower()
    # Remove HTML tags if any
    text = re.sub(r'<[^>]+>', ' ', text)
    # Remove non-alphanumeric characters but keep spaces
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    # Collapse multiple spaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text
