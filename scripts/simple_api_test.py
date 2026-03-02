#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
簡單的中央氣象局 API 測試
"""

import json
try:
    import urllib2
    from urllib import urlencode
except ImportError:
    print("需要安裝 Python 3")
    exit(1)

def test_api():
    api_key = "CWA-497E50F1-FAE9-402B-87FA-71886A6A7652"
    base_url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/O-A0003-001"
    
    params = {
        'Authorization': api_key,
        'format': 'JSON'
    }
    
    try:
        url = base_url + '?' + urlencode(params)
        print("正在測試中央氣象局 API...")
        
        request = urllib2.Request(url)
        response = urllib2.urlopen(request, timeout=10)
        data = json.loads(response.read().decode('utf-8'))
        
        if data.get('success') == 'true':
            stations = data.get('result', {}).get('results', {}).get('station', [])
            print("✅ API 連接成功!")
            print(f"找到 {len(stations)} 個氣象站")
            
            # 顯示第一個氣象站的資訊
            if stations:
                station = stations[0]
                station_info = station.get('stationInfo', {})
                name = station_info.get('locationName', '未知')
                station_id = station_info.get('stationId', '未知')
                
                # 尋找溫度
                temp = "無資料"
                for element in station.get('weatherElement', []):
                    if element.get('elementName') == 'TEMP':
                        temp = element.get('elementValue', {}).get('value', '無資料')
                        break
                
                print(f"範例氣象站: {name} ({station_id})")
                print(f"溫度: {temp}°C")
            
            return True
        else:
            print("❌ API 回傳錯誤")
            print(data)
            return False
            
    except Exception as e:
        print(f"❌ 連接失敗: {e}")
        return False

if __name__ == "__main__":
    test_api()
