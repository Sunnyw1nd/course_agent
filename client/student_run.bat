@echo off
setlocal
cd /d "%~dp0"

set "ENV_FILE=student.env"

echo ===========================================
echo Lecture Agent Student Client
echo ===========================================

if exist "%ENV_FILE%" (
  echo Found %ENV_FILE%.
  choice /M "Use existing config"
  if errorlevel 2 goto :configure
  goto :run
) else (
  goto :configure
)

:configure
echo.
echo --- Configure student.env ---
set /p SERVER_URL="Server URL (e.g. https://127.0.0.1:8000): "
set /p API_KEY="API Key (X-API-Key): "
set /p STUDENT_NO="Student No: "
set "STUDENT_PASSWORD="

rem Try PowerShell (hidden input)
for /f "usebackq delims=" %%P in (`powershell -NoProfile -Command ^
  "$ErrorActionPreference='Stop'; ^
   $p = Read-Host 'Password' -AsSecureString; ^
   $b = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($p); ^
   [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b)" 2^>nul`) do set "STUDENT_PASSWORD=%%P"

rem Fallback: plain input (visible)
if "%STUDENT_PASSWORD%"=="" (
  echo [WARN] PowerShell secure input unavailable. Falling back to visible input.
  set /p STUDENT_PASSWORD="Password (visible): "
)

rem Optional: CA cert
echo.
choice /M "Do you need a custom CA cert (ca.crt) for HTTPS"
if errorlevel 2 (
  set "CA_BUNDLE="
) else (
  set "CA_BUNDLE=ca.crt"
)

if not "%CA_BUNDLE%"=="" (
  if not exist "%CA_BUNDLE%" (
    echo [ERROR] %CA_BUNDLE% not found in current folder: %cd%
    echo         Put ca.crt next to this .bat, or choose "No".
    pause
    exit /b 1
  )
)

echo.
echo Writing %ENV_FILE% ...

> "%ENV_FILE%" echo LECTURE_AGENT_SERVER_URL=%SERVER_URL%
>>"%ENV_FILE%" echo LECTURE_AGENT_API_KEY=%API_KEY%
>>"%ENV_FILE%" echo STUDENT_NO=%STUDENT_NO%
>>"%ENV_FILE%" echo STUDENT_PASSWORD=%STUDENT_PASSWORD%
if not "%CA_BUNDLE%"=="" (
  >>"%ENV_FILE%" echo REQUESTS_CA_BUNDLE=%CA_BUNDLE%
)

echo Done.
echo.

python -V >nul 2>&1
if errorlevel 1 (
  echo [ERROR] Python not found. Please install Python and add it to PATH.
  pause
  exit /b 1
)

echo Checking client dependencies...
python -c "import requests, dotenv" >nul 2>&1
if errorlevel 1 (
  echo Installing client requirements...
  python -m pip install -r requirements.txt
  if errorlevel 1 (
    echo [ERROR] pip install failed. Please run manually:
    echo         python -m pip install -r requirements.txt
    pause
    exit /b 1
  )
)

:run
echo Starting client...
python client.py
echo.
pause
endlocal
