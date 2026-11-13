import dns.resolver
import logging
from typing import List, Optional

def query_mx_records(domain: str) -> List[str]:
    """Query MX records for a domain to verify mail servers exist."""
    try:
        answers = dns.resolver.resolve(domain, 'MX')
        return [str(rdata.exchange).rstrip('.') for rdata in answers]
    except Exception as e:
        logging.warning(f"Failed to resolve MX records for {domain}: {e}")
        return []

def query_a_record(domain: str) -> Optional[str]:
    """Query A record for a domain to resolve its primary IP address."""
    try:
        answers = dns.resolver.resolve(domain, 'A')
        for rdata in answers:
            return str(rdata.address)
    except Exception as e:
        logging.warning(f"Failed to resolve A record for {domain}: {e}")
        return None

def query_txt_records(domain: str) -> List[str]:
    """Query TXT records for a domain (used for SPF/DMARC checks)."""
    try:
        answers = dns.resolver.resolve(domain, 'TXT')
        records = []
        for rdata in answers:
            txt_record = "".join([t.decode('utf-8') for t in rdata.strings])
            records.append(txt_record)
        return records
    except Exception as e:
        logging.warning(f"Failed to resolve TXT records for {domain}: {e}")
        return []
