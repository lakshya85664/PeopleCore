@echo off
setlocal
cd /d "%~dp0.."
if not exist evidence\batch01 mkdir evidence\batch01
echo [1/5] Checking container readiness...
docker compose ps > evidence\batch01\container_status.txt 2>&1
if errorlevel 1 exit /b 1
echo [2/5] API type checking and tests...
docker compose exec -T api npm run typecheck > evidence\batch01\api_typecheck.txt 2>&1
if errorlevel 1 (type evidence\batch01\api_typecheck.txt & exit /b 1)
docker compose exec -T api npm test > evidence\batch01\api_tests.txt 2>&1
if errorlevel 1 (type evidence\batch01\api_tests.txt & exit /b 1)
echo [3/5] Python unit tests...
docker compose exec -T analytics python -m pytest -q > evidence\batch01\analytics_tests.txt 2>&1
if errorlevel 1 (type evidence\batch01\analytics_tests.txt & exit /b 1)
docker compose exec -T analytics python benchmark.py > evidence\batch01\payroll_benchmark.json 2>&1
if errorlevel 1 (type evidence\batch01\payroll_benchmark.json & exit /b 1)
echo [4/5] Web type checking...
docker compose exec -T web npm run typecheck -- --incremental false > evidence\batch01\web_typecheck.txt 2>&1
if errorlevel 1 (type evidence\batch01\web_typecheck.txt & exit /b 1)
echo [5/5] End-to-end API integration tests...
python scripts\integration.py > evidence\batch01\integration_tests.txt 2>&1
if errorlevel 1 (type evidence\batch01\integration_tests.txt & exit /b 1)
type evidence\batch01\integration_tests.txt
echo Batch 01 automated checks complete.
