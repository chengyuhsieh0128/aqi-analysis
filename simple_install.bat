@echo off
echo ========================================
echo    Python 3 安裝輔助腳本
echo ========================================
echo.

echo 步驟 1: 檢查 Python 狀態
echo.

REM 檢查 Python 是否存在
python --version >nul 2>&1
if errorlevel 1 (
    echo [結果] 找不到 Python
    echo.
    echo 請執行以下步驟：
    echo 1. 開啟瀏覽器前往 https://python.org/downloads/
    echo 2. 下載最新版本的 Python 3
    echo 3. 安裝時務必勾選 "Add Python to PATH"
    echo 4. 安裝完成後重新執行此腳本
    echo.
    echo 現在為您開啟下載頁面...
    start https://python.org/downloads/
    pause
    exit /b 0
)

REM 顯示 Python 版本
echo [資訊] 目前 Python 版本：
python --version
echo.

REM 檢查是否為 Python 3
python -c "import sys; exit(0 if sys.version_info[0] == 3 else 1)" >nul 2>&1
if errorlevel 1 (
    echo [結果] 目前是 Python 2，需要安裝 Python 3
    echo.
    echo 請執行以下步驟：
    echo 1. 開啟瀏覽器前往 https://python.org/downloads/
    echo 2. 下載最新版本的 Python 3
    echo 3. 安裝時務必勾選 "Add Python to PATH"
    echo 4. 安裝完成後重新執行此腳本
    echo.
    echo 現在為您開啟下載頁面...
    start https://python.org/downloads/
    pause
    exit /b 0
) else (
    echo [結果] ✅ Python 3 已安裝！
)

echo.
echo 步驟 2: 安裝專案套件
echo.

REM 嘗試安裝套件
echo [安裝] 正在安裝 requests, pandas, folium, python-dotenv...
pip install requests pandas folium python-dotenv

if errorlevel 1 (
    echo.
    echo [錯誤] pip 安裝失敗，嘗試其他方法...
    echo.
    
    echo [嘗試] 使用 python -m pip...
    python -m pip install requests pandas folium python-dotenv
    
    if errorlevel 1 (
        echo.
        echo [錯誤] 所有安裝方法都失敗
        echo 請手動執行：pip install requests pandas folium python-dotenv
        pause
        exit /b 1
    )
)

echo.
echo 步驟 3: 驗證安裝
echo.

REM 驗證套件
echo [驗證] 檢查套件安裝狀態...

python -c "import requests; print('✅ requests')" 2>nul || echo "❌ requests"
python -c "import pandas; print('✅ pandas')" 2>nul || echo "❌ pandas"
python -c "import folium; print('✅ folium')" 2>nul || echo "❌ folium"
python -c "import dotenv; print('✅ python-dotenv')" 2>nul || echo "❌ python-dotenv"

echo.
echo ========================================
echo    安裝完成！
echo ========================================
echo.
echo 現在可以執行專案腳本：
echo   python scripts/cwa_weather_fetcher.py
echo   python scripts/epa_aqi_visualizer.py
echo.
pause
