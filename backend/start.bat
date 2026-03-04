@echo off
echo ============================================================
echo  Universal AI API Analyzer - Backend Startup
echo ============================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.10+
    pause
    exit /b 1
)

REM Create virtualenv if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate venv
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt -q
if errorlevel 1 (
    echo.
    echo ERROR: Dependency installation failed.
    pause
    exit /b 1
)

echo.
set BACKEND_HOST=127.0.0.1
set BACKEND_PORT=8001

echo Starting FastAPI backend on http://%BACKEND_HOST%:%BACKEND_PORT%
echo API Docs: http://%BACKEND_HOST%:%BACKEND_PORT%/docs
echo.

python -m uvicorn app.main:app --reload --host %BACKEND_HOST% --port %BACKEND_PORT%
