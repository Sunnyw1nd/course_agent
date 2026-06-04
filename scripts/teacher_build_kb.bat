@echo off
cd /d "%~dp0.."

echo [1/2] Loading .env ...
call scripts\_common.bat

echo [2/2] Build vector stores ...
python agent\retriever.py
if errorlevel 1 (
  echo [ERROR] Build failed.
  exit /b 1
)

echo [OK] Vector stores built.