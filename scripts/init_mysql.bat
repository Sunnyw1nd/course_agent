@echo off
cd /d "%~dp0.."
call scripts\_common.bat

python scripts\init_mysql.py
if errorlevel 1 exit /b %errorlevel%

echo.
echo [OK] MySQL database and tables initialized.
