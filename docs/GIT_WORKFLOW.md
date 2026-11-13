# GIT_WORKFLOW.md

## AI-Powered Phishing Investigation & Threat Analysis Platform

**Version:** 1.0
**Repository Type:** Monorepo
**Development Model:** Parallel team development
**Target:** 12-hour hackathon MVP
**Primary Platform:** GitHub

---

# 1. Purpose

This document defines the Git and GitHub workflow for the project.

The workflow is designed to allow multiple team members to work **in parallel** without:

* overwriting each other's code
* creating merge conflicts unnecessarily
* breaking the working application
* modifying another team's module accidentally
* committing API keys or secrets
* making uncontrolled architecture changes

The core principle is:

> **Each team owns a clearly defined area of the repository and integrates through agreed contracts.**

---

# 2. Repository Structure

The project uses a monorepo.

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
├── demo/
│
├── docs/
│
├── tests/
│
├── .github/
│   └── workflows/
│
├── .env.example
├── .gitignore
├── CLAUDE.md
├── README.md
└── docker-compose.yml
```

---

# 3. Branch Architecture

Use the following branch structure:

```text
main
  │
  └── develop
        │
        ├── feature/frontend
        ├── feature/backend
        ├── feature/ml
        ├── feature/security
        ├── feature/database
        └── feature/integration
```

### `main`

Production/demo-ready branch.

Rules:

* No direct development.
* No direct pushes.
* Only stable code.
* Used for the final judging/demo version.

---

### `develop`

Integration branch.

Purpose:

* Combine completed team features.
* Detect integration problems.
* Test the complete application before merging into `main`.

---

### Feature branches

Each team works primarily on its own branch.

```text
feature/frontend
feature/backend
feature/ml
feature/security
feature/database
feature/integration
```

---

# 4. Team Ownership

| Team               | Branch                | Primary Directory       |
| ------------------ | --------------------- | ----------------------- |
| Project Lead       | `feature/integration` | Integration/config      |
| Frontend           | `feature/frontend`    | `/frontend`             |
| Backend            | `feature/backend`     | `/backend`              |
| ML                 | `feature/ml`          | `/ml`                   |
| Security/Forensics | `feature/security`    | `/backend/app/security` |
| Database           | `feature/database`    | `/database`             |

Ownership does **not** mean other developers can never touch a directory.

It means:

> The owner should be informed before substantial changes are made to their module.

---

# 5. Branch Naming Convention

Use:

```text
feature/<component>
```

Examples:

```text
feature/frontend
feature/backend
feature/ml
feature/security
feature/database
```

For smaller tasks:

```text
feature/frontend-analysis-page
feature/backend-analysis-api
feature/ml-classifier
feature/security-url-extractor
feature/database-schema
```

Bug fixes:

```text
fix/api-validation
fix/map-rendering
fix/ml-loading
fix/database-relationship
```

Documentation:

```text
docs/api-update
docs/database-update
```

---

# 6. Initial Repository Setup

One person should create the repository.

```bash
git init
git branch -M main
git remote add origin <repository-url>
```

Create the initial structure:

```bash
mkdir frontend backend ml database demo docs tests
```

Then:

```bash
git add .
git commit -m "chore: initialize project repository"
git push -u origin main
```

---

# 7. Create Development Branch

Create the integration branch:

```bash
git checkout -b develop
git push -u origin develop
```

All feature branches should originate from `develop`.

---

# 8. Creating a Team Branch

Example for the frontend developer:

```bash
git checkout develop
git pull origin develop
git checkout -b feature/frontend
```

Push:

```bash
git push -u origin feature/frontend
```

The same process applies to other teams.

---

# 9. Standard Daily Workflow

Every developer follows:

```text
Pull latest changes
       ↓
Create/update feature branch
       ↓
Write code
       ↓
Run tests
       ↓
Commit
       ↓
Push
       ↓
Create Pull Request
       ↓
Review
       ↓
Merge
```

---

# 10. Before Starting Work

Always synchronize your branch.

```bash
git checkout feature/frontend
git fetch origin
git merge origin/develop
```

Or:

```bash
git pull origin develop
```

Then verify:

```bash
git status
```

You should start work with a clean working tree.

---

# 11. Commit Convention

Use conventional commit prefixes.

### Features

```text
feat:
```

Example:

```bash
git commit -m "feat: add email analysis dashboard"
```

### Bug fixes

```text
fix:
```

Example:

```bash
git commit -m "fix: handle invalid analysis response"
```

### Documentation

```text
docs:
```

Example:

```bash
git commit -m "docs: update API documentation"
```

### Refactoring

```text
refactor:
```

Example:

```bash
git commit -m "refactor: simplify risk calculation"
```

### Configuration

```text
chore:
```

Example:

```bash
git commit -m "chore: configure environment variables"
```

### Tests

```text
test:
```

Example:

```bash
git commit -m "test: add analysis endpoint tests"
```

---

# 12. Good Commit vs Bad Commit

### Good

```text
feat: add phishing risk score component
```

```text
fix: handle VirusTotal timeout
```

```text
feat: add URL extraction service
```

### Avoid

```text
update
```

```text
changes
```

```text
final
```

```text
final final
```

```text
working now
```

Commits should describe **what changed**, not how you felt about it.

---

# 13. Commit Size

Avoid giant commits.

Bad:

```text
feat: build entire application
```

Containing:

```text
Frontend
Backend
ML
Database
Security
```

Prefer:

```text
feat: add analysis API
feat: add URL extraction
feat: add risk score component
feat: add PostgreSQL models
```

This makes debugging and reverting significantly easier.

---

# 14. Pull Request Workflow

When a feature is ready:

```bash
git push origin feature/frontend
```

Create a Pull Request:

```text
feature/frontend
        ↓
     develop
```

PR title:

```text
feat: implement phishing analysis dashboard
```

PR description:

```text
## What changed

- Added email submission form
- Added analysis result page
- Added risk score component
- Connected frontend to /api/analyze

## Testing

- Tested phishing email
- Tested legitimate email
- Tested API failure state

## Dependencies

Requires backend /api/analyze endpoint.
```

---

# 15. Pull Request Rules

Before merging:

* [ ] Code runs.
* [ ] No obvious errors.
* [ ] Tests pass.
* [ ] No secrets committed.
* [ ] API contract is respected.
* [ ] Database contract is respected.
* [ ] No unrelated files modified.
* [ ] README/docs updated if necessary.

For the hackathon, **one reviewer is sufficient**.

Do not create a bureaucratic review process that consumes your 12 hours.

---

# 16. Merge Strategy

Use:

```text
Squash and merge
```

when merging feature branches.

Example:

```text
feature/frontend
      │
      ├── commit
      ├── commit
      ├── commit
      └── commit
             ↓
          Squash
             ↓
          develop
```

This keeps the `develop` history clean.

---

# 17. Important: Never Force-Push Shared Branches

Do NOT do:

```bash
git push --force origin develop
```

or:

```bash
git push --force origin main
```

unless the team explicitly understands the consequences.

Force-pushing can destroy another developer's work.

---

# 18. Preventing Merge Conflicts

The most important rule:

> **Do not have multiple developers editing the same files unnecessarily.**

For example:

```text
Frontend team
→ frontend/

ML team
→ ml/

Database team
→ database/

Backend team
→ backend/
```

This dramatically reduces conflicts.

---

# 19. Shared Files

Some files are high-conflict files.

Examples:

```text
README.md
docker-compose.yml
requirements.txt
package.json
.env.example
API.md
ARCHITECTURE.md
```

Do not allow six people to edit these simultaneously.

Assign ownership.

| File                 | Owner        |
| -------------------- | ------------ |
| `README.md`          | Project Lead |
| `API.md`             | Backend      |
| `DATABASE.md`        | Database     |
| `ARCHITECTURE.md`    | Project Lead |
| `docker-compose.yml` | Integration  |
| `requirements.txt`   | Backend      |
| `package.json`       | Frontend     |
| `.env.example`       | Integration  |

---

# 20. API Contract Rule

The API is a shared contract between:

```text
Frontend
    ↕
Backend
```

If the API documentation specifies:

```http
POST /api/analyze
```

with:

```json
{
  "sender": "...",
  "subject": "...",
  "body": "..."
}
```

the backend must not suddenly change it to:

```json
{
  "email_content": "..."
}
```

without coordinating with the frontend.

If the contract changes:

```text
Update API.md
       ↓
Inform frontend
       ↓
Update backend
       ↓
Update frontend
       ↓
Test integration
```

---

# 21. Mock-First Development

This is critical for parallel development.

The frontend should **not wait for the backend**.

Frontend initially uses:

```json
{
  "analysis_id": "demo-001",
  "classification": "phishing",
  "risk_score": 94,
  "confidence": 0.96,
  "indicators": [
    {
      "severity": "high",
      "message": "Suspicious URL detected"
    }
  ]
}
```

Meanwhile backend develops the real API.

Later:

```text
Mock API
   ↓
Real API
```

This allows parallel work.

---

# 22. ML Contract

The ML team should expose a stable interface.

Example:

```python
predict_email(subject, body)
```

Returns:

```json
{
  "prediction": "phishing",
  "confidence": 0.96
}
```

The backend should depend on this interface rather than ML implementation details.

The ML team can internally change:

```text
TF-IDF
Gradient Boosting
DistilBERT
```

without forcing the backend to change its API.

---

# 23. Security Module Contract

Security modules should also expose standardized outputs.

Example:

```python
extract_urls(email_body)
```

Returns:

```json
[
  {
    "url": "https://example.com/login",
    "domain": "example.com"
  }
]
```

DNS:

```python
analyze_domain(domain)
```

Returns:

```json
{
  "spf": "pass",
  "dmarc": "fail",
  "mx": true
}
```

The backend consumes these outputs.

---

# 24. Database Contract

Database schema is defined in:

```text
docs/DATABASE.md
```

Developers should not randomly create tables.

If a new entity is required:

```text
Developer proposes change
       ↓
Database owner reviews
       ↓
DATABASE.md updated
       ↓
Migration created
       ↓
Code updated
```

---

# 25. Database Migrations

Use Alembic.

Example:

```bash
alembic revision --autogenerate -m "add threat intelligence table"
```

Then:

```bash
alembic upgrade head
```

Never rely on:

```text
"it works on my PostgreSQL installation"
```

The database should be reproducible.

---

# 26. Environment Variables

Create:

```text
.env
```

locally.

Example:

```text
DATABASE_URL=...
VIRUSTOTAL_API_KEY=...
PHISHTANK_API_KEY=...
URLSCAN_API_KEY=...
```

Never commit `.env`.

Commit:

```text
.env.example
```

Example:

```text
DATABASE_URL=
VIRUSTOTAL_API_KEY=
PHISHTANK_API_KEY=
URLSCAN_API_KEY=
```

---

# 27. `.gitignore`

Minimum:

```gitignore
# Environment
.env
.env.local

# Python
__pycache__/
*.pyc
.venv/
venv/

# Node
node_modules/
dist/
build/

# ML
*.pkl
*.joblib
models/

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db

# Logs
*.log

# Temporary
tmp/
temp/
```

If the trained model is small and intentionally part of the demo, it can be versioned; otherwise use Git LFS or an artifact store rather than bloating normal Git history.

---

# 28. Secret Management

Before every push:

```bash
git diff
```

Check that you aren't committing:

```text
API keys
passwords
database credentials
tokens
private certificates
```

If a secret is accidentally committed:

> Assume it is compromised and rotate it immediately.

Simply deleting the file in a later commit does **not** remove the secret from Git history.

---

# 29. AI Coding Agent Workflow

Because you're using an AI coding agent, Git discipline becomes even more important.

Before asking the agent to implement something:

```text
1. Read CLAUDE.md
2. Read relevant documentation
3. Inspect existing code
4. Identify owned files
5. Implement one feature
6. Run tests
7. Review diff
8. Commit
```

Do not give the agent:

```text
"Build the entire project."
```

Instead:

```text
"Implement POST /api/analyze according to docs/API.md.
Do not modify the database schema.
Do not change the response contract.
Run the backend tests after implementation."
```

---

# 30. AI Agent Change Boundary

The coding agent should follow:

```text
Task
 ↓
Relevant module
 ↓
Minimal required files
 ↓
Tests
 ↓
Diff review
```

It should NOT:

```text
Modify architecture
+ change API
+ rewrite database
+ redesign frontend
```

just because it thinks the project could be improved.

---

# 31. Before Accepting AI-Generated Code

Run:

```bash
git diff
```

Ask:

### Did it modify files it shouldn't?

```text
✓
```

### Did it introduce a new dependency?

```text
✓
```

### Did it change an API?

```text
✓
```

### Did it expose secrets?

```text
✓
```

### Did it remove existing functionality?

```text
✓
```

### Did it create unnecessary complexity?

```text
✓
```

Only then commit.

---

# 32. Integration Branch

The integration owner periodically merges completed branches:

```text
feature/ml
     ↓
   develop

feature/backend
     ↓
   develop

feature/security
     ↓
   develop

feature/database
     ↓
   develop

feature/frontend
     ↓
   develop
```

After merging:

```bash
git pull origin develop
```

Run the complete application.

---

# 33. Integration Order

For this project, use:

```text
1. Database
       ↓
2. Backend skeleton
       ↓
3. ML
       ↓
4. Security modules
       ↓
5. Risk engine
       ↓
6. Frontend
       ↓
7. Threat intelligence
       ↓
8. GeoIP/map
       ↓
9. Report
```

However, teams should still work simultaneously using mocks.

---

# 34. Integration Checkpoints

Use these milestones.

### Checkpoint 1 — 2 hours

```text
✓ Repository
✓ Branches
✓ Frontend skeleton
✓ Backend skeleton
✓ Database running
✓ ML pipeline started
```

---

### Checkpoint 2 — 4 hours

```text
✓ ML prediction works
✓ URL extraction works
✓ Backend endpoint works
✓ Database schema works
✓ Frontend UI works
```

---

### Checkpoint 3 — 6 hours

```text
✓ Backend + ML integrated
✓ Security integrated
✓ Database persistence works
✓ Risk engine works
```

---

### Checkpoint 4 — 8 hours

```text
✓ Frontend + backend integrated
✓ Threat intelligence
✓ GeoIP
✓ Map
✓ Report
```

---

### Checkpoint 5 — 10 hours

```text
✓ Full end-to-end analysis
✓ Demo emails
✓ Error handling
✓ Fallbacks
```

---

### Checkpoint 6 — 11 hours

```text
🔒 CODE FREEZE
```

Only bug fixes after this point.

---

# 35. Code Freeze

At approximately:

```text
T = 11 hours
```

freeze the repository.

No:

```text
❌ New features
❌ New libraries
❌ Architecture changes
❌ Database redesign
❌ Model replacement
❌ UI redesign
```

Only:

```text
✓ Bug fixes
✓ Configuration fixes
✓ Demo fixes
✓ Critical security fixes
```

---

# 36. Release Process

When the final demo version is stable:

```text
develop
   ↓
Pull Request
   ↓
main
```

Create a release tag:

```bash
git checkout main
git pull origin main
git tag -a v1.0.0 -m "Hackathon MVP"
git push origin v1.0.0
```

---

# 37. Emergency Recovery

If the latest version breaks the application:

```text
main
 ↓
last known good commit
```

Find commits:

```bash
git log --oneline
```

If necessary, revert:

```bash
git revert <commit>
```

Do not immediately rewrite shared history.

---

# 38. Demo Branch

For the final presentation, optionally create:

```text
demo/v1.0
```

from the tested `main`.

This provides a stable reference for the judging environment.

---

# 39. GitHub Issues

Create issues based on modules.

Example:

```text
[ML] Train baseline classifier
[ML] Create prediction interface

[BACKEND] Create FastAPI skeleton
[BACKEND] Implement /api/analyze

[SECURITY] Implement URL extraction
[SECURITY] Implement DNS analyzer

[DATABASE] Create PostgreSQL schema
[DATABASE] Configure Alembic

[FRONTEND] Create analysis page
[FRONTEND] Integrate analysis API

[INTEGRATION] Connect ML to backend
[INTEGRATION] Connect database
```

---

# 40. Labels

Recommended labels:

```text
frontend
backend
ml
security
database
integration
bug
critical
documentation
demo
```

Priority:

```text
P0 = Demo blocker
P1 = Critical
P2 = Important
P3 = Nice to have
```

For a 12-hour hackathon:

> **P0/P1 only until the core pipeline works.**

---

# 41. Pull Request Template

Create:

```text
.github/
└── pull_request_template.md
```

Use:

```markdown
## Description

What does this PR implement?

## Changes

- 
- 
- 

## Testing

- [ ] Tested locally
- [ ] Existing tests pass
- [ ] New tests added if required

## API Changes

- [ ] No API changes
- [ ] API.md updated

## Database Changes

- [ ] No database changes
- [ ] DATABASE.md updated
- [ ] Migration added

## Security

- [ ] No secrets committed
- [ ] External API failures handled
- [ ] No unsafe URL execution

## Demo Impact

- [ ] No impact
- [ ] Improves demo
- [ ] Requires integration testing
```

---

# 42. GitHub Actions

For the MVP, keep CI simple.

Recommended workflow:

```text
Push / Pull Request
        ↓
Install dependencies
        ↓
Lint
        ↓
Run tests
        ↓
Build frontend
        ↓
PASS / FAIL
```

Suggested:

```text
.github/workflows/
└── ci.yml
```

Do not spend hours building sophisticated CI/CD infrastructure.

---

# 43. Final Repository Structure

The final repository should look like:

```text
phishing-investigator/
│
├── .github/
│   ├── workflows/
│   │   └── ci.yml
│   └── pull_request_template.md
│
├── backend/
│   └── app/
│       ├── api/
│       ├── models/
│       ├── schemas/
│       ├── services/
│       └── security/
│
├── frontend/
│   ├── src/
│   └── public/
│
├── ml/
│   ├── data/
│   ├── training/
│   ├── inference/
│   └── models/
│
├── database/
│   ├── migrations/
│   └── README.md
│
├── demo/
│   ├── emails/
│   └── cached_results/
│
├── tests/
│
├── docs/
│   ├── PRD.md
│   ├── TRD.md
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── DATABASE.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── GIT_WORKFLOW.md
│   ├── SECURITY.md
│   └── DEMO_PLAN.md
│
├── .env.example
├── .gitignore
├── CLAUDE.md
├── docker-compose.yml
└── README.md
```

---

# 44. Golden Rules

Your entire team only needs to remember these **10 rules**:

```text
1. Never work directly on main.

2. Pull before starting work.

3. Work in your team's feature branch.

4. Don't modify another team's module unnecessarily.

5. Follow API.md and DATABASE.md.

6. Make small, meaningful commits.

7. Never commit secrets.

8. Test before opening a PR.

9. Don't merge untested code into develop.

10. At 11 hours: CODE FREEZE.
```

---

# 45. Recommended Git Workflow for Your 12-Hour Build

The actual workflow should be:

```text
                    GitHub
                       │
                    main
                       │
                    develop
                       │
       ┌───────────────┼────────────────┐
       │               │                │
       ▼               ▼                ▼
 frontend           backend             ML
       │               │                │
       ▼               ▼                ▼
 security          database         integration
       │               │                │
       └───────────────┼────────────────┘
                       ▼
                    develop
                       │
                 FULL TESTING
                       │
                       ▼
                     main
                       │
                       ▼
                  v1.0.0 DEMO
```

### The key idea

**Git is not just version control for this project; it is your parallel-development coordination system.**

Your `PRD → TRD → Architecture → API → Database → Implementation Plan → Git Workflow` documentation chain now gives the AI coding agent and your team a clear source of truth before implementation begins.
