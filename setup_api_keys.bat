@echo off
echo ========================================
echo    API Keys 設定檢查工具
echo ========================================
echo.

echo 步驟 1: 檢查 .env 檔案狀態
echo.

if exist ".env" (
    echo [結果] .env 檔案存在
    echo.
    echo 步驟 2: 檢查 API Keys 設定
    echo.
    
    REM 檢查 CWA_API_KEY
    findstr /C:"CWA_API_KEY=" .env >nul 2>&1
    if errorlevel 1 (
        echo [狀態] ❌ CWA_API_KEY 未設定
    ) else (
        echo [狀態] ✅ CWA_API_KEY 已設定
    )
    
    REM 檢查 EPA_API_KEY  
    findstr /C:"EPA_API_KEY=" .env >nul 2>&1
    if errorlevel 1 (
        echo [狀態] ❌ EPA_API_KEY 未設定
    ) else (
        echo [狀態] ✅ EPA_API_KEY 已設定
    )
    
    echo.
    echo 步驟 3: 設定建議
    echo.
    
    findstr /C:"CWA_API_KEY=" .env >nul 2>&1
    if errorlevel 1 (
        echo [需要] 請設定 CWA_API_KEY
        echo 您的 CWA API Key: CWA-497E50F1-FAE9-402B-87FA-71886A6A7652
        echo.
    )
    
    findstr /C:"EPA_API_KEY=" .env >nul 2>&1
    if errorlevel 1 (
        echo [需要] 請設定 EPA_API_KEY
        echo 請從 https://data.epa.gov.tw/ 取得 EPA API Key
        echo.
    )
    
    echo 步驟 4: 自動設定選項
    echo.
    echo 是否要自動設定 CWA_API_KEY? (Y/N)
    set /p choice=
    
    if /i "%choice%"=="Y" (
        echo.
        echo [設定] 正在設定 CWA_API_KEY...
        
        REM 備份原檔案
        copy .env .env.backup >nul 2>&1
        
        REM 檢查是否已有 CWA_API_KEY 行
        findstr /C:"CWA_API_KEY=" .env >nul 2>&1
        if errorlevel 1 (
           REM 新增 CWA_API_KEY
            echo CWA_API_KEY=CWA-497E50F1-FAE9-402B-87FA-71886A6A7652 >> .env
            echo [完成] ✅ CWA_API_KEY 已新增到 .env 檔案
        ) else (
            echo [資訊] CWA_API_KEY 已存在，請手動編輯 .env 檔案
        )
    )
    
) else (
    echo [結果] .env 檔案不存在
    echo.
    echo [建立] 從 .env.example 建立 .env 檔案...
    copy .env.example .env
    echo.
    echo [完成] .env 檔案已建立
    echo.
    echo [下一步] 請編輯 .env 檔案，加入您的 API Keys:
    echo   CWA_API_KEY=CWA-497E50F1-FAE9-402B-87FA-71886A6A7652
    echo   EPA_API_KEY=your_epa_api_key_here
)

echo.
echo ========================================
echo    設定完成後的測試
echo ========================================
echo.
echo 執行以下命令測試:
echo   python scripts/cwa_weather_fetcher.py
echo   python scripts/epa_aqi_visualizer.py
echo.
pause
