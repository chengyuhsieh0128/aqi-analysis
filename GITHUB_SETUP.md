# GitHub 設置快速指南

## 🚀 自動化設置腳本 (Windows)

### 步驟 1: 下載安裝 Git
```powershell
# 使用 Chocolatey 安裝 (如果已安裝 Chocolatey)
choco install git

# 或手動下載: https://git-scm.com/download/win
```

### 步驟 2: 下載安裝 GitHub CLI
```powershell
# 使用 Chocolatey 安裝
choco install gh

# 或手動下載: https://cli.github.com/
```

### 步驟 3: 登入 GitHub
```powershell
gh auth login
# 選擇 HTTPS、按 Enter 確認、瀏覽器授權
```

### 步驟 4: 初始化專案
```powershell
cd c:\Users\ifan\CascadeProjects\spatial-analysis
git init
git add .
git commit -m "Initial commit: AQI spatial analysis project"
```

### 步驟 5: 建立並推送倉庫
```powershell
gh repo create aqi-analysis --public --push --source=.
```

## 📦 一鍵設置腳本

創建 `setup_github.bat` 檔案：

```batch
@echo off
echo === GitHub 倉庫設置 ===

echo 1. 檢查 Git 安裝...
git --version >nul 2>&1
if errorlevel 1 (
    echo 請先安裝 Git: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo 2. 檢查 GitHub CLI 安裝...
gh --version >nul 2>&1
if errorlevel 1 (
    echo 請先安裝 GitHub CLI: https://cli.github.com/
    pause
    exit /b 1
)

echo 3. 登入 GitHub...
gh auth login

echo 4. 初始化 Git 倉庫...
git init
git add .
git commit -m "Initial commit: AQI spatial analysis project"

echo 5. 建立 GitHub 倉庫...
gh repo create aqi-analysis --public --push --source=.

echo 完成！您的專案已上傳到 GitHub
pause
```

## 🔧 手動設置 (如果自動化失敗)

### 1. 安裝必要工具
- **Git**: https://git-scm.com/download/win
- **GitHub CLI**: https://cli.github.com/

### 2. 設定 Git
```bash
git config --global user.name "您的姓名"
git config --global user.email "您的郵箱"
```

### 3. 初始化倉庫
```bash
git init
git add .
git commit -m "Initial commit"
```

### 4. 連接 GitHub
```bash
# 在 GitHub 網站上建立名為 aqi-analysis 的新倉庫
git remote add origin https://github.com/您的用戶名/aqi-analysis.git
git branch -M main
git push -u origin main
```

## 📋 完成後的倉庫內容

您的 GitHub 倉庫將包含：
- ✅ 完整的 Python 腳本
- ✅ 配置檔案 (.env.example)
- ✅ 依賴清單 (requirements.txt)
- ✅ 輸出範例 (outputs/)
- ✅ 專案文檔

## 🎯 倉庫特色

- 📊 **實時數據分析**: AQI 和氣象數據
- 🗺️ **互動式地圖**: Folium 視覺化
- 📈 **空間計算**: 距離分析
- 🔧 **自動化**: 一鍵執行腳本
- 📚 **完整文檔**: 使用指南和說明

## 💡 提示

- 確保 `.env` 檔案不被上傳 (已在 .gitignore 中設定)
- 專案已準備好直接執行
- 包含完整的錯誤處理和日誌記錄
