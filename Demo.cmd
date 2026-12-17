@echo off
setlocal
cd /d "%~dp0"
set "LEDGER_HOME=%CD%\data\presentation"
echo Open http://127.0.0.1:8000/ and choose the sample at onboarding.
".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
if errorlevel 1 pause
