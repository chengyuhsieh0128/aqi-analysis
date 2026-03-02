@echo off
REM EPA AQI Visualizer Setup Script for Windows
echo === EPA AQI Visualizer Setup ===

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed. Please install Python first.
    pause
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Check if .env file exists
if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env
    echo Please edit .env file and add your EPA_API_KEY
    echo You can get API key from: https://data.epa.gov.tw/
)

echo Setup complete!
echo To run the AQI visualizer:
echo 1. Add your EPA_API_KEY to .env file
echo 2. Run: python scripts\epa_aqi_visualizer.py
pause
