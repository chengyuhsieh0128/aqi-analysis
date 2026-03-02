#!/usr/bin/env python3
"""
台灣空氣品質指標 (AQI) 空間分析程式
整合數據擷取、空間距離計算與 Folium 地圖視覺化
作者: Spatial Analysis Project
"""

import os
import requests
import json
import math
import pandas as pd
import folium
from folium.plugins import HeatMap
from datetime import datetime
from dotenv import load_dotenv
import urllib3

# 禁用 SSL 警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 載入環境變數
load_dotenv()

# 從 .env 讀取 MOENV_API_KEY (環境部 API Key)
MOENV_API_KEY = os.getenv('MOENV_API_KEY')
if not MOENV_API_KEY:
    # 如果沒有 MOENV_API_KEY，嘗試使用 EPA_API_KEY
    MOENV_API_KEY = os.getenv('EPA_API_KEY')
    if not MOENV_API_KEY:
        raise ValueError("請在 .env 檔案中設定 MOENV_API_KEY 或 EPA_API_KEY")

# API 設定
BASE_URL = "https://data.moenv.gov.tw/api/v2"
DATASET_ID = "AQX_P_432"  # 空氣品質指標(AQI)

# 台北車站坐標
TAIPEI_STATION_LAT = 25.0478
TAIPEI_STATION_LON = 121.5170

# AQI 顏色對應
AQI_COLORS = {
    'good': '#00E400',      # 0-50 綠色
    'moderate': '#FFFF00',   # 51-100 黃色  
    'unhealthy': '#FF0000'   # 101+ 紅色
}

def get_aqi_color(aqi_value):
    """
    根據 AQI 數值回傳對應顏色
    Args:
        aqi_value (int): AQI 數值
    Returns:
        str: 顏色代碼
    """
    if aqi_value <= 50:
        return AQI_COLORS['good']
    elif aqi_value <= 100:
        return AQI_COLORS['moderate']
    else:
        return AQI_COLORS['unhealthy']

def get_aqi_level(aqi_value):
    """
    根據 AQI 數值回傳對應等級描述
    Args:
        aqi_value (int): AQI 數值
    Returns:
        str: AQI 等級描述
    """
    if aqi_value <= 50:
        return '良好'
    elif aqi_value <= 100:
        return '普通'
    else:
        return '不健康'

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    使用 Haversine 公式計算兩點間的距離（公里）
    Args:
        lat1, lon1 (float): 起點坐標
        lat2, lon2 (float): 終點坐標
    Returns:
        float: 距離（公里）
    """
    # 將角度轉換為弧度
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine 公式
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # 地球半徑（公里）
    r = 6371
    
    return c * r

def fetch_data():
    """
    從環境部 API 獲取 AQI 數據
    Returns:
        list: AQI 數據列表，失敗時回傳 None
    """
    url = f"{BASE_URL}/{DATASET_ID}"
    params = {
        'api_key': MOENV_API_KEY,
        'format': 'json',
        'limit': 1000,
        'sort': 'ImportDate desc'
    }
    
    try:
        print("正在獲取環境部 AQI 數據...")
        response = requests.get(url, params=params, verify=False)
        response.raise_for_status()
        
        data = response.json()
        
        if isinstance(data, list) and len(data) > 0:
            print(f"成功獲取 {len(data)} 筆 AQI 記錄")
            return data
        else:
            print("API 回應格式不正確或無數據")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"網路請求錯誤: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"JSON 解析錯誤: {e}")
        return None
    except Exception as e:
        print(f"其他錯誤: {e}")
        return None

def calculate_spatial_distance(aqi_data):
    """
    計算每個測站到台北車站的距離
    Args:
        aqi_data (list): AQI 數據列表
    Returns:
        list: 包含距離資訊的數據列表
    """
    if not aqi_data:
        return None
    
    results = []
    print("正在計算空間距離...")
    
    for record in aqi_data:
        try:
            # 提取測站基本資訊
            site_name = record.get('sitename', '未知')
            county = record.get('county', '未知')
            latitude = float(record.get('latitude', 0))
            longitude = float(record.get('longitude', 0))
            aqi_str = record.get('aqi', 'N/A')
            status = record.get('status', '未知')
            publish_time = record.get('publishtime', '未知')
            
            # 解析 AQI 數值
            try:
                aqi_value = int(aqi_str) if aqi_str and aqi_str.isdigit() else None
            except (ValueError, TypeError):
                aqi_value = None
            
            # 計算到台北車站的距離
            distance = haversine_distance(
                latitude, longitude,
                TAIPEI_STATION_LAT, TAIPEI_STATION_LON
            )
            
            # 距離分類
            if distance <= 10:
                distance_category = "近距離 (10km內)"
            elif distance <= 30:
                distance_category = "中距離 (10-30km)"
            elif distance <= 60:
                distance_category = "遠距離 (30-60km)"
            else:
                distance_category = "超遠距離 (60km+)"
            
            # 建立結果記錄
            result = {
                'site_name': site_name,
                'county': county,
                'latitude': latitude,
                'longitude': longitude,
                'aqi': aqi_value,
                'aqi_level': get_aqi_level(aqi_value) if aqi_value else '未知',
                'aqi_color': get_aqi_color(aqi_value) if aqi_value else '#808080',
                'status': status,
                'distance_km': round(distance, 2),
                'distance_category': distance_category,
                'publish_time': publish_time
            }
            
            results.append(result)
            
        except (ValueError, KeyError, TypeError) as e:
            print(f"處理測站 {record.get('sitename', '未知')} 時發生錯誤: {e}")
            continue
    
    print(f"距離計算完成，共處理 {len(results)} 個測站")
    return results

def create_folium_map(aqi_data):
    """
    創建 Folium 互動式地圖
    Args:
        aqi_data (list): 包含距離資訊的 AQI 數據
    Returns:
        str: 地圖檔案路徑
    """
    if not aqi_data:
        print("沒有數據可創建地圖")
        return None
    
    # 計算地圖中心點
    valid_stations = [s for s in aqi_data if s['latitude'] and s['longitude']]
    if not valid_stations:
        print("沒有有效的坐標數據")
        return None
    
    lats = [s['latitude'] for s in valid_stations]
    lons = [s['longitude'] for s in valid_stations]
    center_lat = sum(lats) / len(lats)
    center_lon = sum(lons) / len(lons)
    
    # 創建基礎地圖
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=8,
        tiles='OpenStreetMap'
    )
    
    # 添加 AQI 圖例
    legend_html = '''
    <div style="position: fixed; 
                bottom: 50px; left: 50px; width: 200px; height: 150px; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px">
    <h4>AQI 空氣品質指標</h4>
    <p><i class="fa fa-circle" style="color:#00E400"></i> 0-50 良好</p>
    <p><i class="fa fa-circle" style="color:#FFFF00"></i> 51-100 普通</p>
    <p><i class="fa fa-circle" style="color:#FF0000"></i> 101+ 不健康</p>
    </div>
    '''
    m.get_root().html.add_child(folium.Element(legend_html))
    
    # 為每個測站添加標記
    for record in valid_stations:
        if record['aqi'] is None:
            continue  # 跳過沒有 AQI 數據的測站
            
        popup_content = f"""
        <div style="font-size: 14px; min-width: 200px;">
            <h4 style="margin: 5px 0; color: #333;">{record['site_name']}</h4>
            <p style="margin: 3px 0;"><b>所在地:</b> {record['county']}</p>
            <p style="margin: 3px 0;"><b>即時 AQI:</b> 
                <span style="color: {record['aqi_color']}; font-weight: bold; font-size: 16px;">
                    {record['aqi']}
                </span>
                <span style="color: #666;">({record['aqi_level']})</span>
            </p>
            <p style="margin: 3px 0; font-size: 12px; color: #666;">
                更新時間: {record['publish_time']}
            </p>
        </div>
        """
        
        folium.CircleMarker(
            location=[record['latitude'], record['longitude']],
            radius=12,  # 固定大小，更清晰
            popup=folium.Popup(popup_content, max_width=300),
            color='black',
            weight=2,
            fillColor=record['aqi_color'],
            fillOpacity=0.8,
            tooltip=f"{record['site_name']} - AQI: {record['aqi']}"
        ).add_to(m)
    
    # 添加熱力圖
    heat_data = [[s['latitude'], s['longitude'], s['aqi']] 
                for s in valid_stations if s['aqi'] is not None]
    
    if heat_data:
        HeatMap(
            heat_data,
            min_opacity=0.4,
            radius=25,
            blur=15,
            gradient={0.3: '#00E400', 0.6: '#FFFF00', 1.0: '#FF0000'}  # 三級顏色梯度
        ).add_to(m)
    
    # 保存地圖
    os.makedirs('outputs', exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    map_file = f"outputs/aqi_map_{timestamp}.html"
    m.save(map_file)
    
    print(f"互動式地圖已保存至: {map_file}")
    return map_file

def save_results(aqi_data):
    """
    保存分析結果到 CSV 檔案
    Args:
        aqi_data (list): 包含距離資訊的 AQI 數據
    Returns:
        str: CSV 檔案路徑
    """
    if not aqi_data:
        print("沒有數據可保存")
        return None
    
    # 按距離排序
    sorted_data = sorted(aqi_data, key=lambda x: x['distance_km'])
    
    # 確保 outputs 目錄存在
    os.makedirs('outputs', exist_ok=True)
    
    # 生成檔案名稱
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_file = f"outputs/aqi_analysis_{timestamp}.csv"
    
    # 轉換為 DataFrame 並保存
    df = pd.DataFrame(sorted_data)
    df.to_csv(csv_file, index=False, encoding='utf-8-sig')
    
    print(f"分析結果已保存至: {csv_file}")
    print(f"總共分析了 {len(df)} 個測站")
    
    return csv_file

def generate_summary(aqi_data):
    """
    生成分析摘要報告
    Args:
        aqi_data (list): 包含距離資訊的 AQI 數據
    """
    if not aqi_data:
        return
    
    # 統計分析
    total_stations = len(aqi_data)
    valid_stations = [s for s in aqi_data if s['aqi'] is not None]
    distances = [s['distance_km'] for s in aqi_data]
    
    # 距離統計
    min_distance = min(distances)
    max_distance = max(distances)
    avg_distance = sum(distances) / len(distances)
    
    # 距離分類統計
    categories = {}
    for item in aqi_data:
        category = item['distance_category']
        categories[category] = categories.get(category, 0) + 1
    
    # AQI 統計
    aqi_levels = {}
    for item in valid_stations:
        level = item['aqi_level']
        aqi_levels[level] = aqi_levels.get(level, 0) + 1
    
    # 最近和最遠的測站
    nearest_station = min(aqi_data, key=lambda x: x['distance_km'])
    farthest_station = max(aqi_data, key=lambda x: x['distance_km'])
    
    print("\n" + "="*60)
    print("           AQI 測站空間距離分析摘要")
    print("="*60)
    print(f"分析時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"總測站數: {total_stations}")
    print(f"有效 AQI 數據: {len(valid_stations)} 個測站")
    print()
    print("距離統計:")
    print(f"  最近距離: {min_distance:.2f} km ({nearest_station['site_name']})")
    print(f"  最遠距離: {max_distance:.2f} km ({farthest_station['site_name']})")
    print(f"  平均距離: {avg_distance:.2f} km")
    print()
    print("距離分類:")
    for category, count in sorted(categories.items()):
        percentage = (count / total_stations) * 100
        print(f"  {category}: {count} 個測站 ({percentage:.1f}%)")
    print()
    print("AQI 等級分布:")
    for level, count in sorted(aqi_levels.items()):
        percentage = (count / len(valid_stations)) * 100
        print(f"  {level}: {count} 個測站 ({percentage:.1f}%)")
    print()
    print("前5名最近的測站:")
    for i, station in enumerate(sorted(aqi_data, key=lambda x: x['distance_km'])[:5]):
        aqi_info = f"AQI: {station['aqi']}" if station['aqi'] else "AQI: 無數據"
        print(f"  {i+1}. {station['site_name']} - {station['distance_km']:.2f} km ({aqi_info})")
    print("="*60)

def main():
    """
    主程式執行流程
    """
    print("="*60)
    print("           台灣 AQI 空間分析程式")
    print("="*60)
    
    try:
        # 1. 獲取數據
        aqi_data = fetch_data()
        if not aqi_data:
            print("數據獲取失敗，程式終止")
            return
        
        # 2. 計算空間距離
        processed_data = calculate_spatial_distance(aqi_data)
        if not processed_data:
            print("距離計算失敗，程式終止")
            return
        
        # 3. 創建互動式地圖
        map_file = create_folium_map(processed_data)
        
        # 4. 保存分析結果
        csv_file = save_results(processed_data)
        
        # 5. 生成摘要報告
        generate_summary(processed_data)
        
        # 6. 輸出完成訊息
        print("\n🎉 程式執行完成！")
        print(f"📊 分析結果: {csv_file}")
        print(f"🗺️ 互動地圖: {map_file}")
        print("📁 所有檔案已保存至 outputs/ 目錄")
        
    except Exception as e:
        print(f"❌ 程式執行錯誤: {e}")
        return

if __name__ == "__main__":
    main()
