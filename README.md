# Berlin Trail Runners - Pace Strategy & Garmin Analysis Tools

A comprehensive Python package for running performance analysis, featuring:
- **Pace Strategy Calculation** for race planning and ultra-marathon preparation
- **Garmin Data Analysis** with advanced visualizations of pace vs elevation performance
- **GPX File Analysis** for route planning and elevation profiling

## Features

### Pace Strategy & Race Planning
- **Pace Strategy Calculation**: Supports neutral, positive split, and negative split pacing
- **Multi-Goal Segment Planning**: Set different time goals and strategies for different segments
- **GPX File Analysis**: Automatically calculates distances and elevation from GPX files
- **Aid Station Planning**: Calculate arrival times and rest periods at aid stations
- **Flexible Pacing**: Sigmoid-based pace curves for realistic running dynamics
- **Race Planning**: Complete race schedule with segment-by-segment breakdowns
- **Auto-Finish Goals**: Automatically create finish goals with target times

### Garmin Data Analysis ✨ NEW
- **Pace vs Elevation Analysis**: Visualize how terrain affects your running performance
- **Activity Filtering**: Filter by date range, run type (trail/road), and distance
- **Performance Trends**: Track improvements and patterns over time
- **Interactive Visualizations**: High-quality charts with multiple themes
- **Comprehensive Reports**: Detailed analysis with statistics and insights
- **Secure Authentication**: Safe credential handling with environment variable support
- **Data Export**: Export charts (PNG) and data (CSV) for further analysis

## Installation

### From GitHub (Recommended for end users)

```bash
pip install git+https://github.com/yourusername/berlin-trail-runners.git
```

### Local Development

```bash
git clone https://github.com/yourusername/berlin-trail-runners.git
cd berlin-trail-runners
pip install -e .
```

## Quick Start

### Garmin Data Analysis

```bash
# Basic analysis of last 30 days
python run_garmin_analysis.py

# Trail runs only, last 60 days with dark theme
python run_garmin_analysis.py --days 60 --type trail --theme dark

# Runs over 10km with data export
python run_garmin_analysis.py --min-distance 10 --export-data

# Interactive analysis with dashboard
python run_garmin_analysis.py --interactive --create-dashboard

# Remove pace outliers (slowest 5%)
python run_garmin_analysis.py --remove-outliers

# Custom outlier threshold (remove slowest 10%)
python run_garmin_analysis.py --remove-outliers --outlier-percentile 90
```

**Authentication Options:**
```bash
# Option 1: Environment variables (recommended)
export GARMIN_EMAIL="your@email.com"
export GARMIN_PASSWORD="yourpassword"

# Option 2: Command line (less secure)
python run_garmin_analysis.py --email your@email.com --password yourpassword

# Option 3: Interactive prompt (safest)
python run_garmin_analysis.py  # Will prompt for credentials
```

### Pace Strategy Planning

```python
from berlin_trail_runners import PaceStrategy, AidStation, SegmentGoal, MultiGoalPaceStrategy

# Initialize calculator
pace_calc = PaceStrategy()

# Define aid stations
aid_stations = [
    AidStation(distance_km=10.0, name="Village Aid", time_minutes=5.0),
    AidStation(distance_km=25.0, name="Forest Station", time_minutes=8.0),
    AidStation(distance_km=42.0, name="Mountain Top", time_minutes=10.0),
]

# Calculate race plan
plan = pace_calc.calculate_race_plan(
    gpx_file_path="your_route.gpx",
    aid_stations=aid_stations,
    strategy=-0.5,  # Moderate negative split
    target_pace_per_km="06:30",
    start_time="06:00:00"
)

# Print results
print(f"Estimated finish: {plan['summary']['estimated_finish_time']}")
for segment in plan['race_plan']:
    print(f"{segment['start_km']:.1f}-{segment['end_km']:.1f}km: "
          f"{segment['pace_per_km']} pace")
```

## Multi-Goal Segment Planning

For complex races with multiple time constraints:

**Note:** All time parameters use **duration from start** format (HH:MM:SS), not clock times. For example:
- `target_duration="12:00:00"` = reach waypoint within 12 hours from start
- `target_finish_duration="20:00:00"` = finish within 20 hours from start
- If you start at 6:00 AM, a 12-hour goal means arriving by 6:00 PM

```python
from berlin_trail_runners import MultiGoalPaceStrategy, SegmentGoal, AidStation

# Initialize multi-goal calculator
pace_calc = MultiGoalPaceStrategy()

# Define aid stations
aid_stations = [
    AidStation(distance_km=25.0, name="Checkpoint", time_minutes=8.0),
]

# Option 1: Multiple explicit goals
segment_goals = [
    SegmentGoal(waypoint_km=25.0, target_duration="12:00:00", strategy=-0.3),
    SegmentGoal(waypoint_km=50.0, target_duration="20:00:00", strategy=-0.5)
]

plan = pace_calc.calculate_race_plan_with_goals(
    gpx_file_path="your_route.gpx",
    aid_stations=aid_stations,
    segment_goals=segment_goals,
    start_time="06:00:00"
)

# Option 2: Single intermediate goal + auto finish
segment_goals = [
    SegmentGoal(waypoint_km=25.0, target_duration="12:00:00", strategy=-0.3)
]

plan = pace_calc.calculate_race_plan_with_goals(
    gpx_file_path="your_route.gpx",
    aid_stations=aid_stations,
    segment_goals=segment_goals,
    start_time="06:00:00",
    target_finish_duration="20:00:00"  # Auto-creates finish goal
)
```

## Pace Strategy Values

- **-1.0**: Strong negative split (slow start, fast finish)
- **-0.5**: Moderate negative split  
- **0.0**: Neutral pace (even throughout)
- **0.5**: Moderate positive split
- **1.0**: Strong positive split (fast start, slow finish)

## Parameters

### Required
- `gpx_file_path`: Path to your GPX route file
- `aid_stations`: List of AidStation objects

### Optional
- `strategy`: Pace strategy from -1.0 to 1.0 (default: 0.0)
- `target_pace_per_km`: Target pace as "MM:SS" (default: "06:00") 
- `target_duration`: Alternative to pace, specify total time as "HH:MM:SS"
- `start_time`: Race start time as "HH:MM:SS" (default: "00:00:00")
- `default_aid_time_minutes`: Default time at aid stations (default: 3.0)

## Garmin Analysis Output

The tool automatically creates organized output directories:

```
output/
├── charts/                          # Visualizations (PNG files)
│   ├── pace_elevation_analysis_all_runs_30_days_2024-10-14.png
│   └── running_dashboard_2024-10-14.png (if --create-dashboard)
├── data/                           # Exported data (CSV files)
│   ├── detailed_run_data_2024-10-14.csv (🆕 always created automatically)
│   ├── removed_outliers_2024-10-14.csv (if --remove-outliers)
│   └── run_data_export_2024-10-14.csv (if --export-data)
└── reports/                        # Analysis summaries
    └── performance_summary_2024-10-14.txt
```

### Chart Themes
- `professional` (default): Clean, presentation-ready charts
- `dark`: Dark theme optimized for screen viewing
- `minimal`: Clean, minimal design
- `high_contrast`: High contrast for accessibility

### Outlier Removal

Remove unusually slow runs that might skew your analysis:

- **Default**: `--remove-outliers` removes the slowest 5% of runs (95th percentile and above)
- **Custom threshold**: `--outlier-percentile 90` removes the slowest 10%
- **Detailed reporting**: Shows which runs were removed and why
- **Transparent**: Complete list of removed activities in the report

**Example**: If you have 100 runs and use `--remove-outliers`, the 5 slowest runs will be excluded from pace vs elevation analysis while still being listed in the detailed report.

### CSV Data Exports

The tool automatically creates detailed CSV files with comprehensive run information:

#### `detailed_run_data_YYYY-MM-DD.csv` (Always Created)
Complete dataset with all runs included in analysis:
- **Basic Info**: Date, activity name, start time, day of week
- **Performance**: Distance, duration, pace (seconds/km), speed (km/h)
- **Pace Calculation**: `duration_seconds ÷ distance_km = pace_seconds_per_km` 
- **Elevation**: Total ascent, descent, elevation coefficient
- **Classification**: Activity type, trail/road detection, distance category
- **Health**: Heart rate data, calories burned
- **Analysis**: Outlier status, inclusion flags

#### `removed_outliers_YYYY-MM-DD.csv` (If `--remove-outliers` used)
Details of runs removed as outliers:
- Activity name, date, pace, distance
- Removal reason and threshold used
- Complete transparency of filtering decisions

#### Key Pace Information
- **`average_pace_seconds_per_km`**: Raw pace value used in analysis
- **`pace_per_km_display`**: Human-readable format (e.g., "06:30")
- **`pace_calculation`**: Shows exact calculation for verification
- **`pace_per_mile_display`**: Converted to miles for convenience

**Pace Source**: Calculated as total duration divided by total distance from Garmin Connect data.

### Command Line Options
```
--days N              Number of days back to analyze (default: 30)
--type TYPE           Activity type: all, trail, road, running
--min-distance N      Minimum distance in km
--max-distance N      Maximum distance in km
--theme THEME         Chart theme (professional, dark, minimal, high_contrast)
--interactive         Enable interactive plot features
--export-data         Export additional legacy CSV format
--create-dashboard    Create comprehensive dashboard view
--remove-outliers     Remove pace outliers from analysis
--outlier-percentile  Percentile threshold for outlier removal (default: 95.0)
--output-dir DIR      Custom output directory (default: output)
```

## Dependencies

### Core Dependencies
- gpxpy: GPX file parsing
- geopy: Distance calculations  
- python-dateutil: Time handling

### Garmin Analysis Dependencies
- garminconnect: Garmin Connect API access
- matplotlib: Chart generation
- pandas: Data manipulation and analysis
- numpy: Numerical computations
- python-dotenv: Environment variable management
- click: Command-line interface

## Example Output

```
Segment 1: 0.0-10.0km
  Pace: 06:15 min/km
  Running Time: 1:02:30
  Arrival: 07:02:30
  Aid Station: Village Aid (5 min)
  Departure: 07:07:30
```

## Privacy & Security

### Data Privacy
- **Local Processing**: All analysis happens locally on your machine
- **No External Transmission**: Your running data never leaves your computer except to authenticate with Garmin Connect
- **Output Control**: The `output/` directory is added to `.gitignore` to prevent accidental sharing of personal data
- **Open Source**: Full transparency - review the code to understand exactly what it does

### Credential Security
- **Environment Variables**: Recommended method for storing credentials
- **No Credential Storage**: The tool never stores your credentials permanently
- **Interactive Prompts**: Safest option - credentials are never written to command history
- **No Hardcoding**: Never put credentials directly in code

### Best Practices
```bash
# Create a .env file (never commit this to git)
echo "GARMIN_EMAIL=your@email.com" > .env
echo "GARMIN_PASSWORD=yourpassword" >> .env

# Load environment variables
source .env

# Run analysis
python run_garmin_analysis.py
```

## Troubleshooting

### Common Issues

**Authentication Failed**
- Verify your Garmin Connect credentials
- Check if 2FA is enabled (may require app-specific password)
- Ensure stable internet connection

**No Activities Found**
- Check your date range (--days parameter)
- Verify activity type filter matches your activities
- Ensure you have running activities in Garmin Connect

**Import Errors**
- Install all dependencies: `pip install -r requirements.txt`
- For development: `pip install -e .`

**Output Permission Errors**
- Check write permissions for output directory
- Try custom output directory: `--output-dir /path/to/writable/dir`

## License

MIT License - see LICENSE file for details.