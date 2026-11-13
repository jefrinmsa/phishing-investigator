# AI_RULES.md

## AI-Powered Phishing Investigation & Threat Analysis Platform

**Version:** 1.0
**Purpose:** Rules for AI coding agents / Claude Opus / Antigravity
**Status:** Mandatory project-level instructions

---

# 1. Purpose

This document defines the rules that every AI coding agent must follow while working on this repository.

The AI agent is an **implementation assistant**, not the project architect.

It must follow the project's existing:

```text
PRD
 ↓
TRD
 ↓
ARCHITECTURE
 ↓
API
 ↓
DATABASE
 ↓
IMPLEMENTATION PLAN
 ↓
GIT WORKFLOW
 ↓
AI RULES
```

If an AI-generated suggestion conflicts with these documents, the documentation takes precedence unless the team explicitly approves the change.

---

# 2. Primary Objective

The AI agent must prioritize:

```text
1. Correctness
2. Security
3. Contract compatibility
4. Simplicity
5. Testability
6. Maintainability
7. Performance
8. Visual polish
```

For the 12-hour hackathon MVP:

> **A simple working implementation is better than a sophisticated incomplete implementation.**

---

# 3. Mandatory Documentation Reading

Before implementing a significant feature, the AI agent MUST inspect the relevant documentation.

### General feature

Read:

```text
docs/PRD.md
docs/TRD.md
docs/ARCHITECTURE.md
docs/IMPLEMENTATION_PLAN.md
```

### API work

Also read:

```text
docs/API.md
```

### Database work

Also read:

```text
docs/DATABASE.md
```

### Git-related work

Also read:

```text
docs/GIT_WORKFLOW.md
```

### Security-related work

Also read:

```text
docs/SECURITY.md
```

---

# 4. Never Assume the Architecture

The AI agent must **inspect the existing repository before coding**.

Do not assume:

```text
"there must be a service for this"
```

or:

```text
"I'll create a microservice."
```

Instead:

```text
Inspect
 ↓
Understand
 ↓
Reuse existing components
 ↓
Implement minimal change
```

---

# 5. No Unrequested Technology

Do not introduce new technologies without approval.

Current approved stack:

```text
Backend
→ Python
→ FastAPI
→ SQLAlchemy

ML
→ Python
→ scikit-learn
→ TF-IDF
→ Gradient Boosting

Security
→ dnspython

Frontend
→ React
→ Tailwind CSS

Database
→ PostgreSQL

Maps
→ Leaflet

Threat Intelligence
→ VirusTotal
→ PhishTank
→ urlscan.io
```

Do not suddenly introduce:

```text
❌ Django
❌ Flask
❌ MongoDB
❌ Firebase
❌ Redis
❌ Kubernetes
❌ GraphQL
❌ Next.js
❌ Another ORM
❌ Another ML framework
```

unless explicitly requested.

---

# 6. No Architecture Overengineering

Do NOT convert the application into:

```text
Frontend
 ↓
API Gateway
 ↓
Service Mesh
 ↓
Microservices
 ↓
Message Queue
 ↓
Multiple databases
```

The MVP should remain:

```text
React
  ↓
FastAPI
  ↓
Analysis Services
  ↓
PostgreSQL
```

External APIs are called by appropriate backend services.

---

# 7. Respect Module Ownership

The repository is divided into:

```text
frontend/
backend/
ml/
database/
docs/
demo/
tests/
```

The AI agent should modify only the files necessary for the requested task.

For example:

> If asked to implement an ML classifier, do not redesign the React frontend.

---

# 8. Minimize Changes

When implementing a feature:

> Change the smallest reasonable number of files.

Do not rewrite working code merely because another implementation looks cleaner.

Avoid unnecessary:

```text
refactoring
renaming
restructuring
dependency changes
architecture changes
```

---

# 9. API Contract Rules

`docs/API.md` is the source of truth for API contracts.

Before modifying an endpoint, verify:

```text
HTTP method
URL
request schema
response schema
status codes
error format
```

For example:

```http
POST /api/analyze
```

must remain compatible with the documented request and response.

---

# 10. Never Silently Change an API

If implementation requires an API change:

```text
STOP
 ↓
Identify required change
 ↓
Update API.md
 ↓
Inform team
 ↓
Update affected clients
 ↓
Test integration
```

Do not silently change:

```json
{
  "sender": "...",
  "subject": "...",
  "body": "..."
}
```

into:

```json
{
  "email_content": "..."
}
```

because it is "cleaner."

---

# 11. Database Rules

`docs/DATABASE.md` is the database source of truth.

Do not:

```text
create random tables
rename columns casually
remove relationships
change types without checking dependencies
```

Any schema change must consider:

```text
Database
 ↓
SQLAlchemy
 ↓
Backend
 ↓
API
 ↓
Frontend
```

---

# 12. Database Migration Rules

Database schema changes must use migrations.

Preferred:

```text
Alembic migration
 ↓
PostgreSQL
```

Never assume:

> "The table already exists on my machine."

The database must be reproducible.

---

# 13. ML Contract

The ML system must expose a predictable interface.

Example:

```python
predict_email(subject, body)
```

Expected output:

```json
{
  "prediction": "phishing",
  "confidence": 0.96
}
```

The AI agent must not expose internal model implementation details through the public API unless specified.

---

# 14. ML Model Rules

The MVP baseline is:

```text
Email
 ↓
Preprocessing
 ↓
TF-IDF
 ↓
Gradient Boosting
 ↓
Prediction
```

Do not replace it with a transformer simply because:

> "BERT will be more accurate."

The project explicitly prioritizes a working MVP.

DistilBERT can be added later as an optional enhancement.

---

# 15. Never Fake ML Results

The AI agent must not hardcode:

```text
Every suspicious email → 95%
```

or:

```text
"phishing" → risk score 100
```

unless the code is explicitly part of a demo fallback.

Real ML results must originate from the model.

Demo results must be clearly marked as demo/cached data.

---

# 16. Risk Engine Rules

The final risk score must be based on evidence.

Potential signals:

```text
ML
URL reputation
DNS
SPF
DKIM
DMARC
Threat intelligence
Infrastructure
Other indicators
```

The AI agent must not arbitrarily override the risk engine to make the demo look better.

---

# 17. Never Invent Threat Intelligence

This is a critical rule.

The system must never fabricate:

```text
VirusTotal detections
PhishTank results
urlscan results
IP reputation
domain reputation
malware detections
```

If the service fails:

```json
{
  "status": "unavailable"
}
```

is preferable to fabricated data.

---

# 18. Cached Threat Intelligence

Cached results are allowed for demo reliability.

However, they must be clearly identified.

Example:

```json
{
  "provider": "virustotal",
  "status": "cached"
}
```

The frontend should not present cached data as:

```text
LIVE VIRUSTOTAL RESULT
```

---

# 19. External API Rules

Every external API request must have:

```text
timeout
error handling
rate-limit handling
fallback behavior
```

Conceptually:

```text
External API
     │
     ├── Success → process result
     │
     ├── Timeout → mark unavailable
     │
     ├── Rate limit → mark rate_limited
     │
     └── Error → mark unavailable
```

One failed provider must not crash the entire analysis.

---

# 20. URL Safety

This project analyzes potentially malicious URLs.

Therefore:

> **Never automatically visit or execute arbitrary URLs submitted in an email.**

The system may:

```text
extract URL
parse URL
normalize URL
analyze domain
query reputation providers
perform controlled DNS lookup
```

It must NOT automatically:

```text
open the URL in a browser
download its contents
execute JavaScript
download files
execute attachments
```

---

# 21. Email Attachment Safety

Do not automatically execute attachments.

Never do:

```text
email attachment
 ↓
execute
```

For the MVP:

```text
attachment
 ↓
metadata/hash analysis
```

is acceptable.

---

# 22. HTML and Email Content

Email content is untrusted input.

Never render raw HTML directly into the frontend.

Use sanitization when displaying HTML email content.

The AI agent must consider:

```text
XSS
HTML injection
malicious scripts
embedded content
```

---

# 23. Input Validation

All API input must be validated.

FastAPI/Pydantic schemas should enforce:

```text
required fields
maximum lengths
valid formats
reasonable payload sizes
```

The backend should reject obviously invalid requests rather than processing arbitrary data.

---

# 24. No Secrets in Code

Never hardcode:

```text
API keys
passwords
database credentials
JWT secrets
private keys
tokens
```

Bad:

```python
VIRUSTOTAL_KEY = "abc123..."
```

Correct:

```python
os.getenv("VIRUSTOTAL_API_KEY")
```

---

# 25. `.env` Rules

Local credentials belong in:

```text
.env
```

The repository should contain:

```text
.env.example
```

but never:

```text
.env
```

The AI agent must check `.gitignore` before creating secret-bearing files.

---

# 26. Frontend Security

Never expose backend API keys in React.

Bad:

```text
React
 ↓
VirusTotal API key
 ↓
VirusTotal
```

Correct:

```text
React
 ↓
FastAPI
 ↓
VirusTotal
```

All sensitive external API credentials remain server-side.

---

# 27. Error Handling

Errors must be predictable.

Bad:

```python
except:
    pass
```

This hides failures.

Prefer:

```text
Catch
 ↓
Log useful information
 ↓
Return controlled error/status
 ↓
Continue where possible
```

---

# 28. Never Hide Errors During Development

Do not implement:

```python
try:
    something()
except:
    return {"success": True}
```

just to make the demo appear functional.

A failed component should be represented accurately.

---

# 29. Logging

Logs should help developers diagnose failures.

Useful:

```text
analysis_id
service
operation
duration
status
error type
```

Avoid logging:

```text
API keys
passwords
tokens
sensitive credentials
```

---

# 30. Async Rules

FastAPI supports asynchronous operations.

Use async appropriately for I/O-bound operations such as:

```text
HTTP requests
external API calls
database operations where supported
```

Do not blindly make CPU-heavy ML operations async.

CPU-heavy operations may need:

```text
worker
thread/process executor
separate model service
```

But don't introduce additional infrastructure unless necessary for the MVP.

---

# 31. Parallel External Requests

Where safe, independent external lookups can execute concurrently.

For example:

```text
             URL
              │
      ┌───────┼────────┐
      ▼       ▼        ▼
 VirusTotal PhishTank urlscan
      │       │        │
      └───────┼────────┘
              ▼
         Risk Engine
```

This reduces total analysis latency.

---

# 32. Do Not Block the Whole Pipeline

If one service fails:

```text
VirusTotal ❌
```

the system should still be able to produce:

```text
ML ✓
URL ✓
DNS ✓
DMARC ✓
GeoIP ✓
Risk ✓
```

with:

```text
Threat Intel = unavailable
```

---

# 33. Frontend State Rules

The frontend should represent:

```text
idle
loading
success
partial success
error
```

Example:

```text
Submit
 ↓
Loading
 ↓
Results
```

If one enrichment fails:

```text
Analysis completed

Threat Intelligence
⚠ Temporarily unavailable
```

Do not show an infinite spinner.

---

# 34. Frontend API Rules

The frontend should communicate through the documented API.

Do not:

```text
Frontend → PostgreSQL
```

Do not:

```text
Frontend → VirusTotal directly
```

Correct:

```text
React
 ↓
FastAPI
 ↓
Services
 ↓
PostgreSQL / External APIs
```

---

# 35. Component Reuse

Before creating a new component, inspect existing components.

If:

```text
RiskCard
```

already exists, reuse it rather than creating:

```text
RiskScoreCard2
RiskCardNew
FinalRiskComponent
```

without reason.

---

# 36. Dependency Rules

Before adding a dependency, ask:

```text
Is it necessary?
Does the current stack already solve this?
Will it increase setup time?
Does it introduce security risk?
Does it complicate deployment?
```

For the 12-hour MVP:

> Avoid dependencies that solve problems already solved by the existing stack.

---

# 37. No Dependency Bloat

Do not install packages simply because they are popular.

For example:

```text
library A
library B
library C
```

when Python standard library or existing dependencies already solve the problem.

Every dependency increases:

```text
setup time
build time
failure surface
security surface
```

---

# 38. Testing Rules

Every significant feature should be tested.

Minimum:

```text
happy path
invalid input
external failure
edge case
```

For example, URL extraction:

```text
Normal URL
Multiple URLs
No URLs
Malformed URL
Suspicious URL
```

---

# 39. Test Before Commit

Before committing:

```bash
git status
git diff
```

Then run relevant tests.

Example:

```bash
pytest
```

Frontend:

```bash
npm run build
```

If the project has linting:

```bash
npm run lint
```

---

# 40. Do Not Modify Tests to Hide Bugs

Never change:

```text
expected result
assertion
test condition
```

just to make failing code pass.

Instead:

```text
Failing test
 ↓
Understand failure
 ↓
Fix implementation
 ↓
Run test
```

If the specification itself changed, update the test and documentation together.

---

# 41. Type Safety

Use types where practical.

Python:

```python
def predict_email(
    subject: str,
    body: str
) -> dict:
    ...
```

Type hints should make interfaces easier to understand.

Frontend should use typed interfaces if TypeScript is used.

Do not introduce TypeScript solely because the AI agent prefers it if the project was already established in JavaScript.

---

# 42. Naming Rules

Use descriptive names.

Good:

```text
analysis_service.py
risk_engine.py
threat_intelligence.py
email_authentication.py
```

Avoid:

```text
helper.py
utils2.py
temp.py
new_service.py
final.py
```

unless the purpose is genuinely generic.

---

# 43. Code Style

Prefer:

```text
small functions
clear names
single responsibility
explicit error handling
minimal nesting
```

Avoid:

```text
huge functions
deep nesting
duplicated logic
magic numbers
hidden side effects
```

---

# 44. Configuration Rules

Configuration belongs outside business logic.

Examples:

```text
API timeout
database URL
API keys
model path
environment
```

should be configurable.

Do not scatter:

```python
timeout = 17
```

through ten different files.

---

# 45. No Magic Risk Weights

Avoid:

```python
score = ml * 0.41 + url * 0.27 + x * 0.32
```

with no explanation.

Risk weights should be centralized and documented.

Example:

```text
risk_engine.py
```

with clearly named constants.

---

# 46. Explainability

The system must provide reasons for its verdict.

Do not output only:

```text
PHISHING — 94
```

Provide evidence such as:

```text
• Suspicious URL
• DMARC failure
• Malicious reputation
• Suspicious domain
• ML classification
```

The purpose is to make the platform an **investigation tool**, not merely a binary classifier.

---

# 47. Geolocation Accuracy Rules

Never describe GeoIP as definitive physical attribution.

Avoid:

> "Attacker is located in Chennai."

Prefer:

> "Observed infrastructure resolves to this approximate location."

IP geolocation is approximate and may represent:

```text
VPN
proxy
cloud server
CDN
hosting provider
NAT
```

---

# 48. Threat Intelligence Interpretation

A threat-intelligence provider result is an evidence signal, not absolute proof.

For example:

```text
VirusTotal: 0 detections
```

does not necessarily mean:

```text
URL = safe
```

The AI agent must avoid overclaiming.

---

# 49. DNS Interpretation

DNS results must be treated as evidence.

For example:

```text
DMARC fail
```

is suspicious but does not automatically prove phishing.

The risk engine should correlate multiple signals.

---

# 50. Demo Integrity

The AI agent must not manipulate the system solely to guarantee a specific demo outcome.

Allowed:

```text
Prepared demo emails
Cached threat-intelligence responses
Fallback mode
Controlled test data
```

Not allowed:

```text
Hardcoding demo email → 99
Fake external API responses presented as live
Fake geolocation
Fake ML predictions
```

---

# 51. Demo Mode

If demo mode exists:

```text
DEMO_MODE=true
```

it must be clearly separated from production behavior.

Example:

```text
Live Analysis
Demo Analysis
```

The system should never silently substitute demo data for live results.

---

# 52. AI Agent Should Not Change Scope

If asked:

> "Fix the URL extraction bug."

Do not additionally:

```text
rewrite database
redesign dashboard
replace ML model
change API
```

unless required to fix the bug.

---

# 53. Ask Before Major Changes

The AI agent should request human approval before:

```text
changing architecture
changing API contracts
changing database schema significantly
adding major dependencies
replacing ML models
removing major functionality
changing authentication/security architecture
```

Small implementation decisions do not require approval.

---

# 54. Preserve Existing Work

Before modifying a file:

```text
inspect current implementation
```

Do not overwrite working code with a clean-room implementation unless explicitly requested.

Especially protect:

```text
API integrations
ML model
database migrations
frontend components
environment configuration
```

---

# 55. Git Rules for AI

The AI agent should never:

```text
force push
delete branches
reset shared branches
rewrite shared history
push secrets
```

without explicit human instruction.

Preferred:

```text
feature branch
 ↓
commit
 ↓
PR
 ↓
review
```

---

# 56. AI Commit Rules

If the agent is asked to commit, use conventional commits.

Examples:

```text
feat: add URL extraction service
fix: handle threat intelligence timeout
test: add risk engine tests
docs: update API documentation
refactor: simplify analysis service
```

Never use:

```text
"AI changes"
"Claude update"
"final changes"
```

---

# 57. Before Finishing a Task

The AI agent must verify:

```text
[ ] Implementation matches requirements
[ ] Existing functionality preserved
[ ] API contract preserved
[ ] Database contract preserved
[ ] No secrets added
[ ] Tests run
[ ] Errors handled
[ ] No unnecessary dependencies
[ ] Git diff reviewed
```

---

# 58. Response Format for AI Coding Tasks

When reporting completed work, the AI agent should provide:

```text
## Implemented

- Feature 1
- Feature 2

## Files Changed

- backend/app/...
- tests/...

## API Changes

None

## Database Changes

None

## Testing

- pytest ✓
- frontend build ✓

## Notes

Any limitations or known issues.
```

This makes AI-generated changes easy for the team to review.

---

# 59. Known Limitations Must Be Honest

If something isn't implemented:

Say:

```text
Not implemented — requires DKIM selector from email headers.
```

Do NOT say:

```text
DKIM verified
```

when it wasn't actually verified.

Similarly:

```text
GeoIP unavailable
```

is better than fabricated coordinates.

---

# 60. Priority During the 12-Hour Hackathon

When forced to choose:

```text
Working core pipeline
        ↓
Correct results
        ↓
Security
        ↓
Error handling
        ↓
Demo reliability
        ↓
UI polish
        ↓
Advanced features
```

Never sacrifice the core pipeline for a low-value feature.

---

# 61. Feature Priority

### P0 — Must work

```text
Email submission
ML detection
URL extraction
Risk score
Evidence
API
Database
Dashboard
```

### P1 — Important

```text
DNS
SPF/DKIM/DMARC
Threat intelligence
GeoIP
Map
Report
```

### P2 — Nice to have

```text
History improvements
Advanced visualizations
Additional analytics
```

### P3 — Future

```text
DistilBERT
Campaign clustering
User accounts
RBAC
Real mailbox integration
Enterprise deployment
```

---

# 62. Performance Rules

Do not optimize prematurely.

First ensure:

```text
correctness
```

Then:

```text
latency
```

Then:

```text
resource usage
```

For the hackathon, an analysis taking a few seconds is acceptable if the experience is reliable and understandable.

---

# 63. Caching Rules

Caching may be used for:

```text
threat-intelligence lookups
DNS results
demo data
```

But cached data must have:

```text
provider
timestamp
status
```

where practical.

Do not confuse stale data with live results.

---

# 64. API Rate Limiting

External services may impose rate limits.

The AI agent should gracefully handle:

```text
HTTP 429
```

and return:

```text
rate_limited
```

rather than repeatedly retrying indefinitely.

---

# 65. Retry Rules

Retries should be:

```text
limited
```

and preferably use:

```text
exponential backoff
```

Do not implement:

```text
while request_failed:
    retry()
```

which can create an infinite loop.

---

# 66. Timeout Rules

Every external network operation needs a finite timeout.

Never allow:

```text
request → hangs forever
```

The analysis pipeline must eventually return a result or controlled failure.

---

# 67. Data Privacy

The system processes email content.

Therefore:

```text
Do not unnecessarily duplicate email contents.
Do not log full email bodies.
Do not expose submitted emails in frontend URLs.
Do not send email content to external providers unless required.
```

Only send the minimum information required for an external lookup.

---

# 68. Production vs MVP

The AI agent must distinguish:

```text
MVP implementation
```

from:

```text
production implementation
```

For example, a local PostgreSQL setup may be perfectly acceptable for the hackathon.

Do not turn every MVP component into enterprise infrastructure.

---

# 69. Documentation Synchronization

When implementation changes an important behavior, update the relevant documentation.

Example:

```text
API changed
→ API.md

Database changed
→ DATABASE.md

Architecture changed
→ ARCHITECTURE.md

Implementation changed
→ IMPLEMENTATION_PLAN.md
```

Documentation should describe the actual system.

---

# 70. No Documentation Drift

Never allow:

```text
API.md says A
Code implements B
Frontend expects C
```

The AI agent should flag inconsistencies rather than silently choosing one.

---

# 71. Conflict Resolution Priority

If two requirements conflict, use:

```text
1. Explicit human instruction
2. Security requirements
3. API contract
4. Database contract
5. Architecture
6. TRD
7. PRD
8. Implementation preference
```

When uncertainty remains:

> Stop and ask rather than making a major architectural assumption.

---

# 72. Final AI Safety Checklist

Before delivering any implementation:

```text
SECURITY
[ ] No secrets
[ ] No arbitrary URL execution
[ ] No attachment execution
[ ] Input validated
[ ] External APIs have timeouts
[ ] External failures handled
[ ] No unsafe HTML rendering

ARCHITECTURE
[ ] Existing architecture respected
[ ] No unnecessary services
[ ] No unnecessary dependencies

API
[ ] API.md followed
[ ] Request schema correct
[ ] Response schema correct
[ ] Errors documented

DATABASE
[ ] DATABASE.md followed
[ ] Relationships preserved
[ ] Migration created if necessary

ML
[ ] Real model output used
[ ] No fabricated predictions
[ ] Confidence correctly represented

DEMO
[ ] Demo fallback clearly identified
[ ] No fake live results
[ ] Core pipeline works

GIT
[ ] Correct branch
[ ] No secrets
[ ] Diff reviewed
[ ] Tests passed
```

---

# 73. The Golden Rule

The AI agent should always follow this principle:

```text
              ┌────────────────────┐
              │ PROJECT DOCUMENTS  │
              └─────────┬──────────┘
                        ↓
                 UNDERSTAND SYSTEM
                        ↓
                  INSPECT CODEBASE
                        ↓
                 IMPLEMENT MINIMUM
                        ↓
                     TEST
                        ↓
                  REVIEW DIFF
                        ↓
                    COMMIT
                        ↓
                 INTEGRATE SAFELY
```

> **Do not let the AI "vibe" its way into changing the project's architecture.**

The AI is there to **implement the team's design**, not continuously redesign it.

---

# 74. One-Line Instruction for Claude/Antigravity

If you want the shortest possible rule for the coding agent:

> **"Read the project documentation before coding, follow the existing architecture and contracts, make the smallest necessary change, never invent security/threat-intelligence results, never expose secrets, test everything you change, and ask before making architectural or contract-level changes."**


