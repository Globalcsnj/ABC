@echo off
title ABC Pawnshop Inventory (computers only - no phones)
cd /d "%~dp0"

echo ================================================
echo   ABC Pawnshop Inventory  (computers only)
echo   Phones/iPhone cannot connect in this mode.
echo ================================================
echo.
echo Checking for updates...
git pull
if errorlevel 1 (
    echo.
    echo [!] Could not check for updates ^(no internet or git?^).
    echo     Starting with the version you already have.
)
echo.

echo Installing/updating dependencies...
pip install -r requirements.txt -q

REM Open the browser to the app after a short delay
start "" cmd /c "timeout /t 4 >nul & start http://localhost:8000"

echo.
echo Starting server (phones off)... (leave this window open; close it to stop)
python run.py --no-phone
pause
