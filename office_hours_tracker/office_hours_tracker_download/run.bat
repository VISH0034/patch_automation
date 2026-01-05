@echo off
REM Office Hours Tracker Startup Script for Windows

echo === Office Hours Tracker Setup ===

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python 3 is required but not installed. Please install Python 3.11 or later.
    pause
    exit /b 1
)

echo Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo Failed to install dependencies. Please check your Python environment.
    pause
    exit /b 1
)

echo Dependencies installed successfully!
echo.
echo Starting Office Hours Tracker...
echo The application will be available at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start the application
python main.py

pause