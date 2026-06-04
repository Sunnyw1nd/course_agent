@echo off
cd /d "%~dp0.."
call scripts\_common.bat

set "HOST=0.0.0.0"
set "PORT=8000"

echo Starting server: http://%HOST%:%PORT%
python -m uvicorn server.server:app --host %HOST% --port %PORT%
