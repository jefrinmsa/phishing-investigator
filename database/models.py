import uuid
from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text, JSON, Boolean
from sqlalchemy.orm import relationship
from database.database import Base
from datetime import datetime, timezone

def generate_uuid():
    return str(uuid.uuid4())

class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    classification = Column(String, nullable=False)
    risk_score = Column(Integer, nullable=False)
    confidence = Column(Float, nullable=True)
    header_score = Column(Integer, default=0)
    content_score = Column(Integer, default=0)
    url_score = Column(Integer, default=0)
    is_genai_phishing = Column(Boolean, default=False)
    campaign_id = Column(String(100), nullable=True)
    trigger_phrases = Column(JSON, nullable=True)
    status = Column(String, nullable=False)  # processing/completed/failed
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    email_data = relationship("EmailData", uselist=False, back_populates="analysis", cascade="all, delete-orphan")
    ml_result = relationship("MLResult", uselist=False, back_populates="analysis", cascade="all, delete-orphan")
    email_authentication = relationship("EmailAuthentication", uselist=False, back_populates="analysis", cascade="all, delete-orphan")
    urls = relationship("URL", back_populates="analysis", cascade="all, delete-orphan")
    indicators = relationship("Indicator", back_populates="analysis", cascade="all, delete-orphan")
    threat_intelligence = relationship("ThreatIntelligence", back_populates="analysis", cascade="all, delete-orphan")
    geo_locations = relationship("GeoLocation", back_populates="analysis", cascade="all, delete-orphan")

class EmailData(Base):
    __tablename__ = "email_data"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    analysis_id = Column(String, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    sender = Column(String(320), nullable=False)
    subject = Column(String(500), nullable=False)
    body = Column(Text, nullable=False)
    headers = Column(JSON, nullable=True)
    raw_email = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    analysis = relationship("Analysis", back_populates="email_data")

class MLResult(Base):
    __tablename__ = "ml_results"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    analysis_id = Column(String, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    prediction = Column(String(20), nullable=False)
    confidence = Column(Float, nullable=False)
    model_name = Column(String(100), nullable=False)
    model_version = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    analysis = relationship("Analysis", back_populates="ml_result")

class EmailAuthentication(Base):
    __tablename__ = "email_authentication"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    analysis_id = Column(String, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    spf = Column(String(20), nullable=False)
    dkim = Column(String(20), nullable=False)
    dmarc = Column(String(20), nullable=False)
    checked_domain = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    analysis = relationship("Analysis", back_populates="email_authentication")

class URL(Base):
    __tablename__ = "urls"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    analysis_id = Column(String, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    url = Column(Text, nullable=False)
    domain = Column(String(255), nullable=True)
    ip_address = Column(String(45), nullable=True)
    risk_level = Column(String(20), nullable=True)
    reputation_score = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    analysis = relationship("Analysis", back_populates="urls")

class Indicator(Base):
    __tablename__ = "indicators"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    analysis_id = Column(String, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    type = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)
    message = Column(Text, nullable=False)
    value = Column(Text, nullable=True)
    source = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    analysis = relationship("Analysis", back_populates="indicators")

class ThreatIntelligence(Base):
    __tablename__ = "threat_intelligence"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    analysis_id = Column(String, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    indicator_id = Column(String, nullable=True)
    provider = Column(String(50), nullable=False)
    status = Column(String(20), nullable=False)
    malicious_count = Column(Integer, nullable=True)
    suspicious_count = Column(Integer, nullable=True)
    raw_response = Column(JSON, nullable=True)
    checked_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    analysis = relationship("Analysis", back_populates="threat_intelligence")

class GeoLocation(Base):
    __tablename__ = "geo_locations"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    analysis_id = Column(String, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    ip_address = Column(String(45), nullable=True)
    country = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    isp = Column(String(255), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    provider = Column(String(50), nullable=True)
    status = Column(String(20), nullable=True)
    hop_index = Column(Integer, nullable=True)
    is_origin = Column(Boolean, default=False)
    location_type = Column(String(50), default="hop")  # "hop" or "landing_page"
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    analysis = relationship("Analysis", back_populates="geo_locations")
