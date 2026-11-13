import sys
import os
from datetime import datetime, timezone

# Add parent directory to sys.path to enable direct imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database import SessionLocal, engine, Base
from database.models import (
    Analysis, EmailData, MLResult, EmailAuthentication,
    URL, Indicator, ThreatIntelligence, GeoLocation
)

def seed_database():
    print("Recreating database tables...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        print("Seeding database with demo cases...")
        
        # --- CASE 1: Obvious Phishing ---
        anl1 = Analysis(
            id="ANL-DEMO-001",
            classification="phishing",
            risk_score=95,
            confidence=0.98,
            status="completed",
            created_at=datetime.now(timezone.utc)
        )
        db.add(anl1)
        db.commit()
        
        email1 = EmailData(
            analysis_id=anl1.id,
            sender="billing-security@paypal-security.com",
            subject="Urgent: Your account has been suspended!",
            body="Dear Customer, we detected unauthorized activity on your PayPal account. Click http://paypal-security.com/login to verify your identity immediately or your account will be deleted permanently.",
            headers={"received": "from mail.paypal-security.com", "return-path": "bounce@paypal-security.com"}
        )
        ml1 = MLResult(
            analysis_id=anl1.id,
            prediction="phishing",
            confidence=0.98,
            model_name="tfidf_gradient_boosting",
            model_version="1.0"
        )
        auth1 = EmailAuthentication(
            analysis_id=anl1.id,
            spf="fail",
            dkim="neutral",
            dmarc="fail",
            checked_domain="paypal-security.com"
        )
        url1 = URL(
            analysis_id=anl1.id,
            url="http://paypal-security.com/login",
            domain="paypal-security.com",
            ip_address="104.21.43.120",
            risk_level="high",
            reputation_score=15
        )
        ind1_1 = Indicator(
            analysis_id=anl1.id,
            type="ml",
            severity="high",
            message="Language model detected strong phishing patterns",
            source="ml_engine"
        )
        ind1_2 = Indicator(
            analysis_id=anl1.id,
            type="url",
            severity="high",
            message="Suspicious URL detected: paypal-security.com",
            source="url_analyzer"
        )
        ind1_3 = Indicator(
            analysis_id=anl1.id,
            type="authentication",
            severity="high",
            message="DMARC authentication failed",
            source="dns_analyzer"
        )
        ti1 = ThreatIntelligence(
            analysis_id=anl1.id,
            provider="virustotal",
            status="available",
            malicious_count=14,
            suspicious_count=3,
            raw_response={"malicious": 14, "suspicious": 3}
        )
        geo1 = GeoLocation(
            analysis_id=anl1.id,
            ip_address="104.21.43.120",
            country="Netherlands",
            city="Amsterdam",
            isp="Cloudflare Inc. / Hostinger",
            latitude=52.3676,
            longitude=4.9041,
            provider="cached",
            status="success"
        )
        db.add_all([email1, ml1, auth1, url1, ind1_1, ind1_2, ind1_3, ti1, geo1])
        
        # --- CASE 2: Legitimate Email ---
        anl2 = Analysis(
            id="ANL-DEMO-002",
            classification="legitimate",
            risk_score=5,
            confidence=0.95,
            status="completed",
            created_at=datetime.now(timezone.utc)
        )
        db.add(anl2)
        db.commit()
        
        email2 = EmailData(
            analysis_id=anl2.id,
            sender="notifications@github.com",
            subject="GitHub: Password changed successfully",
            body="Hi user, this is to inform you that your GitHub account password was recently changed. If this wasn't you, secure your account.",
            headers={"received": "from mail.github.com", "return-path": "noreply@github.com"}
        )
        ml2 = MLResult(
            analysis_id=anl2.id,
            prediction="legitimate",
            confidence=0.95,
            model_name="tfidf_gradient_boosting",
            model_version="1.0"
        )
        auth2 = EmailAuthentication(
            analysis_id=anl2.id,
            spf="pass",
            dkim="pass",
            dmarc="pass",
            checked_domain="github.com"
        )
        db.add_all([email2, ml2, auth2])

        # --- CASE 3: Sophisticated Phishing ---
        anl3 = Analysis(
            id="ANL-DEMO-003",
            classification="suspicious",
            risk_score=75,
            confidence=0.72,
            status="completed",
            created_at=datetime.now(timezone.utc)
        )
        db.add(anl3)
        db.commit()
        
        email3 = EmailData(
            analysis_id=anl3.id,
            sender="executive-ceo@googlemail.com",
            subject="Quick Request - Are you at your desk?",
            body="I am in a meeting. Need you to purchase 5 Apple gift cards for a client immediately and send me the codes.",
            headers={"received": "from mail.google.com", "return-path": "executive-ceo@googlemail.com"}
        )
        ml3 = MLResult(
            analysis_id=anl3.id,
            prediction="phishing",
            confidence=0.72,
            model_name="tfidf_gradient_boosting",
            model_version="1.0"
        )
        auth3 = EmailAuthentication(
            analysis_id=anl3.id,
            spf="pass",
            dkim="pass",
            dmarc="pass",
            checked_domain="googlemail.com"
        )
        ind3_1 = Indicator(
            analysis_id=anl3.id,
            type="domain",
            severity="high",
            message="Brand Impersonation: Email references 'Google' but is sent from a public or mismatched domain (googlemail.com)",
            source="risk_engine"
        )
        ind3_2 = Indicator(
            analysis_id=anl3.id,
            type="header",
            severity="medium",
            message="Suspicious Sender: Public webmail account sending executive/CEO financial request",
            source="risk_engine"
        )
        db.add_all([email3, ml3, auth3, ind3_1, ind3_2])
        
        db.commit()
        print("Database seeded successfully with 3 demo analyses!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
