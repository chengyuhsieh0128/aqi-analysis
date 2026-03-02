@echo off
echo ========================================
echo    Python 3 Installation Helper
echo ========================================
echo.

echo Step 1: Check Python Status
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [Result] Python not found
    echo.
    echo Please follow these steps:
    echo 1. Open browser to https://python.org/downloads/
    echo 2. Download latest Python 3
    echo 3. During installation, CHECK "Add Python to PATH"
    echo 4. Run this script again after installation
    echo.
    echo Opening download page now...
    start https://python.org/downloads/
    pause
    exit /b 0
)

echo [Info] Current Python version:
python --version
echo.

python -c "import sys; exit(0 if sys.version_info[0] == 3 else 1)" >nul 2>&1
if errorlevel 1 (
    echo [Result] Currently Python 2, need Python 3
    echo.
    echo Please follow these steps:
    echo 1. Open browser to https://python.org/downloads/
    echo 2. Download latest Python 3
    echo 3. During installation, CHECK "Add Python to PATH"
    echo 4. Run this script again after installation
    echo.
    echo Opening download page now...
    start https://python.org/downloads/
    pause
    exit /b 0
) else (
    echo [Result] Python 3 is installed!
)

echo.
echo Step 2: Install Project Packages
echo.

echo [Installing] Installing requests, pandas, folium, python-dotenv...
pip install requests pandas folium python-dotenv

if errorlevel 1 (
    echo.
    echo [Error] pip install failed, trying alternative...
    echo.
    
    echo [Trying] Using python -m pip...
    python -m pip install requests pandas folium python-dotenv
    
    if errorlevel 1 (
        echo.
        echo [Error] All installation methods failed
        echo Please run manually: pip install requests pandas folium python-dotenv
        pause
        exit /b 1
    )
)

echo.
echo Step 3: Verify Installation
echo.

echo [Verifying] Checking package installation...

python -c "import requests; print('OK requests')" 2>nul || echo "FAIL requests"
python -c "import pandas; print('OK pandas')" 2>nul || echo "FAIL pandas"
python -c "import folium; print('OK folium')" 2>nul || echo "FAIL folium"
python -c "import dotenv; print('OK python-dotenv')" 2>nul || echo "FAIL python-dotenv"

echo.
echo ========================================
echo    Installation Complete!
echo ========================================
echo.
echo You can now run project scripts:
echo   python scripts/cwa_weather_fetcher.py
echo   python scripts/epa_aqi_visualizer.py
echo.
pause
