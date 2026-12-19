# PeopleCore Batch 01 — Core implementation

## Architecture
Browser -> Nginx (loopback port 8077) -> Next.js UI or Express versioned API -> private PostgreSQL. Express delegates validated payroll and workforce calculations to private FastAPI via service authentication. Redis is provisioned for future jobs; no worker is claimed in Batch 01.

## Roles
Administrator: HR + payroll. HR officer: employee lifecycle, departments, attendance corrections, leave decisions, reviews, documents and audit. Manager: own and direct reports, approval and performance reviews. Employee: own attendance, leave, documents, performance and payslips. Payroll specialist: salary and payroll only, directory for identification. Tenant scope is derived from authenticated database sessions.

## Payroll rules (synthetic, not regulatory)
Gross = base + allowances + overtime hours × rate. Overtime is elapsed completed attendance beyond eight hours per work day. Unpaid leave deduction = base × eligible unpaid workdays / calendar days in period. Deduction total = configured deduction + unpaid deduction. Half-up rounding to INR paise. Leap years use actual calendar days. No actual bank payments or tax rules. Full monthly base is used for eligible employees (proration is not yet implemented). Run creation, input snapshot, payslips and audit are atomic; tenant/period advisory lock and unique constraints prevent duplicate results. Previous signed-off totals are immutable by application routes. The service uses bounded timeout and rollback on failure. Approval for payroll corrections and job retry workflows will follow.

## Database relationships
Tenants -> departments -> employees (self manager reference) -> attendance, assignments, leave balances/requests, salary, reviews, documents and users; users -> sessions, audit; tenant -> payroll runs -> payslips with employee FK. Composite foreign keys prevent cross-tenant links. Leave overlap blocked by GiST exclusion constraint; decision row and balance update use transaction.

## Known scope limits
Batch 01 does not include provider AI, vector retrieval, approval-agent checkpoints, OAuth integrations, worker scheduling, multi-step HR approvals, secure upload, payroll account provisioning for newly created employees, date-based shift policy validation, comprehensive time zone calculations, production CI/HTTPS/backup evidence, browser automation, complete OpenAPI/Postman or final submission. The shift assignment API supports overnight start/end data, but an overnight policy test and holiday scheduling features remain pending. All demo records use fictional data. Passwords are seeded only for local assessment; public deployment must use replacement credentials.

## Verification
Run scripts/verify_batch01.cmd on Windows after compose startup. Unit tests, authenticated integration tests and replay checks are distinct from planned future tests. Do not label absent results as passing.
