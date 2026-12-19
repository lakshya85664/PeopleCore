@echo off
setlocal
cd /d "%~dp0.."
if not exist evidence\batch02 mkdir evidence\batch02
echo [1/5] Container status
docker compose ps > evidence\batch02\container_status.txt 2>&1
if errorlevel 1 exit /b 1
echo [2/5] API types and tests
docker compose exec -T api npm run typecheck > evidence\batch02\api_typecheck.txt 2>&1
if errorlevel 1 (type evidence\batch02\api_typecheck.txt & exit /b 1)
docker compose exec -T api npm test > evidence\batch02\api_tests.txt 2>&1
if errorlevel 1 (type evidence\batch02\api_tests.txt & exit /b 1)
echo [3/5] Python tests and evaluation
docker compose exec -T analytics python -m pytest -q > evidence\batch02\analytics_tests.txt 2>&1
if errorlevel 1 (type evidence\batch02\analytics_tests.txt & exit /b 1)
docker compose exec -T analytics python evaluate.py > evidence\batch02\ai_evaluation.json 2>&1
if errorlevel 1 (type evidence\batch02\ai_evaluation.json & exit /b 1)
echo [4/5] Web types
docker compose exec -T web npm run typecheck -- --incremental false > evidence\batch02\web_typecheck.txt 2>&1
if errorlevel 1 (type evidence\batch02\web_typecheck.txt & exit /b 1)
echo [5/5] Live AI and agent integration
python scripts\integration_batch02.py > evidence\batch02\integration_tests.txt 2>&1
if errorlevel 1 (type evidence\batch02\integration_tests.txt & exit /b 1)
type evidence\batch02\integration_tests.txt
echo Batch 02 automated checks complete.
