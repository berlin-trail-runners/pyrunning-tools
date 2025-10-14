# Pace Calculation & Data Export Reference

## How Pace is Calculated

The pace used in all analyses is calculated as:

```
Average Pace (seconds/km) = Total Duration (seconds) ÷ Total Distance (km)
```

### Data Source
- **Duration**: Total activity duration from Garmin Connect (`duration` field)
- **Distance**: Total distance from Garmin Connect (`distance` field in meters, converted to km)
- **Source**: Raw activity data from Garmin Connect API

### Example Calculation
```
Activity: "Morning Run"
Duration: 1800 seconds (30 minutes)
Distance: 5.0 km
Pace = 1800s ÷ 5.0km = 360 seconds/km = 6:00 min/km
```

## CSV Export Details

### Main Export: `detailed_run_data_YYYY-MM-DD.csv`

**Always created** with comprehensive run information:

| Column | Description | Example |
|--------|-------------|---------|
| `activity_id` | Garmin Connect activity ID | `"12345678"` |
| `activity_name` | Name of the run | `"Morning Run"` |
| `date` | Date of the run | `"2024-10-14"` |
| `start_time` | Full start timestamp | `"2024-10-14 07:30:00"` |
| `day_of_week` | Day name | `"Monday"` |
| `distance_km` | Distance in kilometers | `5.23` |
| `duration_seconds` | Total duration in seconds | `1887` |
| `duration_display` | Human-readable duration | `"0:31:27"` |
| `average_pace_seconds_per_km` | Raw pace value used in analysis | `360.8` |
| `pace_per_km_display` | Human-readable pace | `"06:01"` |
| `pace_calculation` | Shows exact calculation | `"1887s ÷ 5.23km = 360.8s/km"` |
| `total_ascent_m` | Total elevation gain | `156.2` |
| `total_descent_m` | Total elevation loss | `148.7` |
| `elevation_coefficient` | (ascent + descent) / distance | `58.3` |
| `elevation_coefficient_calculation` | Shows exact calculation | `"(156.2m + 148.7m) ÷ 5.23km = 58.3m/km"` |
| `activity_type` | Garmin activity type | `"running"` |
| `is_trail_run` | Detected as trail run | `true` |
| `is_road_run` | Detected as road run | `false` |
| `distance_category` | Short/medium/long/ultra | `"medium"` |
| `average_heart_rate` | Average HR if available | `145` |
| `max_heart_rate` | Maximum HR if available | `162` |
| `calories` | Calories burned | `387` |
| `speed_kmh` | Average speed | `9.96` |
| `pace_per_mile_display` | Pace converted to per-mile | `"09:41"` |
| `outlier_status` | Analysis inclusion status | `"Included in analysis"` |

### Outlier Export: `removed_outliers_YYYY-MM-DD.csv`

**Created when `--remove-outliers` is used:**

| Column | Description | Example |
|--------|-------------|---------|
| `activity_name` | Name of removed run | `"Recovery Jog"` |
| `date` | Date of the run | `"2024-09-15"` |
| `pace_display` | Pace that triggered removal | `"08:45"` |
| `distance_km` | Distance of the run | `3.2` |
| `reason` | Why it was removed | `"Pace >07:30 (>95.0th percentile)"` |
| `threshold_pace` | Cutoff pace used | `"07:30"` |
| `percentile_threshold` | Percentile threshold | `95.0` |

## Outlier Removal Details

### How Outliers are Identified
1. **Calculate percentile** of all pace values
2. **Set threshold** at specified percentile (default: 95th)
3. **Remove activities** with pace slower than threshold
4. **Report details** of what was removed

### Example with 20 runs:
- Paces range from 5:30 to 9:00 min/km
- 95th percentile = 8:15 min/km
- Runs slower than 8:15 are removed (typically 1 run)
- Analysis uses remaining 19 runs

### Usage Recommendations
- **Default (95th percentile)**: Remove obvious outliers (injuries, recovery runs)
- **90th percentile**: More aggressive filtering for cleaner analysis
- **98th percentile**: Conservative filtering, only removes extreme outliers

## Data Transparency

All calculations are fully transparent:
- **Pace calculation** shown in CSV with exact formula
- **Elevation coefficient calculation** shown with exact formula  
- **Outlier removal** lists exactly which runs were excluded and why
- **Original data** always preserved (outliers listed separately, not deleted)

This ensures you can verify any analysis results and understand exactly how your data was processed.