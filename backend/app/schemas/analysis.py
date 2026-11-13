from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime

# --- Request Schemas ---

class AttachmentMetadata(BaseModel):
    filename: str
    content_type: str
    size: int

class AnalyzeRequest(BaseModel):
    raw_email: str = Field(..., description="Full EML or raw pasted email contents")

# --- Response Schemas ---

class MLAnalysis(BaseModel):
    prediction: str
    confidence: float

class EmailAuthentication(BaseModel):
    spf: str
    dkim: str
    dmarc: str
    checked_domain: Optional[str] = None

class URLAnalysis(BaseModel):
    url: str
    domain: str
    risk_level: str
    reputation_score: int
    ip_address: Optional[str] = None

class VirusTotalData(BaseModel):
    status: str
    malicious: Optional[int] = None
    suspicious: Optional[int] = None
    harmless: Optional[int] = None

class PhishTankData(BaseModel):
    status: str
    is_phishing: Optional[bool] = None

class UrlScanData(BaseModel):
    status: str
    malicious: Optional[bool] = None

class ThreatIntelligence(BaseModel):
    virustotal: Optional[VirusTotalData] = None
    phishtank: Optional[PhishTankData] = None
    urlscan: Optional[UrlScanData] = None

class Geolocation(BaseModel):
    ip_address: str
    country: Optional[str] = None
    city: Optional[str] = None
    isp: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class Indicator(BaseModel):
    type: str
    severity: str
    message: str
    value: Optional[str] = None
    source: Optional[str] = None

class HopItem(BaseModel):
    hop_index: int
    ip_address: str
    country: Optional[str] = None
    city: Optional[str] = None
    isp: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_origin: bool

class AnalyzeResponse(BaseModel):
    analysis_id: str
    status: str
    classification: str
    risk_score: int
    confidence: float
    header_score: int
    content_score: int
    url_score: int
    is_genai_phishing: bool
    campaign_id: Optional[str] = None
    campaign_matches_count: int
    trigger_phrases: List[str]
    hop_chain: List[HopItem]
    ml_analysis: MLAnalysis
    email_authentication: EmailAuthentication
    urls: List[URLAnalysis]
    threat_intelligence: ThreatIntelligence
    geolocation: Geolocation
    indicators: List[Indicator]
    recommendation: str
    created_at: datetime

class HistoryItem(BaseModel):
    analysis_id: str
    classification: str
    risk_score: int
    confidence: float
    created_at: datetime

class HistoryResponse(BaseModel):
    total: int
    items: List[HistoryItem]

class ReportSummary(BaseModel):
    classification: str
    risk_score: int
    severity: str

class ReportIndicator(BaseModel):
    type: str
    value: str
    severity: str

class ReportResponse(BaseModel):
    analysis_id: str
    summary: ReportSummary
    findings: List[str]
    indicators: List[ReportIndicator]
    recommendation: List[str]
