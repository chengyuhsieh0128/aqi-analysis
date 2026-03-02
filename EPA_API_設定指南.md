# EPA API Key 取得與設定指南

## 🎯 當前狀況

✅ **已修正項目**:
- EPA API 網址已更新為正確的 `https://data.moenv.gov.tw/api/v2/AQX_P_432`
- SSL 憑證問題已解決
- API 連接測試正常 (HTTP 200)

❌ **需要解決**:
- EPA API Key 無效，需要取得有效的 API Key

## 📋 EPA API Key 取得步驟

### 1. 註冊帳號
1. 前往 [環境部環境資料開放平臺](https://data.moenv.gov.tw/)
2. 點擊右上角「會員註冊」
3. 填寫註冊表單（建議使用真實資料）
4. 完成 email 驗證

### 2. 申請 API Key
1. 登入後，前往「會員中心」
2. 找到「API 金鑰管理」或「API Key」選項
3. 申請新的 API Key
4. 系統會將 API Key 發送到您的 email

### 3. 設定 API Key
將收到的 API Key 設定到 `.env` 檔案中：

```bash
# 編輯 .env 檔案
EPA_API_KEY=your-actual-epa-api-key-here
```

## 🧪 測試 API Key

設定完成後，執行測試：

```bash
python scripts/test_epa_api.py
```

成功時會顯示：
```
=== EPA API 連接測試 ===
API Key: your-actual-...
HTTP 狀態碼: 200
取得 XX 筆記錄
欄位: ['測站名稱', '縣市', '空氣品質指標', ...]

EPA API 連接成功！
```

## 🚀 執行完整視覺化

API Key 設定完成後，執行：

```bash
python scripts/epa_aqi_visualizer.py
```

## 📊 預期輸出

成功執行後會產生：
- **互動式地圖**: `outputs/aqi_map_YYYYMMDD_HHMMSS.html`
- **CSV 數據**: `outputs/epa_aqi_data_YYYYMMDD_HHMMSS.csv`
- **統計摘要**: 顯示 AQI 分布和空氣品質狀況

## 🔧 故障排除

### 問題 1: 註冊失敗
- 確認填寫資料完整
- 檢查 email 是否正確
- 嘗試使用不同瀏覽器

### 問題 2: API Key 收不到
- 檢查垃圾郵件資料夾
- 確認 email 地址正確
- 聯繫平台客服

### 問題 3: API Key 無效
- 確認複製完整，沒有多餘空格
- 檢查是否已過期
- 重新申請新的 API Key

## 📱 替代方案

如果無法取得 EPA API Key，可以：

1. **使用政府資料開放平台**:
   - 前往 https://data.gov.tw/
   - 搜尋「空氣品質指標」
   - 可能有其他可用的 API 端點

2. **使用現有數據**:
   - 專案已包含 CWA 氣象站數據
   - 可進行溫度相關的空間分析

## 💡 提示

- EPA API Key 申請通常需要 1-3 個工作天
- 保存好您的 API Key，不要分享給他人
- API Key 可能有使用次數限制

## 📞 需要協助？

如果遇到問題，請提供：
1. 註冊時的錯誤訊息
2. 收到的 API Key 格式
3. 測試腳本的完整輸出
