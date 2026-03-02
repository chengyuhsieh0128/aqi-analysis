@echo off
echo ========================================
echo    GitHub 倉庫自動化設置
echo ========================================
echo.

echo 步驟 1: 檢查 Git 安裝...
git --version >nul 2>&1
if errorlevel 1 (
    echo [結果] Git 未安裝
    echo.
    echo 請前往以下網址下載安裝 Git:
    echo https://git-scm.com/download/win
    echo.
    echo 安裝完成後請重新執行此腳本
    start https://git-scm.com/download/win
    pause
    exit /b 1
) else (
    echo [結果] Git 已安裝
    git --version
)

echo.
echo 步驟 2: 檢查 GitHub CLI 安裝...
gh --version >nul 2>&1
if errorlevel 1 (
    echo [結果] GitHub CLI 未安裝
    echo.
    echo 請前往以下網址下載安裝 GitHub CLI:
    echo https://cli.github.com/
    echo.
    echo 安裝完成後請重新執行此腳本
    start https://cli.github.com/
    pause
    exit /b 1
) else (
    echo [結果] GitHub CLI 已安裝
    gh --version
)

echo.
echo 步驟 3: 檢查 GitHub 登入狀態...
gh auth status >nul 2>&1
if errorlevel 1 (
    echo [結果] 未登入 GitHub，正在開啟登入頁面...
    gh auth login
    if errorlevel 1 (
        echo [錯誤] GitHub 登入失敗
        pause
        exit /b 1
    )
) else (
    echo [結果] 已登入 GitHub
)

echo.
echo 步驟 4: 初始化 Git 倉庫...
git init >nul 2>&1
if errorlevel 1 (
    echo [警告] Git 倉庫可能已存在
) else (
    echo [結果] Git 倉庫初始化完成
)

echo.
echo 步驟 5: 添加檔案到 Git...
git add .
if errorlevel 1 (
    echo [錯誤] 添加檔案失敗
    pause
    exit /b 1
) else (
    echo [結果] 檔案添加完成
)

echo.
echo 步驟 6: 提交變更...
git commit -m "Initial commit: AQI spatial analysis project"
if errorlevel 1 (
    echo [錯誤] 提交失敗，可能是因為沒有設定使用者資訊
    echo.
    echo 請執行以下命令設定 Git 使用者資訊:
    echo git config --global user.name "您的姓名"
    echo git config --global user.email "您的郵箱"
    pause
    exit /b 1
) else (
    echo [結果] 提交完成
)

echo.
echo 步驟 7: 建立 GitHub 倉庫...
gh repo create aqi-analysis --public --push --source=. --description "AQI空間分析專案 - 台灣空氣品質監測與空間距離分析"
if errorlevel 1 (
    echo [錯誤] GitHub 倉庫建立失敗
    pause
    exit /b 1
) else (
    echo [結果] GitHub 倉庫建立完成
)

echo.
echo ========================================
echo    設置完成！
echo ========================================
echo.
echo 您的專案已成功上傳到 GitHub:
echo 倉庫名稱: aqi-analysis
echo 網址: https://github.com/您的用戶名/aqi-analysis
echo.
echo 專案包含:
echo - AQI 數據擷取和視覺化
echo - 空間距離分析
echo - 互動式地圖
echo - 完整的文檔和說明
echo.
echo 感謝使用 AQI 空間分析專案！
echo.
pause
