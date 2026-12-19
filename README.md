# PeopleCore — HRMS / Workforce Management
Technical Skills Evaluation, Project 07. Batch 01 core release candidate; all data synthetic.

## Setup (Windows CMD)
1. Extract this folder into E:\Tayana_Major_Projects\PeopleCore.
2. From that directory run `python scripts\setup_env.py` to create isolated credentials.
3. Run `docker compose up -d --build --wait`.
4. Open http://localhost:8077. The DB, Redis, API and Python service have no public ports.
5. Login as admin@peoplecore.test, hr@peoplecore.test, manager@peoplecore.test, employee@peoplecore.test, payroll@peoplecore.test or isolated@peoplecore.test. The demo password is in your local .env.
6. Run `scripts\verify_batch01.cmd`. Results are generated under evidence/batch01.

If port 8077 is already in use, edit PEOPLECORE_PORT in .env before startup. Compose project name peoplecore isolates containers, networks and its named volume from previous projects. Never run `docker system prune` or `docker compose down -v`. Migrations run at initial volume creation only.

## API examples
POST /api/v1/auth/login with email/password; use access_token as Authorization: Bearer token. POST /api/v1/auth/refresh rotates refresh token. GET /api/v1/employees, /attendance, /leave, /leave/balances, /shifts, /departments, /reviews, /documents, /payslips. Payroll roles: GET/POST /payroll; GET/PUT /salary. POST /payroll uses {"period":"2026-11"}; repeats return same run ID. See docs/batch01.md for design and caveats. UI is a Next.js App Router application with TanStack Query, Zod and Tailwind; API uses Express and pg parameterized SQL; Python uses FastAPI/Pydantic Decimal calculation.

## Git local commit
```cmd
git init
git add .
git commit -m "Implement PeopleCore HRMS core and payroll foundation"
```
Remote CI/CD, container publishing, deployment verification and comprehensive final README follow in Batch 03.

## Status
The package contains initial implementation, not a verified 15-assessment release. Execute the provided tests on your machine before marking completion. No real payroll, production data or banking operations.
