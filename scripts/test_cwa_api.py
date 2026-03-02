#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
中央氣象局 API 測試腳本 (Python 2.7 相容版本)
測試 CWA API 連接和基本數據擷取
"""

import os
import json
try:
    import urllib2
    from urllib import urlencode
except ImportError:
    import urllib.request as urllib2
    from urllib.parse import urlencode

def load_env():
    """讀取 .env 檔案中的環境變數"""
    env_vars = {}
    try:
        with open('.env', 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
    except FileNotFoundError:
        print("找不到 .env 檔案")
        return None
    return env_vars

def test_cwa_api():
    """測試中央氣象局 API"""
    print("=== 中央氣象局 API 測試 ===")
    
    # 讀取 API Key
    env_vars = load_env()
    if not env_vars:
        return False
    
    api_key = env_vars.get('CWA_API_KEY')
    if not api_key:
        print("❌ 在 .env 檔案中找不到 CWA_API_KEY")
        return False
    
    print("✅ 找到 CWA_API_KEY")
    print(f"API Key: {api_key[:10]}...")
    
    # API 設定
    base_url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/O-A0003-001"
    params = {
        'Authorization': api_key,
        'format': 'JSON'
    }
    
    try:
        # 建構請求 URL
        url = base_url + '?' + urlencode(params)
        print(f"請求 URL: {base_url}")
        print("正在擷取氣象站數據...")
        
        # 發送請求
        request = urllib2.Request(url)
        response = urllib2.urlopen(request)
        data = json.loads(response.read().decode('utf-8'))
        
        # 檢查回應
        if data.get('success') == 'true':
            print("✅ API 連接成功!")
            
            # 獲取氣象站數量
            stations = data.get('result', {}).get('results', {}).get('station', [])
            print(f"✅ 找到 {len(stations)} 個氣象站")
            
            # 顯示前 3 個氣象站的資訊
            print("\n=== 氣象站資訊範例 ===")
            for i, station in enumerate(stations[:3]):
                station_info = station.get('stationInfo', {})
                station_name = station_info.get('locationName', '未知')
                station_id = station_info.get('stationId', '未知')
                obs_time = station_info.get('obsTime', '未知')
                
                # 尋找溫度資料
                temp_value = "無資料"
                weather_elements = station.get('weatherElement', [])
                for element in weather_elements:
                    if element.get('elementName') == 'TEMP':
                        temp_data = element.get('elementValue', {})
                        temp_value = temp_data.get('value', '無資料')
                        break
                
                print(f"{i+1}. {station_name} ({station_id})")
                print(f"   溫度: {temp_value}°C")
                print(f"   觀測時間: {obs_time}")
                print()
            
            return True
        else:
            error_msg = data.get('message', '未知錯誤')
            print(f"❌ API 回傳錯誤: {error_msg}")
            return False
            
    except Exception as e:
        print(f"❌ 連接錯誤: {str(e)}")
        return False

def main():
    """主函數"""
    print("中央氣象局 API 連接測試")
    print("=" * 40)
    
    success = test_cwa_api()
    
    if success:
        print("\n✅ 測試完成！API 連接正常")
        print("💡 建議安裝 Python 3 以使用完整功能")
        print("   下載地址: https://python.org/downloads/")
    else:
        print("\n❌ 測試失敗，請檢查:")
        print("   1. API Key 是否正確")
        print("   2. 網路連接是否正常")
        print("   3. .env 檔案是否存在")

if __name__ == "__main__":
    main()
