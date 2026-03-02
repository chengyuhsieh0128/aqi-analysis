@echo off
echo Testing Python installation...
echo.

REM Try different Python commands
python --version >nul 2>&1
if not errorlevel 1 (
    echo Found Python:
    python --version
    echo.
    echo Testing EPA AQI Visualizer...
    python scripts\epa_aqi_visualizer.py
    goto :end
)

python3 --version >nul 2>&1
if not errorlevel 1 (
    echo Found Python3:
    python3 --version
    echo.
    echo Testing EPA AQI Visualizer...
    python3 scripts\epa_aqi_visualizer.py
    goto :end
)

py --version >nul 2>&1
if not errorlevel 1 (
    echo Found Py launcher:
    py --version
    echo.
    echo Testing EPA AQI Visualizer...
    py scripts\epa_aqi_visualizer.py
    goto :end
)

echo Python not found in PATH.
echo Please install Python from https://python.org/
echo Make sure to check "Add Python to PATH" during installation.

:end
pause
