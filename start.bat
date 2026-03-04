@echo off
echo ============================================================
echo  Universal AI API Analyzer - Single URL Startup
echo ============================================================
echo.

cd /d "%~dp0"

echo Building frontend...
cd frontend
call npm install
if errorlevel 1 (
    echo.
    echo ERROR: Frontend dependency installation failed.
    pause
    exit /b 1
)

call npm run build
if errorlevel 1 (
    echo.
    echo ERROR: Frontend build failed.
    pause
    exit /b 1
)

echo.
echo Starting backend...
cd ..\backend
call .\start.bat
