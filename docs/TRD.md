# Technical Requirements Document
## AI-Powered Email Threat Detection, GeoLocation and Forensic Intelligence Platform

---

## 1. Tech stack

| Layer | Choice | Why |
|---|---|---|
| Backend/API | Python + FastAPI | Async support for parallel external calls (threat intel, geolocation); native fit with ML libraries; auto-generated OpenAPI docs speed up contract-first work |
| Content classifier | scikit-learn (TF-IDF + gradient boosting) baseline, optional DistilBERT upgrade | Fast to train, no GPU dependency for baseline; transformer only if time allows |
| Header/auth checks | dnspython | Standard library for SPF/DKIM/DMARC record queries |
| Geolocation | MaxMind GeoLite2 (local DB) or ip-api.com | Free tier, no per-call cost; GeoLite2 avoids live-demo rate-limit risk |
| Threat intel | VirusTotal, PhishTank, urlscan.io | Free tier, cross-checks classifier output against known-bad indicators |
| Frontend | React + Tailwind | Live interactive state for score/map/report; fast styling for hackathon pace |
| Map rendering | Leaflet.js | Free, no billing-enabled API key required (unlike Google Maps) — avoids live-demo failure risk |
| Database | PostgreSQL | Relational data (sender → email history → campaign cluster) fits joins naturally; `jsonb` support for flexible forensic-report fields |

## 2. System modules

1. **Ingestion** — parses raw `.eml` / pasted email text into headers, body, attachments
2. **Header & Auth Analysis** — SPF/DKIM/DMARC validation, hop-chain extraction
3. **Content NLP Classifier** — phishing/BEC/spam scoring
4. **URL & Attachment Scanner** — threat-intel lookups on extracted URLs/hashes
5. **Threat Scoring Engine** — combines signals 2–4 into a weighted score + confidence
6. **Geolocation** — resolves hop IPs to origin, feeds the map
7. **Forensic Report Generator** — builds the structured case file, runs campaign correlation
8. **Incident-Response Stub** — mocked containment actions triggered above a threat threshold
9. **Dashboard (frontend)** — consumes all of the above via API

## 3. API contract (define this FIRST — everything else builds against it)

### `POST /api/analyze`
**Request:**
```json
{
  "raw_email": "string (full .eml content or pasted headers+body)",
  "already_actioned": {
    "clicked_link": false,
    "entered_credentials": false,
    "opened_attachment": false,
    "replied": false
  }
}
```

**Response:**
```json
{
  "email_id": "uuid",
  "verdict": "phishing | bec | malware | spam | legitimate",
  "threat_score": 0.87,
  "confidence": 0.91,
  "signals": {
    "header_score": 0.9,
    "content_score": 0.82,
    "url_score": 0.95
  },
  "auth_results": { "spf": "fail", "dkim": "fail", "dmarc": "fail" },
  "hop_chain": [
    { "ip": "203.0.113.5", "lat": 55.75, "lon": 37.61, "country": "RU" }
  ],
  "iocs": {
    "urls": ["http://malicious-example.com"],
    "attachment_hashes": []
  },
  "campaign_id": "uuid or null",
  "related_emails": ["email_id_1", "email_id_2"],
  "incident_response": {
    "triggered": true,
    "actions": ["password_reset_recommended", "recipients_of_campaign_notified"]
  }
}
```

### `GET /api/report/{email_id}`
Returns the full forensic case file (superset of the analyze response, formatted for export).

### `GET /api/campaigns`
Returns clustered campaigns across all analyzed emails, for the dashboard's campaign view.

> **Why this matters for parallel work:** frontend can build the entire dashboard against a hardcoded mock of this JSON before the backend is finished. ML/backend can build and test each module independently as long as it produces fields that fit this shape. Agree on this contract in the first hour and do not change field names casually after that.

## 4. Data model (Postgres)

- `emails` (id, raw_content, verdict, threat_score, confidence, created_at)
- `signals` (email_id FK, header_score, content_score, url_score)
- `iocs` (email_id FK, type [url/ip/hash], value)
- `hops` (email_id FK, ip, lat, lon, country, hop_order)
- `campaigns` (id, first_seen, template_signature)
- `campaign_members` (campaign_id FK, email_id FK)

## 5. Non-functional requirements

- Analysis of a single email should complete in under ~5 seconds for a live demo (avoid long-running synchronous model calls in the request path where possible)
- External API calls (threat intel, geolocation) must have a local fallback/cache so a lost connection doesn't break the demo
- No real user data or credentials should be used in demo samples — construct synthetic phishing examples