@echo off
chcp 65001 >nul
echo ========================================
echo    Python 3 自動化安裝與設定腳本
echo ========================================
echo.

echo 🔍 檢查當前 Python 狀態...
python --version >nul 2>&1
if not errorlevel 1 (
    for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
    echo ✅ 找到 Python %PYTHON_VERSION%
    
    echo %PYTHON_VERSION% | findstr "3." >nul
    if not errorlevel 1 (
        echo ✅ Python 3 已經安裝！
        echo.
        echo 📦 開始安裝專案套件...
        goto :install_packages
    ) else (
        echo ❌ 目前是 Python 2，需要安裝 Python 3
    )
) else (
    echo ❌ 找不到 Python，需要安裝 Python 3
)

echo.
echo 🌐 正在開啟 Python 官網下載頁面...
echo 請下載最新版本的 Python 3
echo.
echo 📋 安裝時請務必：
echo    ☑️ 勾選 "Add Python to PATH"
echo    ☑️ 勾選 "Install launcher for all users"
echo.
echo 💡 安裝完成後請重新執行此腳本
echo.

start https://python.org/downloads/
pause
exit /b 0

:install_packages
echo.
echo 📦 安裝專案所需套件...
echo.

REM 嘗試不同的 pip 命令
pip install -r requirements.txt >nul 2>&1
if not errorlevel 1 (
    echo ✅ 使用 pip 安裝成功
    goto :test_installation
)

echo ⚠️ pip 安裝失敗，嘗試使用 python -m pip...
python -m pip install -r requirements.txt >nul 2>&1
if not errorlevel 1 (
    echo ✅ 使用 python -m pip 安裝成功
    goto :test_installation
)

echo ⚠️ python -m pip 失敗，嘗試使用 py 啟動器...
py -3 -m pip install -r requirements.txt >nul 2>&1
if not errorlevel 1 (
    echo ✅ 使用 py 啟動器安裝成功
    goto :test_installation
)

echo ❌ 所有安裝方法都失敗了
echo 請手動執行：pip install -r requirements.txt
pause
exit /b 1

:test_installation
echo.
echo 🧪 測試安裝...
echo.

REM 測試 requests
python -c "import requests; print('✅ requests 已安裝')" >nul 2>&1
if errorlevel 1 echo ❌ requests 安裝失敗

REM 測試 pandas
python -c "import pandas; print('✅ pandas 已安裝')" >nul 2>&1
if errorlevel 1 echo ❌ pandas 安裝失敗

REM 測試 folium
python -c "import folium; print('✅ folium 已安裝')" >nul 2>&1
if errorlevel 1 echo ❌ folium 安裝失敗

REM 測試 dotenv
python -c "import dotenv; print('✅ python-dotenv 已安裝')" >nul 2>&1
if errorlevel 1 echo ❌ python-dotenv 安裝失敗

echo.
echo 🎉 安裝完成！
echo.
echo 🚀 現在可以執行專案腳本：
echo    python scripts/cwa_weather_fetcher.py
echo    python scripts/epa_aqi_visualizer.py
echo.
pause
