Absolutely. For this project, the architecture document should be technical enough for implementation but also clean enough to show judges. I’d structure it around the actual 12-hour prototype rather than designing an over-engineered production system.

Architecture Documentation — AI-Powered Phishing Investigation Platform
1. System Overview

The proposed system is an AI-powered phishing email detection and investigation platform designed to analyze suspicious emails using multiple independent evidence sources.

Unlike a conventional phishing classifier that produces only a binary prediction, the platform combines:

Machine-learning-based email classification
URL and domain analysis
SPF/DKIM/DMARC verification
Threat-intelligence enrichment
IP geolocation
Risk-score aggregation
Explainable forensic reporting

The architecture follows a modular monolithic architecture for the prototype. All backend modules run within a single FastAPI application while maintaining clear logical boundaries between ML, security analysis, threat intelligence, geolocation, and persistence.

This approach allows the team to develop modules independently while avoiding the operational complexity of microservices during the 12-hour implementation window.

2. High-Level Architecture
                         ┌──────────────────────────┐
                         │       USER / ANALYST     │
                         └────────────┬─────────────┘
                                      │
                                      │ Email / .eml
                                      ▼
                         ┌──────────────────────────┐
                         │      REACT FRONTEND      │
                         │     React + Tailwind     │
                         └────────────┬─────────────┘
                                      │
                              REST / JSON API
                                      │
                                      ▼
                    ┌─────────────────────────────────┐
                    │          FASTAPI BACKEND        │
                    │                                 │
                    │          API Gateway            │
                    └───────────────┬─────────────────┘
                                    │
              ┌─────────────────────┼─────────────────────┐
              │                     │                     │
              ▼                     ▼                     ▼
       ┌──────────────┐      ┌──────────────┐      ┌──────────────┐
       │  ML ENGINE   │      │  FORENSICS   │      │ THREAT INTEL │
       │              │      │   ENGINE     │      │   ENGINE     │
       │ TF-IDF       │      │ URL Analysis │      │ VirusTotal   │
       │ Classifier   │      │ DNS          │      │ PhishTank    │
       │              │      │ SPF/DKIM     │      │ urlscan.io   │
       └──────┬───────┘      └──────┬───────┘      └──────┬───────┘
              │                     │                     │
              └─────────────────────┼─────────────────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │    RISK ENGINE       │
                         │                      │
                         │ Evidence Aggregation │
                         │ Risk Score 0–100     │
                         └──────────┬───────────┘
                                    │
                         ┌──────────┴───────────┐
                         ▼                      ▼
                ┌─────────────────┐     ┌──────────────────┐
                │  GEOLOCATION    │     │   REPORT ENGINE  │
                │                 │     │                  │
                │ IP → Location   │     │ Explanation      │
                │ Leaflet Map      │     │ IOCs             │
                └────────┬────────┘     │ Evidence         │
                         │              └────────┬─────────┘
                         │                       │
                         └───────────┬───────────┘
                                     ▼
                           ┌──────────────────┐
                           │   PostgreSQL     │
                           │                  │
                           │ Reports          │
                           │ Emails           │
                           │ IOCs             │
                           │ Threat Intel     │
                           └──────────────────┘
3. Architectural Style
3.1 Modular Monolith

The backend uses a modular monolithic architecture.

Instead of deploying every component independently:

ML → Microservice
DNS → Microservice
Threat Intel → Microservice
Geo → Microservice

we implement:

                FastAPI
                   │
     ┌─────────────┼─────────────┐
     │             │             │
     ML        Forensics    Threat Intel
     │             │             │
     └─────────────┼─────────────┘
                   │
             Risk Engine
                   │
              PostgreSQL
Why?

For the prototype:

Lower deployment complexity
Faster development
Easier debugging
No service-to-service networking
No Kubernetes/container orchestration requirement
Easier Git collaboration

However, each module has a defined interface so it can later be extracted into independent services.

4. Component Architecture
4.1 Presentation Layer
Technology
React
Vite
Tailwind CSS
Axios
Leaflet.js
Responsibilities

The frontend:

Accepts email input/upload
Sends analysis request
Displays risk score
Displays classification
Shows forensic evidence
Displays threat-intelligence results
Displays geographic information
Presents the final investigation report

The frontend does not perform security analysis.

All security decisions originate from the backend.

5. API Layer

FastAPI acts as the primary application interface.

React
   │
   │ POST /api/analyze
   ▼
FastAPI
   │
   ├── Validate request
   ├── Create analysis ID
   ├── Invoke analysis modules
   ├── Aggregate evidence
   └── Return JSON response
Core API
POST /api/analyze
Request
{
  "sender": "security@example.com",
  "subject": "Urgent: Verify your account",
  "body": "Click here to verify your account..."
}
Response
{
  "analysis_id": "ANL-001",
  "classification": "phishing",
  "risk_score": 94,
  "confidence": 0.96,

  "ml_analysis": {
    "prediction": "phishing",
    "confidence": 0.96
  },

  "email_authentication": {
    "spf": "fail",
    "dkim": "fail",
    "dmarc": "fail"
  },

  "urls": [
    {
      "url": "https://suspicious-domain.example",
      "risk": "high"
    }
  ],

  "threat_intelligence": {
    "virustotal": {
      "malicious": 8,
      "suspicious": 2
    }
  },

  "geolocation": {
    "country": "Example",
    "latitude": 12.34,
    "longitude": 56.78
  },

  "indicators": [
    "Suspicious URL",
    "DMARC failure",
    "Known malicious domain"
  ]
}
6. ML Detection Engine
Architecture
              Email
                │
                ▼
        Text Preprocessing
                │
                ▼
          TF-IDF Vectorizer
                │
                ▼
        ML Classification
                │
                ▼
       Phishing Probability
Initial implementation
TF-IDF
   +
Gradient Boosting / Logistic Regression

For a 12-hour prototype, the priority is reliable inference, not maximum benchmark performance.

Input
Subject
+
Email Body
Features

The model can capture:

Word frequency
Character patterns
URLs
Urgency language
Account/security terminology
Suspicious phrases
Output
{
  "prediction": "phishing",
  "confidence": 0.94
}
7. Email Forensics Engine

This module provides deterministic security evidence.

Email
 │
 ├── Header Parser
 │
 ├── URL Extractor
 │
 ├── Domain Extractor
 │
 ├── DNS Analyzer
 │
 └── SPF/DKIM/DMARC Analyzer
URL Extraction

Extract:

http://...
https://...
www....

Then normalize URLs before further analysis.

Domain Analysis

Extract:

URL
 ↓
Domain
 ↓
DNS/IP
 ↓
Reputation
Email Authentication

Check:

SPF
DKIM
DMARC

The results become independent evidence for the risk engine.

8. Threat Intelligence Layer

Threat intelligence provides external validation of the platform's findings.

                 Extracted IOC
                      │
          ┌───────────┼───────────┐
          ▼           ▼           ▼
     VirusTotal   PhishTank    urlscan.io
          │           │           │
          └───────────┼───────────┘
                      ▼
               Threat Evidence
Indicators of Compromise

The system can investigate:

URLs
Domains
IP addresses
File hashes
Important architectural principle

Threat intelligence should be considered enrichment, not the sole source of truth.

If VirusTotal is unavailable:

ML ──────────────┐
DNS ─────────────┤
Email Auth ──────┤
URL Analysis ────┤──→ Risk Engine
Threat Intel ────┘

The system should continue operating.

9. Geolocation Layer

The geolocation system converts IP information into geographic information.

IP Address
     │
     ▼
GeoIP Database/API
     │
     ▼
Country
City
ISP
Latitude
Longitude
     │
     ▼
Leaflet.js
     │
     ▼
Interactive Map

For the prototype, MaxMind GeoLite2 can be preferred because local lookups eliminate dependence on a live geolocation API during the demonstration.

10. Risk Engine

This is the central intelligence layer.

Rather than trusting only the ML model:

ML Prediction
       +
URL Risk
       +
DNS Risk
       +
Email Authentication
       +
Threat Intelligence
       +
Domain/IP Signals
       ↓
  Risk Aggregator
       ↓
 Risk Score 0–100

Example weighting:

Evidence	Weight
ML prediction	40%
URL analysis	20%
SPF/DKIM/DMARC	15%
Threat intelligence	15%
Domain/IP signals	10%

Conceptually:

Final Risk =
    ML × 0.40
  + URL × 0.20
  + Auth × 0.15
  + ThreatIntel × 0.15
  + DomainIP × 0.10

The weights should be treated as prototype configuration, not scientifically validated probabilities.

11. Explainability Layer

The system should not simply output:

PHISHING — 94%

It should explain:

WHY?

✓ Suspicious URL detected
✓ Domain reputation is poor
✓ DMARC authentication failed
✓ Threat intelligence identified malicious activity
✓ ML classifier detected phishing-like language

This is particularly important for the judge/demo experience.

The explanation engine converts raw technical signals into human-readable findings.

12. Report Generation

The final analysis is converted into a forensic report.

                    Analysis
                       │
                       ▼
             ┌───────────────────┐
             │   Report Engine   │
             └─────────┬─────────┘
                       │
       ┌───────────────┼───────────────┐
       ▼               ▼               ▼
   Risk Score       Evidence           IOCs
       │               │               │
       └───────────────┼───────────────┘
                       ▼
                Investigation Report

Report sections:

Classification
Risk score
Confidence
Email information
Suspicious indicators
URL analysis
Authentication results
Threat intelligence
Geolocation
Recommended action
13. Database Architecture

PostgreSQL stores persistent investigation data.

Core schema
users
  │
  ▼
analyses
  │
  ├──────────► email_data
  │
  ├──────────► indicators
  │
  ├──────────► threat_intelligence
  │
  ├──────────► geo_locations
  │
  └──────────► analysis_results
analyses
id
created_at
classification
risk_score
confidence
status
email_data
id
analysis_id
sender
subject
body
headers
indicators
id
analysis_id
type
value
risk_level
source
threat_intelligence
id
analysis_id
indicator
source
malicious_count
suspicious_count
raw_response
geo_locations
id
analysis_id
ip
country
city
isp
latitude
longitude

Use PostgreSQL JSONB where flexible raw API responses need to be retained.

14. End-to-End Data Flow

This is the most important architecture flow for your presentation.

                    USER
                     │
                     ▼
              Upload / Paste Email
                     │
                     ▼
               React Frontend
                     │
                     │ POST /api/analyze
                     ▼
               FastAPI API
                     │
                     ▼
              Input Validation
                     │
          ┌──────────┼──────────┐
          ▼          ▼          ▼
         ML       Forensics   Threat Intel
          │          │          │
          │          │          ├── VT
          │          │          ├── PhishTank
          │          │          └── urlscan
          │          │
          │          ├── URLs
          │          ├── DNS
          │          └── SPF/DKIM/DMARC
          │
          └──────────┬──────────┘
                     │
                     ▼
                Risk Engine
                     │
                     ▼
                Risk Score
                     │
             ┌───────┴────────┐
             ▼                ▼
        Geo Analysis     Report Engine
             │                │
             ▼                │
        Leaflet Map            │
             │                │
             └───────┬────────┘
                     ▼
                PostgreSQL
                     │
                     ▼
              JSON Response
                     │
                     ▼
                React UI
15. Failure-Tolerant Architecture

A major requirement for the demo is that external services shouldn't bring down the application.

Without fallback
VirusTotal DOWN
      ↓
Analysis FAILS
      ↓
Demo FAILS
Recommended architecture
VirusTotal
     │
     ├── Available ──→ Live Result
     │
     └── Unavailable ──→ Cached/Unavailable Status
                              │
                              ▼
                         Risk Engine

For the prototype, maintain a small set of cached threat-intelligence responses for your predetermined demo emails.

The UI should explicitly distinguish:

LIVE
CACHED
UNAVAILABLE

rather than pretending cached data is live.

16. Security Architecture

Since this is a cybersecurity project, your architecture should itself demonstrate security awareness.

Input security
User Input
   ↓
Validation
   ↓
Sanitization
   ↓
Analysis

Implement:

request size limits
URL validation
input sanitization
API timeouts
exception handling
environment variables for API keys

Never commit:

VT_API_KEY=...

to GitHub.

Instead:

.env

and:

.env.example
17. Repository Architecture
phishing-investigator/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   └── App.jsx
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   │
│   │   ├── routes/
│   │   │   └── analysis.py
│   │   │
│   │   ├── schemas/
│   │   │   └── analysis.py
│   │   │
│   │   ├── services/
│   │   │   ├── analyzer.py
│   │   │   ├── risk_engine.py
│   │   │   └── report_engine.py
│   │   │
│   │   └── config.py
│   │
│   └── requirements.txt
│
├── ml/
│   ├── data/
│   ├── models/
│   ├── preprocessing.py
│   ├── train.py
│   └── predict.py
│
├── security/
│   ├── url_extractor.py
│   ├── dns_analyzer.py
│   ├── email_auth.py
│   └── header_parser.py
│
├── threat_intel/
│   ├── virustotal.py
│   ├── phishtank.py
│   ├── urlscan.py
│   └── geoip.py
│
├── database/
│   ├── models.py
│   ├── database.py
│   └── seed.py
│
├── tests/
│
├── docs/
│   ├── PRD.md
│   ├── TRD.md
│   ├── ARCHITECTURE.md
│   ├── API.md
│   └── IMPLEMENTATION.md
│
├── .env.example
├── docker-compose.yml
├── README.md
└── .gitignore
18. Team-to-Architecture Mapping

This directly maps your architecture to the parallel Git workflow.

Team 1 ── Backend/API
             │
             ▼
         FastAPI
             │
     ┌───────┼────────┐
     │       │        │
Team 2     Team 3   Team 4
  ML      Security  Threat Intel
     │       │        │
     └───────┼────────┘
             │
             ▼
        Risk Engine
             │
             ▼
Team 5 ── React Frontend
             │
             ▼
Team 6 ── Database + Integration

Every team works against predefined interfaces.

19. Deployment Architecture

For the prototype:

                   Internet
                      │
                      ▼
             ┌─────────────────┐
             │ React Frontend  │
             └────────┬────────┘
                      │
                      ▼
             ┌─────────────────┐
             │ FastAPI Backend │
             └────────┬────────┘
                      │
             ┌────────┴────────┐
             ▼                 ▼
       PostgreSQL        External APIs
                            │
                    ┌───────┼───────┐
                    ▼       ▼       ▼
                   VT   PhishTank  GeoIP

During development, Docker Compose can run:

frontend
backend
postgres

You don't need Kubernetes for this project.

20. Scalability — Future Architecture

If the prototype becomes a real product, the modular monolith can evolve into:

                       API Gateway
                            │
            ┌───────────────┼────────────────┐
            ▼               ▼                ▼
       ML Service     Forensics Service   Threat Intel
            │               │                │
            └───────────────┼────────────────┘
                            ▼
                       Risk Engine
                            │
                 ┌──────────┴──────────┐
                 ▼                     ▼
            PostgreSQL              Redis
                                      │
                                      ▼
                              Background Workers

This gives you a strong answer if judges ask:

"Can this scale beyond the prototype?"

You can explain that the initial system deliberately uses a modular monolith for rapid development, while the module boundaries allow the computationally expensive or independently scalable components to later become microservices.

21. Key Architectural Decisions
Decision	Choice	Reason
Backend	FastAPI	Fast development + API documentation + async support
Architecture	Modular monolith	Best fit for 12-hour prototype
Frontend	React	Interactive dashboard
Styling	Tailwind	Rapid UI development
ML	TF-IDF + classifier	Fast training and reliable baseline
NLP upgrade	DistilBERT later	Better semantic detection
DNS	dnspython	Mature Python DNS tooling
Database	PostgreSQL	Relational investigation data + JSONB
Geo	MaxMind GeoLite2	Local lookup and demo reliability
Map	Leaflet	Lightweight and no Google billing dependency
Threat Intel	VT + PhishTank + urlscan	Independent evidence
API format	REST/JSON	Simple frontend/backend integration
Deployment	Docker Compose	Reproducible environment
22. Core Architectural Principle

The entire project can be summarized by one principle:

Don't let the AI make the final decision alone.

Instead:

                ┌─────────────┐
                │ ML Evidence │
                └──────┬──────┘
                       │
┌─────────────┐        │        ┌────────────────┐
│ URL Evidence├────────┼────────┤ Threat Intel   │
└─────────────┘        │        └────────────────┘
                       │
┌─────────────┐        ▼        ┌────────────────┐
│ DNS/Auth    ├────► RISK ENGINE ◄┤ Geo/Domain    │
└─────────────┘                 └────────────────┘
                       │
                       ▼
                 FINAL RISK SCORE
                       │
                       ▼
               EXPLAINABLE REPORT

That is the core differentiator of the platform: it is not just a phishing classifier; it is a phishing investigation and evidence-correlation platform.