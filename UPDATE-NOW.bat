@echo off
title ABC Inventory - Get Latest Version
cd /d "%~dp0"

echo ================================================
echo   Getting the latest version from GitHub...
echo ================================================
echo.

git fetch origin
git checkout -f -B claude/audit-barcode-count-logo-5uijku origin/claude/audit-barcode-count-logo-5uijku

if errorlevel 1 (
    echo.
    echo [!] Could not update. Check the internet connection and try again.
) else (
    echo.
    echo Done! You now have the latest version.
    echo You can close this window and double-click start.bat as usual.
)
echo.
pause
