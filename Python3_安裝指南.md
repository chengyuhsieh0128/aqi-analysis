# Python 3 安裝與設定指南

## 🎯 目標
安裝 Python 3 以執行空間分析專案的氣象站和空氣品質數據擷取腳本。

## 📥 步驟一：下載 Python 3

### 方法 1：官網下載（推薦）
1. 前往 https://python.org/downloads/
2. 點擊「Download Python 3.x.x」按鈕
3. 下載完成後執行安裝檔案

### 方法 2：Microsoft Store（Windows 10/11）
1. 開啟 Microsoft Store
2. 搜尋「Python 3.11」或最新版本
3. 點擊「取得」或「安裝」

## ⚙️ 步驟二：安裝設定

### 🔥 重要：安裝時必須勾選這兩個選項
```
☑️ Add Python 3.x to PATH
☑️ Install launcher for all users (recommended)
```

### 安裝畫面說明
1. **第一頁**：勾選「Add Python to PATH」
2. **第二頁**：選擇「Install Now」或「Customize installation」
3. **完成**：等待安裝完成，點擊「Close」

## 🧪 步驟三：驗證安裝

安裝完成後，開啟**命令提示字元**（CMD）或**PowerShell**，執行：

```bash
# 檢查 Python 版本
python --version

# 應該顯示：Python 3.x.x

# 檢查 pip 版本
pip --version
```

## 📦 步驟四：安裝專案套件

在專案資料夾中執行：

```bash
# 進入專案目錄
cd c:\Users\ifan\CascadeProjects\spatial-analysis

# 安裝所需套件
pip install -r requirements.txt
```

## 🚀 步驟五：測試執行

安裝完成後，測試腳本：

```bash
# 測試中央氣象局 API
python scripts/cwa_weather_fetcher.py

# 測試 EPA AQI 視覺化
python scripts/epa_aqi_visualizer.py
```

## 🔧 故障排除

### 問題 1：python 命令無法使用
```bash
# 嘗試使用 py 啟動器
py -3 scripts/cwa_weather_fetcher.py

# 或者直接使用完整路徑
"C:\Python311\python.exe" scripts/cwa_weather_fetcher.py
```

### 問題 2：pip 不是內部或外部命令
```bash
# 使用 py 啟動器安裝
py -3 -m pip install -r requirements.txt

# 或使用完整路徑
"C:\Python311\python.exe" -m pip install -r requirements.txt
```

### 問題 3：權限錯誤
```bash
# 以管理員身份執行命令提示字元
# 或使用 --user 參數
pip install --user -r requirements.txt
```

## ✅ 驗證清單

安裝完成後，確認以下項目：

- [ ] Python 3 已安裝（執行 `python --version` 顯示 3.x.x）
- [ ] pip 可正常使用（執行 `pip --version`）
- [ ] 所有必要套件已安裝（無錯誤訊息）
- [ ] CWA 氣象站腳本可正常執行
- [ ] EPA AQI 視覺化腳本可正常執行

## 📞 需要協助？

如果遇到問題，請提供：
1. 錯誤訊息的完整內容
2. 執行的具體命令
3. Python 版本輸出結果

## 🎉 安裝完成後的功能

安裝完成後，您將能夠：
- 🌡️ 獲取全台氣象站即時溫度數據
- 🗺️ 產生互動式空氣品質地圖
- 📊 匯出 CSV 數據檔案
- 📈 分析氣象和空氣品質趨勢
