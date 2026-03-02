#!/usr/bin/env python3
"""
CWA API 調試腳本 - 檢查 API 回應結構
"""

import os
import requests
import json
from datetime import datetime
from dotenv import load_dotenv
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Load environment variables
load_dotenv()

def debug_cwa_api():
    """調試 CWA API 回應"""
    api_key = os.getenv('CWA_API_KEY')
    base_url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore"
    dataset_id = "O-A0003-001"
    
    url = f"{base_url}/{dataset_id}"
    params = {
        'Authorization': api_key,
        'format': 'JSON'
    }
    
    try:
        print("=== CWA API 調試 ===")
        print(f"URL: {url}")
        print(f"API Key: {api_key[:10]}...")
        print("正在請求數據...")
        
        response = requests.get(url, params=params, verify=False)
        print(f"HTTP 狀態碼: {response.status_code}")
        
        data = response.json()
        print(f"API 成功狀態: {data.get('success')}")
        
        # 顯示回應結構
        print("\n=== 回應結構 ===")
        print("頂層鍵值:", list(data.keys()))
        
        if 'records' in data:
            records = data['records']
            print(f"records 類型: {type(records)}")
            if isinstance(records, list):
                print(f"records 長度: {len(records)}")
                if records:
                    print("第一個 record 鍵值:", list(records[0].keys()))
            else:
                print("records 鍵值:", list(records.keys()))
                
                if 'Station' in records:
                    stations = records['Station']
                    print(f"Station 類型: {type(stations)}")
                    if isinstance(stations, list):
                        print(f"Station 長度: {len(stations)}")
                        if stations:
                            print("第一個氣象站鍵值:", list(stations[0].keys()))
                            first_station = stations[0]
                            
                            # 顯示坐標相關欄位
                            if 'GeoInfo' in first_station:
                                geo = first_station['GeoInfo']
                                print("GeoInfo 鍵值:", list(geo.keys()))
                                
                                if 'Coordinates' in geo:
                                    coords = geo['Coordinates']
                                    print(f"Coordinates 類型: {type(coords)}")
                                    print(f"Coordinates 值: {coords}")
                                    
                                    if isinstance(coords, list):
                                        print("坐標列表內容:")
                                        for i, coord in enumerate(coords):
                                            print(f"  [{i}]: {coord} (類型: {type(coord)})")
                            
                            # 顯示溫度相關欄位
                            if 'WeatherElement' in first_station:
                                weather = first_station['WeatherElement']
                                print("WeatherElement 鍵值:", list(weather.keys()))
                                
                                # 查找溫度相關欄位
                                temp_keys = [k for k in weather.keys() if 'temp' in k.lower() or 'air' in k.lower()]
                                print("溫度相關欄位:", temp_keys)
                                
                                for key in temp_keys:
                                    print(f"  {key}: {weather[key]}")
                    else:
                        print("Station 鍵值:", list(stations.keys()))
        
        if 'result' in data:
            result = data['result']
            print("result 鍵值:", list(result.keys()))
            
            if 'results' in result:
                results = result['results']
                print("results 鍵值:", list(results.keys()))
                
                if 'station' in results:
                    stations = results['station']
                    print(f"氣象站數量: {len(stations)}")
                    
                    if stations:
                        print("\n=== 第一個氣象站結構 ===")
                        first_station = stations[0]
                        print("氣象站鍵值:", list(first_station.keys()))
                        
                        if 'stationInfo' in first_station:
                            station_info = first_station['stationInfo']
                            print("stationInfo 鍵值:", list(station_info.keys()))
                        
                        if 'weatherElement' in first_station:
                            weather_elements = first_station['weatherElement']
                            print(f"weatherElement 數量: {len(weather_elements)}")
                            
                            if weather_elements:
                                first_element = weather_elements[0]
                                print("第一個元素鍵值:", list(first_element.keys()))
                                print("元素名稱:", first_element.get('elementName'))
                                
                                if 'elementValue' in first_element:
                                    element_value = first_element['elementValue']
                                    print("elementValue 鍵值:", list(element_value.keys()))
                                    print("元素值:", element_value.get('value'))
        
        # 保存完整回應到檔案
        with open('outputs/cwa_api_response.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("\n完整回應已保存到: outputs/cwa_api_response.json")
        
    except Exception as e:
        print(f"錯誤: {e}")

if __name__ == "__main__":
    debug_cwa_api()
