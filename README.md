# PeopleCore — Employee Lifecycle, Attendance, Leave & Payroll Platform

Technical Skills Evaluation • Project 07 • HRMS / Workforce Management

A synthetic-data, multi-tenant workforce platform with role-scoped HR operations, payroll, analytics and a controlled AI workspace. No real employee data, bank instructions or statutory payroll claims.

## Technology stack

| Component | Technology |
|---|---|
| Frontend | Next.js App Router, React, TypeScript, Tailwind, TanStack Query, Zod |
| Gateway | Nginx loopback HTTP; optional HTTPS tunnel |
| API | Node.js, Express, PostgreSQL parameterized SQL, Zod, JWT |
| Database | PostgreSQL 16, constraints, transactions, indexes, audit |
| Python services | FastAPI, Pydantic, Decimal payroll, httpx, pytest |
| AI | Versioned lexical vector retrieval, deterministic mock and optional OpenAI-compatible provider |
| Jobs | Scheduled retention worker, PostgreSQL ledger, Redis heartbeat |
| DevOps | Docker Compose, GitHub Actions, GHCR |

## Architecture

```mermaid
flowchart LR
  U[Browser] --> N[Nginx gateway :8077]
  N --> W[Next.js web]
  N --> A[Express REST / MCP]
  A --> P[(PostgreSQL)]
  A --> F[FastAPI payroll / analytics / AI]
  J[Retention worker] --> P
  J --> R[(Redis heartbeat)]
  F -. optional approved policy only .-> L[OpenAI-compatible model]
```

Only the gateway has a loopback host port. PostgreSQL, Redis, API, worker, web and FastAPI are private. The Compose project is peoplecore; do not run global prune or remove previous projects.

## Quick start on Windows

Prerequisites: Docker Desktop/Compose, Python 3, Git (Windows CMD).

```cmd
cd /d E:\Tayana_Major_Projects\PeopleCore
python scripts\setup_env.py
docker compose up -d --build --wait postgres redis analytics api web gateway
docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U peoplecore -d peoplecore < database\003-ai.sql
docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U peoplecore -d peoplecore < database\004-policy-seed.sql
docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U peoplecore -d peoplecore < database\005-release.sql
docker compose up -d --wait worker
```

For an existing Batch 02 database, apply only 005 then rebuild changed API/web services and start worker. First-stage schema and synthetic seed (001/002) are initialized by Postgres on a fresh volume. Never delete volumes to apply migrations. Open http://localhost:8077. If 8077 is in use, configure PEOPLECORE_PORT in .env before startup.

## Demo roles and permissions

| Account | Scope |
|---|---|
| admin@peoplecore.test | Tenant administration, audit, HR, payroll, operations |
| hr@peoplecore.test | HR lifecycle, scoped documents, final leave decisions, knowledge |
| manager@peoplecore.test | Own and direct-report records, recommendations, reviews |
| employee@peoplecore.test | Own data, attendance, leave, payslips and AI tools |
| payroll@peoplecore.test | Payroll runs, salary components, test export |
| isolated@peoplecore.test | Separate tenant isolation fixture |

The local password is set in .env by setup_env.py. Rotate prior to public tunnel with scripts/rotate_demo_password.py; do not transmit or publish credentials.

## Core modules

Employee onboarding, activation/offboarding, departments, reporting, attendance check-in/out and audited corrections, overnight shift schedules with IANA timezones, holiday calendar, leave overlap prevention and balances, manager recommendation then HR approval (admin exception), salary components, completed payroll and payslips, performance reviews, scoped synthetic documents, audit and analytics.

Payroll uses Python Decimal half-up rounding, gross=base+allowances+overtime; unpaid deduction=base/period_days×unpaid_days; net=gross-deductions. Rule version synthetic-calendar-v1. Completed monthly payroll is immutable via application API. A PostgreSQL advisory lock and unique tenant-period constraint prevent duplicate runs. Payroll rules are illustrative, not statutory or jurisdiction-specific.

## AI and controlled workflow

In AI workspace ask policy questions or own-record questions. Authorized policy chunks use normalized 128-dimensional hashed lexical vectors, not semantic neural embeddings; embedding version hash-bow-128-v1. Role and tenant filtering occur before retrieval; revocation purges chunks. Deterministic default provider cites exact excerpts. Optional .env settings AI_PROVIDER=openai, AI_BASE_URL, AI_MODEL, AI_API_KEY enable configured compatible provider; AI_ENABLED=false disables AI. Do not submit private data. Model outputs are advisory, not approval decisions. User feedback records a rating without storing assistant text.

A leave agent persists an awaiting_approval proposal; owner confirms to submit a pending leave request, not final approval. Replays use client key and transactional row lock. HR and manager decisions apply separately. Outbox simulates email/calendar; test-only payroll CSV contains synthetic employee codes and totals, never real bank instructions. MCP-compatible JSON-RPC endpoint /api/v1/mcp supports initialize, tools/list, tools/call (own balance/attendance only), ping; limited stateless transport.

## API documentation

- [OpenAPI 3.0](docs/api/openapi.json), also GET /api/v1/openapi.json.
- [Postman collection](docs/api/PeopleCore.postman_collection.json).
- Python internal OpenAPI served by FastAPI, not public.
- POST /auth/login returns access and refresh tokens. Set Authorization: Bearer token; refresh rotates and logout revokes.
- GET /employees, /attendance, /shifts/schedule, /holidays, /leave, /payslips. Payroll/admin POST /payroll with {"period":"2026-11"} safely replays.
- POST /ai/assistant with question; the API enforces actor-derived scopes and per-user AI rate limit.
- Errors: 400 input, 401 auth, 403 permission, 404 not found/scoped, 409 conflict, 429 limit, 503 unavailable.

## Verification and evidence

```cmd
scripts\verify_batch01.cmd
scripts\verify_batch02.cmd
scripts\verify_batch03.cmd
```

Each script writes separate evidence; use sequentially after corresponding migrations. Existing evidence reports Batch 01 29/29 and Batch 02 43/43 integration passes from local Windows runs. Regression scripts preserve prior synthetic data and replay existing fixtures. Actual final evidence comes from evidence/batch03. Workspace-only tests are identified as such.

## Backup, incident and HTTPS

```cmd
python -m pip install cryptography
python scripts\backup_restore.py
docker compose exec -T worker ./node_modules/.bin/tsx src/worker.ts --incident
python scripts\rotate_demo_password.py
```

Backup uses AES-256-GCM with key stored separately in the operator home directory, tests wrong key failure and restores into a disposable DB only. Protect key and archives; never commit either. Retain test backups for seven days, then manually prune. For temporary HTTPS synthetic demo, run an authenticated tunnel to 8077 and verify actual URL using `python scripts\https_check.py https://YOUR-HOST`. Do not expose known demo passwords, production records or database ports. Keep tunnel open only when demonstrating. See [runbook](docs/release.md) for incident actions and rollback.

## Git, CI and container publishing

Commit each implementation batch with descriptive messages. Create an empty repository on GitHub and add its actual remote. Set branch protection and required status checks, replace CODEOWNERS placeholder with real authorized owner and request a peer reviewer. GitHub Actions runs migrations, tests, evaluation, release regression, incident probe and dependency audits, and publishes verified API/web/analytics images to GHCR on main push. Release workflow verifies supplied live HTTPS URL; configure environment approval where supported. Note high/moderate audit findings require review even if CI critical threshold passes.

```cmd
git add .
git status --short
git commit -m "Release PeopleCore workforce platform and operational controls"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/PeopleCore.git
git push -u origin main
```

Actual repository URL, CI result, published package links and public HTTPS evidence must be collected after push/deployment.

## Assessment traceability and limitations

[15-assessment coverage](docs/assessment-coverage.md) • [Batch 01](docs/batch01.md) • [Batch 02](docs/batch02.md) • [Release operations](docs/release.md).

The application is designed for a synthetic assessment. Simulated external integrations are not real email/calendar/bank deliveries, MCP transport is a read-only subset, lexical embeddings have limited semantic recall, the provider smoke and actual CI/HTTPS remain pending until run, and this is not production HR compliance or a statutory payroll engine.
