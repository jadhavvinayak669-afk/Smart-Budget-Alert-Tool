@echo off
setlocal
cd /d "%~dp0"
".venv\Scripts\python.exe" phone_demo.py
if errorlevel 1 pause
