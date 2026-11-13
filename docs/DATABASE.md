# Database Documentation

## AI-Powered Phishing Investigation Platform

**Version:** 1.0
**Status:** MVP / Hackathon Prototype
**Database:** PostgreSQL
**ORM:** SQLAlchemy
**Primary API:** FastAPI

---

# 1. Purpose

This document defines the database architecture, schema, relationships, constraints, indexes, and data-storage strategy for the AI-Powered Phishing Investigation Platform.

The database stores information generated during phishing investigations, including:

* Submitted email information
* Analysis results
* ML predictions
* Extracted URLs and domains
* Security indicators
* SPF/DKIM/DMARC results
* Threat-intelligence results
* IP geolocation
* Risk scores
* Explainable findings
* Analysis timestamps and status

The database is designed for the MVP while keeping the schema extensible for future features such as user accounts, campaign clustering, feedback, and historical reputation analysis.

---

# 2. Database Technology

## 2.1 PostgreSQL

PostgreSQL is selected as the primary database.

### Reasons

* Relational data model fits investigation relationships.
* Strong support for JSON/JSONB.
* Reliable transactions.
* Excellent indexing capabilities.
* Easy integration with Python and SQLAlchemy.
* Suitable for analytical queries.
* Can scale beyond the prototype.

---

# 3. Database Architecture

The conceptual relationship is:

```text
                         ┌──────────────────┐
                         │     ANALYSES     │
                         │                  │
                         │ id               │
                         │ classification   │
                         │ risk_score       │
                         │ confidence       │
                         │ status           │
                         └────────┬─────────┘
                                  │
                ┌─────────────────┼─────────────────┐
                │                 │                 │
                ▼                 ▼                 ▼
        ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
        │ EMAIL_DATA   │  │  INDICATORS  │  │   URLS       │
        └──────────────┘  └──────────────┘  └──────┬───────┘
                                                    │
                                                    ▼
                                           ┌──────────────┐
                                           │ THREAT_INTEL │
                                           └──────────────┘

                                  ANALYSES
                                     │
                                     ▼
                              ┌──────────────┐
                              │ GEO_LOCATIONS│
                              └──────────────┘

                                  ANALYSES
                                     │
                                     ▼
                              ┌──────────────┐
                              │ ML_RESULTS   │
                              └──────────────┘

                                  ANALYSES
                                     │
                                     ▼
                              ┌──────────────┐
                              │ AUTH_RESULTS │
                              └──────────────┘
```

---

# 4. Design Principles

The database follows these principles:

1. Each email analysis receives a unique identifier.
2. Investigation data is linked through `analysis_id`.
3. Frequently queried fields are stored in relational columns.
4. Flexible third-party API responses may be stored using JSONB.
5. Sensitive credentials are never stored in the database.
6. Raw email content is stored only when required by the prototype.
7. Database records should preserve the original analysis result.
8. External API failures should be represented by status fields rather than missing records alone.
9. Foreign-key relationships maintain referential integrity.
10. Indexes are added only where they improve realistic queries.

---

# 5. Core Tables

The MVP contains the following tables:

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

Optional future tables:

```text
users
campaigns
feedback
```

These future tables should NOT be implemented unless the MVP is already complete.

---

# 6. Entity Relationship Diagram

```text
                         ┌─────────────────┐
                         │    ANALYSES     │
                         │─────────────────│
                         │ PK id           │
                         │ classification  │
                         │ risk_score      │
                         │ confidence      │
                         │ status          │
                         │ created_at      │
                         └────────┬────────┘
                                  │
              ┌───────────────────┼────────────────────┐
              │                   │                    │
              │ 1                 │ 1                  │ N
              ▼                   ▼                    ▼
      ┌──────────────┐    ┌──────────────┐     ┌──────────────┐
      │ EMAIL_DATA   │    │  ML_RESULTS  │     │    URLS      │
      │──────────────│    │──────────────│     │──────────────│
      │ PK id        │    │ PK id        │     │ PK id        │
      │ FK analysis  │    │ FK analysis  │     │ FK analysis  │
      │ sender       │    │ prediction   │     │ url          │
      │ subject      │    │ confidence   │     │ domain       │
      │ body         │    │ model        │     │ risk_level   │
      └──────────────┘    └──────────────┘     └──────┬───────┘
                                                       │
                                      ┌────────────────┼───────────────┐
                                      │                │               │
                                      ▼                ▼               ▼
                               THREAT_INTEL       GEO_LOCATION      INDICATORS
```

---

# 7. Table: `analyses`

This is the **central table**.

Every investigation begins with one record in this table.

## Schema

| Column           | Type         | Constraints | Description                    |
| ---------------- | ------------ | ----------- | ------------------------------ |
| `id`             | UUID         | PK          | Unique analysis ID             |
| `classification` | VARCHAR(20)  | NOT NULL    | phishing/legitimate/suspicious |
| `risk_score`     | INTEGER      | NOT NULL    | 0–100                          |
| `confidence`     | DECIMAL(5,4) | NULL        | ML confidence                  |
| `status`         | VARCHAR(20)  | NOT NULL    | processing/completed/failed    |
| `created_at`     | TIMESTAMP    | NOT NULL    | Analysis creation time         |
| `completed_at`   | TIMESTAMP    | NULL        | Completion time                |

### Example

```text
id: 550e8400-e29b-41d4-a716-446655440000
classification: phishing
risk_score: 94
confidence: 0.9600
status: completed
```

---

# 8. Table: `email_data`

Stores the email submitted for analysis.

## Schema

| Column        | Type         | Constraints | Description          |
| ------------- | ------------ | ----------- | -------------------- |
| `id`          | UUID         | PK          | Email record ID      |
| `analysis_id` | UUID         | FK          | Related analysis     |
| `sender`      | VARCHAR(320) | NOT NULL    | Sender address       |
| `subject`     | VARCHAR(500) | NOT NULL    | Email subject        |
| `body`        | TEXT         | NOT NULL    | Email body           |
| `headers`     | JSONB        | NULL        | Parsed email headers |
| `created_at`  | TIMESTAMP    | NOT NULL    | Record creation      |

### Relationship

```text
analyses 1 ─────── 1 email_data
```

One analysis corresponds to one submitted email in the MVP.

---

# 9. Table: `ml_results`

Stores the machine-learning classification result.

## Schema

| Column          | Type         | Constraints | Description         |
| --------------- | ------------ | ----------- | ------------------- |
| `id`            | UUID         | PK          | Result ID           |
| `analysis_id`   | UUID         | FK          | Analysis            |
| `prediction`    | VARCHAR(20)  | NOT NULL    | phishing/legitimate |
| `confidence`    | DECIMAL(5,4) | NOT NULL    | 0–1                 |
| `model_name`    | VARCHAR(100) | NOT NULL    | Model used          |
| `model_version` | VARCHAR(50)  | NULL        | Model version       |
| `created_at`    | TIMESTAMP    | NOT NULL    | Timestamp           |

### Example

```text
prediction: phishing
confidence: 0.9600
model_name: tfidf_gradient_boosting
model_version: 1.0
```

---

# 10. Table: `urls`

Stores every URL extracted from the email.

## Schema

| Column             | Type         | Constraints | Description      |
| ------------------ | ------------ | ----------- | ---------------- |
| `id`               | UUID         | PK          | URL record ID    |
| `analysis_id`      | UUID         | FK          | Related analysis |
| `url`              | TEXT         | NOT NULL    | Original URL     |
| `domain`           | VARCHAR(255) | NULL        | Extracted domain |
| `ip_address`       | INET         | NULL        | Resolved IP      |
| `risk_level`       | VARCHAR(20)  | NULL        | Risk level       |
| `reputation_score` | INTEGER      | NULL        | 0–100            |
| `created_at`       | TIMESTAMP    | NOT NULL    | Timestamp        |

### Relationship

```text
analyses 1 ─────── N urls
```

One email can contain multiple URLs.

---

# 11. Table: `email_authentication`

Stores SPF, DKIM, and DMARC analysis.

## Schema

| Column           | Type         | Description      |
| ---------------- | ------------ | ---------------- |
| `id`             | UUID         | Primary key      |
| `analysis_id`    | UUID         | Related analysis |
| `spf`            | VARCHAR(20)  | SPF result       |
| `dkim`           | VARCHAR(20)  | DKIM result      |
| `dmarc`          | VARCHAR(20)  | DMARC result     |
| `checked_domain` | VARCHAR(255) | Domain checked   |
| `created_at`     | TIMESTAMP    | Timestamp        |

### Possible values

```text
pass
fail
neutral
none
unknown
```

### Relationship

```text
analyses 1 ─────── 1 email_authentication
```

---

# 12. Table: `indicators`

Stores explainable security findings.

## Schema

| Column        | Type        | Description                |
| ------------- | ----------- | -------------------------- |
| `id`          | UUID        | Primary key                |
| `analysis_id` | UUID        | Related analysis           |
| `type`        | VARCHAR(50) | Indicator category         |
| `severity`    | VARCHAR(20) | Severity                   |
| `message`     | TEXT        | Human-readable explanation |
| `value`       | TEXT        | Optional indicator value   |
| `source`      | VARCHAR(50) | Detection source           |
| `created_at`  | TIMESTAMP   | Timestamp                  |

### Example

```text
type: url
severity: high
message: Suspicious URL detected
value: https://example.com/login
source: url_analyzer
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

# 13. Table: `threat_intelligence`

Stores normalized threat-intelligence results.

## Schema

| Column             | Type        | Description                |
| ------------------ | ----------- | -------------------------- |
| `id`               | UUID        | Primary key                |
| `analysis_id`      | UUID        | Related analysis           |
| `indicator_id`     | UUID        | Related IOC                |
| `provider`         | VARCHAR(50) | VT/PhishTank/urlscan       |
| `status`           | VARCHAR(20) | available/timeout/etc.     |
| `malicious_count`  | INTEGER     | Malicious detections       |
| `suspicious_count` | INTEGER     | Suspicious detections      |
| `raw_response`     | JSONB       | Original provider response |
| `checked_at`       | TIMESTAMP   | Lookup timestamp           |

### Example

```text
provider: virustotal
status: available
malicious_count: 8
suspicious_count: 2
```

---

# 14. Table: `geo_locations`

Stores IP geolocation information.

## Schema

| Column        | Type         | Description      |
| ------------- | ------------ | ---------------- |
| `id`          | UUID         | Primary key      |
| `analysis_id` | UUID         | Related analysis |
| `ip_address`  | INET         | IP address       |
| `country`     | VARCHAR(100) | Country          |
| `city`        | VARCHAR(100) | City             |
| `isp`         | VARCHAR(255) | ISP              |
| `latitude`    | DECIMAL(9,6) | Latitude         |
| `longitude`   | DECIMAL(9,6) | Longitude        |
| `provider`    | VARCHAR(50)  | GeoIP provider   |
| `status`      | VARCHAR(20)  | Lookup status    |
| `created_at`  | TIMESTAMP    | Timestamp        |

### Example

```text
IP: 203.0.113.10
Country: Example Country
City: Example City
ISP: Example ISP
Latitude: 12.340000
Longitude: 56.780000
```

---

# 15. Relationship Summary

| Parent     | Child                  | Relationship |
| ---------- | ---------------------- | ------------ |
| `analyses` | `email_data`           | 1:1          |
| `analyses` | `ml_results`           | 1:1          |
| `analyses` | `email_authentication` | 1:1          |
| `analyses` | `urls`                 | 1:N          |
| `analyses` | `indicators`           | 1:N          |
| `analyses` | `threat_intelligence`  | 1:N          |
| `analyses` | `geo_locations`        | 1:N          |

---

# 16. Foreign Keys

All child records must reference a valid analysis.

Example:

```sql
FOREIGN KEY (analysis_id)
REFERENCES analyses(id)
ON DELETE CASCADE
```

This ensures that deleting an analysis also removes its dependent investigation records.

For the MVP, `ON DELETE CASCADE` is acceptable.

For a production system, retention and audit requirements should be evaluated before enabling destructive cascading deletes.

---

# 17. Indexing Strategy

Indexes should focus on fields used for history and investigation queries.

### Recommended indexes

```text
analyses.created_at
analyses.classification
analyses.risk_score

urls.domain
urls.ip_address

indicators.type
indicators.severity

threat_intelligence.provider
threat_intelligence.status

geo_locations.ip_address
```

### Example

```sql
CREATE INDEX idx_analyses_created_at
ON analyses(created_at DESC);
```

---

# 18. UUID Strategy

Use UUIDs instead of sequential integer IDs for investigation records.

Example:

```text
550e8400-e29b-41d4-a716-446655440000
```

Reasons:

* Harder to guess.
* Suitable for distributed systems.
* Avoids exposing sequential record counts.
* Easier migration to future services.

PostgreSQL can use:

```sql
gen_random_uuid()
```

where supported.

---

# 19. JSONB Usage

PostgreSQL `JSONB` should be used selectively.

Recommended fields:

```text
email_data.headers
threat_intelligence.raw_response
```

Example:

```json
{
  "Received": "from mail.example.com",
  "Return-Path": "bounce@example.com",
  "Authentication-Results": "dmarc=fail"
}
```

Do not store the entire database as JSON.

Use relational columns for data that will frequently be:

* filtered
* sorted
* joined
* indexed

Use JSONB for flexible or provider-specific data.

---

# 20. Risk Score Storage

The final risk score belongs in:

```text
analyses.risk_score
```

It should always be between:

```text
0 and 100
```

Database constraint:

```sql
CHECK (risk_score >= 0 AND risk_score <= 100)
```

The database stores the final result but does not calculate the risk score.

Risk calculation belongs to the backend Risk Engine.

---

# 21. Confidence Storage

ML confidence is stored as a decimal:

```text
0.0000 – 1.0000
```

Database constraint:

```sql
CHECK (confidence >= 0 AND confidence <= 1)
```

Example:

```text
0.9642
```

The API may return:

```json
{
  "confidence": 0.9642
}
```

---

# 22. Status Management

Analysis status:

```text
processing
completed
failed
```

Threat-intelligence status:

```text
available
cached
timeout
rate_limited
unavailable
```

These status values allow the frontend to distinguish between:

```text
No malicious result
```

and:

```text
Threat-intelligence service was unavailable
```

These are fundamentally different conditions.

---

# 23. Database Transaction Flow

When a new analysis starts:

```text
BEGIN TRANSACTION
       │
       ▼
Create analysis
       │
       ▼
Store email
       │
       ▼
Run analysis modules
       │
       ├── ML
       ├── URLs
       ├── DNS/Auth
       ├── Threat Intel
       └── GeoIP
       │
       ▼
Store results
       │
       ▼
Calculate final risk
       │
       ▼
Update analysis
       │
       ▼
COMMIT
```

If a critical database operation fails:

```text
ROLLBACK
```

External API failure alone should not automatically roll back the entire investigation.

---

# 24. Example Analysis Record

A completed analysis may look conceptually like:

```text
ANALYSIS
────────────────────────────────
ID             ANL-001
Classification phishing
Risk Score     94
Confidence     0.96
Status         completed

EMAIL
────────────────────────────────
Sender         security@example.com
Subject        Verify your account

ML RESULT
────────────────────────────────
Prediction     phishing
Confidence     0.96

AUTHENTICATION
────────────────────────────────
SPF            fail
DKIM           fail
DMARC          fail

URL
────────────────────────────────
example.com
Risk           high

THREAT INTEL
────────────────────────────────
VirusTotal     8 malicious
PhishTank      phishing

GEOLOCATION
────────────────────────────────
Country        Example Country
City           Example City
ISP            Example ISP

INDICATORS
────────────────────────────────
[HIGH] Suspicious URL
[HIGH] DMARC failure
[CRITICAL] Known malicious activity
```

---

# 25. SQLAlchemy Model Structure

The backend should organize database models approximately as:

```text
backend/
└── app/
    └── models/
        ├── analysis.py
        ├── email.py
        ├── ml_result.py
        ├── url.py
        ├── indicator.py
        ├── authentication.py
        ├── threat_intelligence.py
        └── geolocation.py
```

A central model registry can import these models for SQLAlchemy metadata.

---

# 26. Database Connection Architecture

```text
                 FastAPI
                    │
                    ▼
              SQLAlchemy ORM
                    │
                    ▼
             PostgreSQL Driver
                    │
                    ▼
               PostgreSQL
```

The database connection string must be stored in an environment variable.

Example:

```text
DATABASE_URL=postgresql://username:password@localhost:5432/phishing_db
```

This value must never be committed to GitHub.

The repository should contain only:

```text
.env.example
```

---

# 27. Environment Configuration

Required environment variables:

```text
DATABASE_URL=
VIRUSTOTAL_API_KEY=
PHISHTANK_API_KEY=
URLSCAN_API_KEY=
```

Only services actually used by the implementation need to be configured.

Secrets should never be placed in:

```text
Python source code
React source code
database records
GitHub repository
API responses
```

---

# 28. Data Retention

For the hackathon prototype:

* Keep analysis history in PostgreSQL.
* Store only data required for demonstration.
* Avoid storing unnecessary personal information.
* Avoid storing credentials.
* Avoid storing email attachments themselves.

For a production version, establish explicit:

* retention period
* deletion policy
* privacy policy
* access controls
* audit logging

---

# 29. Database Security

The database should follow these rules:

### Credentials

Use strong database credentials.

### Network

PostgreSQL should not be publicly exposed unnecessarily.

### Least privilege

The application database user should have only the permissions required by the application.

### Sensitive data

Do not store:

```text
API keys
passwords
authentication tokens
private credentials
```

### SQL injection

Use SQLAlchemy parameterized queries rather than constructing SQL using string concatenation.

---

# 30. Backup Strategy

For the MVP:

```text
PostgreSQL
    ↓
Manual database dump
```

Example:

```bash
pg_dump phishing_db > backup.sql
```

Production deployment should use automated backups and tested restoration procedures.

---

# 31. Database Development Workflow

The database developer should work in:

```text
/database
```

and coordinate schema changes with the backend developer.

Recommended structure:

```text
database/
├── models/
├── migrations/
├── seed/
├── database.py
└── README.md
```

If SQLAlchemy/Alembic is used:

```text
Alembic
   ↓
Migration
   ↓
PostgreSQL
```

Every schema modification should be represented as a migration rather than manually changing the production database.

---

# 32. Seed Data

The prototype should include controlled seed data for the demo.

Example:

```text
Demo Analysis 1
→ obvious phishing

Demo Analysis 2
→ legitimate email

Demo Analysis 3
→ sophisticated phishing
```

This provides a fallback if external services are unavailable during judging.

Seed data should clearly be identified as:

```text
DEMO DATA
```

and must not be presented as live threat-intelligence results.

---

# 33. Example Queries

### Recent analyses

```sql
SELECT *
FROM analyses
ORDER BY created_at DESC
LIMIT 10;
```

### High-risk emails

```sql
SELECT *
FROM analyses
WHERE risk_score >= 80
ORDER BY risk_score DESC;
```

### Phishing count

```sql
SELECT COUNT(*)
FROM analyses
WHERE classification = 'phishing';
```

### Most common suspicious domains

```sql
SELECT domain, COUNT(*) AS occurrences
FROM urls
WHERE risk_level IN ('high', 'critical')
GROUP BY domain
ORDER BY occurrences DESC;
```

---

# 34. Performance Considerations

The MVP database workload is expected to be relatively small.

Therefore:

* Keep schema simple.
* Use indexes on realistic query fields.
* Avoid premature partitioning.
* Avoid database sharding.
* Avoid complicated caching infrastructure.

PostgreSQL should easily handle the prototype workload.

If the platform later processes thousands/millions of emails, optimization can include:

```text
Redis
Read replicas
Partitioning
Background workers
Search indexes
Dedicated analytics storage
```

These are future considerations, not MVP requirements.

---

# 35. Future Extensions

The schema can later support:

## Users

```text
users
```

for authentication and role management.

## Campaigns

```text
campaigns
```

to group related phishing emails.

Example:

```text
Campaign
   │
   ├── Email 1
   ├── Email 2
   ├── Email 3
   └── Email 4
```

## Sender reputation

Historical sender behavior can be stored to calculate:

```text
Sender Reputation Score
```

## Analyst feedback

Analysts could mark:

```text
confirmed_phishing
false_positive
confirmed_legitimate
```

This could eventually provide additional training data for the ML model.

---

# 36. MVP Database Scope

The following are mandatory:

```text
✓ PostgreSQL
✓ analyses
✓ email_data
✓ ml_results
✓ urls
✓ indicators
✓ email_authentication
✓ threat_intelligence
✓ geo_locations
✓ Foreign keys
✓ Basic indexes
✓ JSONB for flexible data
✓ SQLAlchemy integration
```

The following are NOT required for the 12-hour prototype:

```text
✗ User authentication
✗ RBAC
✗ Campaign clustering
✗ Data warehouse
✗ Redis
✗ Database sharding
✗ Read replicas
✗ Complex audit system
✗ Multi-region database
```

---

# 37. Definition of Done

The database implementation is complete when:

* [ ] PostgreSQL is running.
* [ ] SQLAlchemy connects successfully.
* [ ] All MVP tables exist.
* [ ] Primary keys are implemented.
* [ ] Foreign keys are implemented.
* [ ] Required constraints are implemented.
* [ ] Risk score constraint is implemented.
* [ ] Confidence constraint is implemented.
* [ ] Required indexes are created.
* [ ] JSONB fields work correctly.
* [ ] Analysis records can be created.
* [ ] Email data can be stored.
* [ ] ML results can be stored.
* [ ] URLs can be stored.
* [ ] Indicators can be stored.
* [ ] Authentication results can be stored.
* [ ] Threat-intelligence results can be stored.
* [ ] Geolocation results can be stored.
* [ ] Complete analysis can be retrieved using `analysis_id`.
* [ ] History query works.
* [ ] Database migrations are reproducible.
* [ ] Demo seed data is available.
* [ ] No secrets are stored in Git.

---

# 38. Final Database Architecture

```text
                         FASTAPI
                            │
                       SQLAlchemy
                            │
                            ▼
                    ┌───────────────┐
                    │   ANALYSES    │
                    │───────────────│
                    │ Risk Score    │
                    │ Classification│
                    │ Confidence    │
                    │ Status        │
                    └───────┬───────┘
                            │
        ┌───────────┬───────┼────────┬───────────┐
        │           │       │        │           │
        ▼           ▼       ▼        ▼           ▼
      EMAIL         ML     URL    AUTH       INDICATORS
      DATA        RESULT   DATA   RESULT
                            │
                            ▼
                    THREAT INTEL
                            │
                            ▼
                       GEOLOCATION

                            │
                            ▼
                       PostgreSQL
```

---

# 39. Database ↔ API Mapping

The API and database must remain synchronized.

| API Data               | Database                  |
| ---------------------- | ------------------------- |
| `analysis_id`          | `analyses.id`             |
| `classification`       | `analyses.classification` |
| `risk_score`           | `analyses.risk_score`     |
| `confidence`           | `analyses.confidence`     |
| `sender`               | `email_data.sender`       |
| `subject`              | `email_data.subject`      |
| `body`                 | `email_data.body`         |
| `ml_analysis`          | `ml_results`              |
| `urls`                 | `urls`                    |
| `email_authentication` | `email_authentication`    |
| `indicators`           | `indicators`              |
| `threat_intelligence`  | `threat_intelligence`     |
| `geolocation`          | `geo_locations`           |

This mapping allows the backend team to translate database records into the API response defined in `API.md`.

---

# 40. Source of Truth

The database implementation must follow:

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
SQLAlchemy Models
 ↓
PostgreSQL
```

The database team must not independently introduce new entities or change API-facing fields without coordinating with the backend team.

The objective of the MVP schema is:

> **Store enough structured evidence to reconstruct an investigation without creating unnecessary database complexity.**
