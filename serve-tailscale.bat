@echo off
title ABC Inventory - Share over Tailscale
cd /d "%~dp0"

echo ================================================
echo   Share ABC Inventory on your Tailscale network
echo ================================================
echo.
echo Make sure start.bat is already running (the app must be
echo listening on http://localhost:8000) before running this.
echo.

REM Serve the app over Tailscale with automatic HTTPS, in the background.
REM This gives a URL like https://THIS-PC.your-tailnet.ts.net that any device
REM signed in to your Tailscale network can open (phones/tablets included).
tailscale serve --bg 8000

echo.
echo ------------------------------------------------
echo  The https URL shown above is your inventory on the tailnet.
echo  Open it on any device signed in to Tailscale.
echo  To STOP sharing later, run:   tailscale serve reset
echo ------------------------------------------------
pause
