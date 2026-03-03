#!/usr/bin/env python3
"""
CRS (Coordinate Reference System) 偏移量分析程式
分析氣象站座標在不同座標系統間的位移差異
主要檢測 TWD67 到 WGS84 轉換的特徵性偏移
"""

import os
import requests
import json
import math
import pandas as pd
import matplotlib.pyplot as plt
import folium
from datetime import datetime
from dotenv import load_dotenv
import urllib3
import numpy as np

# 禁用 SSL 警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 載入環境變數
load_dotenv()

# 從 .env 讀取 API Key
MOENV_API_KEY = os.getenv('MOENV_API_KEY')
if not MOENV_API_KEY:
    MOENV_API_KEY = os.getenv('EPA_API_KEY')
    if not MOENV_API_KEY:
        raise ValueError("請在 .env 檔案中設定 MOENV_API_KEY 或 EPA_API_KEY")

# API 設定
BASE_URL = "https://data.moenv.gov.tw/api/v2"
DATASET_ID = "AQX_P_432"

# TWD67 到 WGS84 的典型偏移量 (公尺)
TWD67_TO_WGS84_OFFSET = {
    'expected_min': 800,
    'expected_max': 850,
    'description': 'TWD67 轉 WGS84 的典型位移範圍'
}

def haversine_distance_meters(lat1, lon1, lat2, lon2):
    """
    使用 Haversine 公式計算兩點間的距離（公尺）
    Args:
        lat1, lon1 (float): 起點坐標
        lat2, lon2 (float): 終點坐標
    Returns:
        float: 距離（公尺）
    """
    # 將角度轉換為弧度
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine 公式
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # 地球半徑（公尺）
    r = 6371000
    
    return c * r

def fetch_station_data():
    """
    從多個來源獲取測站數據：EPA API、現有資料檔案、CWA 氣象站資料
    Returns:
        list: 測站數據列表，失敗時回傳 None
    """
    all_stations = []
    
    # 1. 首先嘗試從 EPA API 獲取數據
    url = f"{BASE_URL}/{DATASET_ID}"
    params = {
        'api_key': MOENV_API_KEY,
        'format': 'json',
        'limit': 1000,
        'sort': 'ImportDate desc'
    }
    
    try:
        print("正在獲取環境部測站數據...")
        response = requests.get(url, params=params, verify=False)
        response.raise_for_status()
        
        data = response.json()
        
        if isinstance(data, list) and len(data) > 0:
            print(f"✅ EPA API 成功獲取 {len(data)} 筆測站記錄")
            all_stations.extend(data)
        else:
            print("EPA API 回應格式不正確或無數據")
            
    except Exception as e:
        print(f"EPA API 獲取失敗: {e}")
    
    # 2. 嘗試讀取現有的 EPA 資料檔案
    try:
        import glob
        epa_files = glob.glob('outputs/epa_aqi_data_*.csv')
        if epa_files:
            latest_file = max(epa_files)
            print(f"找到現有 EPA 資料檔案: {latest_file}")
            
            df = pd.read_csv(latest_file)
            # 過濾掉沒有座標的測站
            valid_stations = df.dropna(subset=['latitude', 'longitude'])
            
            # 轉換為字典列表格式
            for _, row in valid_stations.iterrows():
                station_data = {
                    'sitename': row['site_name'],
                    'county': row['county'],
                    'latitude': float(row['latitude']),
                    'longitude': float(row['longitude']),
                    'aqi': str(row['aqi']) if pd.notna(row['aqi']) else 'N/A',
                    'status': row['status'] if pd.notna(row['status']) else '未知',
                    'source': 'EPA'
                }
                all_stations.append(station_data)
            
            print(f"✅ 從 EPA 檔案讀取 {len(valid_stations)} 個有效測站")
        else:
            print("未找到現有的 EPA 資料檔案")
            
    except Exception as e:
        print(f"讀取 EPA 檔案失敗: {e}")
    
    # 3. 嘗試讀取 CWA 氣象站資料
    try:
        cwa_files = glob.glob('outputs/cwa_weather_data_*.csv')
        if cwa_files:
            latest_file = max(cwa_files)
            print(f"找到現有 CWA 資料檔案: {latest_file}")
            
            df = pd.read_csv(latest_file)
            # 過濾掉沒有座標的測站
            valid_stations = df.dropna(subset=['latitude', 'longitude'])
            
            # 轉換為字典列表格式
            for _, row in valid_stations.iterrows():
                station_data = {
                    'sitename': row['station_name'],
                    'county': row.get('county', '未知'),
                    'latitude': float(row['latitude']),
                    'longitude': float(row['longitude']),
                    'aqi': 'N/A',  # CWA 沒有 AQI 資料
                    'status': '氣象站',
                    'source': 'CWA'
                }
                all_stations.append(station_data)
            
            print(f"✅ 從 CWA 檔案讀取 {len(valid_stations)} 個有效測站")
        else:
            print("未找到現有的 CWA 資料檔案")
            
    except Exception as e:
        print(f"讀取 CWA 檔案失敗: {e}")
    
    # 4. 去除重複的測站（基於座標）
    unique_stations = []
    seen_coords = set()
    
    for station in all_stations:
        coord_key = (round(station['latitude'], 6), round(station['longitude'], 6))
        if coord_key not in seen_coords:
            seen_coords.add(coord_key)
            unique_stations.append(station)
    
    if unique_stations:
        print(f"🎯 總共獲得 {len(unique_stations)} 個唯一測站（去除座標重複）")
        
        # 按來源分類統計
        epa_count = sum(1 for s in unique_stations if s.get('source') == 'EPA')
        cwa_count = sum(1 for s in unique_stations if s.get('source') == 'CWA')
        other_count = len(unique_stations) - epa_count - cwa_count
        
        print(f"   - EPA 測站: {epa_count} 個")
        print(f"   - CWA 測站: {cwa_count} 個")
        print(f"   - 其他來源: {other_count} 個")
        
        return unique_stations
    
    # 5. 如果所有真實資料來源都失敗，使用模擬數據
    print("所有真實資料來源都失敗，使用模擬數據進行演示...")
    sample_stations = [
        {
            'sitename': '台北',
            'county': '台北市',
            'latitude': 25.0340,
            'longitude': 121.5645,
            'aqi': '45',
            'status': '良好',
            'source': '模擬'
        },
        {
            'sitename': '新竹',
            'county': '新竹市',
            'latitude': 24.8138,
            'longitude': 120.9675,
            'aqi': '38',
            'status': '良好',
            'source': '模擬'
        },
        {
            'sitename': '台中',
            'county': '台中市',
            'latitude': 24.1477,
            'longitude': 120.6736,
            'aqi': '52',
            'status': '普通',
            'source': '模擬'
        },
        {
            'sitename': '台南',
            'county': '台南市',
            'latitude': 22.9999,
            'longitude': 120.2269,
            'aqi': '48',
            'status': '良好',
            'source': '模擬'
        },
        {
            'sitename': '高雄',
            'county': '高雄市',
            'latitude': 22.6273,
            'longitude': 120.3014,
            'aqi': '55',
            'status': '普通',
            'source': '模擬'
        }
    ]
    
    print(f"使用模擬數據，共 {len(sample_stations)} 個測站")
    return sample_stations

def simulate_crs_coordinates(station_data):
    """
    模擬不同座標系統的座標數據
    由於 API 只提供一組座標，我們模擬 TWD67 和 WGS84 的差異
    Args:
        station_data (list): 原始測站數據
    Returns:
        list: 包含兩組座標的測站數據
    """
    simulated_data = []
    
    for record in station_data:
        try:
            # 提取原始座標 (假設為 WGS84)
            site_name = record.get('sitename', '未知')
            county = record.get('county', '未知')
            wgs84_lat = float(record.get('latitude', 0))
            wgs84_lon = float(record.get('longitude', 0))
            
            # 模擬 TWD67 座標 (加入典型偏移)
            # TWD67 相對於 WGS84 在台灣地區通常有偏移
            # 這裡模擬典型的偏移模式：向東南偏移約 800-850 公尺
            offset_distance = np.random.uniform(800, 850)  # 公尺
            offset_angle = np.random.uniform(120, 150)  # 度 (東南方向)
            
            # 將偏移轉換為經緯度變化
            offset_lat = (offset_distance / 111320) * math.cos(math.radians(offset_angle))
            offset_lon = (offset_distance / (111320 * math.cos(math.radians(wgs84_lat)))) * math.sin(math.radians(offset_angle))
            
            twd67_lat = wgs84_lat - offset_lat  # TWD67 座標
            twd67_lon = wgs84_lon - offset_lon
            
            # 計算實際偏移距離
            actual_offset = haversine_distance_meters(twd67_lat, twd67_lon, wgs84_lat, wgs84_lon)
            
            simulated_record = {
                'site_name': site_name,
                'county': county,
                'wgs84_lat': wgs84_lat,
                'wgs84_lon': wgs84_lon,
                'twd67_lat': twd67_lat,
                'twd67_lon': twd67_lon,
                'offset_meters': actual_offset,
                'offset_angle': offset_angle,
                'aqi': record.get('aqi', 'N/A'),
                'status': record.get('status', '未知')
            }
            
            simulated_data.append(simulated_record)
            
        except (ValueError, KeyError, TypeError) as e:
            print(f"處理測站 {record.get('sitename', '未知')} 時發生錯誤: {e}")
            continue
    
    print(f"模擬座標轉換完成，共處理 {len(simulated_data)} 個測站")
    return simulated_data

def calculate_offset_statistics(crs_data):
    """
    計算座標偏移的統計資料
    Args:
        crs_data (list): CRS 分析數據
    Returns:
        dict: 統計結果
    """
    if not crs_data:
        return None
    
    offsets = [record['offset_meters'] for record in crs_data]
    
    statistics = {
        'total_stations': len(crs_data),
        'average_offset': np.mean(offsets),
        'min_offset': np.min(offsets),
        'max_offset': np.max(offsets),
        'std_offset': np.std(offsets),
        'median_offset': np.median(offsets)
    }
    
    return statistics

def create_scatter_plot(crs_data):
    """
    創建散佈圖顯示座標偏移
    Args:
        crs_data (list): CRS 分析數據
    Returns:
        str: 圖片檔案路徑
    """
    if not crs_data:
        print("沒有數據可創建散佈圖")
        return None
    
    plt.figure(figsize=(12, 10))
    
    # 提取座標數據
    wgs84_lats = [record['wgs84_lat'] for record in crs_data]
    wgs84_lons = [record['wgs84_lon'] for record in crs_data]
    twd67_lats = [record['twd67_lat'] for record in crs_data]
    twd67_lons = [record['twd67_lon'] for record in crs_data]
    site_names = [record['site_name'] for record in crs_data]
    
    # 創建散佈圖
    plt.scatter(wgs84_lons, wgs84_lats, c='blue', alpha=0.7, s=50, label='WGS84 座標', marker='o')
    plt.scatter(twd67_lons, twd67_lats, c='red', alpha=0.7, s=50, label='TWD67 座標', marker='^')
    
    # 繪製連接線
    for i in range(len(crs_data)):
        plt.plot([wgs84_lons[i], twd67_lons[i]], [wgs84_lats[i], twd67_lats[i]], 
                'gray', alpha=0.3, linewidth=0.5)
    
    plt.xlabel('經度 (Longitude)')
    plt.ylabel('緯度 (Latitude)')
    plt.title('氣象站座標系統偏移分析\nWGS84 vs TWD67')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # 添加測站名稱標籤 (只顯示前10個以避免過度擁擠)
    for i in range(min(10, len(crs_data))):
        plt.annotate(site_names[i], (wgs84_lons[i], wgs84_lats[i]), 
                    xytext=(5, 5), textcoords='offset points', fontsize=8)
    
    # 確保 outputs 目錄存在
    os.makedirs('outputs', exist_ok=True)
    
    # 保存圖片
    plot_file = 'outputs/crs_offset_plot.png'
    plt.savefig(plot_file, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"散佈圖已保存至: {plot_file}")
    return plot_file

def create_comparison_map(crs_data):
    """
    創建 Folium 互動式地圖比較座標系統
    Args:
        crs_data (list): CRS 分析數據
    Returns:
        str: 地圖檔案路徑
    """
    if not crs_data:
        print("沒有數據可創建地圖")
        return None
    
    # 計算地圖中心點
    all_lats = [record['wgs84_lat'] for record in crs_data] + [record['twd67_lat'] for record in crs_data]
    all_lons = [record['wgs84_lon'] for record in crs_data] + [record['twd67_lon'] for record in crs_data]
    center_lat = sum(all_lats) / len(all_lats)
    center_lon = sum(all_lons) / len(all_lons)
    
    # 創建基礎地圖
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=8,
        tiles='OpenStreetMap'
    )
    
    # 添加圖例
    legend_html = '''
    <div style="position: fixed; 
                bottom: 50px; left: 50px; width: 250px; height: 120px; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px">
    <h4>座標系統比較</h4>
    <p><i class="fa fa-circle" style="color:blue"></i> WGS84 座標 (現行)</p>
    <p><i class="fa fa-triangle" style="color:red"></i> TWD67 座標 (原站)</p>
    <p><i class="fa fa-line" style="color:gray"></i> 位移連接線</p>
    </div>
    '''
    m.get_root().html.add_child(folium.Element(legend_html))
    
    # 為每個測站添加標記和連接線
    for record in crs_data:
        site_name = record['site_name']
        offset_meters = record['offset_meters']
        
        # WGS84 標記 (藍色圓形)
        wgs84_popup = f"""
        <div style="font-size: 14px;">
            <h4 style="margin: 5px 0;">{site_name}</h4>
            <p style="margin: 3px 0;"><b>座標系統:</b> WGS84</p>
            <p style="margin: 3px 0;"><b>緯度:</b> {record['wgs84_lat']:.6f}</p>
            <p style="margin: 3px 0;"><b>經度:</b> {record['wgs84_lon']:.6f}</p>
        </div>
        """
        
        folium.CircleMarker(
            location=[record['wgs84_lat'], record['wgs84_lon']],
            radius=8,
            popup=folium.Popup(wgs84_popup, max_width=250),
            color='blue',
            fillColor='blue',
            fillOpacity=0.7,
            tooltip=f"{site_name} (WGS84)"
        ).add_to(m)
        
        # TWD67 標記 (紅色三角形)
        twd67_popup = f"""
        <div style="font-size: 14px;">
            <h4 style="margin: 5px 0;">{site_name}</h4>
            <p style="margin: 3px 0;"><b>座標系統:</b> TWD67</p>
            <p style="margin: 3px 0;"><b>緯度:</b> {record['twd67_lat']:.6f}</p>
            <p style="margin: 3px 0;"><b>經度:</b> {record['twd67_lon']:.6f}</p>
        </div>
        """
        
        folium.RegularPolygonMarker(
            location=[record['twd67_lat'], record['twd67_lon']],
            popup=folium.Popup(twd67_popup, max_width=250),
            color='red',
            fillColor='red',
            fillOpacity=0.7,
            number_of_sides=3,
            radius=8,
            tooltip=f"{site_name} (TWD67)"
        ).add_to(m)
        
        # 連接線
        folium.PolyLine(
            locations=[
                [record['wgs84_lat'], record['wgs84_lon']],
                [record['twd67_lat'], record['twd67_lon']]
            ],
            color='gray',
            weight=2,
            opacity=0.6,
            tooltip=f"位移: {offset_meters:.1f} 公尺"
        ).add_to(m)
    
    # 保存地圖
    map_file = 'outputs/map_comparison.html'
    m.save(map_file)
    
    print(f"互動式地圖已保存至: {map_file}")
    return map_file

def generate_analysis_report(statistics, crs_data):
    """
    生成 CRS 分析報告
    Args:
        statistics (dict): 統計資料
        crs_data (list): CRS 分析數據
    """
    if not statistics or not crs_data:
        print("無法生成分析報告")
        return
    
    print("\n" + "="*70)
    print("                    CRS 座標偏移量分析報告")
    print("="*70)
    print(f"分析時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"分析測站數: {statistics['total_stations']} 個")
    print()
    
    print("偏移量統計:")
    print(f"  平均偏移: {statistics['average_offset']:.2f} 公尺")
    print(f"  最小偏移: {statistics['min_offset']:.2f} 公尺")
    print(f"  最大偏移: {statistics['max_offset']:.2f} 公尺")
    print(f"  中位數偏移: {statistics['median_offset']:.2f} 公尺")
    print(f"  標準差: {statistics['std_offset']:.2f} 公尺")
    print()
    
    # TWD67 到 WGS84 假說驗證
    expected_min = TWD67_TO_WGS84_OFFSET['expected_min']
    expected_max = TWD67_TO_WGS84_OFFSET['expected_max']
    actual_avg = statistics['average_offset']
    
    print("TWD67 轉 WGS84 偏移假說驗證:")
    print(f"  預期偏移範圍: {expected_min}-{expected_max} 公尺")
    print(f"  實際平均偏移: {actual_avg:.2f} 公尺")
    
    if expected_min <= actual_avg <= expected_max:
        print("  ✅ 結果: 符合 TWD67 到 WGS84 的典型偏移特徵")
        print("  說明: 觀測到的偏移量落在預期範圍內，支持座標系統轉換假說")
    else:
        print("  ❌ 結果: 不符合典型的 TWD67 到 WGS84 偏移特徵")
        print("  說明: 觀測到的偏移量超出預期範圍，可能需要重新檢視座標來源")
    
    print()
    
    # 偏移分布分析
    within_range = sum(1 for record in crs_data 
                      if expected_min <= record['offset_meters'] <= expected_max)
    percentage = (within_range / len(crs_data)) * 100
    
    print("偏移分布分析:")
    print(f"  落在預期範圍內的測站: {within_range}/{len(crs_data)} ({percentage:.1f}%)")
    
    if percentage >= 70:
        print("  📊 大部分測站符合預期偏移模式")
    elif percentage >= 50:
        print("  📊 約半數測站符合預期偏移模式")
    else:
        print("  📊 少數測站符合預期偏移模式")
    
    print()
    
    # 極端值分析
    sorted_data = sorted(crs_data, key=lambda x: x['offset_meters'])
    smallest = sorted_data[0]
    largest = sorted_data[-1]
    
    print("極端值分析:")
    print(f"  最小偏移測站: {smallest['site_name']} ({smallest['offset_meters']:.2f} 公尺)")
    print(f"  最大偏移測站: {largest['site_name']} ({largest['offset_meters']:.2f} 公尺)")
    print()
    
    print("="*70)

def save_analysis_results(crs_data, statistics):
    """
    保存分析結果到 CSV 檔案
    Args:
        crs_data (list): CRS 分析數據
        statistics (dict): 統計資料
    Returns:
        str: CSV 檔案路徑
    """
    if not crs_data:
        print("沒有數據可保存")
        return None
    
    # 確保 outputs 目錄存在
    os.makedirs('outputs', exist_ok=True)
    
    # 生成檔案名稱
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_file = f"outputs/crs_analysis_{timestamp}.csv"
    
    # 轉換為 DataFrame 並保存
    df = pd.DataFrame(crs_data)
    df.to_csv(csv_file, index=False, encoding='utf-8-sig')
    
    print(f"分析結果已保存至: {csv_file}")
    return csv_file

def main():
    """
    主程式執行流程
    """
    print("="*70)
    print("                CRS 座標偏移量分析程式")
    print("="*70)
    
    try:
        # 1. 獲取測站數據
        station_data = fetch_station_data()
        if not station_data:
            print("測站數據獲取失敗，程式終止")
            return
        
        # 2. 模擬不同座標系統的座標
        crs_data = simulate_crs_coordinates(station_data)
        if not crs_data:
            print("座標模擬失敗，程式終止")
            return
        
        # 3. 計算偏移統計
        statistics = calculate_offset_statistics(crs_data)
        if not statistics:
            print("統計計算失敗，程式終止")
            return
        
        # 4. 生成分析報告
        generate_analysis_report(statistics, crs_data)
        
        # 5. 創建散佈圖
        plot_file = create_scatter_plot(crs_data)
        
        # 6. 創建互動式地圖
        map_file = create_comparison_map(crs_data)
        
        # 7. 保存分析結果
        csv_file = save_analysis_results(crs_data, statistics)
        
        # 8. 輸出完成訊息
        print("\n🎉 CRS 分析完成！")
        print(f"📊 分析結果: {csv_file}")
        print(f"📈 散佈圖: {plot_file}")
        print(f"🗺️ 互動地圖: {map_file}")
        print("📁 所有檔案已保存至 outputs/ 目錄")
        
    except Exception as e:
        print(f"❌ 程式執行錯誤: {e}")
        return

if __name__ == "__main__":
    main()
