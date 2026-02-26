@echo off
REM Wissen Seating Management System - Startup Script for Windows

echo ==================================
echo Wissen Seating Management System
echo ==================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python 3 is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org
    pause
    exit /b 1
)

echo Python found:
python --version
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo Error: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install requirements
echo Installing dependencies...
pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)
echo Dependencies installed

REM Initialize database
if not exist "instance\seating.db" (
    echo Initializing database...
    python init_db.py
    if %errorlevel% neq 0 (
        echo Error: Failed to initialize database
        pause
        exit /b 1
    )
    echo Database initialized
)

REM Start the application
echo.
echo ==================================
echo Starting Flask Application
echo ==================================
echo Access the application at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

python run.py
pause
