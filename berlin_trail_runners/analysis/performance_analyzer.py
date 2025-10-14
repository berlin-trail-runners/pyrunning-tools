"""Performance analysis engine for comprehensive running data analysis."""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime, timedelta

from ..garmin.models import RunActivity, ActivityFilter
from .metrics import (
    generate_performance_summary,
    calculate_pace_metrics,
    calculate_elevation_metrics,
    categorize_activities_by_type,
    detect_pace_elevation_correlation,
    remove_pace_outliers,
    detect_pace_outliers
)


class PerformanceAnalyzer:
    """Main analysis engine for running performance data."""
    
    def __init__(self, activities: List[RunActivity], remove_outliers: bool = False, outlier_percentile: float = 95.0):
        """
        Initialize analyzer with running activities.
        
        Args:
            activities: List of RunActivity objects to analyze
            remove_outliers: Whether to automatically remove pace outliers
            outlier_percentile: Percentile threshold for outlier removal (default: 95.0)
        """
        self.original_activities = activities
        self.outlier_report = None
        
        # Apply outlier removal if requested
        if remove_outliers and activities:
            self.activities, self.outlier_report = remove_pace_outliers(activities, outlier_percentile)
        else:
            self.activities = activities
            
        self.df = self._create_dataframe()
        
    def _create_dataframe(self) -> pd.DataFrame:
        """Create pandas DataFrame from activities for easier analysis."""
        if not self.activities:
            return pd.DataFrame()
            
        data = []
        for activity in self.activities:
            data.append({
                'activity_id': activity.activity_id,
                'activity_name': activity.activity_name,
                'date': activity.start_time.date(),
                'start_time': activity.start_time,
                'distance_km': activity.distance_km,
                'duration_seconds': activity.duration_seconds,
                'pace_seconds_per_km': activity.average_pace_seconds_per_km,
                'total_ascent_m': activity.total_ascent_m,
                'total_descent_m': activity.total_descent_m,
                'elevation_coefficient': activity.elevation_coefficient or 0.0,
                'activity_type': activity.activity_type,
                'is_trail_run': activity.is_trail_run,
                'is_road_run': activity.is_road_run,
                'distance_category': activity.get_distance_category(),
                'average_heart_rate': activity.average_heart_rate,
                'max_heart_rate': activity.max_heart_rate,
                'calories': activity.calories
            })
            
        return pd.DataFrame(data)
    
    def analyze_pace_elevation_relationship(self) -> Dict[str, Any]:
        """
        Analyze the relationship between pace and elevation coefficient.
        This is the core analysis for the main visualization.
        
        Returns:
            Dictionary containing analysis results for visualization
        """
        if self.df.empty:
            return {'error': 'No data available for analysis'}
            
        # Prepare data for scatter plot
        scatter_data = []
        for _, row in self.df.iterrows():
            scatter_data.append({
                'pace_seconds_per_km': row['pace_seconds_per_km'],
                'elevation_coefficient': row['elevation_coefficient'],
                'distance_km': row['distance_km'],
                'activity_name': row['activity_name'],
                'date': row['date'].isoformat(),
                'is_trail_run': row['is_trail_run'],
                'is_road_run': row['is_road_run'],
                'distance_category': row['distance_category'],
                'pace_display': f"{int(row['pace_seconds_per_km'] // 60):02d}:{int(row['pace_seconds_per_km'] % 60):02d}"
            })
        
        # Calculate correlation
        correlation_stats = detect_pace_elevation_correlation(self.activities)
        
        # Calculate ranges for axis limits
        pace_range = {
            'min': self.df['pace_seconds_per_km'].min(),
            'max': self.df['pace_seconds_per_km'].max(),
            'mean': self.df['pace_seconds_per_km'].mean()
        }
        
        elevation_range = {
            'min': self.df['elevation_coefficient'].min(),
            'max': self.df['elevation_coefficient'].max(),
            'mean': self.df['elevation_coefficient'].mean()
        }
        
        distance_range = {
            'min': self.df['distance_km'].min(),
            'max': self.df['distance_km'].max(),
            'mean': self.df['distance_km'].mean()
        }
        
        return {
            'scatter_data': scatter_data,
            'correlation_stats': correlation_stats,
            'ranges': {
                'pace': pace_range,
                'elevation': elevation_range,
                'distance': distance_range
            },
            'activity_counts': {
                'total': len(self.activities),
                'trail': len([a for a in self.activities if a.is_trail_run]),
                'road': len([a for a in self.activities if a.is_road_run]),
                'mixed': len([a for a in self.activities if not a.is_trail_run and not a.is_road_run])
            }
        }
    
    def generate_comprehensive_analysis(self) -> Dict[str, Any]:
        """
        Generate comprehensive performance analysis including all metrics.
        
        Returns:
            Complete analysis dictionary
        """
        base_summary = generate_performance_summary(self.activities)
        pace_elevation_analysis = self.analyze_pace_elevation_relationship()
        
        # Add additional analysis
        weekly_analysis = self._analyze_weekly_patterns()
        seasonal_analysis = self._analyze_seasonal_patterns()
        personal_records = self._find_personal_records()
        
        return {
            **base_summary,
            'pace_elevation_analysis': pace_elevation_analysis,
            'weekly_patterns': weekly_analysis,
            'seasonal_patterns': seasonal_analysis,
            'personal_records': personal_records
        }
    
    def _analyze_weekly_patterns(self) -> Dict[str, Any]:
        """Analyze patterns by day of the week."""
        if self.df.empty:
            return {}
            
        # Add day of week
        self.df['day_of_week'] = pd.to_datetime(self.df['start_time']).dt.day_name()
        
        weekly_stats = {}
        for day in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']:
            day_data = self.df[self.df['day_of_week'] == day]
            if not day_data.empty:
                weekly_stats[day] = {
                    'count': len(day_data),
                    'avg_distance': day_data['distance_km'].mean(),
                    'avg_pace': day_data['pace_seconds_per_km'].mean(),
                    'avg_elevation_coeff': day_data['elevation_coefficient'].mean()
                }
            else:
                weekly_stats[day] = {
                    'count': 0,
                    'avg_distance': 0,
                    'avg_pace': 0,
                    'avg_elevation_coeff': 0
                }
                
        return weekly_stats
    
    def _analyze_seasonal_patterns(self) -> Dict[str, Any]:
        """Analyze patterns by month/season."""
        if self.df.empty:
            return {}
            
        # Add month
        self.df['month'] = pd.to_datetime(self.df['start_time']).dt.month
        
        monthly_stats = {}
        for month in range(1, 13):
            month_data = self.df[self.df['month'] == month]
            if not month_data.empty:
                monthly_stats[month] = {
                    'count': len(month_data),
                    'avg_distance': month_data['distance_km'].mean(),
                    'avg_pace': month_data['pace_seconds_per_km'].mean(),
                    'total_distance': month_data['distance_km'].sum()
                }
                
        return monthly_stats
    
    def _find_personal_records(self) -> Dict[str, Any]:
        """Find personal records across different categories."""
        if self.df.empty:
            return {}
            
        records = {}
        
        # Distance records
        longest_run = self.df.loc[self.df['distance_km'].idxmax()]
        records['longest_run'] = {
            'distance_km': longest_run['distance_km'],
            'activity_name': longest_run['activity_name'],
            'date': longest_run['date'].isoformat()
        }
        
        # Pace records (fastest = lowest seconds per km)
        fastest_run = self.df.loc[self.df['pace_seconds_per_km'].idxmin()]
        records['fastest_run'] = {
            'pace_seconds_per_km': fastest_run['pace_seconds_per_km'],
            'pace_display': f"{int(fastest_run['pace_seconds_per_km'] // 60):02d}:{int(fastest_run['pace_seconds_per_km'] % 60):02d}",
            'activity_name': fastest_run['activity_name'],
            'date': fastest_run['date'].isoformat(),
            'distance_km': fastest_run['distance_km']
        }
        
        # Elevation records
        highest_elevation_run = self.df.loc[self.df['elevation_coefficient'].idxmax()]
        records['highest_elevation_run'] = {
            'elevation_coefficient': highest_elevation_run['elevation_coefficient'],
            'activity_name': highest_elevation_run['activity_name'],
            'date': highest_elevation_run['date'].isoformat(),
            'total_ascent_m': highest_elevation_run['total_ascent_m']
        }
        
        # Most calories burned
        if 'calories' in self.df.columns and self.df['calories'].notna().any():
            highest_calories = self.df.loc[self.df['calories'].idxmax()]
            records['highest_calories'] = {
                'calories': highest_calories['calories'],
                'activity_name': highest_calories['activity_name'],
                'date': highest_calories['date'].isoformat()
            }
            
        return records
    
    def filter_activities(self, activity_filter: ActivityFilter) -> 'PerformanceAnalyzer':
        """
        Create new analyzer with filtered activities.
        
        Args:
            activity_filter: Filter criteria
            
        Returns:
            New PerformanceAnalyzer instance with filtered data
        """
        filtered_activities = [
            activity for activity in self.activities
            if activity_filter.matches_activity(activity)
        ]
        
        return PerformanceAnalyzer(filtered_activities)
    
    def get_activities_for_visualization(self) -> List[Dict[str, Any]]:
        """
        Get activities formatted specifically for visualization.
        
        Returns:
            List of activity dictionaries optimized for plotting
        """
        if self.df.empty:
            return []
            
        viz_data = []
        for _, row in self.df.iterrows():
            viz_data.append({
                'x': row['pace_seconds_per_km'],  # X-axis: pace
                'y': row['elevation_coefficient'],  # Y-axis: elevation coefficient  
                'size': row['distance_km'],  # Color/size: distance
                'label': row['activity_name'],
                'date': row['date'].isoformat(),
                'pace_display': f"{int(row['pace_seconds_per_km'] // 60):02d}:{int(row['pace_seconds_per_km'] % 60):02d}",
                'distance_display': f"{row['distance_km']:.1f}km",
                'elevation_display': f"{row['elevation_coefficient']:.1f}m/km",
                'activity_type': 'Trail' if row['is_trail_run'] else 'Road' if row['is_road_run'] else 'Mixed',
                'distance_category': row['distance_category']
            })
            
        return viz_data
    
    def export_to_csv(self, filepath: str):
        """
        Export comprehensive analysis data to CSV file with all run details.
        
        Args:
            filepath: Path where to save the CSV file
        """
        if not self.activities:
            return
            
        # Create comprehensive export data
        export_data = []
        for activity in self.activities:
            export_data.append({
                # Basic Information
                'activity_id': activity.activity_id,
                'activity_name': activity.activity_name,
                'date': activity.start_time.strftime('%Y-%m-%d'),
                'start_time': activity.start_time.strftime('%Y-%m-%d %H:%M:%S'),
                'day_of_week': activity.start_time.strftime('%A'),
                
                # Distance and Duration
                'distance_km': round(activity.distance_km, 2),
                'duration_seconds': int(activity.duration_seconds),
                'duration_display': activity.duration_str,
                
                # Pace Information (THIS IS KEY)
                'average_pace_seconds_per_km': round(activity.average_pace_seconds_per_km, 1),
                'pace_per_km_display': activity.pace_per_km_str,
                'pace_calculation': f"{int(activity.duration_seconds)}s ÷ {activity.distance_km:.2f}km = {activity.average_pace_seconds_per_km:.1f}s/km",
                
                # Elevation Data
                'total_ascent_m': round(activity.total_ascent_m, 1),
                'total_descent_m': round(activity.total_descent_m, 1),
                'elevation_coefficient': round(activity.elevation_coefficient or 0, 2),
                'elevation_coefficient_calculation': f"({activity.total_ascent_m:.1f}m + {activity.total_descent_m:.1f}m) ÷ {activity.distance_km:.2f}km = {activity.elevation_coefficient or 0:.2f}m/km",
                
                # Activity Classification
                'activity_type': activity.activity_type,
                'activity_sub_type': activity.activity_sub_type or '',
                'is_trail_run': activity.is_trail_run,
                'is_road_run': activity.is_road_run,
                'distance_category': activity.get_distance_category(),
                
                # Health Metrics
                'average_heart_rate': activity.average_heart_rate or '',
                'max_heart_rate': activity.max_heart_rate or '',
                'calories': activity.calories or '',
                
                # Weather (if available)
                'temperature_celsius': activity.temperature_celsius or '',
                'weather_condition': activity.weather_condition or '',
                
                # Performance Metrics
                'speed_kmh': round(activity.distance_km / (int(activity.duration_seconds) / 3600), 2) if activity.duration_seconds > 0 else 0,
                'pace_per_mile_display': self._convert_pace_to_mile(activity.average_pace_seconds_per_km),
                
                # Analysis Flags
                'included_in_analysis': True,  # All activities in this export were included
                'outlier_status': self._get_outlier_status(activity)
            })
        
        # Create DataFrame and export
        import pandas as pd
        export_df = pd.DataFrame(export_data)
        
        # Sort by date
        export_df = export_df.sort_values('date')
        
        export_df.to_csv(filepath, index=False)
    
    def _convert_pace_to_mile(self, pace_seconds_per_km: float) -> str:
        """Convert pace per km to pace per mile."""
        pace_seconds_per_mile = pace_seconds_per_km * 1.60934  # km to mile conversion
        minutes = int(pace_seconds_per_mile // 60)
        seconds = int(pace_seconds_per_mile % 60)
        return f"{minutes:02d}:{seconds:02d}"
    
    def _get_outlier_status(self, activity) -> str:
        """Determine if activity was considered an outlier."""
        if not self.outlier_report:
            return "Not analyzed"
        
        # Check if this activity was in the original list but not in current list
        original_ids = {a.activity_id for a in self.original_activities}
        current_ids = {a.activity_id for a in self.activities}
        
        if activity.activity_id in original_ids and activity.activity_id not in current_ids:
            return "Removed as outlier"
        else:
            return "Included in analysis"
    
    def export_outliers_to_csv(self, filepath: str):
        """
        Export removed outliers to a separate CSV file.
        
        Args:
            filepath: Path where to save the outliers CSV file
        """
        if not self.outlier_report or not self.outlier_report['removed_activities']:
            # Create empty file with headers if no outliers
            import pandas as pd
            empty_df = pd.DataFrame(columns=['activity_name', 'date', 'pace_display', 'distance_km', 'reason'])
            empty_df.to_csv(filepath, index=False)
            return
        
        # Create DataFrame from removed activities
        import pandas as pd
        outlier_df = pd.DataFrame(self.outlier_report['removed_activities'])
        outlier_df['reason'] = f"Pace >{self.outlier_report['threshold_pace_display']} (>{self.outlier_report['percentile_threshold']:.1f}th percentile)"
        outlier_df['threshold_pace'] = self.outlier_report['threshold_pace_display']
        outlier_df['percentile_threshold'] = self.outlier_report['percentile_threshold']
        
        outlier_df.to_csv(filepath, index=False)
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """Get quick summary statistics."""
        if self.df.empty:
            return {}
            
        summary = {
            'total_runs': len(self.df),
            'total_distance_km': self.df['distance_km'].sum(),
            'total_time_hours': self.df['duration_seconds'].sum() / 3600,
            'avg_pace_per_km': f"{int(self.df['pace_seconds_per_km'].mean() // 60):02d}:{int(self.df['pace_seconds_per_km'].mean() % 60):02d}",
            'avg_distance_km': self.df['distance_km'].mean(),
            'date_range': {
                'start': self.df['date'].min().isoformat(),
                'end': self.df['date'].max().isoformat(),
                'days': (self.df['date'].max() - self.df['date'].min()).days
            }
        }
        
        # Add outlier information if outliers were removed
        if self.outlier_report:
            summary['outlier_removal'] = {
                'removed_count': self.outlier_report['removed_count'],
                'original_count': self.outlier_report['original_count'],
                'threshold_pace_display': self.outlier_report['threshold_pace_display'],
                'percentile_threshold': self.outlier_report['percentile_threshold']
            }
            
        return summary
    
    def apply_outlier_removal(self, percentile_threshold: float = 95.0) -> 'PerformanceAnalyzer':
        """
        Create new analyzer with outliers removed.
        
        Args:
            percentile_threshold: Percentile threshold for outlier removal
            
        Returns:
            New PerformanceAnalyzer instance with outliers removed
        """
        return PerformanceAnalyzer(
            self.original_activities, 
            remove_outliers=True, 
            outlier_percentile=percentile_threshold
        )
    
    def get_outlier_report(self) -> Optional[Dict[str, Any]]:
        """
        Get detailed report of removed outliers.
        
        Returns:
            Outlier report dictionary or None if no outliers were removed
        """
        return self.outlier_report
    
    def detect_current_outliers(self, percentile_threshold: float = 95.0) -> Dict[str, Any]:
        """
        Detect outliers in current dataset without removing them.
        
        Args:
            percentile_threshold: Percentile threshold for outlier detection
            
        Returns:
            Dictionary containing outlier analysis
        """
        return detect_pace_outliers(self.activities, percentile_threshold)