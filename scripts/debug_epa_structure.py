#!/usr/bin/env python3
"""
EPA API 數據結構調試腳本
"""

import os
import requests
from dotenv import load_dotenv
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Load environment variables
load_dotenv()

def debug_epa_data_structure():
    """調試 EPA API 數據結構"""
    api_key = os.getenv('EPA_API_KEY')
    base_url = "https://data.moenv.gov.tw/api/v2/AQX_P_432"
    
    params = {
        'api_key': api_key,
        'format': 'json',
        'limit': 3,  # 只取前3筆
        'sort': 'ImportDate desc'
    }
    
    try:
        print("=== EPA API 數據結構調試 ===")
        response = requests.get(base_url, params=params, verify=False)
        data = response.json()
        
        print(f"總記錄數: {len(data)}")
        
        if data:
            first_record = data[0]
            print("\n=== 第一筆完整記錄 ===")
            for key, value in first_record.items():
                print(f"{key}: {value}")
            
            print("\n=== 重要欄位檢查 ===")
            important_fields = {
                'sitename': '測站名稱',
                'county': '縣市', 
                'aqi': 'AQI值',
                'latitude': '緯度',
                'longitude': '經度',
                'pm2.5': 'PM2.5',
                'status': '狀態'
            }
            
            for field, desc in important_fields.items():
                if field in first_record:
                    print(f"{desc} ({field}): {first_record[field]}")
                else:
                    print(f"{desc} ({field}): 未找到")
            
            # 檢查坐標是否為數字
            try:
                lat = float(first_record.get('latitude', 0))
                lon = float(first_record.get('longitude', 0))
                aqi = int(first_record.get('aqi', 0))
                print(f"\n坐標轉換測試: 緯度={lat}, 經度={lon}, AQI={aqi}")
            except ValueError as e:
                print(f"數值轉換錯誤: {e}")
        
        return data
        
    except Exception as e:
        print(f"錯誤: {e}")
        return None

if __name__ == "__main__":
    debug_epa_data_structure()
