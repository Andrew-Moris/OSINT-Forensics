@echo off
TITLE OSINT Forensics - Docker Runner
:: Navigate to the script directory
cd /d "%~dp0"

echo ==========================================
echo         OSINT FORENSICS SEARCHING
echo ==========================================
echo.
set /p target="Enter Target (Username or URL): "

if "%target%"=="" (
    echo [!] No target entered. Exiting...
    pause
    exit /b
)

echo.
echo [+] Starting scan for: %target%
echo [+] Please wait...
echo.

docker compose run --rm osint --target "%target%" --mode full

echo.
echo ==========================================
echo    Scan Complete! Check 'evidence' folder.
echo ==========================================
pause
