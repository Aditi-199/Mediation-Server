@echo off
echo ======================================================================
echo Launching Mediation Server (Python API Engine + React Admin Console UI)
echo ======================================================================

set "ROOT_DIR=%~dp0"
set "PYTHON_EXE=C:\Users\Devendra\AppData\Local\Programs\Python\Python312\python.exe"
if not exist "%PYTHON_EXE%" set "PYTHON_EXE=python"

echo Starting Python Mediation API Engine on http://127.0.0.1:8000 ...
start "Python Mediation API" cmd /k "cd /d %ROOT_DIR%python && set SHARED_API_KEY=resumebell_secret_key_123&& set PORT=8000&& %PYTHON_EXE% mediation_api.py"

echo Starting React HR Admin Console UI on http://127.0.0.1:5173 ...
start "React Admin Console" cmd /k "cd /d %ROOT_DIR% && npm run dev -- --port 5173 --host 127.0.0.1"

echo ======================================================================
echo Mediation Server Services Launched Successfully!
echo - Python REST API Engine: http://127.0.0.1:8000
echo - React HR Admin Console: http://127.0.0.1:5173
echo ======================================================================
