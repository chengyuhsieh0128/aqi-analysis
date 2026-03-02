#!/usr/bin/env python3
"""
空間距離計算腳本
計算每個 AQI 測站到台北車站的距離
"""

import os
import requests
import json
import pandas as pd
import math
from datetime import datetime
from dotenv import load_dotenv
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Load environment variables
load_dotenv()

class SpatialDistanceCalculator:
    def __init__(self):
        self.api_key = os.getenv('EPA_API_KEY')
        self.base_url = "https://data.moenv.gov.tw/api/v2/AQX_P_432"
        # 台北車站坐標
        self.taipei_station_lat = 25.0478
        self.taipei_station_lon = 121.5170
        
    def haversine_distance(self, lat1, lon1, lat2, lon2):
        """
        使用 Haversine 公式計算兩點間的距離（公里）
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
    
    def fetch_aqi_data(self):
        """獲取 EPA AQI 數據"""
        params = {
            'api_key': self.api_key,
            'format': 'json',
            'limit': 1000,
            'sort': 'ImportDate desc'
        }
        
        try:
            print("正在獲取 EPA AQI 數據...")
            response = requests.get(self.base_url, params=params, verify=False)
            response.raise_for_status()
            
            data = response.json()
            
            if isinstance(data, list) and len(data) > 0:
                print(f"成功獲取 {len(data)} 筆 AQI 記錄")
                return data
            else:
                raise Exception("無效的數據格式")
                
        except Exception as e:
            print(f"獲取數據失敗: {e}")
            return None
    
    def calculate_distances(self, aqi_data):
        """計算所有測站到台北車站的距離"""
        if not aqi_data:
            return None
        
        results = []
        
        print("正在計算距離...")
        
        for record in aqi_data:
            try:
                # 提取測站資訊
                site_name = record.get('sitename', '未知')
                county = record.get('county', '未知')
                latitude = float(record.get('latitude', 0))
                longitude = float(record.get('longitude', 0))
                aqi = record.get('aqi', 'N/A')
                status = record.get('status', '未知')
                
                # 計算到台北車站的距離
                distance = self.haversine_distance(
                    latitude, longitude,
                    self.taipei_station_lat, self.taipei_station_lon
                )
                
                # 分類距離等級
                if distance <= 10:
                    distance_category = "近距離 (10km內)"
                elif distance <= 30:
                    distance_category = "中距離 (10-30km)"
                elif distance <= 60:
                    distance_category = "遠距離 (30-60km)"
                else:
                    distance_category = "超遠距離 (60km+)"
                
                result = {
                    '測站名稱': site_name,
                    '縣市': county,
                    '緯度': latitude,
                    '經度': longitude,
                    'AQI': aqi,
                    '空氣品質狀態': status,
                    '到台北車站距離_km': round(distance, 2),
                    '距離分類': distance_category,
                    '數據更新時間': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
                results.append(result)
                
            except (ValueError, KeyError) as e:
                print(f"處理測站 {record.get('sitename', '未知')} 時發生錯誤: {e}")
                continue
        
        return results
    
    def save_to_csv(self, distance_data, filename=None):
        """保存距離計算結果到 CSV"""
        if not distance_data:
            print("沒有數據可保存")
            return None
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"outputs/aqi_distance_analysis_{timestamp}.csv"
        
        # 確保 outputs 目錄存在
        os.makedirs('outputs', exist_ok=True)
        
        # 按距離排序
        sorted_data = sorted(distance_data, key=lambda x: x['到台北車站距離_km'])
        
        df = pd.DataFrame(sorted_data)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        
        print(f"距離分析結果已保存到: {filename}")
        print(f"總共分析了 {len(df)} 個測站")
        
        return filename
    
    def generate_summary(self, distance_data):
        """生成距離分析摘要"""
        if not distance_data:
            return None
        
        # 統計分析
        total_stations = len(distance_data)
        distances = [item['到台北車站距離_km'] for item in distance_data]
        
        # 距離統計
        min_distance = min(distances)
        max_distance = max(distances)
        avg_distance = sum(distances) / len(distances)
        
        # 距離分類統計
        categories = {}
        for item in distance_data:
            category = item['距離分類']
            categories[category] = categories.get(category, 0) + 1
        
        # 最近和最遠的測站
        nearest_station = min(distance_data, key=lambda x: x['到台北車站距離_km'])
        farthest_station = max(distance_data, key=lambda x: x['到台北車站距離_km'])
        
        print("\n" + "="*60)
        print("           AQI 測站距離台北車站分析摘要")
        print("="*60)
        print(f"分析時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"總測站數: {total_stations}")
        print()
        print("距離統計:")
        print(f"  最近距離: {min_distance:.2f} km ({nearest_station['測站名稱']})")
        print(f"  最遠距離: {max_distance:.2f} km ({farthest_station['測站名稱']})")
        print(f"  平均距離: {avg_distance:.2f} km")
        print()
        print("距離分類:")
        for category, count in sorted(categories.items()):
            percentage = (count / total_stations) * 100
            print(f"  {category}: {count} 個測站 ({percentage:.1f}%)")
        print()
        print("前5名最近的測站:")
        for i, station in enumerate(sorted(distance_data, key=lambda x: x['到台北車站距離_km'])[:5]):
            print(f"  {i+1}. {station['測站名稱']} - {station['到台北車站距離_km']:.2f} km (AQI: {station['AQI']})")
        print("="*60)

def main():
    """主函數"""
    print("="*60)
    print("           AQI 測站空間距離分析工具")
    print("="*60)
    
    try:
        # 初始化計算器
        calculator = SpatialDistanceCalculator()
        
        # 獲取 AQI 數據
        aqi_data = calculator.fetch_aqi_data()
        
        if aqi_data:
            # 計算距離
            distance_data = calculator.calculate_distances(aqi_data)
            
            if distance_data:
                # 保存結果
                csv_file = calculator.save_to_csv(distance_data)
                
                # 生成摘要
                calculator.generate_summary(distance_data)
                
                print(f"\n分析完成！結果已保存至: {csv_file}")
                
            else:
                print("距離計算失敗")
        else:
            print("無法獲取 AQI 數據")
            
    except Exception as e:
        print(f"程式執行錯誤: {e}")

if __name__ == "__main__":
    main()
