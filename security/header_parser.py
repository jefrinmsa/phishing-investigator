import email
from email.policy import default
import re
from typing import Dict, Optional, List, Any

def parse_headers(raw_headers: Optional[Dict[str, str]]) -> Dict[str, str]:
    """Deprecated: Parse and clean email headers dictionary."""
    if not raw_headers:
        return {}
    parsed = {}
    for key, value in raw_headers.items():
        parsed[key.lower()] = value
    return parsed

def parse_raw_email(raw_email_str: str) -> Dict[str, Any]:
    """
    Parses a raw email (EML) string into structured components.
    Fails gracefully if headers or body are stripped/malformed.
    """
    if not raw_email_str:
        raw_email_str = ""
        
    raw_email_str = raw_email_str.strip()

    # Check if raw_email_str is actually structured or just a plain body.
    # If it contains no colon and looks like plain text, we treat it as body only.
    is_plain_body = False
    if ":" not in raw_email_str or "\n" not in raw_email_str:
        is_plain_body = True
        
    if is_plain_body:
        return {
            "from": "unknown@unknown.com",
            "reply_to": None,
            "subject": "No Subject",
            "date": None,
            "received": [],
            "spf": "none",
            "dkim": "unknown",
            "dmarc": "none",
            "body": raw_email_str,
            "headers": {}
        }
        
    try:
        msg = email.message_from_string(raw_email_str, policy=default)
    except Exception:
        # Fallback if email parsing completely crashes
        return {
            "from": "unknown@unknown.com",
            "reply_to": None,
            "subject": "No Subject",
            "date": None,
            "received": [],
            "spf": "none",
            "dkim": "unknown",
            "dmarc": "none",
            "body": raw_email_str,
            "headers": {}
        }

    # Extract standard fields
    frm = msg.get("From", "unknown@unknown.com")
    reply_to = msg.get("Reply-To")
    subject = msg.get("Subject", "No Subject")
    date_str = msg.get("Date")
    
    # Extract headers dict
    headers_dict = {}
    for k, v in msg.items():
        headers_dict[k.lower()] = str(v)

    # Extract Received headers
    received_headers = msg.get_all("Received") or []
    received_headers = [str(r) for r in received_headers]

    # Extract SPF/DKIM/DMARC from Authentication-Results or other custom headers
    spf = "none"
    dkim = "unknown"
    dmarc = "none"
    
    auth_headers = msg.get_all("Authentication-Results") or []
    for auth in auth_headers:
        auth_str = str(auth).lower()
        # Search for spf=pass/fail/softfail/none
        spf_match = re.search(r'\bspf=(\w+)', auth_str)
        if spf_match:
            spf = spf_match.group(1)
        # Search for dkim=pass/fail/none
        dkim_match = re.search(r'\bdkim=(\w+)', auth_str)
        if dkim_match:
            dkim = dkim_match.group(1)
        # Search for dmarc=pass/fail/none
        dmarc_match = re.search(r'\bdmarc=(\w+)', auth_str)
        if dmarc_match:
            dmarc = dmarc_match.group(1)

    # Extract Body & Attachments
    attachments = []
    body = ""
    try:
        if msg.is_multipart():
            html_parts = []
            text_parts = []
            for part in msg.walk():
                content_type = part.get_content_type()
                disposition = str(part.get("Content-Disposition", ""))
                filename = part.get_filename()
                
                if "attachment" in disposition or filename:
                    payload = part.get_payload(decode=True)
                    if payload:
                        fn = filename or f"attachment_{len(attachments) + 1}"
                        import hashlib
                        md5_hash = hashlib.md5(payload).hexdigest()
                        sha256_hash = hashlib.sha256(payload).hexdigest()
                        attachments.append({
                            "filename": fn,
                            "content_type": content_type,
                            "size": len(payload),
                            "md5": md5_hash,
                            "sha256": sha256_hash
                        })
                    continue
                
                if content_type == "text/plain":
                    payload = part.get_payload(decode=True)
                    if payload:
                        text_parts.append(payload.decode(part.get_content_charset() or "utf-8", errors="ignore"))
                elif content_type == "text/html":
                    payload = part.get_payload(decode=True)
                    if payload:
                        html_parts.append(payload.decode(part.get_content_charset() or "utf-8", errors="ignore"))
            
            if text_parts:
                body = "\n".join(text_parts)
            elif html_parts:
                html_str = "\n".join(html_parts)
                body = re.sub(r'<[^>]+>', '', html_str)
        else:
            payload = msg.get_payload(decode=True)
            if payload:
                body = payload.decode(msg.get_content_charset() or "utf-8", errors="ignore")
            else:
                body = str(msg.get_payload())
    except Exception:
        body = raw_email_str

    return {
        "from": str(frm),
        "reply_to": str(reply_to) if reply_to else None,
        "subject": str(subject),
        "date": str(date_str) if date_str else None,
        "received": received_headers,
        "spf": spf,
        "dkim": dkim,
        "dmarc": dmarc,
        "body": str(body),
        "headers": headers_dict,
        "attachments": attachments
    }

def extract_received_ips(received_headers: List[str]) -> List[str]:
    """
    Extracts public IP addresses from Received headers in chronological order
    (bottom of the headers block is the originating hop, top is the most recent relay).
    Received headers are prepended by servers, so the list received_headers is usually
    ordered from top (most recent) to bottom (oldest). We read it from bottom to top (reversed)
    to get chronological order.
    """
    ip_pattern = re.compile(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b')
    ips = []
    # Process received headers bottom-to-top (chronological order)
    for header in reversed(received_headers):
        found_ips = ip_pattern.findall(header)
        for ip in found_ips:
            if is_public_ip(ip) and ip not in ips:
                ips.append(ip)
    return ips

def is_public_ip(ip: str) -> bool:
    """Check if an IP address is a public IPv4 address (excluding local/private ranges)."""
    parts = ip.split('.')
    if len(parts) != 4:
        return False
    try:
        p1, p2, p3, p4 = int(parts[0]), int(parts[1]), int(parts[2]), int(parts[3])
    except ValueError:
        return False
    # Check 127.x.x.x (Loopback)
    if p1 == 127:
        return False
    # Check 10.x.x.x (Private)
    if p1 == 10:
        return False
    # Check 192.168.x.x (Private)
    if p1 == 192 and p2 == 168:
        return False
    # Check 172.16.x.x to 172.31.x.x (Private)
    if p1 == 172 and (16 <= p2 <= 31):
        return False
    # Check 169.254.x.x (Link-local)
    if p1 == 169 and p2 == 254:
        return False
    # Check 224.x.x.x and above (Multicast / Reserved)
    if p1 >= 224:
        return False
    # Check 0.x.x.x
    if p1 == 0:
        return False
    return True

