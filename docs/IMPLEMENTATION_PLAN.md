
# Implementation Plan

## AI-Powered Phishing Investigation & Threat Analysis Platform

**Version:** 1.0
**Target:** 12-hour showcaseable MVP
**Backend:** FastAPI + Python
**Frontend:** React + Tailwind CSS
**ML:** TF-IDF + Gradient Boosting
**Database:** PostgreSQL
**Threat Intelligence:** VirusTotal + PhishTank + urlscan.io
**DNS:** dnspython
**Geolocation:** MaxMind GeoLite2 / IP-API
**Map:** Leaflet.js

---

# 1. Implementation Objective

The goal is **not** to build a production-grade cybersecurity platform in 12 hours.

The goal is to build a working vertical slice:

```text
User submits email
       ↓
FastAPI
       ↓
Email preprocessing
       ↓
ML phishing detection
       ↓
URL extraction
       ↓
DNS / SPF / DKIM / DMARC
       ↓
Threat intelligence
       ↓
IP geolocation
       ↓
Risk aggregation
       ↓
Forensic report
       ↓
PostgreSQL
       ↓
React dashboard
```

The final demo should allow a judge to submit an email and see:

* Phishing/legitimate classification
* Risk score
* Confidence
* Suspicious URLs
* Domain information
* SPF/DKIM/DMARC
* Threat-intelligence results
* Attacker/source geolocation
* Explainable indicators
* Investigation timeline/report

---

# 2. Critical MVP Principle

Build **one complete path first**.

Do NOT build:

```text
Frontend → wait for backend
Backend → wait for ML
ML → wait for database
Database → wait for API
```

Instead:

```text
                 CONTRACTS
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
    Frontend     Backend        ML
        │           │           │
        └─────┬─────┴─────┬─────┘
              ▼           ▼
          MOCK DATA    REAL MODULES
              │           │
              └─────┬─────┘
                    ▼
                INTEGRATION
```

Every team can work independently against the API contract.

---

# 3. Team Structure

Assuming **6 members**:

| Team   | Members | Responsibility              |
| ------ | ------: | --------------------------- |
| Team 1 |       1 | Project Lead / Integration  |
| Team 2 |       1 | ML / Detection              |
| Team 3 |       1 | Backend / API               |
| Team 4 |       1 | Cybersecurity / Forensics   |
| Team 5 |       1 | Frontend / Dashboard        |
| Team 6 |       1 | Database / DevOps / Testing |

---

# 4. Git Repository Structure

Create a **single monorepo**.

```text
phishing-investigator/
│
├── frontend/
│
├── backend/
│
├── ml/
│
├── database/
│
├── docs/
│
├── demo/
│
├── .env.example
├── .gitignore
├── README.md
└── docker-compose.yml
```

---

# 5. Documentation Structure

Before vibe coding, create:

```text
docs/
│
├── PRD.md
├── TRD.md
├── ARCHITECTURE.md
├── API.md
├── DATABASE.md
├── IMPLEMENTATION_PLAN.md
├── SECURITY.md
└── DEMO_PLAN.md
```

The AI coding agent should read these files before modifying the project.

---

# 6. Git Branch Strategy

Do NOT let everyone directly push to `main`.

Use:

```text
main
 │
 ├── develop
 │
 ├── feature/frontend
 ├── feature/backend
 ├── feature/ml
 ├── feature/security
 ├── feature/database
 └── feature/integration
```

Recommended workflow:

```text
Developer
   ↓
feature branch
   ↓
Commit
   ↓
Pull Request
   ↓
Review
   ↓
develop
   ↓
Final integration
   ↓
main
```

---

# 7. Branch Ownership

### Frontend

```text
feature/frontend
```

Owns:

```text
frontend/
```

### Backend

```text
feature/backend
```

Owns:

```text
backend/
```

### ML

```text
feature/ml
```

Owns:

```text
ml/
```

### Security

```text
feature/security
```

Owns:

```text
backend/app/security/
```

### Database

```text
feature/database
```

Owns:

```text
database/
```

### Integration

```text
feature/integration
```

Responsible for connecting everything.

---

# 8. Phase 0 — Repository Setup

## Time: 0:00–0:30

### Project Lead

Create repository.

```text
phishing-investigator
```

Initialize:

```text
README.md
.gitignore
.env.example
docs/
frontend/
backend/
ml/
database/
demo/
```

Create GitHub issues for each team.

---

# 9. Create the `.gitignore`

Must include:

```text
.env
__pycache__/
node_modules/
.venv/
*.pyc
*.pkl
*.joblib
dist/
build/
```

Never commit:

```text
.env
API keys
database passwords
private credentials
```

---

# 10. Phase 1 — Contract Freeze

## Time: 0:30–1:00

This is extremely important.

Before serious coding begins, freeze:

### API

`API.md`

### Database

`DATABASE.md`

### Architecture

`ARCHITECTURE.md`

### Request

```json
{
  "sender": "security@example.com",
  "subject": "Verify account",
  "body": "Click this link..."
}
```

### Response

```json
{
  "analysis_id": "...",
  "classification": "phishing",
  "risk_score": 94,
  "confidence": 0.96,
  "urls": [],
  "indicators": [],
  "threat_intelligence": {},
  "geolocation": {}
}
```

After this point:

> **Nobody changes the API contract casually.**

---

# 11. Phase 2 — Skeleton Applications

## Time: 1:00–2:00

All teams work simultaneously.

---

## Backend

Create:

```text
backend/
└── app/
    ├── main.py
    ├── api/
    ├── models/
    ├── schemas/
    ├── services/
    └── core/
```

Implement:

```text
GET /api/health
POST /api/analyze
```

Initially `/api/analyze` returns mock data.

---

## Frontend

Create React application.

Pages:

```text
Dashboard
Investigation
History
Report
```

Build the primary screen:

```text
┌───────────────────────────────────────────────┐
│ PHISHING INVESTIGATOR                         │
├───────────────────────────────────────────────┤
│                                               │
│ Paste Email                                   │
│ ┌───────────────────────────────────────────┐ │
│ │ From:                                     │ │
│ │ Subject:                                  │ │
│ │                                           │ │
│ │ Email body...                             │ │
│ └───────────────────────────────────────────┘ │
│                                               │
│             [ ANALYZE EMAIL ]                 │
│                                               │
└───────────────────────────────────────────────┘
```

---

## ML

Prepare:

```text
dataset
preprocessing
training
evaluation
model export
```

Target:

```text
model.joblib
vectorizer.joblib
```

---

## Security

Build independently:

```text
URL extractor
DNS analyzer
SPF checker
DKIM checker
DMARC checker
```

---

## Database

Create PostgreSQL database.

Implement tables from:

```text
DATABASE.md
```

---

# 12. Phase 3 — ML Engine

## Time: 1:00–4:00

ML member works independently.

### Step 1

Prepare dataset.

For example:

```text
text
label
```

Where:

```text
0 = legitimate
1 = phishing
```

---

### Step 2

Text preprocessing.

Pipeline:

```text
Email
 ↓
Lowercase
 ↓
Clean text
 ↓
TF-IDF
 ↓
Gradient Boosting
 ↓
Prediction
```

---

### Step 3

Train baseline.

Output:

```text
model.joblib
vectorizer.joblib
```

---

### Step 4

Expose a clean interface.

Example:

```python
result = predict_email(subject, body)
```

Returns:

```json
{
  "prediction": "phishing",
  "confidence": 0.94
}
```

---

# 13. ML Definition of Done

The ML team is finished when:

* [ ] Dataset loads.
* [ ] Model trains.
* [ ] Model evaluates.
* [ ] Model is saved.
* [ ] Prediction function works.
* [ ] Prediction returns standardized JSON/dict.
* [ ] Model can classify at least the prepared demo emails.

Do **not** spend hours trying to optimize accuracy.

A working baseline is more valuable than an unfinished DistilBERT model.

---

# 14. Phase 4 — Backend API

## Time: 1:00–5:00

Backend team builds the orchestration layer.

Structure:

```text
backend/app/
│
├── main.py
│
├── api/
│   └── routes/
│       ├── analysis.py
│       ├── history.py
│       └── health.py
│
├── schemas/
│
├── services/
│   ├── analysis_service.py
│   ├── risk_engine.py
│   └── report_service.py
│
└── models/
```

---

# 15. Backend Analysis Service

The core service:

```text
analyze_email()
```

Conceptually:

```python
def analyze_email(email):
    validate(email)

    ml_result = ml_analyzer(email)

    urls = extract_urls(email)

    security_results = analyze_security(urls)

    threat_results = analyze_threats(urls)

    geo_results = analyze_geolocation(urls)

    risk = calculate_risk(
        ml_result,
        security_results,
        threat_results,
        geo_results
    )

    report = generate_report(...)

    save_to_database(...)

    return response
```

---

# 16. Phase 5 — Security/Forensics Engine

## Time: 1:00–5:00

Security team works independently.

Build these modules:

```text
security/
├── url_extractor.py
├── dns_analyzer.py
├── email_auth.py
├── ip_analyzer.py
└── reputation.py
```

---

# 17. URL Extraction

Input:

```text
Email body
```

Output:

```json
[
  {
    "url": "https://example.com/login",
    "domain": "example.com"
  }
]
```

Use a robust URL extraction approach.

Do not actually visit arbitrary URLs from submitted emails during the MVP.

---

# 18. DNS Analysis

Use `dnspython`.

Check:

```text
A
MX
TXT
```

And identify:

```text
SPF
DMARC
```

DKIM verification is more complicated because it generally requires the selector from the email headers.

Therefore, for the MVP:

> Do not fake DKIM verification.

If the required information isn't available:

```json
{
  "dkim": "unknown"
}
```

This is much safer during judging than claiming a false verification.

---

# 19. Threat Intelligence

Integrate:

```text
VirusTotal
PhishTank
urlscan.io
```

Pipeline:

```text
Extract URL
     ↓
Normalize URL
     ↓
Check cache
     ↓
Threat Intel API
     ↓
Normalize result
```

If API fails:

```text
status = unavailable
```

Do not crash the analysis.

---

# 20. GeoIP

Pipeline:

```text
URL
 ↓
Domain
 ↓
DNS
 ↓
IP
 ↓
GeoIP
 ↓
Country / City / ISP
 ↓
Map
```

Output:

```json
{
  "ip": "1.2.3.4",
  "country": "...",
  "city": "...",
  "isp": "...",
  "latitude": 12.34,
  "longitude": 56.78
}
```

---

# 21. Phase 6 — Risk Engine

## Time: 3:30–6:00

This is one of the most important components.

Do not simply do:

```text
ML says phishing → risk = 100
```

Instead aggregate evidence.

Example conceptual scoring:

```text
ML prediction          → 40%
URL reputation         → 20%
Email authentication   → 15%
Threat intelligence    → 20%
Other indicators       → 5%
```

Example:

```text
ML                36/40
URL               18/20
Authentication    15/15
Threat Intel      20/20
Other              4/5
────────────────────────
Risk               93/100
```

The exact weighting can be tuned during testing.

---

# 22. Risk Engine Output

```json
{
  "risk_score": 93,
  "classification": "phishing",
  "confidence": 0.96
}
```

Plus:

```json
{
  "indicators": [
    {
      "type": "url",
      "severity": "high",
      "message": "Suspicious URL detected"
    },
    {
      "type": "authentication",
      "severity": "high",
      "message": "DMARC validation failed"
    }
  ]
}
```

---

# 23. Phase 7 — Database Integration

## Time: 4:00–6:00

Database team creates:

```text
analyses
email_data
ml_results
urls
indicators
email_authentication
threat_intelligence
geo_locations
```

Backend then connects through SQLAlchemy.

---

# 24. Database Integration Sequence

When `/api/analyze` is called:

```text
POST /analyze
      ↓
Create analysis
      ↓
analysis_id
      ↓
Run modules
      ↓
Store results
      ↓
Update risk score
      ↓
Set status = completed
```

---

# 25. Phase 8 — Frontend Integration

## Time: 5:00–7:00

Frontend replaces mock API with:

```text
POST /api/analyze
```

Display:

### Risk Card

```text
┌────────────────────────┐
│      RISK SCORE        │
│                        │
│          94            │
│       CRITICAL         │
└────────────────────────┘
```

### Classification

```text
PHISHING DETECTED
96% confidence
```

### Indicators

```text
⚠ Suspicious URL
⚠ DMARC failure
⚠ Malicious reputation
```

---

# 26. Investigation Dashboard

Recommended layout:

```text
┌──────────────────────────────────────────────┐
│              INVESTIGATION RESULT            │
├──────────────┬───────────────────────────────┤
│              │                               │
│  RISK: 94    │      ATTACK PATH / MAP        │
│              │                               │
│  PHISHING    │         🌍                    │
│              │                               │
├──────────────┴───────────────────────────────┤
│                 EVIDENCE                      │
├──────────────────────────────────────────────┤
│ URL Analysis                                  │
│ SPF / DKIM / DMARC                            │
│ Threat Intelligence                           │
│ ML Analysis                                   │
└──────────────────────────────────────────────┘
```

---

# 27. Phase 9 — Map

## Time: 6:00–7:30

Use Leaflet.

Display:

```text
Email
 ↓
Domain
 ↓
IP
 ↓
Location
```

If multiple hops are available:

```text
Source
  │
  ├────────► IP 1
  │
  └────────► IP 2
                │
                ▼
             Location
```

Do not claim that an IP's geolocation is necessarily the attacker's physical location.

Use wording such as:

> "Observed infrastructure geolocation"

This is technically more defensible.

---

# 28. Phase 10 — Forensic Report

## Time: 6:30–8:00

Generate a report containing:

```text
Investigation ID
Timestamp

Email Information

ML Analysis

URL Analysis

Authentication Analysis

Threat Intelligence

Infrastructure / GeoIP

Risk Score

Indicators

Final Verdict

Recommended Action
```

Example:

```text
FINAL VERDICT
────────────────────
PHISHING

Risk Score: 94/100

Primary Evidence:
• Malicious URL reputation
• Authentication failure
• Suspicious domain
• ML classification
```

---

# 29. Phase 11 — History

## Time: 7:00–8:00

Implement:

```text
GET /api/history
```

Frontend:

```text
Investigation History

──────────────────────────────
ID       Verdict      Risk
──────────────────────────────
001      PHISHING      94
002      LEGITIMATE    12
003      SUSPICIOUS    67
```

Clicking a record:

```text
GET /api/analysis/{id}
```

---

# 30. Phase 12 — Error Handling

## Time: 7:30–8:30

Test failures intentionally.

### VirusTotal unavailable

System should still return:

```text
Analysis completed
VirusTotal: unavailable
```

### GeoIP unavailable

```text
Location unavailable
```

### DNS failure

```text
DNS lookup unavailable
```

### Invalid email

```text
422
Invalid request
```

---

# 31. Phase 13 — Demo Data

## Time: 8:00–9:00

Prepare **three controlled emails**.

### Demo 1 — Obvious phishing

Contains:

```text
urgent language
fake login
suspicious URL
authentication problems
```

Expected:

```text
PHISHING
90+
```

---

### Demo 2 — Legitimate

Example:

```text
Normal internal communication
No suspicious links
Normal domain
```

Expected:

```text
LEGITIMATE
<30
```

---

### Demo 3 — Sophisticated phishing

This is the most important demo.

Make it less obvious:

```text
professional language
minimal spelling mistakes
realistic social engineering
suspicious infrastructure
```

Expected:

```text
SUSPICIOUS / PHISHING
```

This lets you demonstrate that the system doesn't depend only on obvious keywords.

---

# 32. Phase 14 — API Failure Fallback

## Time: 8:30–9:30

This is mandatory for the demo.

Create:

```text
demo/
├── phishing_email.json
├── legitimate_email.json
├── sophisticated_phishing.json
└── cached_threat_results.json
```

If:

```text
VirusTotal
PhishTank
urlscan
GeoIP
```

fails during judging, your system can use cached **clearly labeled demo results**.

Never present cached data as live.

---

# 33. Phase 15 — Full Integration

## Time: 9:00–10:00

Run:

```text
Frontend
   ↓
FastAPI
   ↓
ML
   ↓
Security
   ↓
Threat Intel
   ↓
GeoIP
   ↓
Risk Engine
   ↓
PostgreSQL
```

Test the complete flow.

---

# 34. Integration Test

Submit:

```text
Demo phishing email
```

Verify:

```text
✓ API request
✓ Validation
✓ Analysis ID
✓ ML prediction
✓ URL extraction
✓ DNS
✓ SPF/DKIM/DMARC
✓ Threat Intel
✓ GeoIP
✓ Risk score
✓ Indicators
✓ Database storage
✓ Frontend rendering
✓ Report
```

---

# 35. Phase 16 — UI Polish

## Time: 10:00–11:00

Only now polish the UI.

Add:

```text
Loading animations
Risk visualization
Cards
Icons
Map styling
Charts
Evidence timeline
```

Do NOT spend the first 6 hours making the UI beautiful.

A beautiful dashboard with a broken backend is useless.

---

# 36. Phase 17 — Final Testing

## Time: 11:00–11:30

Test:

### Functional

```text
✓ Analyze email
✓ View result
✓ View history
✓ Open report
✓ View map
```

### Failure

```text
✓ Invalid input
✓ API timeout
✓ Threat API unavailable
✓ DNS unavailable
```

### Security

```text
✓ No API keys in Git
✓ No secrets in frontend
✓ HTML sanitized
✓ Arbitrary links not automatically executed
```

---

# 37. Phase 18 — Demo Lock

## Time: 11:30–12:00

**STOP DEVELOPING.**

This is important.

At 11:30:

```text
No new features.
No architecture changes.
No model upgrades.
No UI redesign.
```

Only:

```text
Testing
Bug fixes
Demo rehearsal
```

---

# 38. Final 5-Minute Demo Flow

Your presentation should follow this sequence.

### 0:00–0:30

Explain the problem:

> "Traditional phishing detection often stops at classification. Our platform turns one suspicious email into an explainable investigation."

---

### 0:30–1:00

Paste phishing email.

Click:

```text
ANALYZE
```

---

### 1:00–2:00

Show:

```text
PHISHING
94/100
96% confidence
```

---

### 2:00–3:00

Show evidence:

```text
Suspicious URL
       ↓
Domain
       ↓
DNS
       ↓
Threat Intelligence
```

---

### 3:00–4:00

Show map:

```text
Observed IP
 ↓
ISP
 ↓
Country
 ↓
Infrastructure location
```

---

### 4:00–5:00

Show forensic report:

```text
ML
+
DNS
+
Threat Intel
+
Infrastructure
+
Evidence
        ↓
Final Risk
```

Then explain:

> "The important part is that the final verdict isn't based on a single model. We correlate independent signals and show the evidence behind the score."

That is a strong judge-facing narrative.

---

# 39. What NOT to Build

For a 12-hour prototype, explicitly prohibit:

```text
❌ DistilBERT fine-tuning
❌ User authentication
❌ Admin dashboard
❌ Mobile app
❌ Complex campaign clustering
❌ Real-time email mailbox integration
❌ Browser extension
❌ Automated attachment execution
❌ Complex Kubernetes deployment
❌ Microservice architecture
❌ Custom LLM
❌ Huge analytics system
```

These are scope traps.

---

# 40. Priority Matrix

| Feature                | Priority    |
| ---------------------- | ----------- |
| Email analysis         | 🔴 Critical |
| ML detection           | 🔴 Critical |
| URL extraction         | 🔴 Critical |
| Risk score             | 🔴 Critical |
| Explainable indicators | 🔴 Critical |
| React dashboard        | 🔴 Critical |
| PostgreSQL             | 🔴 Critical |
| DNS/authentication     | 🟠 High     |
| Threat intelligence    | 🟠 High     |
| GeoIP                  | 🟠 High     |
| Map                    | 🟠 High     |
| Report                 | 🟠 High     |
| History                | 🟡 Medium   |
| DistilBERT             | ⚪ Later     |
| Authentication         | ⚪ Later     |
| Campaign clustering    | ⚪ Later     |

---

# 41. Dependency Graph

The implementation dependencies should be:

```text
                  API CONTRACT
                       │
           ┌───────────┼───────────┐
           ▼           ▼           ▼
        Backend       ML       Database
           │           │           │
           │           │           │
           └───────┬───┴───────────┘
                   │
                   ▼
             Security Engine
                   │
                   ▼
            Threat Intelligence
                   │
                   ▼
                 GeoIP
                   │
                   ▼
              Risk Engine
                   │
                   ▼
             Report Engine
                   │
                   ▼
               Frontend
                   │
                   ▼
              Final Demo
```

But in actual development, **mock the dependencies** so teams don't have to wait.

---

# 42. AI Coding Agent Instructions

Since you're planning to use an AI coding agent, put this at the top of the repository's `README.md` or create:

```text
CLAUDE.md
```

The agent should follow these rules:

```text
PROJECT RULES

1. Read docs/PRD.md before implementing features.

2. Read docs/TRD.md before making architectural decisions.

3. Read docs/ARCHITECTURE.md before modifying system structure.

4. Read docs/API.md before creating or modifying API endpoints.

5. Read docs/DATABASE.md before modifying database models.

6. Do not change API contracts without updating API.md.

7. Do not introduce new technologies unless explicitly requested.

8. Do not create unnecessary microservices.

9. Do not expose API keys or secrets.

10. Do not modify another team's module unnecessarily.

11. Keep implementation compatible with the existing repository structure.

12. Prefer simple working implementations over premature optimization.

13. Every external API call must have timeout and error handling.

14. External service failure must not crash the entire analysis.

15. Never execute arbitrary URLs or email attachments.

16. Do not invent threat-intelligence results.

17. Clearly distinguish live results from cached/demo results.

18. Run tests after significant changes.

19. Do not delete existing functionality unless explicitly instructed.

20. Before implementing a new feature, inspect the existing codebase.
```

---

# 43. Definition of Done — Entire Project

The project is ready for judging when:

### Backend

* [ ] FastAPI running
* [ ] `/api/analyze`
* [ ] `/api/history`
* [ ] `/api/analysis/{id}`
* [ ] `/api/report`
* [ ] `/api/health`

### ML

* [ ] Model trained
* [ ] Model loaded by backend
* [ ] Prediction works
* [ ] Confidence returned

### Security

* [ ] URL extraction
* [ ] DNS analysis
* [ ] SPF
* [ ] DKIM when evidence is available
* [ ] DMARC
* [ ] IP extraction

### Threat Intelligence

* [ ] VirusTotal
* [ ] PhishTank
* [ ] urlscan
* [ ] Failure fallback

### Geolocation

* [ ] IP lookup
* [ ] Coordinates
* [ ] Leaflet map

### Database

* [ ] PostgreSQL
* [ ] All core tables
* [ ] Analysis persistence
* [ ] History retrieval

### Frontend

* [ ] Email input
* [ ] Analyze button
* [ ] Loading state
* [ ] Risk score
* [ ] Classification
* [ ] Evidence
* [ ] Threat intelligence
* [ ] Map
* [ ] Report
* [ ] History

### Demo

* [ ] 3 prepared emails
* [ ] Cached fallback
* [ ] No secrets in Git
* [ ] Complete end-to-end test
* [ ] Demo rehearsed

---

# 44. The Actual 12-Hour Schedule

| Time         | Main Goal                          |
| ------------ | ---------------------------------- |
| **0–1 hr**   | Git + documentation + API contract |
| **1–2 hr**   | Skeletons + mock API               |
| **2–4 hr**   | ML + security modules              |
| **3–5 hr**   | Backend orchestration              |
| **4–6 hr**   | Database + risk engine             |
| **5–7 hr**   | Frontend integration               |
| **6–8 hr**   | Threat intel + GeoIP + map         |
| **7–9 hr**   | Report + history                   |
| **9–10 hr**  | Full integration                   |
| **10–11 hr** | UI polish + testing                |
| **11–12 hr** | Bug fixing + demo rehearsal        |

The overlapping times are intentional. **Nobody should be waiting for another team to finish.**

---

## The most important implementation rule

Your project should reach this state **as early as possible**:

```text
                    ┌─────────────┐
                    │ React UI    │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   FastAPI   │
                    └──────┬──────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ analyze_email() │
                  └────────┬────────┘
                           │
          ┌────────────────┼────────────────┐
          ▼                ▼                ▼
         ML             Security       Threat Intel
          │                │                │
          └────────────────┼────────────────┘
                           ▼
                     Risk Engine
                           │
                           ▼
                      PostgreSQL
                           │
                           ▼
                       Dashboard
```

Once **this vertical slice works**, everything else is enhancement.

That is the architecture/implementation strategy I would use for your 12-hour build.
