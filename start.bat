@echo off
title ABC Pawnshop Inventory
cd /d "%~dp0"

echo ================================================
echo   ABC Pawnshop Inventory
echo ================================================
echo.
echo Checking for updates...
git fetch origin
git checkout -f -B claude/audit-barcode-count-logo-5uijku origin/claude/audit-barcode-count-logo-5uijku
if errorlevel 1 (
    echo.
    echo [!] Could not get the latest version ^(no internet or git?^).
    echo     Starting with the version you already have.
)
echo.

echo Installing/updating dependencies...
pip install -r requirements.txt -q

REM Open the browser to the app after a short delay
start "" cmd /c "timeout /t 4 >nul & start http://localhost:8000"

echo.
echo Starting server... (leave this window open; close it to stop)
python run.py
pause
