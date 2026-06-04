@echo off
cd /d "%~dp0.."
call scripts\_common.bat

powershell -ExecutionPolicy Bypass -File scripts\generate_dev_certs.ps1 -Force %*
if errorlevel 1 exit /b %errorlevel%

echo.
echo [OK] Development certificates generated.
