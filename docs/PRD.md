# Product Requirements Document
## AI-Powered Email Threat Detection, GeoLocation and Forensic Intelligence Platform
**Problem Statement:** SIH26107 (AICTE — Blockchain & Cybersecurity)

---

## 1. Problem statement (restated)

Organizations are increasingly targeted by phishing, business email compromise (BEC), and malware-laden emails. Modern GenAI-written phishing emails no longer contain the spelling/grammar tells that classic filters rely on, making detection harder. Beyond flagging a message as malicious, security teams need to know **where the attack originated** and have an **evidence trail** to investigate and respond — not just a spam/not-spam label.

## 2. Goals

| Goal | Why it matters |
|---|---|
| Classify emails as phishing / BEC / malware / spam / legitimate | Core detection capability, the baseline expectation |
| Trace sender infrastructure to a physical/network origin | Differentiates from a generic spam filter; aids investigation |
| Generate a structured, exportable forensic case file per flagged email | Makes the tool usable by an investigator, not just an inbox filter |
| Detect coordinated campaigns across multiple flagged emails | Shows depth beyond single-email classification; real security value |
| Remain effective against GenAI-written phishing (no typos/grammar tells) | The genuinely hard, current-relevance angle for 2026 |

## 3. Non-goals (explicitly out of scope for the hackathon build)

- Real email client/inbox integration (Gmail/Outlook API quarantine actions) — mocked/stubbed only
- Real endpoint isolation or AV scanning after a malicious attachment is opened — stubbed as a notification, not built
- Multi-tenant user management / auth system — single-session demo tool is sufficient
- Production-grade model accuracy benchmarking — a working, reasonably accurate baseline is the bar, not SOTA

## 4. Users / personas

- **SOC analyst / IT admin** — receives forensic reports, needs fast triage (this is who the dashboard is designed for)
- **End user (indirect)** — the person who received the email; the incident-response stub represents what would happen to protect them
- **Judges (hackathon-specific)** — need to understand the pipeline and see it work live on real-looking input within minutes

## 5. Core features (mapped to the 3 problem-statement pillars)

### 5.1 Threat Detection
- Accept a raw email (paste text or upload `.eml`) as input
- Header analysis: SPF/DKIM/DMARC validation, `Received:` chain parsing, Reply-To mismatch detection
- Content analysis: NLP classifier scoring phishing/BEC/spam likelihood
- URL/attachment analysis: extracted URLs checked against threat-intel feeds
- Combined weighted threat score with confidence and contributing-signal breakdown

### 5.2 GeoLocation
- Extract hop IPs from the `Received:` header chain
- Resolve each hop to approximate geographic location
- Render the routing path on an interactive map

### 5.3 Forensic Intelligence
- Auto-generate a structured case file per flagged email: headers, extracted IOCs (IPs, URLs, hashes), sender reputation, geolocation, threat score breakdown
- Campaign correlation: detect and surface other flagged emails sharing sending infrastructure or template similarity
- Incident-response stub: when an email is marked as already-actioned by a user, show the mocked containment response (password reset trigger, alert to other recipients of the same campaign)

## 6. Success criteria for the demo

- Live classification of 3 prepared sample emails (obvious phish, GenAI-written phish, legitimate) with correct verdicts
- Map visibly renders sender origin for at least one sample
- A forensic report is viewable/exportable for a flagged email
- At least a basic campaign-correlation result shown across 2+ related samples
- Judges can articulate, after the demo, why this is more than "a spam filter"

## 7. Risks

| Risk | Mitigation |
|---|---|
| GenAI phishing evades content classifier | Lean on header/structural anomaly signals, not just content; call this out explicitly in the pitch |
| External APIs (threat intel, geolocation) rate-limited/down during judging | Cache known-good responses locally as fallback |
| Live model behaves unpredictably on judge-provided input | Pre-test and rehearse on prepared samples; don't rely solely on live typed input |
| Team members blocked waiting on each other's modules | Contract-first development — see Implementation Plan |