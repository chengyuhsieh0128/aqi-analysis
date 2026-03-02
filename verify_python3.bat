@echo off
chcp 65001 >nul
echo ========================================
echo    Python 3 快速驗證與測試腳本
echo ========================================
echo.

echo 🔍 檢查 Python 安裝狀態...
echo.

REM 檢查 Python 版本
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 未安裝或不在 PATH 中
    echo 請先執行 install_python3.bat
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo 📋 Python 版本: %PYTHON_VERSION%

REM 檢查是否為 Python 3
echo %PYTHON_VERSION% | findstr "3." >nul
if errorlevel 1 (
    echo ❌ 目前不是 Python 3
    echo 請安裝 Python 3
    pause
    exit /b 1
) else (
    echo ✅ Python 3 已正確安裝
)

echo.
echo 📦 檢查必要套件...
echo.

REM 檢查套件
python -c "import requests; print('✅ requests')" 2>nul || echo ❌ requests 未安裝
python -c "import pandas; print('✅ pandas')" 2>nul || echo ❌ pandas 未安裝
python -c "import folium; print('✅ folium')" 2>nul || echo ❌ folium 未安裝
python -c "import dotenv; print('✅ python-dotenv')" 2>nul || echo ❌ python-dotenv 未安裝

echo.
echo 🧪 測試專案腳本...
echo.

REM 檢查 .env 檔案
if exist ".env" (
    echo ✅ .env 檔案存在
) else (
    echo ❌ .env 檔案不存在
    echo 請複製 .env.example 為 .env 並設定 API Keys
)

REM 檢查腳本檔案
if exist "scripts\cwa_weather_fetcher.py" (
    echo ✅ CWA 氣象站腳本存在
) else (
    echo ❌ CWA 氣象站腳本不存在
)

if exist "scripts\epa_aqi_visualizer.py" (
    echo ✅ EPA AQI 視覺化腳本存在
) else (
    echo ❌ EPA AQI 視覺化腳本不存在
)

echo.
echo 🚀 執行測試...
echo.

REM 簡單的 Python 測試
python -c "print('✅ Python 執行正常')" 2>nul || (
    echo ❌ Python 執行失敗
    pause
    exit /b 1
)

echo.
echo 🎉 驗證完成！
echo.
echo 💡 如果所有項目都顯示 ✅，您可以執行：
echo    python scripts/cwa_weather_fetcher.py
echo    python scripts/epa_aqi_visualizer.py
echo.
echo ❌ 如果有任何 ❌ 項目，請執行 install_python3.bat
echo.
pause
