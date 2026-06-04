@echo off
cd /d "%~dp0.."
call scripts\_common.bat

set "HOST=0.0.0.0"
set "PORT=8000"

if not exist "certs\server.key" (
  echo [ERROR] certs\server.key not found
  exit /b 1
)
if not exist "certs\server.crt" (
  echo [ERROR] certs\server.crt not found
  exit /b 1
)

echo Starting server: https://%HOST%:%PORT%
python -m uvicorn server.server:app --host %HOST% --port %PORT% ^
  --ssl-keyfile certs/server.key --ssl-certfile certs/server.crt