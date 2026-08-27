# API Documentation

## AI-Powered Phishing Investigation Platform

**Version:** 1.0
**Status:** MVP / Hackathon Prototype
**API Style:** REST
**Data Format:** JSON
**Backend:** Python + FastAPI
**Database:** PostgreSQL

---

# 1. Purpose

This document defines the REST API contract for the AI-Powered Phishing Investigation Platform.

The API provides a standardized interface between the React frontend and the backend analysis engine.

The backend orchestrates multiple analysis modules:

```text
                         POST /api/analyze
                                  │
                                  ▼
                            FastAPI Backend
                                  │
             ┌────────────────────┼────────────────────┐
             ▼                    ▼                    ▼
          ML Engine          Security Engine      Threat Intel
             │                    │                    │
             │              ┌─────┴─────┐        ┌─────┼─────┐
             │              ▼           ▼        ▼     ▼     ▼
             │             URL         DNS       VT  Phish  Geo
             │             Auth
             └────────────────────┬────────────────────┘
                                  ▼
                            Risk Engine
                                  │
                                  ▼
                           Report Generator
                                  │
                                  ▼
                              PostgreSQL
                                  │
                                  ▼
                              JSON Response
                                  │
                                  ▼
                            React Frontend
```

The API contract defined here must be treated as the **source of truth** for frontend/backend integration.

---

# 2. Base URL

### Development

```text
http://localhost:8000
```

### API prefix

```text
/api
```

Therefore:

```text
http://localhost:8000/api
```

---

# 3. API Design Principles

The API follows these principles:

1. RESTful endpoint structure.
2. JSON request and response format.
3. Pydantic models for request validation.
4. Consistent HTTP status codes.
5. No API keys or secrets returned to the frontend.
6. External threat-intelligence failures must not crash the complete analysis.
7. Every analysis receives a unique `analysis_id`.
8. The frontend should depend only on the documented response schema.
9. Backend modules must remain independently replaceable.
10. The API should return explainable evidence rather than only a classification.

---

# 4. Authentication

Authentication is **out of scope for the MVP**.

The prototype does not require:

```text
User registration
Login
JWT
OAuth
Role management
```

Authentication can be added in a future production version.

---

# 5. Content Type

Requests containing JSON must use:

```http
Content-Type: application/json
```

Responses use:

```http
Content-Type: application/json
```

---

# 6. API Endpoints

The MVP contains the following endpoints:

| Method | Endpoint                             | Purpose                    |
| ------ | ------------------------------------ | -------------------------- |
| POST   | `/api/analyze`                       | Analyze an email           |
| GET    | `/api/analysis/{analysis_id}`        | Retrieve previous analysis |
| GET    | `/api/history`                       | Retrieve analysis history  |
| GET    | `/api/health`                        | Check backend health       |
| GET    | `/api/analysis/{analysis_id}/report` | Retrieve forensic report   |

---

# 7. POST `/api/analyze`

## Purpose

Analyzes a submitted email and generates:

* ML classification
* phishing confidence
* risk score
* URL analysis
* domain information
* SPF/DKIM/DMARC results
* threat-intelligence results
* IP geolocation
* explainable indicators
* forensic report

---

## Request

### Endpoint

```http
POST /api/analyze
```

### Headers

```http
Content-Type: application/json
```

### Request Body

```json
{
  "sender": "security@example.com",
  "subject": "Urgent: Verify your account",
  "body": "Your account requires verification. Click https://example.com/login"
}
```

---

# 8. Analyze Request Schema

| Field         | Type   | Required | Description                  |
| ------------- | ------ | -------- | ---------------------------- |
| `sender`      | string | Yes      | Sender email address         |
| `subject`     | string | Yes      | Email subject                |
| `body`        | string | Yes      | Email body                   |
| `headers`     | object | No       | Optional email headers       |
| `attachments` | array  | No       | Optional attachment metadata |

### Example with headers

```json
{
  "sender": "security@example.com",
  "subject": "Verify your account",
  "body": "Please verify your account.",
  "headers": {
    "Received": "from mail.example.com",
    "Return-Path": "bounce@example.com"
  }
}
```

---

# 9. Successful Response

### HTTP Status

```http
200 OK
```

### Response

```json
{
  "analysis_id": "ANL-20260827-001",
  "status": "completed",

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
      "url": "https://example.com/login",
      "domain": "example.com",
      "risk_level": "high",
      "reputation_score": 90
    }
  ],

  "threat_intelligence": {
    "virustotal": {
      "status": "available",
      "malicious": 8,
      "suspicious": 2,
      "harmless": 70
    },
    "phishtank": {
      "status": "available",
      "is_phishing": true
    },
    "urlscan": {
      "status": "available",
      "malicious": true
    }
  },

  "geolocation": {
    "ip": "203.0.113.10",
    "country": "Example Country",
    "city": "Example City",
    "isp": "Example ISP",
    "latitude": 12.34,
    "longitude": 56.78
  },

  "indicators": [
    {
      "type": "url",
      "severity": "high",
      "message": "Suspicious URL detected"
    },
    {
      "type": "authentication",
      "severity": "high",
      "message": "DMARC authentication failed"
    },
    {
      "type": "threat_intelligence",
      "severity": "critical",
      "message": "URL associated with known malicious activity"
    }
  ],

  "recommendation": "Do not click links or provide credentials.",

  "created_at": "2026-08-27T15:30:00Z"
}
```

---

# 10. Classification Values

The `classification` field can contain:

```text
phishing
legitimate
suspicious
```

### Meaning

| Classification | Meaning                                                         |
| -------------- | --------------------------------------------------------------- |
| `legitimate`   | No significant phishing indicators detected                     |
| `suspicious`   | Some indicators detected but insufficient evidence for phishing |
| `phishing`     | Strong evidence indicates phishing                              |

---

# 11. Risk Score

The `risk_score` is an integer between:

```text
0–100
```

Recommended interpretation:

|  Score | Risk     |
| -----: | -------- |
|   0–20 | Very Low |
|  21–40 | Low      |
|  41–60 | Medium   |
|  61–80 | High     |
| 81–100 | Critical |

The score is an **evidence aggregation score**, not a mathematically calibrated probability.

---

# 12. ML Analysis Schema

```json
{
  "prediction": "phishing",
  "confidence": 0.96
}
```

### Fields

| Field        | Type   | Description                      |
| ------------ | ------ | -------------------------------- |
| `prediction` | string | ML classification                |
| `confidence` | float  | Model confidence between 0 and 1 |

The ML engine must not directly determine the final `risk_score`.

---

# 13. Email Authentication Schema

```json
{
  "spf": "fail",
  "dkim": "pass",
  "dmarc": "fail"
}
```

Possible values:

```text
pass
fail
neutral
none
unknown
```

If the required DNS record cannot be retrieved:

```json
{
  "spf": "unknown"
}
```

The backend must not treat an unavailable DNS lookup as automatically malicious.

---

# 14. URL Analysis Schema

Each extracted URL should return:

```json
{
  "url": "https://example.com/login",
  "domain": "example.com",
  "risk_level": "high",
  "reputation_score": 90
}
```

### Risk levels

```text
low
medium
high
critical
unknown
```

Possible additional fields:

```json
{
  "url": "https://example.com/login",
  "domain": "example.com",
  "ip": "203.0.113.10",
  "risk_level": "high",
  "reputation_score": 90,
  "redirects": 2
}
```

These additional fields are optional and should not break the frontend if absent.

---

# 15. Threat Intelligence Schema

Threat-intelligence providers must expose a normalized structure to the rest of the application.

The internal implementation may differ between providers, but the API should maintain a consistent format.

### VirusTotal

```json
{
  "virustotal": {
    "status": "available",
    "malicious": 8,
    "suspicious": 2,
    "harmless": 70
  }
}
```

### PhishTank

```json
{
  "phishtank": {
    "status": "available",
    "is_phishing": true
  }
}
```

### urlscan.io

```json
{
  "urlscan": {
    "status": "available",
    "malicious": true
  }
}
```

---

# 16. External API Failure Handling

External services must never cause the entire analysis to fail.

For example:

```json
{
  "virustotal": {
    "status": "unavailable",
    "malicious": null,
    "suspicious": null,
    "harmless": null
  }
}
```

Valid status values:

```text
available
unavailable
rate_limited
timeout
cached
```

The risk engine should continue using the remaining available evidence.

---

# 17. Geolocation Schema

```json
{
  "ip": "203.0.113.10",
  "country": "Example Country",
  "city": "Example City",
  "isp": "Example ISP",
  "latitude": 12.34,
  "longitude": 56.78
}
```

All geographic fields except `ip` may be `null` when unavailable.

Example:

```json
{
  "ip": "203.0.113.10",
  "country": null,
  "city": null,
  "isp": null,
  "latitude": null,
  "longitude": null
}
```

The frontend should display:

```text
Location unavailable
```

rather than failing.

---

# 18. Indicators Schema

Indicators are the primary explainability mechanism.

Example:

```json
{
  "type": "url",
  "severity": "high",
  "message": "Suspicious URL detected"
}
```

### Indicator types

```text
ml
url
domain
dns
authentication
threat_intelligence
geolocation
header
attachment
```

### Severity

```text
info
low
medium
high
critical
```

---

# 19. GET `/api/analysis/{analysis_id}`

## Purpose

Retrieves an existing analysis.

### Request

```http
GET /api/analysis/ANL-20260827-001
```

### Successful Response

```http
200 OK
```

The response follows the same structure as:

```text
POST /api/analyze
```

---

## Not Found

If the analysis does not exist:

```http
404 Not Found
```

Response:

```json
{
  "error": {
    "code": "ANALYSIS_NOT_FOUND",
    "message": "Analysis ANL-20260827-001 was not found."
  }
}
```

---

# 20. GET `/api/history`

## Purpose

Returns previously completed analyses.

### Request

```http
GET /api/history
```

### Optional parameters

```text
limit
offset
classification
```

Example:

```http
GET /api/history?limit=10&offset=0
```

### Response

```json
{
  "total": 25,
  "items": [
    {
      "analysis_id": "ANL-001",
      "classification": "phishing",
      "risk_score": 94,
      "confidence": 0.96,
      "created_at": "2026-08-27T15:30:00Z"
    },
    {
      "analysis_id": "ANL-002",
      "classification": "legitimate",
      "risk_score": 12,
      "confidence": 0.91,
      "created_at": "2026-08-27T15:35:00Z"
    }
  ]
}
```

---

# 21. GET `/api/analysis/{analysis_id}/report`

## Purpose

Returns the formatted forensic report for a particular analysis.

### Request

```http
GET /api/analysis/ANL-20260827-001/report
```

### Response

```json
{
  "analysis_id": "ANL-20260827-001",

  "summary": {
    "classification": "phishing",
    "risk_score": 94,
    "severity": "critical"
  },

  "findings": [
    "Suspicious URL detected",
    "DMARC authentication failed",
    "Known malicious activity detected"
  ],

  "indicators": [
    {
      "type": "url",
      "value": "https://example.com/login",
      "severity": "high"
    }
  ],

  "recommendation": [
    "Do not click links",
    "Do not provide credentials",
    "Report the email to the security team"
  ]
}
```

---

# 22. GET `/api/health`

## Purpose

Checks whether the backend is operational.

### Request

```http
GET /api/health
```

### Response

```json
{
  "status": "healthy",
  "service": "phishing-investigator",
  "version": "1.0.0"
}
```

---

# 23. Detailed Health Check

For development, the endpoint may additionally expose dependency status.

```json
{
  "status": "healthy",

  "services": {
    "database": "healthy",
    "ml_model": "healthy",
    "threat_intelligence": "healthy",
    "geolocation": "healthy"
  }
}
```

For production, sensitive infrastructure details should not be exposed publicly.

---

# 24. Error Response Format

All API errors should use a consistent structure.

```json
{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "Email body cannot be empty."
  }
}
```

---

# 25. HTTP Status Codes

| Status | Meaning                         |
| -----: | ------------------------------- |
|  `200` | Successful request              |
|  `201` | Resource created                |
|  `400` | Invalid request                 |
|  `404` | Resource not found              |
|  `422` | Validation error                |
|  `429` | Rate limit exceeded             |
|  `500` | Internal server error           |
|  `503` | Service temporarily unavailable |

---

# 26. Validation Rules

The backend must validate user input before analysis.

### Sender

Must contain a valid email-like structure.

### Subject

Maximum recommended length:

```text
500 characters
```

### Body

Maximum recommended size:

```text
100 KB
```

### Headers

Must be an object when supplied.

### Attachments

Only metadata should be accepted in the MVP.

The prototype should **not automatically execute or open uploaded attachments**.

---

# 27. Analysis Pipeline

The `/api/analyze` endpoint follows this sequence:

```text
                    Request
                       │
                       ▼
                Input Validation
                       │
                       ▼
                Create Analysis ID
                       │
          ┌────────────┼────────────┐
          ▼            ▼            ▼
       ML Engine    URL Engine    Header Engine
          │            │            │
          │            ▼            ▼
          │          DNS/Auth Analysis
          │            │
          └────────────┼────────────┘
                       ▼
                Threat Intelligence
                       │
                       ▼
                  GeoIP Analysis
                       │
                       ▼
                  Risk Engine
                       │
                       ▼
               Explainability
                       │
                       ▼
                Report Generator
                       │
                       ▼
                   PostgreSQL
                       │
                       ▼
                    Response
```

---

# 28. Internal Module Contracts

The REST API is not the only contract.

Each backend module should also expose a predictable internal interface.

## ML Module

Input:

```python
{
    "subject": "...",
    "body": "..."
}
```

Output:

```python
{
    "prediction": "phishing",
    "confidence": 0.96
}
```

---

## URL Analyzer

Input:

```python
{
    "body": "Email text containing URLs..."
}
```

Output:

```python
[
    {
        "url": "https://example.com",
        "domain": "example.com",
        "risk_level": "high"
    }
]
```

---

## DNS/Auth Analyzer

Input:

```python
{
    "domain": "example.com"
}
```

Output:

```python
{
    "spf": "pass",
    "dkim": "fail",
    "dmarc": "fail"
}
```

---

## Threat Intelligence Module

Input:

```python
{
    "indicator": "https://example.com"
}
```

Output:

```python
{
    "status": "available",
    "malicious": 8,
    "suspicious": 2
}
```

---

## GeoIP Module

Input:

```python
{
    "ip": "203.0.113.10"
}
```

Output:

```python
{
    "country": "Example Country",
    "city": "Example City",
    "isp": "Example ISP",
    "latitude": 12.34,
    "longitude": 56.78
}
```

---

# 29. Risk Engine Contract

All analysis modules return evidence to the risk engine.

```text
ML
 └── ML score

URL
 └── URL score

DNS
 └── DNS score

Authentication
 └── Authentication score

Threat Intel
 └── Threat score

Domain/IP
 └── Reputation score
```

The risk engine produces:

```json
{
  "risk_score": 94,
  "classification": "phishing",
  "confidence": 0.96,
  "indicators": []
}
```

The risk engine is the **only module responsible for producing the final risk score**.

---

# 30. Mock API Requirement

During parallel development, the frontend must not wait for the backend.

The frontend should initially use a mock response matching this API specification.

Example:

```text
frontend/
└── src/
    └── mocks/
        └── analysisResponse.json
```

This allows:

```text
Frontend Team ───────────► Work immediately
                              │
Backend Team ────────────────► Work independently
                              │
ML Team ─────────────────────► Work independently
                              │
Security Team ───────────────► Work independently
```

The mock response must follow `API.md` exactly.

---

# 31. API Ownership

| Component              | Owner                 |
| ---------------------- | --------------------- |
| API routes             | Backend               |
| Request schemas        | Backend               |
| Response schemas       | Backend               |
| ML interface           | ML                    |
| Security interface     | Security              |
| Threat-intel interface | Threat Intel          |
| Risk engine            | Backend + ML/Security |
| Frontend API client    | Frontend              |
| Database persistence   | Database              |

No team should independently modify the API response structure.

Changes must first be reflected in this document.

---

# 32. API Versioning

The MVP uses:

```text
/api
```

Future breaking versions can use:

```text
/api/v2
```

Do not introduce versioning complexity into the 12-hour prototype unless required.

---

# 33. Security Requirements

The API must follow these rules:

### Secrets

Never expose:

```text
VirusTotal API key
GeoIP credentials
Database password
Other service credentials
```

through API responses.

### Environment variables

Use:

```text
.env
```

for local secrets.

Commit only:

```text
.env.example
```

### External requests

Every external API request must have:

```text
timeout
exception handling
rate-limit handling
fallback
```

### User input

Treat all submitted email content as untrusted input.

Do not:

```text
execute scripts
execute attachments
render raw HTML without sanitization
follow arbitrary links automatically
```

---

# 34. Performance Requirements

For the hackathon prototype:

```text
Target analysis time: < 10 seconds
```

External API calls should have individual timeouts.

The system should prioritize returning a partial analysis over failing completely.

Example:

```text
ML             ✓
URL Analysis   ✓
DNS            ✓
VirusTotal     ✗ timeout
GeoIP          ✓
                 ↓
           Analysis succeeds
```

The response should indicate:

```json
{
  "threat_intelligence": {
    "virustotal": {
      "status": "timeout"
    }
  }
}
```

---

# 35. API Interaction Example

Complete user journey:

```text
1. User pastes email
        ↓
2. React sends POST /api/analyze
        ↓
3. FastAPI validates input
        ↓
4. ML classifier analyzes language
        ↓
5. URL extractor finds URLs
        ↓
6. DNS module checks domains
        ↓
7. SPF/DKIM/DMARC analyzed
        ↓
8. Threat intelligence queried
        ↓
9. IP geolocation performed
        ↓
10. Risk engine aggregates evidence
        ↓
11. Report generated
        ↓
12. Result stored in PostgreSQL
        ↓
13. JSON returned to React
        ↓
14. Dashboard displays:
        - Risk score
        - Classification
        - Evidence
        - Threat intelligence
        - Map
        - Forensic report
```

---

# 36. Example Frontend API Client

The frontend should interact with the backend through a centralized API service rather than making raw requests throughout individual components.

Conceptually:

```text
src/services/api.js
```

Functions:

```text
analyzeEmail()
getAnalysis()
getHistory()
getReport()
getHealth()
```

Components should call these functions rather than directly constructing API URLs.

---

# 37. OpenAPI Documentation

FastAPI automatically exposes interactive API documentation.

During development:

```text
/docs
```

and:

```text
/redoc
```

The generated OpenAPI specification should remain synchronized with this document.

The development team should use the Swagger interface to manually test endpoints before frontend integration.

---

# 38. MVP API Scope

The following endpoints are **mandatory**:

```text
POST /api/analyze
GET  /api/analysis/{analysis_id}
GET  /api/history
GET  /api/analysis/{analysis_id}/report
GET  /api/health
```

The following are **out of scope for the 12-hour prototype**:

```text
POST /api/auth/login
POST /api/users
DELETE /api/analysis/{id}
POST /api/feedback
POST /api/campaigns
POST /api/webhooks
```

These can be added in future versions.

---

# 39. Source of Truth

The following hierarchy must be followed during implementation:

```text
PRD
 ↓
TRD
 ↓
ARCHITECTURE.md
 ↓
API.md
 ↓
DATABASE.md
 ↓
Implementation
```

If implementation conflicts with the documentation, the team must update the documentation **before** changing the architecture or API.

The AI coding agent must not independently redefine these contracts.

---

# 40. Definition of Done

The API implementation is considered complete when:

* [ ] `POST /api/analyze` works
* [ ] Input validation works
* [ ] ML module is connected
* [ ] URL extraction works
* [ ] DNS analysis works
* [ ] SPF/DKIM/DMARC analysis works
* [ ] Threat intelligence integration works or gracefully falls back
* [ ] Geolocation works or gracefully falls back
* [ ] Risk engine produces 0–100 score
* [ ] Explainable indicators are generated
* [ ] Analysis is stored in PostgreSQL
* [ ] Previous analyses can be retrieved
* [ ] History endpoint works
* [ ] Report endpoint works
* [ ] Health endpoint works
* [ ] API errors follow the standard format
* [ ] Swagger documentation works
* [ ] Frontend can consume the API without custom transformations

---

# 41. Final API Architecture

```text
                         React
                           │
                           │ JSON
                           ▼
                    ┌──────────────┐
                    │    FastAPI   │
                    └──────┬───────┘
                           │
                    POST /analyze
                           │
              ┌────────────┼────────────┐
              │            │            │
              ▼            ▼            ▼
             ML        Forensics    Threat Intel
              │            │            │
              │       ┌────┴────┐   ┌───┴────┐
              │       │         │   │        │
              │      URL       DNS  VT     PhishTank
              │      Auth      Geo  │
              │                    urlscan
              └────────────┬───────────┘
                           │
                           ▼
                     Risk Engine
                           │
                           ▼
                    Report Engine
                           │
                           ▼
                       PostgreSQL
```

**The central API endpoint is `POST /api/analyze`.** Everything else exists to support the investigation workflow around that endpoint.

The key design rule for the team is: **frontend, ML, security, and threat-intelligence developers can all work in parallel because they only need to honor the contracts defined in this document.**
