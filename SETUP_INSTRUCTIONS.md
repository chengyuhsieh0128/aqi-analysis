# EPA AQI Visualizer - Python 3 Setup Instructions

## Current Status
✅ API Keys configured in `.env` file  
✅ Scripts created and ready  
❌ Python 3 needs to be installed (currently have Python 2.7)

## Quick Setup Steps

### 1. Install Python 3
- Download from: https://python.org/downloads/
- **Important**: Check "Add Python to PATH" during installation
- Verify installation: Open Command Prompt and run `python --version`

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the AQI Visualizer
```bash
python scripts/epa_aqi_visualizer.py
```

## Expected Output
The program will:
- Fetch real-time AQI data from EPA API
- Create interactive map with color-coded stations
- Save HTML map to `outputs/` folder
- Save CSV data to `outputs/` folder
- Display summary statistics

## Troubleshooting
If you encounter issues:
1. Ensure Python 3 is in PATH
2. Verify EPA_API_KEY is correctly set in `.env`
3. Check internet connection for API access

## Files Ready to Use
- `scripts/epa_aqi_visualizer.py` - Main visualization script
- `scripts/cwa_weather_fetcher.py` - Weather data fetcher
- `.env` - Your API keys (already configured)
- `requirements.txt` - Python dependencies
