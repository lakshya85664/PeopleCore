# 15-assessment traceability (release candidate)
| # | Evidence / implementation | Remaining verification or limit |
|---|---|---|
| 01 | Next.js responsive HR/AI UI; feedback and references | Browser screenshot; no durable conversation history |
| 02 | Typed Express REST, auth, provider boundary, metadata and MCP | Live provider optional; mock default |
| 03 | PostgreSQL FKs, indexes, salary/leave/payroll, hashed vector metadata | lexical vectors rather than pgvector; synthetic scale |
| 04 | JWT sessions, RBAC, tenant scope, injection and tool ACL | production external security review not claimed |
| 05 | Python Decimal payroll, benchmark, ingestion/evaluation | synthetic configurable rules, no statutory guarantee |
| 06 | FastAPI workforce and model/retrieval service | deterministic metrics and optional hosted provider |
| 07 | Attendance/overnight schedule, holiday calendar, overlap constraint, manager recommendation then HR confirmation, approval checkpoints | admin exception documented; live regression pending |
| 08 | Scoped documents, simulated email/calendar and mock payroll export, read-only MCP-compatible adapter | no external email, bank, or cloud-object delivery |
| 09 | 7 container stack, private network, scheduled worker, health and Redis heartbeat | worker verification pending |
| 10 | Git PR template, prompt versions, release runbook and CODEOWNERS template | actual PR approvals/protected rules require repo owner setup |
| 11 | GitHub Actions, migrations, deterministic gates, critical audit, GHCR publishing | real Actions run/published package pending |
| 12 | 21 API unit tests, Python payroll and AI tests, end-to-end core/AI/release suites | final local regression pending |
| 13 | OpenAPI JSON + Postman collection, machine-readable tool list | import and review against running API |
| 14 | private DB, loopback gateway, HTTPS verification, rotated secrets, AES-GCM backup/restore | tunnel, backup and restore must be executed; not production hosting |
| 15 | incident runbook; provider outage test, payroll invariants, scope, attendance and worker failure/recovery | actual execution/evidence pending |
