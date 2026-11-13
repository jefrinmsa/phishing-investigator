import logging
from security.dns_analyzer import query_txt_records

def verify_spf(domain: str) -> str:
    """Check TXT records of root domain for SPF string."""
    if not domain or domain == "unknown":
        return "none"
        
    records = query_txt_records(domain)
    for record in records:
        if record.startswith("v=spf1"):
            return "pass"
    return "fail"

def verify_dmarc(domain: str) -> str:
    """Check TXT records of _dmarc.domain for DMARC string."""
    if not domain or domain == "unknown":
        return "none"
        
    dmarc_domain = f"_dmarc.{domain}"
    records = query_txt_records(dmarc_domain)
    for record in records:
        if record.startswith("v=DMARC1") or record.startswith("v=dmarc1"):
            return "pass"
    return "fail"

def verify_dkim(domain: str) -> str:
    """DKIM selector verification helper.
    Since selector is typically missing from body payload,
    we return 'neutral' or 'unknown' as recommended by docs/IMPLEMENTATION_PLAN.md.
    """
    return "unknown"

def analyze_email_authentication(sender_email: str) -> dict:
    """Perform SPF, DKIM, and DMARC analysis for the sender's domain."""
    domain = sender_email.split("@")[-1] if "@" in sender_email else "unknown"
    
    if domain == "unknown" or "." not in domain:
        return {
            "spf": "none",
            "dkim": "unknown",
            "dmarc": "fail",
            "checked_domain": domain
        }
        
    spf_status = verify_spf(domain)
    dmarc_status = verify_dmarc(domain)
    dkim_status = verify_dkim(domain)
    
    return {
        "spf": spf_status,
        "dkim": dkim_status,
        "dmarc": dmarc_status,
        "checked_domain": domain
    }
