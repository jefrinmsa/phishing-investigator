import sys
import os
from datetime import datetime, timezone
import uuid
from sqlalchemy.orm import Session
import logging
from typing import Dict, Any, List, Tuple, Optional
import hashlib

# Ensure root monorepo is in Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

# Schema imports
from backend.app.schemas.analysis import (
    AnalyzeRequest, AnalyzeResponse, MLAnalysis, EmailAuthentication as AuthSchema,
    URLAnalysis, ThreatIntelligence as ThreatSchema, VirusTotalData, PhishTankData, UrlScanData,
    Geolocation as GeoSchema, Indicator as IndSchema, HopItem
)

# Root logic imports
from ml.predict import predict_email
from security.url_extractor import extract_urls, normalize_url
from security.email_auth import analyze_email_authentication
from security.header_parser import parse_raw_email, extract_received_ips
from threat_intel.virustotal import get_virustotal_report
from threat_intel.phishtank import get_phishtank_report
from threat_intel.urlscan import get_urlscan_report
from threat_intel.geoip import get_geoip_data, get_ip_geoip_data

# Services imports
from backend.app.services.risk_engine import calculate_risk
from backend.app.services.report_engine import generate_recommendation

# Database model imports
from database.models import (
    Analysis, EmailData, MLResult, EmailAuthentication,
    URL, Indicator, ThreatIntelligence, GeoLocation
)

def find_campaign_matches(
    db: Session,
    sender: str,
    body: str,
    originating_ip: Optional[str]
) -> Tuple[Optional[str], List[str]]:
    """
    Queries past database analyses to identify campaigns sharing sender domains,
    originating IPs, or identical template body hashes.
    """
    from database.models import EmailData, GeoLocation, Analysis
    
    sender_domain = sender.split("@")[-1].lower() if "@" in sender else ""
    body_hash = hashlib.sha256(body.encode("utf-8", errors="ignore")).hexdigest()
    
    matching_ids = set()
    
    # 1. Match identical body template hash
    past_emails = db.query(EmailData).order_by(EmailData.created_at.desc()).limit(150).all()
    for pe in past_emails:
        pe_body_hash = hashlib.sha256(pe.body.encode("utf-8", errors="ignore")).hexdigest()
        if pe_body_hash == body_hash:
            matching_ids.add(pe.analysis_id)
            continue
            
        # 2. Match sender domain + originating IP
        pe_domain = pe.sender.split("@")[-1].lower() if "@" in pe.sender else ""
        if pe_domain == sender_domain and sender_domain not in ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "protonmail.com"]:
            pe_origin_geo = db.query(GeoLocation).filter_by(analysis_id=pe.analysis_id, is_origin=True).first()
            if pe_origin_geo and originating_ip and pe_origin_geo.ip_address == originating_ip:
                matching_ids.add(pe.analysis_id)
                
    # 3. Match identical originating IP
    if originating_ip:
        ip_matches = db.query(GeoLocation).filter_by(ip_address=originating_ip, is_origin=True).limit(50).all()
        for ipm in ip_matches:
            matching_ids.add(ipm.analysis_id)
            
    matches_list = list(matching_ids)
    
    # Resolve or create campaign ID
    campaign_id = None
    if matches_list:
        campaign_check = db.query(Analysis).filter(Analysis.id.in_(matches_list)).filter(Analysis.campaign_id.isnot(None)).first()
        if campaign_check:
            campaign_id = campaign_check.campaign_id
        else:
            campaign_id = f"CMP-{hashlib.md5(sender_domain.encode()).hexdigest()[:8].upper()}"
    
    return campaign_id, matches_list

from typing import Optional

async def run_analysis_pipeline(request: AnalyzeRequest, db: Session) -> AnalyzeResponse:
    """Orchestrates the advanced email parsing, multi-hop geolocating, scoring, and correlation pipeline."""
    
    analysis_id = f"ANL-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
    
    # 1. Parse Raw EML / pasted text content
    parsed = parse_raw_email(request.raw_email)
    sender = parsed["from"]
    subject = parsed["subject"]
    body = parsed["body"]
    received_headers = parsed["received"]
    headers = parsed["headers"]
    
    # 2. Run ML Content Prediction
    ml_output = predict_email(subject, body)
    ml_result_schema = MLAnalysis(
        prediction=ml_output["prediction"],
        confidence=ml_output["confidence"]
    )
    
    # 3. Extract and Normalize URLs
    raw_urls = extract_urls(body)
    urls_schema = []
    
    for r_url in raw_urls[:5]:  # Limit to 5 URLs
        norm = normalize_url(r_url)
        risk_level = "low"
        reputation_score = 95
        if "login" in r_url or "verify" in r_url or "secure" in r_url or "update" in r_url:
            risk_level = "high"
            reputation_score = 15
            
        urls_schema.append(URLAnalysis(
            url=norm["url"],
            domain=norm["domain"],
            risk_level=risk_level,
            reputation_score=reputation_score
        ))
        
    # 4. Check Email Authentication (SPF/DKIM/DMARC)
    auth_output = analyze_email_authentication(sender)
    # Override with Authentication-Results parsed headers if present in EML
    if parsed["spf"] != "none":
        auth_output["spf"] = parsed["spf"]
    if parsed["dkim"] != "unknown":
        auth_output["dkim"] = parsed["dkim"]
    if parsed["dmarc"] != "none":
        auth_output["dmarc"] = parsed["dmarc"]
        
    auth_schema = AuthSchema(
        spf=auth_output["spf"],
        dkim=auth_output["dkim"],
        dmarc=auth_output["dmarc"],
        checked_domain=auth_output["checked_domain"]
    )
    
    # 5. Geolocation Lookup (Multi-hop IPs & Landing Page URL)
    received_ips = extract_received_ips(received_headers)
    hop_chain_schema = []
    db_geos = []
    
    for idx, ip in enumerate(received_ips):
        is_origin = (idx == 0)  # Chronologically bottom-most public IP is source origin
        hop_geo = get_ip_geoip_data(ip)
        
        hop_item = HopItem(
            hop_index=idx,
            ip_address=ip,
            country=hop_geo.get("country", "Unknown"),
            city=hop_geo.get("city", "Unknown"),
            isp=hop_geo.get("isp", "Unknown"),
            latitude=hop_geo.get("latitude", 0.0),
            longitude=hop_geo.get("longitude", 0.0),
            is_origin=is_origin
        )
        hop_chain_schema.append(hop_item)
        
        db_geo = GeoLocation(
            analysis_id=analysis_id,
            ip_address=ip,
            country=hop_geo.get("country"),
            city=hop_geo.get("city"),
            isp=hop_geo.get("isp"),
            latitude=hop_geo.get("latitude"),
            longitude=hop_geo.get("longitude"),
            provider=hop_geo.get("provider", "unknown"),
            status=hop_geo.get("status", "fail"),
            hop_index=idx,
            is_origin=is_origin,
            location_type="hop"
        )
        db_geos.append(db_geo)
        
    # Geolocate the landing page domain (first URL)
    primary_domain = urls_schema[0].domain if urls_schema else None
    landing_geo_schema = None
    
    if primary_domain:
        landing_geo = get_geoip_data(primary_domain)
        landing_geo_schema = GeoSchema(
            ip_address=landing_geo.get("ip", "0.0.0.0"),
            country=landing_geo.get("country", "Unknown"),
            city=landing_geo.get("city", "Unknown"),
            isp=landing_geo.get("isp", "Unknown"),
            latitude=landing_geo.get("latitude", 0.0),
            longitude=landing_geo.get("longitude", 0.0)
        )
        
        db_landing = GeoLocation(
            analysis_id=analysis_id,
            ip_address=landing_geo.get("ip"),
            country=landing_geo.get("country"),
            city=landing_geo.get("city"),
            isp=landing_geo.get("isp"),
            latitude=landing_geo.get("latitude"),
            longitude=landing_geo.get("longitude"),
            provider=landing_geo.get("provider", "unknown"),
            status=landing_geo.get("status", "fail"),
            hop_index=-1,
            is_origin=False,
            location_type="landing_page"
        )
        db_geos.append(db_landing)
    else:
        # Fallback Geolocation schema to originating hop or 0.0.0.0
        if hop_chain_schema:
            origin = hop_chain_schema[0]
            landing_geo_schema = GeoSchema(
                ip_address=origin.ip_address,
                country=origin.country,
                city=origin.city,
                isp=origin.isp,
                latitude=origin.latitude,
                longitude=origin.longitude
            )
        else:
            landing_geo_schema = GeoSchema(
                ip_address="0.0.0.0",
                country="Unknown",
                city="Unknown",
                isp="Unknown",
                latitude=0.0,
                longitude=0.0
            )

    # 6. Threat Intelligence Lookup
    vt_data = VirusTotalData(status="unavailable")
    pt_data = PhishTankData(status="unavailable")
    us_data = UrlScanData(status="unavailable")
    
    if urls_schema:
        primary_url = urls_schema[0]
        vt_res = get_virustotal_report(primary_url.url, primary_url.domain)
        pt_res = get_phishtank_report(primary_url.url, primary_url.domain)
        us_res = get_urlscan_report(primary_url.url, primary_url.domain)
        
        if vt_res.get("status") == "available":
            vt_data = VirusTotalData(
                status="available",
                malicious=vt_res.get("malicious"),
                suspicious=vt_res.get("suspicious"),
                harmless=vt_res.get("harmless")
            )
        if pt_res.get("status") == "available":
            pt_data = PhishTankData(
                status="available",
                is_phishing=pt_res.get("is_phishing")
            )
        if us_res.get("status") == "available":
            us_data = UrlScanData(
                status="available",
                malicious=us_res.get("malicious")
            )
            
    threat_intel_schema = ThreatSchema(
        virustotal=vt_data,
        phishtank=pt_data,
        urlscan=us_data
    )
    
    # 7. Risk Engine Scoring
    risk_score, classification, confidence, indicators_schema, header_score, content_score, url_score, is_genai_phishing, trigger_phrases = calculate_risk(
        ml_result_schema,
        auth_schema,
        urls_schema,
        threat_intel_schema,
        sender,
        subject,
        body
    )
    
    # 7.5 Process attachments as indicators
    for att in parsed.get("attachments", []):
        ext = os.path.splitext(att["filename"])[-1].lower()
        severity = "low"
        message = f"Attachment parsed: {att['filename']} ({att['size']} bytes)"
        if ext in [".exe", ".scr", ".bat", ".vbs", ".js", ".zip", ".rar", ".jar", ".cab"]:
            severity = "critical"
            message = f"CRITICAL: Suspicious executable/archive attachment ({att['filename']}). SHA256: {att['sha256'][:16]}..."
        elif ext in [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".xlsm"]:
            severity = "medium"
            message = f"Warning: Document attachment ({att['filename']}). SHA256: {att['sha256'][:16]}..."
            
        indicators_schema.append(IndSchema(
            type="attachment",
            severity=severity,
            message=message,
            value=f"Filename: {att['filename']} | SHA256: {att['sha256']} | MD5: {att['md5']}",
            source="attachment_parser"
        ))
        
    # 8. Campaign Correlation
    originating_ip = hop_chain_schema[0].ip_address if hop_chain_schema else None
    campaign_id, campaign_matches = find_campaign_matches(db, sender, body, originating_ip)
    
    # 9. Recommendation
    recommendation = generate_recommendation(classification, risk_score)
    
    # 10. Relational Database Persistence
    db_analysis = Analysis(
        id=analysis_id,
        classification=classification,
        risk_score=risk_score,
        confidence=confidence,
        header_score=header_score,
        content_score=content_score,
        url_score=url_score,
        is_genai_phishing=is_genai_phishing,
        campaign_id=campaign_id,
        trigger_phrases=trigger_phrases,
        status="completed",
        created_at=datetime.now(timezone.utc)
    )
    db.add(db_analysis)
    db.commit()  # Commit central analysis first
    
    db_email = EmailData(
        analysis_id=analysis_id,
        sender=sender,
        subject=subject,
        body=body,
        headers=headers,
        raw_email=request.raw_email
    )
    
    db_ml = MLResult(
        analysis_id=analysis_id,
        prediction=ml_result_schema.prediction,
        confidence=ml_result_schema.confidence,
        model_name="tfidf_gradient_boosting",
        model_version="1.0"
    )
    
    db_auth = EmailAuthentication(
        analysis_id=analysis_id,
        spf=auth_schema.spf,
        dkim=auth_schema.dkim,
        dmarc=auth_schema.dmarc,
        checked_domain=auth_schema.checked_domain
    )
    
    db.add_all([db_email, db_ml, db_auth])
    
    # Save URL structures
    for idx, u_schema in enumerate(urls_schema):
        # Tie resolved IP of landing page to primary URL record
        ip_addr = landing_geo_schema.ip_address if (idx == 0 and landing_geo_schema) else None
        db_url = URL(
            analysis_id=analysis_id,
            url=u_schema.url,
            domain=u_schema.domain,
            ip_address=ip_addr,
            risk_level=u_schema.risk_level,
            reputation_score=u_schema.reputation_score
        )
        db.add(db_url)
        
    # Save indicators timeline
    for ind in indicators_schema:
        db_ind = Indicator(
            analysis_id=analysis_id,
            type=ind.type,
            severity=ind.severity,
            message=ind.message,
            value=ind.value,
            source=ind.source
        )
        db.add(db_ind)
        
    # Save Threat Intel logs
    if vt_data.status == "available":
        db_vt = ThreatIntelligence(
            analysis_id=analysis_id,
            provider="virustotal",
            status=vt_data.status,
            malicious_count=vt_data.malicious,
            suspicious_count=vt_data.suspicious,
            raw_response={"malicious": vt_data.malicious, "suspicious": vt_data.suspicious, "harmless": vt_data.harmless}
        )
        db.add(db_vt)
        
    if pt_data.status == "available":
        db_pt = ThreatIntelligence(
            analysis_id=analysis_id,
            provider="phishtank",
            status=pt_data.status,
            raw_response={"is_phishing": pt_data.is_phishing}
        )
        db.add(db_pt)
        
    if us_data.status == "available":
        db_us = ThreatIntelligence(
            analysis_id=analysis_id,
            provider="urlscan",
            status=us_data.status,
            raw_response={"malicious": us_data.malicious}
        )
        db.add(db_us)
        
    # Save all Geolocations (Hops + Landing page)
    db.add_all(db_geos)
    
    db.commit()
    
    return AnalyzeResponse(
        analysis_id=analysis_id,
        status="completed",
        classification=classification,
        risk_score=risk_score,
        confidence=confidence,
        header_score=header_score,
        content_score=content_score,
        url_score=url_score,
        is_genai_phishing=is_genai_phishing,
        campaign_id=campaign_id,
        campaign_matches_count=len(campaign_matches),
        trigger_phrases=trigger_phrases,
        hop_chain=hop_chain_schema,
        ml_analysis=ml_result_schema,
        email_authentication=auth_schema,
        urls=urls_schema,
        threat_intelligence=threat_intel_schema,
        geolocation=landing_geo_schema,
        indicators=indicators_schema,
        recommendation=recommendation,
        created_at=db_analysis.created_at
    )
