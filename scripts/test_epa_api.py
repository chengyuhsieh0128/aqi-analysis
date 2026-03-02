#!/usr/bin/env python3
"""
EPA API 連接測試腳本
"""

import os
import requests
from dotenv import load_dotenv
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Load environment variables
load_dotenv()

def test_epa_api():
    """測試 EPA API 連接"""
    api_key = os.getenv('EPA_API_KEY')
    base_url = "https://data.moenv.gov.tw/api/v2/AQX_P_432"
    
    params = {
        'api_key': api_key,
        'format': 'json',
        'limit': 5,  # 只取前5筆資料測試
        'sort': 'ImportDate desc'
    }
    
    try:
        print("=== EPA API 連接測試 ===")
        print(f"API Key: {api_key[:10]}..." if api_key else "API Key: 未設定")
        print(f"URL: {base_url}")
        print("正在請求數據...")
        
        response = requests.get(base_url, params=params, timeout=10, verify=False)
        print(f"HTTP 狀態碼: {response.status_code}")
        
        if response.status_code == 200:
            print(f"回應內容長度: {len(response.text)}")
            print(f"回應前200字元: {response.text[:200]}")
            
            try:
                data = response.json()
                print(f"資料類型: {type(data)}")
            except:
                print("回應不是 JSON 格式")
                return False
            
            if isinstance(data, list):
                print(f"取得 {len(data)} 筆記錄")
                
                if data:
                    print("\n=== 第一筆記錄結構 ===")
                    first_record = data[0]
                    print("欄位:", list(first_record.keys()))
                    
                    # 顯示重要欄位
                    important_fields = ['測站名稱', '縣市', '空氣品質指標', '緯度', '經度']
                    for field in important_fields:
                        if field in first_record:
                            print(f"{field}: {first_record[field]}")
                    
                    print("\nEPA API 連接成功！")
                    return True
            else:
                print("回應格式不符預期")
                print("實際回應:", data)
                return False
        else:
            print(f"HTTP 錯誤: {response.status_code}")
            print("回應內容:", response.text[:200])
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"網路連接錯誤: {e}")
        return False
    except Exception as e:
        print(f"其他錯誤: {e}")
        return False

def get_api_key_info():
    """提供 API Key 取得資訊"""
    print("\n=== EPA API Key 取得方式 ===")
    print("1. 前往 https://data.moenv.gov.tw/")
    print("2. 點擊「會員註冊」")
    print("3. 填寫註冊資料")
    print("4. 收到 API Key 後，更新 .env 檔案中的 EPA_API_KEY")
    print("5. 重新執行測試")

if __name__ == "__main__":
    success = test_epa_api()
    
    if not success:
        get_api_key_info()
