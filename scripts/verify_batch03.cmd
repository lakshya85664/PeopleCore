@echo off
setlocal
cd /d "%~dp0.."
if not exist evidence\batch03 mkdir evidence\batch03
echo [1/6] Container status
docker compose ps > evidence\batch03\container_status.txt 2>&1
if errorlevel 1 exit /b 1
echo [2/6] API types and unit tests
docker compose exec -T api npm run typecheck > evidence\batch03\api_typecheck.txt 2>&1
if errorlevel 1 (type evidence\batch03\api_typecheck.txt & exit /b 1)
docker compose exec -T api npm test > evidence\batch03\api_tests.txt 2>&1
if errorlevel 1 (type evidence\batch03\api_tests.txt & exit /b 1)
echo [3/6] Python tests and AI evaluation
docker compose exec -T analytics python -m pytest -q > evidence\batch03\analytics_tests.txt 2>&1
if errorlevel 1 (type evidence\batch03\analytics_tests.txt & exit /b 1)
docker compose exec -T analytics python evaluate.py > evidence\batch03\ai_evaluation.json 2>&1
if errorlevel 1 (type evidence\batch03\ai_evaluation.json & exit /b 1)
echo [4/6] Web type checking
docker compose exec -T web npm run typecheck -- --incremental false > evidence\batch03\web_typecheck.txt 2>&1
if errorlevel 1 (type evidence\batch03\web_typecheck.txt & exit /b 1)
echo [5/6] Release regression tests
python scripts\release_integration.py > evidence\batch03\release_integration.txt 2>&1
if errorlevel 1 (type evidence\batch03\release_integration.txt & exit /b 1)
type evidence\batch03\release_integration.txt
echo [6/6] Scheduled job incident and recovery
docker compose exec -T worker ./node_modules/.bin/tsx src/worker.ts --incident > evidence\batch03\worker_incident.txt 2>&1
if errorlevel 1 (type evidence\batch03\worker_incident.txt & exit /b 1)
type evidence\batch03\worker_incident.txt
echo Batch 03 local checks complete.
