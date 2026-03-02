# Spatial Analysis Project

A professional spatial analysis project with organized directory structure for data processing, analysis, and visualization.

## Project Structure

```
spatial-analysis/
├── data/                  # Data storage
│   ├── raw/              # Original, unprocessed data
│   ├── processed/        # Cleaned and processed data
│   └── external/         # Data from external sources
├── outputs/               # Analysis results and outputs
│   ├── figures/          # Charts, maps, and visualizations
│   ├── reports/          # Analysis reports and summaries
│   └── exports/          # Exported datasets
├── scripts/               # Analysis and processing scripts
│   ├── data_processing/  # Data cleaning and preparation
│   ├── analysis/         # Spatial analysis functions
│   ├── visualization/    # Plotting and mapping scripts
│   └── utils/            # Utility functions
├── .env                   # Environment variables (API keys, etc.)
├── .gitignore            # Git ignore rules
└── README.md             # Project documentation
```

## Setup

1. Clone this repository
2. Copy `.env.example` to `.env` and fill in your API keys
3. Install required dependencies (create `requirements.txt` as needed)
4. Run analysis scripts from the `scripts/` directory

## Data Management

- **Raw data**: Store original datasets in `data/raw/`
- **Processed data**: Store cleaned datasets in `data/processed/`
- **External data**: Store third-party data in `data/external/`

## Output Organization

- **Figures**: Maps, charts, and visualizations in `outputs/figures/`
- **Reports**: Analysis summaries and documentation in `outputs/reports/`
- **Exports**: Processed datasets for sharing in `outputs/exports/`

## Environment Variables

The `.env` file contains sensitive configuration:
- API keys for mapping services (ArcGIS, Mapbox, Google Maps)
- Database connection strings
- Other project-specific settings

**Important**: Never commit `.env` to version control. It's already excluded in `.gitignore`.

## Git Workflow

This project is configured to ignore:
- Environment variables and secrets
- Large data files
- Output files and temporary data
- IDE and OS specific files

Focus on committing code, documentation, and configuration files while keeping sensitive data and large datasets out of version control.
