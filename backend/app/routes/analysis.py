from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

# Database imports
from database.database import get_db
from database.models import Analysis, Indicator

# Schema imports
from backend.app.schemas.analysis import (
    AnalyzeRequest, AnalyzeResponse, HistoryResponse, HistoryItem,
    ReportResponse, ReportSummary, ReportIndicator, MLAnalysis,
    EmailAuthentication, URLAnalysis, ThreatIntelligence, VirusTotalData,
    PhishTankData, UrlScanData, Geolocation, Indicator as IndSchema, HopItem
)

# Services imports
from backend.app.services.analyzer import run_analysis_pipeline

router = APIRouter()

@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_email(request: AnalyzeRequest, db: Session = Depends(get_db)):
    """Run analysis pipeline and return relational results."""
    try:
        response = await run_analysis_pipeline(request, db)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis pipeline execution failed: {e}")

@router.get("/analysis/{analysis_id}", response_model=AnalyzeResponse)
def get_analysis(analysis_id: str, db: Session = Depends(get_db)):
    """Retrieve full analysis report from normalized relational tables."""
    record = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not record:
        raise HTTPException(status_code=404, detail={
            "error": {
                "code": "ANALYSIS_NOT_FOUND",
                "message": f"Analysis {analysis_id} was not found."
            }
        })
        
    # 1. Reconstruct ML result
    ml_data = MLAnalysis(
        prediction=record.ml_result.prediction,
        confidence=record.ml_result.confidence
    ) if record.ml_result else MLAnalysis(prediction="unknown", confidence=0.0)
    
    # 2. Reconstruct Auth
    auth_data = EmailAuthentication(
        spf=record.email_authentication.spf,
        dkim=record.email_authentication.dkim,
        dmarc=record.email_authentication.dmarc,
        checked_domain=record.email_authentication.checked_domain
    ) if record.email_authentication else EmailAuthentication(spf="none", dkim="unknown", dmarc="fail")
    
    # 3. Reconstruct URLs
    urls_data = [
        URLAnalysis(
            url=u.url,
            domain=u.domain,
            risk_level=u.risk_level,
            reputation_score=u.reputation_score
        ) for u in record.urls
    ]
    
    # 4. Reconstruct Indicators
    indicators_data = [
        IndSchema(
            type=ind.type,
            severity=ind.severity,
            message=ind.message,
            value=ind.value,
            source=ind.source
        ) for ind in record.indicators
    ]
    
    # 5. Reconstruct Threat Intelligence
    vt_data = VirusTotalData(status="unavailable")
    pt_data = PhishTankData(status="unavailable")
    us_data = UrlScanData(status="unavailable")
    
    for ti in record.threat_intelligence:
        if ti.provider == "virustotal":
            vt_data = VirusTotalData(
                status=ti.status,
                malicious=ti.malicious_count,
                suspicious=ti.suspicious_count,
                harmless=ti.raw_response.get("harmless") if ti.raw_response else None
            )
        elif ti.provider == "phishtank":
            pt_data = PhishTankData(
                status=ti.status,
                is_phishing=ti.raw_response.get("is_phishing") if ti.raw_response else None
            )
        elif ti.provider == "urlscan":
            us_data = UrlScanData(
                status=ti.status,
                malicious=ti.raw_response.get("malicious") if ti.raw_response else None
            )
            
    threat_intel = ThreatIntelligence(
        virustotal=vt_data,
        phishtank=pt_data,
        urlscan=us_data
    )
    
    # 6. Reconstruct Geolocation (Hops & Landing Page)
    hops_rec = [g for g in record.geo_locations if g.location_type == "hop"]
    hops_rec.sort(key=lambda x: x.hop_index or 0)
    hop_chain_data = [
        HopItem(
            hop_index=h.hop_index if h.hop_index is not None else 0,
            ip_address=h.ip_address if h.ip_address else "0.0.0.0",
            country=h.country if h.country else "Unknown",
            city=h.city if h.city else "Unknown",
            isp=h.isp if h.isp else "Unknown",
            latitude=h.latitude if h.latitude is not None else 0.0,
            longitude=h.longitude if h.longitude is not None else 0.0,
            is_origin=h.is_origin if h.is_origin is not None else False
        ) for h in hops_rec
    ]

    landing_rec = [g for g in record.geo_locations if g.location_type == "landing_page"]
    geo_rec = landing_rec[0] if landing_rec else (record.geo_locations[0] if record.geo_locations else None)
    geo_data = Geolocation(
        ip_address=geo_rec.ip_address if geo_rec else "0.0.0.0",
        country=geo_rec.country if geo_rec else "Unknown",
        city=geo_rec.city if geo_rec else "Unknown",
        isp=geo_rec.isp if geo_rec else "Unknown",
        latitude=geo_rec.latitude if geo_rec else 0.0,
        longitude=geo_rec.longitude if geo_rec else 0.0
    )
    
    # 7. Extract Recommendation
    recommendation = "Do not click links or provide credentials. Report immediately."
    if record.risk_score <= 30:
        recommendation = "No significant threats detected."
    elif record.risk_score <= 60:
        recommendation = "Exercise caution. Verify the sender's identity through other channels."
        
    campaign_matches_count = db.query(Analysis).filter_by(campaign_id=record.campaign_id).count() - 1 if record.campaign_id else 0
    campaign_matches_count = max(0, campaign_matches_count)

    return AnalyzeResponse(
        analysis_id=record.id,
        status=record.status,
        classification=record.classification,
        risk_score=record.risk_score,
        confidence=record.confidence if record.confidence else 0.0,
        header_score=record.header_score or 0,
        content_score=record.content_score or 0,
        url_score=record.url_score or 0,
        is_genai_phishing=record.is_genai_phishing or False,
        campaign_id=record.campaign_id,
        campaign_matches_count=campaign_matches_count,
        trigger_phrases=record.trigger_phrases or [],
        hop_chain=hop_chain_data,
        ml_analysis=ml_data,
        email_authentication=auth_data,
        urls=urls_data,
        threat_intelligence=threat_intel,
        geolocation=geo_data,
        indicators=indicators_data,
        recommendation=recommendation,
        created_at=record.created_at
    )

@router.get("/history", response_model=HistoryResponse)
def get_history(
    limit: int = Query(10, ge=1, le=100), 
    offset: int = Query(0, ge=0),
    classification: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Retrieve list of historical analysis items."""
    query = db.query(Analysis)
    if classification:
        query = query.filter(Analysis.classification == classification)
        
    total = query.count()
    records = query.order_by(Analysis.created_at.desc()).offset(offset).limit(limit).all()
    
    items = [
        HistoryItem(
            analysis_id=r.id,
            classification=r.classification,
            risk_score=r.risk_score,
            confidence=r.confidence if r.confidence else 0.0,
            created_at=r.created_at
        ) for r in records
    ]
    
    return HistoryResponse(total=total, items=items)

@router.get("/analysis/{analysis_id}/report", response_model=ReportResponse)
def get_report(analysis_id: str, db: Session = Depends(get_db)):
    """Retrieve detailed explainable forensic reports for judges or analysts."""
    record = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Analysis not found")
        
    severity = "low"
    if record.risk_score > 80:
        severity = "critical"
    elif record.risk_score > 60:
        severity = "high"
    elif record.risk_score > 40:
        severity = "medium"
        
    summary = ReportSummary(
        classification=record.classification,
        risk_score=record.risk_score,
        severity=severity
    )
    
    findings = [ind.message for ind in record.indicators]
    indicators_report = [
        ReportIndicator(
            type=ind.type,
            value=ind.value if ind.value else "Detected",
            severity=ind.severity
        ) for ind in record.indicators
    ]
    
    recommendation = "Do not click links or provide credentials. Report immediately."
    if record.risk_score <= 30:
        recommendation = "No significant threats detected."
    elif record.risk_score <= 60:
        recommendation = "Exercise caution. Verify the sender's identity through other channels."
        
    return ReportResponse(
        analysis_id=record.id,
        summary=summary,
        findings=findings,
        indicators=indicators_report,
        recommendation=[recommendation]
    )

@router.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "phishing-investigator",
        "version": "1.0.0"
    }
