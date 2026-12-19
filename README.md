# PeopleCore — Employee Lifecycle, Attendance, Leave & Payroll Platform

Technical Skills Evaluation • Project 07 • HRMS / Workforce Management

**Author:** Lakshya Paliwal | **Release evidence:** 19 December 2026

[Source repository](https://github.com/lakshya85664/PeopleCore) • [CI/CD](https://github.com/lakshya85664/PeopleCore/actions) • [Security remediation commit](https://github.com/lakshya85664/PeopleCore/commit/6c1fc6a2db7cd1d3eebd4ac545873826383b96bf)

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

Each script writes separate evidence; use sequentially after corresponding migrations. Regression scripts preserve prior synthetic data and replay existing fixtures. Run them sequentially to reduce resource contention. Workspace-only tests are identified as such.

| Verification | Local result |
|---|---:|
| API unit suite (Vitest 5.1.2 retest) | 21/21 |
| Python tests | 14/14 |
| Deterministic AI evaluation | 6/6 |
| Batch 01 core integration | 29/29 |
| Batch 02 AI integration | 43/43 |
| Batch 03 release integration | 38/38 first run; 33/33 subsequent replay |
| Total across original final suites (not cumulative repeated runs) | **151/151** |
| API and web TypeScript checks | Pass |
| API npm audit after remediation | 0 vulnerabilities |
| Frontend npm audit after remediation | 0 critical; 2 high, 1 moderate |
| AES-256-GCM backup and temporary DB recovery | Pass |
| Worker failure, retry and replay | Pass |
| HTTPS certificate and three HTTP endpoints | Pass (temporary tunnel) |

Evidence: [batch01](evidence/batch01), [batch02](evidence/batch02), [batch03](evidence/batch03). Key release records: [release regression](evidence/batch03/release_integration.txt), [AI evaluation](evidence/batch03/ai_evaluation.json), [backup and restore](evidence/batch03/backup_restore.json), [worker incident](evidence/batch03/worker_incident.txt), [API audit](evidence/batch03/api_audit.txt), [web audit](evidence/batch03/web_audit.txt), [HTTPS](evidence/batch03/https.json).

The 33-check replay follows the already-approved leave branch, rather than repeating all initial approval transitions. A fresh GitHub-hosted database subsequently passed 38/38 after the identifier compatibility correction.

The API audit was repeated inside the rebuilt container, returning zero findings. Frontend type checking and image build passed after Next.js 15.5.31 / Zod 4.6.7 updates. Residual PostCSS and Sharp high-severity findings and one moderate finding require remediation before a real production rollout; no forced major upgrade was made. The critical threshold is not equivalent to a clean security review.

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

### Release record

- Repository: https://github.com/lakshya85664/PeopleCore
- Initial release commit: `a532b63`; security remediation: `6c1fc6a`.
- Initial CI run passed the test gates, but failed dependency audit; image publishing was skipped.
- Remediation CI: [run 50500184205](https://github.com/lakshya85664/PeopleCore/actions/runs/50500184205) hit a PostgreSQL identifier compatibility issue after Zod 4 tightened UUID validation. Commit `d9bf1f2` preserved canonical identifier validation and existing record scopes. [Run 50500804626](https://github.com/lakshya85664/PeopleCore/actions/runs/50500804626) passed all functional/audit gates and published the API image but the registry denied the analytics image. Image-source association labels were added in `31781b2`. [Final release run 50501564998](https://github.com/lakshya85664/PeopleCore/actions/runs/50501564998): **SUCCESS** — build, migrations, types/unit tests, core/AI/release integration, critical-level audits, evidence upload, all three GHCR image publications and cleanup completed successfully.
- Published image names: `ghcr.io/lakshya85664/peoplecore-api`, `ghcr.io/lakshya85664/peoplecore-web`, `ghcr.io/lakshya85664/peoplecore-analytics`. The verified release published commit tag `31781b29312f6939931910dde01a92ce874b1815` and `latest` for all three images; package visibility/access is governed by GitHub settings. Main publishes immutable commit tags and latest only after gates pass.
- HTTPS demo: `https://quartered-justifier-alone.ngrok-free.dev` was verified 19 December 2026 with valid TLS and status 200 for /, /api/v1/health, /api/v1/ready. This URL is temporary and may be offline or assigned to a different project. Recheck before demonstration. Password rotation is required; the verification establishes connectivity, not proof of password rotation.

### Updating the existing repository

```cmd
cd /d E:\Tayana_Major_Projects\PeopleCore
git status --short
git add README.md
git commit -m "Document verified PeopleCore release and assessment coverage"
git push origin main
```

Check the Actions tab after pushing; even documentation commits trigger this workflow. Do not add the remote a second time. Avoid committing .env, backup keys, archive files, node_modules, or logs containing secrets.

## Assessment traceability and limitations

[15-assessment coverage](docs/assessment-coverage.md) • [Batch 01](docs/batch01.md) • [Batch 02](docs/batch02.md) • [Release operations](docs/release.md).

The application is designed for a synthetic assessment. Simulated external integrations are not real email/calendar/bank deliveries, MCP transport is a read-only subset, lexical embeddings have limited semantic recall, live provider smoke, formal peer review and branch-protection enforcement are not verified, and this is not production HR compliance or a statutory payroll engine.


## Repository structure and engineering walkthrough

| Path | Responsibility |
|---|---|
| web/app/page.tsx | Responsive workspace, form interactions, role-aware navigation, AI assistant and workflow controls |
| api/src/app.ts | Express routing, validation, authorization and transactional business operations |
| api/src/db.ts | PostgreSQL connection boundary |
| api/src/ai.ts | Assistant routing, scoped context, guarded proposal and feedback |
| api/src/mcp.ts | Restricted read-only JSON-RPC tools |
| api/src/worker.ts | Scheduled retention and recovery probe |
| analytics/main.py | FastAPI service and Decimal calculations |
| analytics/knowledge.py | Versioned policy vector retrieval |
| analytics/evaluate.py | Deterministic AI benchmark |
| database/001.sql through 005-release.sql | Relational schema, synthetic fixtures, AI and release migrations |
| scripts/ | Local configuration, grouped verification, backups, HTTPS checks |
| docs/api/ | 50 documented OpenAPI operations and Postman collection |
| .github/workflows/ | CI quality gates, GHCR publishing and deployment verification |

## 15-area assessment mapping (verified scope)

| Area | Implementation / evidence |
|---|---|
| 01 Frontend | Interactive Next.js workspace and AI interface, web typecheck/build |
| 02 Node / REST | Express, typed contracts, endpoint tests, API documentation |
| 03 Database | Postgres tenant constraints, unique payroll, transactions, recovery |
| 04 Security | Authentication, RBAC, tenant scoping, input validation, dependency audit |
| 05 Python | Decimal payroll rules, benchmarks, pytest |
| 06 AI service | FastAPI, policy ingestion, lexical retrieval, evaluation |
| 07 Workflow | Attendance and shifts, leave approvals, replay protection |
| 08 Integrations | Mock outbox, CSV export and restricted MCP |
| 09 Containers | Seven services, scoped network and scheduled worker |
| 10 Git collaboration | Git commits, PR template and CODEOWNERS template; real peer review not verified |
| 11 CI/CD | Actions gates and GHCR release automation; see release record |
| 12 Testing | 151 checks across final unit/evaluation/regression suites |
| 13 Documentation | README, OpenAPI, collection and operations runbook |
| 14 Deployment | Verified temporary HTTPS, encrypted backup and recovery |
| 15 Troubleshooting | Incident recovery, outage fallback and regression checks |

## Local troubleshooting

- If the gateway becomes stale after replacing API or web, run `docker compose restart gateway`.
- When web type checking encounters a read-only incremental state, use `docker compose exec -T web npm run typecheck -- --incremental false`.
- Run `docker compose ps` and `docker compose logs --tail 80 api worker` for health and worker diagnosis.
- If a previous project is running, leave its containers and volumes unchanged. Only run Compose from the PeopleCore directory. Avoid global cleanup, `docker system prune`, and local `docker compose down -v`.
- Stop a temporary tunnel when not actively demonstrating; use synthetic records only.

## Operational readiness boundary

This is a release-ready assessment demonstration, not a certified production payroll or personal-data platform. No permanent public hosting, legal payroll compliance, live external delivery, full MCP conformance, external penetration test, or peer approval is claimed. Higher severity frontend dependencies remain in the risk register. Verify a fresh run, scan production images, secure and rotate credentials, configure real review policies and approved retention, and validate legal obligations before production use.
