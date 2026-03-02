#!/usr/bin/env python3
"""
Environmental Protection Agency AQI Data Visualizer
Fetches real-time AQI data from EPA API and visualizes on interactive map
API: aqx_p_432 (空氣品質測站即時觀測資料)
"""

import os
import requests
import json
from datetime import datetime
import pandas as pd
import folium
from folium.plugins import HeatMap
import branca
from dotenv import load_dotenv
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Load environment variables
load_dotenv()

class EPAAQIVisualizer:
    def __init__(self):
        self.api_key = os.getenv('EPA_API_KEY')
        self.base_url = "https://data.moenv.gov.tw/api/v2"
        self.dataset_id = "AQX_P_432"  # 空氣品質指標(AQI)
        
        if not self.api_key:
            raise ValueError("EPA_API_KEY not found in environment variables")
        
        # AQI color mapping - 簡化為三級顏色
        self.aqi_colors = {
            'good': '#00E400',      # 0-50 綠色
            'moderate': '#FFFF00',   # 51-100 黃色  
            'unhealthy': '#FF0000'   # 101+ 紅色
        }
    
    def get_aqi_color(self, aqi_value):
        """Get color based on AQI value"""
        if aqi_value <= 50:
            return self.aqi_colors['good']
        elif aqi_value <= 100:
            return self.aqi_colors['moderate']
        else:
            return self.aqi_colors['unhealthy']
    
    def get_aqi_level(self, aqi_value):
        """Get AQI level description"""
        if aqi_value <= 50:
            return '良好'
        elif aqi_value <= 100:
            return '普通'
        else:
            return '不健康'
    
    def fetch_aqi_data(self):
        """Fetch real-time AQI data from EPA API"""
        url = f"{self.base_url}/{self.dataset_id}"
        params = {
            'api_key': self.api_key,
            'format': 'json',
            'limit': 1000,
            'sort': 'ImportDate desc'
        }
        
        try:
            print(f"Fetching AQI data from EPA API...")
            # Disable SSL verification for compatibility
            response = requests.get(url, params=params, verify=False)
            response.raise_for_status()
            
            data = response.json()
            
            # EPA API doesn't have a 'success' field, check if we have records
            if isinstance(data, list) and len(data) > 0:
                print(f"Successfully fetched AQI data at {datetime.now()}")
                return {'records': data}
            else:
                raise Exception("No data returned from API")
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON response: {e}")
            return None
    
    def parse_aqi_data(self, raw_data):
        """Parse raw EPA API data into structured format"""
        if not raw_data:
            return None
        
        aqi_records = []
        records = raw_data.get('records', [])
        
        for record in records:
            try:
                # Extract station information
                site_id = record.get('siteid')
                site_name = record.get('sitename')
                county = record.get('county')
                latitude = float(record.get('latitude', 0)) if record.get('latitude') else None
                longitude = float(record.get('longitude', 0)) if record.get('longitude') else None
                
                # Parse AQI value
                aqi_str = record.get('aqi', '')
                aqi_value = int(aqi_str) if aqi_str and aqi_str.isdigit() else None
                
                if latitude and longitude and aqi_value is not None:
                    aqi_record = {
                        'site_id': site_id,
                        'site_name': site_name,
                        'county': county,
                        'latitude': latitude,
                        'longitude': longitude,
                        'aqi': aqi_value,
                        'aqi_level': self.get_aqi_level(aqi_value),
                        'aqi_color': self.get_aqi_color(aqi_value),
                        'pm25': record.get('pm2.5'),
                        'pm10': record.get('pm10'),
                        'o3': record.get('o3'),
                        'no2': record.get('no2'),
                        'so2': record.get('so2'),
                        'co': record.get('co'),
                        'wind_speed': record.get('wind_speed'),
                        'wind_direction': record.get('wind_direc'),
                        'publish_time': record.get('publishtime'),
                        'status': record.get('status')
                    }
                    
                    aqi_records.append(aqi_record)
                    
            except (ValueError, KeyError) as e:
                print(f"Error parsing station {record.get('sitename', 'Unknown')}: {e}")
                continue
        
        return aqi_records
    
    def create_aqi_map(self, aqi_data, save_html=True, save_csv=True):
        """Create interactive Folium map with AQI stations"""
        if not aqi_data:
            print("No AQI data to visualize")
            return None
        
        # Calculate center of Taiwan
        lats = [record['latitude'] for record in aqi_data]
        lons = [record['longitude'] for record in aqi_data]
        center_lat = sum(lats) / len(lats)
        center_lon = sum(lons) / len(lons)
        
        # Create base map
        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=8,
            tiles='OpenStreetMap'
        )
        
        # Add AQI legend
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
        
        # Add markers for each station
        for record in aqi_data:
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
        
        # Add heatmap layer
        heat_data = [[record['latitude'], record['longitude'], record['aqi']] 
                    for record in aqi_data if record['aqi'] is not None]
        
        if heat_data:
            HeatMap(
                heat_data,
                min_opacity=0.4,
                radius=25,
                blur=15,
                gradient={0.3: '#00E400', 0.6: '#FFFF00', 1.0: '#FF0000'}  # 三級顏色梯度
            ).add_to(m)
        
        # Save map
        if save_html:
            os.makedirs('outputs', exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            map_file = f"outputs/aqi_map_{timestamp}.html"
            m.save(map_file)
            print(f"AQI map saved to: {map_file}")
        
        return m, map_file if save_html else (m, None)
    
    def save_to_csv(self, aqi_data, filename=None):
        """Save AQI data to CSV file"""
        if not aqi_data:
            print("No data to save")
            return None
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"outputs/epa_aqi_data_{timestamp}.csv"
        
        os.makedirs('outputs', exist_ok=True)
        
        df = pd.DataFrame(aqi_data)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"AQI data saved to: {filename}")
        print(f"Total stations: {len(df)}")
        
        return filename
    
    def get_summary_stats(self, aqi_data):
        """Get summary statistics of AQI data"""
        if not aqi_data:
            return None
        
        aqi_values = [record['aqi'] for record in aqi_data if record['aqi'] is not None]
        
        if not aqi_values:
            return None
        
        # Count stations by AQI level
        level_counts = {}
        for record in aqi_data:
            level = record['aqi_level']
            level_counts[level] = level_counts.get(level, 0) + 1
        
        stats = {
            'total_stations': len(aqi_data),
            'stations_with_aqi': len(aqi_values),
            'max_aqi': max(aqi_values),
            'min_aqi': min(aqi_values),
            'avg_aqi': sum(aqi_values) / len(aqi_values),
            'level_distribution': level_counts,
            'data_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        return stats

def main():
    """Main function to fetch and visualize EPA AQI data"""
    print("=== EPA AQI Data Visualizer ===")
    
    try:
        # Initialize visualizer
        visualizer = EPAAQIVisualizer()
        
        # Fetch data
        raw_data = visualizer.fetch_aqi_data()
        
        if raw_data:
            # Parse data
            aqi_data = visualizer.parse_aqi_data(raw_data)
            
            if aqi_data:
                # Save to CSV
                csv_file = visualizer.save_to_csv(aqi_data)
                
                # Create map
                aqi_map, map_file = visualizer.create_aqi_map(aqi_data)
                
                # Show summary
                stats = visualizer.get_summary_stats(aqi_data)
                if stats:
                    print("\n=== AQI Summary Statistics ===")
                    print(f"Total stations: {stats['total_stations']}")
                    print(f"Stations with AQI data: {stats['stations_with_aqi']}")
                    print(f"Max AQI: {stats['max_aqi']}")
                    print(f"Min AQI: {stats['min_aqi']}")
                    print(f"Average AQI: {stats['avg_aqi']:.1f}")
                    print(f"Data fetched at: {stats['data_time']}")
                    
                    print("\n=== AQI Level Distribution ===")
                    for level, count in stats['level_distribution'].items():
                        print(f"{level}: {count} stations")
                
                print(f"\nInteractive map saved to: {map_file}")
                print("Open the HTML file in your browser to view the interactive AQI map!")
                
            else:
                print("No valid AQI data parsed")
        else:
            print("Failed to fetch AQI data")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
