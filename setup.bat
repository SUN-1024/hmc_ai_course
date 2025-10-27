@echo off
REM ================================================
REM AI Lab Platform - Development Setup Script (Windows)
REM ================================================

echo ========================================
echo AI Lab Platform Setup
echo ========================================
echo.

REM Check Python
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH!
    exit /b 1
)
echo Python found.
echo.

REM Backend setup
echo Setting up backend...
cd backend

REM Create virtual environment
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)

REM Activate virtual environment and install dependencies
echo Installing dependencies...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
echo Dependencies installed.
echo.

REM Create storage directories
echo Creating storage directories...
if not exist "..\storage\ai-course" mkdir "..\storage\ai-course"
if not exist "..\storage\ai-course-temp" mkdir "..\storage\ai-course-temp"
echo Storage directories created.

REM Check .env file
if not exist ".env" (
    echo WARNING: No .env file found, copying from .env.example
    copy .env.example .env
    echo Please review and update .env file!
)

cd ..

REM Frontend setup
echo.
echo Setting up frontend...
cd frontend

REM Check npm
where npm >nul 2>&1
if errorlevel 1 (
    echo ERROR: npm is not installed!
    echo Please install Node.js first.
    exit /b 1
)

echo Installing frontend dependencies...
call npm install
echo Frontend dependencies installed.

cd ..

REM Summary
echo.
echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo Next steps:
echo.
echo 1. Backend (in one terminal):
echo    cd backend
echo    .venv\Scripts\activate
echo    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
echo.
echo 2. Frontend (in another terminal):
echo    cd frontend
echo    npm run dev
echo.
echo 3. Run tests:
echo    cd backend
echo    .venv\Scripts\activate
echo    pytest tests/
echo.
echo ========================================
pause
