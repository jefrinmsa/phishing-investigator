from typing import List, Dict, Any, Tuple
from backend.app.schemas.analysis import MLAnalysis, EmailAuthentication, URLAnalysis, ThreatIntelligence, Indicator

def calculate_risk(
    ml_result: MLAnalysis,
    auth_result: EmailAuthentication,
    urls: List[URLAnalysis],
    threat_intel: ThreatIntelligence,
    sender: str,
    subject: str,
    body: str
) -> Tuple[int, str, float, List[Indicator], int, int, int, bool, List[str]]:
    """
    Core risk aggregation logic.
    Returns: (risk_score, classification, confidence, indicators, header_score, content_score, url_score, is_genai_phishing, trigger_phrases)
    """
    indicators = []
    trigger_phrases = []
    
    # Define trigger phrase lists
    urgency_phrases = ["verification", "verify", "security alert", "suspend", "confirm", "lock", "unauthorized", "urgent", "action required", "password reset", "expire"]
    text_content_lower = f"{subject} {body}".lower()
    
    for phrase in urgency_phrases:
        if phrase in text_content_lower:
            trigger_phrases.append(phrase)

    # 1. HEADER SCORE CALCULATION
    header_score = 0
    if auth_result.dmarc == "fail":
        header_score += 45
        indicators.append(Indicator(type="authentication", severity="high", message="DMARC authentication failed", value=auth_result.checked_domain, source="email_auth"))
    elif auth_result.spf == "fail":
        header_score += 30
        indicators.append(Indicator(type="authentication", severity="medium", message="SPF authentication failed", value=auth_result.checked_domain, source="email_auth"))
    elif auth_result.dkim == "fail":
        header_score += 20
        indicators.append(Indicator(type="authentication", severity="low", message="DKIM signature verification failed", value=auth_result.checked_domain, source="email_auth"))
        
    sender_domain = sender.split("@")[-1].lower() if "@" in sender else ""
    public_webmail_domains = ["gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "aol.com", "protonmail.com"]
    subject_lower = subject.lower()
    
    # Check for security subjects sent from public webmails
    if sender_domain in public_webmail_domains:
        has_phishing_trigger = any(trigger in subject_lower for trigger in urgency_phrases)
        if has_phishing_trigger:
            header_score += 35
            indicators.append(Indicator(
                type="header",
                severity="medium",
                message=f"Suspicious Sender: Public webmail account ({sender_domain}) sending administrative/verification subject ('{subject}')",
                value=sender,
                source="risk_engine"
            ))
            
    header_score = min(header_score, 100)

    # 2. CONTENT SCORE CALCULATION
    content_score = 0
    if ml_result.prediction == "phishing":
        content_score += int(55 * ml_result.confidence)
        indicators.append(Indicator(type="ml", severity="high", message="Language model detected strong phishing patterns", source="ml_predict"))
    elif ml_result.prediction == "suspicious":
        content_score += int(30 * ml_result.confidence)
        indicators.append(Indicator(type="ml", severity="medium", message="Language model detected suspicious patterns", source="ml_predict"))
        
    # Brand Impersonation check
    brand_domains = {
        "google": ["google.com", "googlemail.com"],
        "paypal": ["paypal.com", "paypal-security.com"],
        "docusign": ["docusign.com"],
        "microsoft": ["microsoft.com", "office365.com"],
        "netflix": ["netflix.com"],
        "amazon": ["amazon.com"],
    }
    
    for brand, allowed_domains in brand_domains.items():
        if brand in text_content_lower:
            if sender_domain in public_webmail_domains or (sender_domain and sender_domain not in allowed_domains):
                content_score += 45
                indicators.append(Indicator(
                    type="domain",
                    severity="high",
                    message=f"Brand Impersonation: Email references '{brand.capitalize()}' but is sent from a public or mismatched domain ({sender_domain})",
                    value=sender,
                    source="risk_engine"
                ))
                break
                
    # Add trigger phrases contribution to content score
    if trigger_phrases:
        content_score += min(len(trigger_phrases) * 10, 30)
        
    content_score = min(content_score, 100)

    # 3. URL SCORE CALCULATION
    url_score = 0
    for url in urls:
        if url.risk_level == "high":
            url_score += 40
            indicators.append(Indicator(type="url", severity="high", message=f"Suspicious URL detected: {url.domain}", value=url.url, source="url_extractor"))
            
    if threat_intel.virustotal and threat_intel.virustotal.status == "available":
        if threat_intel.virustotal.malicious and threat_intel.virustotal.malicious > 0:
            url_score += 50
            indicators.append(Indicator(type="threat_intelligence", severity="critical", message="URL associated with known malicious activity on VirusTotal", source="virustotal"))
            
    if threat_intel.phishtank and threat_intel.phishtank.status == "available":
        if threat_intel.phishtank.is_phishing:
            url_score += 50
            indicators.append(Indicator(type="threat_intelligence", severity="critical", message="URL confirmed as active phishing on PhishTank", source="phishtank"))

    if threat_intel.urlscan and threat_intel.urlscan.status == "available":
        if threat_intel.urlscan.malicious:
            url_score += 50
            indicators.append(Indicator(type="threat_intelligence", severity="high", message="URL flagged as malicious by urlscan.io", source="urlscan"))
            
    url_score = min(url_score, 100)

    # 4. OVERALL RISK AGGREGATION
    # Weigh components, but guarantee high score if any single component is critical
    base_weight = int(0.20 * header_score + 0.45 * content_score + 0.35 * url_score)
    max_component = max(header_score, content_score, url_score)
    
    risk_score = max(base_weight, int(0.85 * max_component))
    risk_score = min(max(risk_score, 10), 100)

    # 5. GENAI-WRITTEN PHISHING HEURISTIC
    # GenAI emails have perfect grammar/clean formatting, but fail infrastructure authentications.
    # We trigger this when content_score is high AND authentication has failed or brand is impersonated.
    is_genai_phishing = False
    if content_score >= 50:
        # Check if auth failed or brand was impersonated
        has_auth_fail = auth_result.spf == "fail" or auth_result.dmarc == "fail"
        has_brand_spoof = any(ind.type == "domain" for ind in indicators)
        if has_auth_fail or has_brand_spoof:
            is_genai_phishing = True
            indicators.append(Indicator(
                type="heuristic",
                severity="medium",
                message="GenAI-Written Phishing Signature: High-fidelity language profile combined with spoofed infrastructure.",
                source="risk_engine"
            ))

    # Determine final classification
    if risk_score > 60:
        classification = "phishing"
        confidence = max(0.85, ml_result.confidence)
    elif risk_score > 30:
        classification = "suspicious"
        confidence = max(0.60, ml_result.confidence)
    else:
        classification = "legitimate"
        confidence = max(0.75, ml_result.confidence)
        
    return risk_score, classification, confidence, indicators, header_score, content_score, url_score, is_genai_phishing, trigger_phrases
