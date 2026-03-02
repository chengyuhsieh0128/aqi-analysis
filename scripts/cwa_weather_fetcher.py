#!/usr/bin/env python3
"""
Central Weather Administration (CWA) Weather Station Data Fetcher
Fetches real-time temperature data from automatic weather stations across Taiwan
API: 0-A0003-001 (自動氣象站-氣象觀測資料)
"""

import os
import requests
import json
from datetime import datetime
import pandas as pd
from dotenv import load_dotenv
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Load environment variables
load_dotenv()

class CWAWeatherFetcher:
    def __init__(self):
        self.api_key = os.getenv('CWA_API_KEY')
        self.base_url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore"
        self.dataset_id = "O-A0003-001"  # 自動氣象站-氣象觀測資料
        
        if not self.api_key:
            raise ValueError("CWA_API_KEY not found in environment variables")
    
    def fetch_weather_data(self):
        """Fetch real-time weather station data from CWA API"""
        url = f"{self.base_url}/{self.dataset_id}"
        params = {
            'Authorization': self.api_key,
            'format': 'JSON'
        }
        
        try:
            print(f"Fetching weather data from CWA API...")
            # Disable SSL verification for compatibility
            response = requests.get(url, params=params, verify=False)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('success') != 'true':
                raise Exception(f"API returned error: {data.get('message', 'Unknown error')}")
            
            print(f"Successfully fetched data at {datetime.now()}")
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON response: {e}")
            return None
    
    def parse_weather_data(self, raw_data):
        """Parse raw CWA API data into structured format"""
        if not raw_data:
            return None
        
        weather_records = []
        stations = raw_data.get('records', {}).get('Station', [])
        
        for station in stations:
            try:
                # Extract station information
                station_id = station.get('StationId')
                station_name = station.get('StationName')
                observation_time = station.get('ObsTime', {}).get('DateTime', '')
                county = station.get('County', '')
                
                # Extract coordinates from GeoInfo
                geo_info = station.get('GeoInfo', {})
                coordinates = geo_info.get('Coordinates', [])
                
                # Use WGS84 coordinates (usually the second in the list)
                latitude = longitude = None
                if isinstance(coordinates, list):
                    for coord in coordinates:
                        if coord.get('CoordinateName') == 'WGS84':
                            latitude = float(coord.get('StationLatitude', 0))
                            longitude = float(coord.get('StationLongitude', 0))
                            break
                    
                    # If WGS84 not found, use first available
                    if latitude is None and coordinates:
                        first_coord = coordinates[0]
                        latitude = float(first_coord.get('StationLatitude', 0))
                        longitude = float(first_coord.get('StationLongitude', 0))
                
                # Extract weather elements
                weather_elements = station.get('WeatherElement', {})
                
                # Find temperature data
                temp_value = weather_elements.get('AirTemperature', '')
                
                if latitude and longitude and temp_value:
                    record = {
                        'station_id': station_id,
                        'station_name': station_name,
                        'latitude': latitude,
                        'longitude': longitude,
                        'temperature': float(temp_value) if temp_value else None,
                        'temperature_unit': 'C',
                        'observation_time': observation_time,
                        'county': county,
                        'dataset_description': '自動氣象站-氣象觀測資料'
                    }
                    
                    weather_records.append(record)
                    
            except (KeyError, ValueError, IndexError) as e:
                print(f"Error parsing station {station.get('StationName', 'Unknown')}: {e}")
                continue
        
        return weather_records
    
    def save_to_csv(self, weather_data, filename=None):
        """Save weather data to CSV file"""
        if not weather_data:
            print("No data to save")
            return
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"outputs/cwa_weather_data_{timestamp}.csv"
        
        # Ensure outputs directory exists
        os.makedirs('outputs', exist_ok=True)
        
        df = pd.DataFrame(weather_data)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"Weather data saved to: {filename}")
        print(f"Total records: {len(df)}")
        
        return filename
    
    def get_summary_stats(self, weather_data):
        """Get summary statistics of temperature data"""
        if not weather_data:
            return None
        
        temperatures = [record['temperature'] for record in weather_data if record['temperature'] is not None]
        
        if not temperatures:
            return None
        
        stats = {
            'total_stations': len(weather_data),
            'stations_with_temp': len(temperatures),
            'max_temp': max(temperatures),
            'min_temp': min(temperatures),
            'avg_temp': sum(temperatures) / len(temperatures),
            'data_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        return stats

def main():
    """Main function to fetch and process CWA weather data"""
    print("=== CWA Weather Station Data Fetcher ===")
    
    try:
        # Initialize fetcher
        fetcher = CWAWeatherFetcher()
        
        # Fetch data
        raw_data = fetcher.fetch_weather_data()
        
        if raw_data:
            # Parse data
            weather_data = fetcher.parse_weather_data(raw_data)
            
            if weather_data:
                # Save to CSV
                csv_file = fetcher.save_to_csv(weather_data)
                
                # Show summary
                stats = fetcher.get_summary_stats(weather_data)
                if stats:
                    print("\n=== Summary Statistics ===")
                    print(f"Total stations: {stats['total_stations']}")
                    print(f"Stations with temperature data: {stats['stations_with_temp']}")
                    print(f"Max temperature: {stats['max_temp']:.1f}°C")
                    print(f"Min temperature: {stats['min_temp']:.1f}°C")
                    print(f"Average temperature: {stats['avg_temp']:.1f}°C")
                    print(f"Data fetched at: {stats['data_time']}")
                
                # Show first few records
                print("\n=== Sample Data ===")
                for i, record in enumerate(weather_data[:3]):
                    print(f"{i+1}. {record['station_name']} ({record['station_id']}): "
                          f"{record['temperature']}°{record['temperature_unit']} "
                          f"at {record['observation_time']}")
            else:
                print("No valid weather data parsed")
        else:
            print("Failed to fetch weather data")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
