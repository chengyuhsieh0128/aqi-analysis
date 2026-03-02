#!/bin/bash
# EPA AQI Visualizer Setup Script
echo "=== EPA AQI Visualizer Setup ==="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please edit .env file and add your EPA_API_KEY"
    echo "You can get API key from: https://data.epa.gov.tw/"
fi

echo "Setup complete!"
echo "To run the AQI visualizer:"
echo "1. Add your EPA_API_KEY to .env file"
echo "2. Run: python scripts/epa_aqi_visualizer.py"
