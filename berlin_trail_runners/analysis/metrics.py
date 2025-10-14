"""Performance metrics calculation utilities for running data analysis."""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime, timedelta
import statistics

from ..garmin.models import RunActivity


def calculate_elevation_coefficient(total_ascent_m: float, total_descent_m: float, distance_km: float) -> float:
    """
    Calculate elevation coefficient: (total_ascent + total_descent) / distance_km.
    
    Args:
        total_ascent_m: Total elevation gain in meters
        total_descent_m: Total elevation descent in meters  
        distance_km: Distance in kilometers
        
    Returns:
        Elevation coefficient in meters per kilometer
    """
    if distance_km <= 0:
        return 0.0
    return (total_ascent_m + total_descent_m) / distance_km


def calculate_pace_metrics(activities: List[RunActivity]) -> Dict[str, float]:
    """
    Calculate various pace-related metrics for a collection of activities.
    
    Args:
        activities: List of RunActivity objects
        
    Returns:
        Dictionary containing pace statistics
    """
    if not activities:
        return {}
        
    paces = [activity.average_pace_seconds_per_km for activity in activities]
    
    return {
        'average_pace_seconds_per_km': statistics.mean(paces),
        'median_pace_seconds_per_km': statistics.median(paces),
        'fastest_pace_seconds_per_km': min(paces),
        'slowest_pace_seconds_per_km': max(paces),
        'pace_std_dev': statistics.stdev(paces) if len(paces) > 1 else 0.0,
        'pace_range_seconds': max(paces) - min(paces)
    }


def calculate_distance_metrics(activities: List[RunActivity]) -> Dict[str, float]:
    """
    Calculate distance-related metrics for a collection of activities.
    
    Args:
        activities: List of RunActivity objects
        
    Returns:
        Dictionary containing distance statistics
    """
    if not activities:
        return {}
        
    distances = [activity.distance_km for activity in activities]
    
    return {
        'total_distance_km': sum(distances),
        'average_distance_km': statistics.mean(distances),
        'median_distance_km': statistics.median(distances),
        'longest_run_km': max(distances),
        'shortest_run_km': min(distances),
        'distance_std_dev': statistics.stdev(distances) if len(distances) > 1 else 0.0
    }


def calculate_elevation_metrics(activities: List[RunActivity]) -> Dict[str, float]:
    """
    Calculate elevation-related metrics for a collection of activities.
    
    Args:
        activities: List of RunActivity objects
        
    Returns:
        Dictionary containing elevation statistics
    """
    if not activities:
        return {}
        
    elevation_coefficients = [activity.elevation_coefficient or 0.0 for activity in activities]
    total_ascents = [activity.total_ascent_m for activity in activities]
    total_descents = [activity.total_descent_m for activity in activities]
    
    return {
        'average_elevation_coefficient': statistics.mean(elevation_coefficients),
        'median_elevation_coefficient': statistics.median(elevation_coefficients),
        'max_elevation_coefficient': max(elevation_coefficients),
        'min_elevation_coefficient': min(elevation_coefficients),
        'total_ascent_m': sum(total_ascents),
        'total_descent_m': sum(total_descents),
        'average_ascent_per_run_m': statistics.mean(total_ascents),
        'average_descent_per_run_m': statistics.mean(total_descents)
    }


def categorize_activities_by_type(activities: List[RunActivity]) -> Dict[str, List[RunActivity]]:
    """
    Categorize activities by type (trail, road, mixed).
    
    Args:
        activities: List of RunActivity objects
        
    Returns:
        Dictionary with activity type as key and list of activities as value
    """
    categorized = {
        'trail': [],
        'road': [], 
        'mixed': []
    }
    
    for activity in activities:
        if activity.is_trail_run:
            categorized['trail'].append(activity)
        elif activity.is_road_run:
            categorized['road'].append(activity)
        else:
            categorized['mixed'].append(activity)
            
    return categorized


def categorize_activities_by_distance(activities: List[RunActivity]) -> Dict[str, List[RunActivity]]:
    """
    Categorize activities by distance (short, medium, long, ultra).
    
    Args:
        activities: List of RunActivity objects
        
    Returns:
        Dictionary with distance category as key and list of activities as value
    """
    categorized = {
        'short': [],    # < 5km
        'medium': [],   # 5-15km
        'long': [],     # 15-25km
        'ultra': []     # > 25km
    }
    
    for activity in activities:
        category = activity.get_distance_category()
        categorized[category].append(activity)
        
    return categorized


def detect_pace_elevation_correlation(activities: List[RunActivity]) -> Dict[str, float]:
    """
    Calculate correlation between pace and elevation coefficient.
    
    Args:
        activities: List of RunActivity objects
        
    Returns:
        Dictionary containing correlation statistics
    """
    if len(activities) < 2:
        return {'correlation': 0.0, 'p_value': 1.0, 'sample_size': len(activities)}
    
    paces = [activity.average_pace_seconds_per_km for activity in activities]
    elevation_coeffs = [activity.elevation_coefficient or 0.0 for activity in activities]
    
    # Calculate Pearson correlation
    try:
        correlation = np.corrcoef(paces, elevation_coeffs)[0, 1]
        if np.isnan(correlation):
            correlation = 0.0
    except:
        correlation = 0.0
    
    return {
        'correlation': correlation,
        'sample_size': len(activities),
        'strength': _interpret_correlation_strength(correlation)
    }


def _interpret_correlation_strength(correlation: float) -> str:
    """Interpret correlation coefficient strength."""
    abs_corr = abs(correlation)
    if abs_corr < 0.1:
        return 'negligible'
    elif abs_corr < 0.3:
        return 'weak'
    elif abs_corr < 0.5:
        return 'moderate'
    elif abs_corr < 0.7:
        return 'strong'
    else:
        return 'very_strong'


def calculate_performance_trends(activities: List[RunActivity], days_window: int = 7) -> Dict[str, Any]:
    """
    Calculate performance trends over time using moving averages.
    
    Args:
        activities: List of RunActivity objects (should be sorted by date)
        days_window: Number of days for moving average calculation
        
    Returns:
        Dictionary containing trend analysis
    """
    if len(activities) < 2:
        return {'trend': 'insufficient_data', 'activities_count': len(activities)}
    
    # Sort activities by date
    sorted_activities = sorted(activities, key=lambda x: x.start_time)
    
    # Create DataFrame for easier analysis
    df = pd.DataFrame([
        {
            'date': activity.start_time.date(),
            'pace': activity.average_pace_seconds_per_km,
            'distance': activity.distance_km,
            'elevation_coeff': activity.elevation_coefficient or 0.0
        }
        for activity in sorted_activities
    ])
    
    # Calculate moving averages
    df['pace_ma'] = df['pace'].rolling(window=min(days_window, len(df)), min_periods=1).mean()
    df['distance_ma'] = df['distance'].rolling(window=min(days_window, len(df)), min_periods=1).mean()
    
    # Calculate trends (positive = improvement for pace means faster/lower values)
    pace_trend = 'stable'
    distance_trend = 'stable'
    
    if len(df) >= 2:
        # Simple linear trend detection
        pace_start = df['pace_ma'].iloc[:len(df)//3].mean()
        pace_end = df['pace_ma'].iloc[-len(df)//3:].mean()
        pace_change_pct = ((pace_end - pace_start) / pace_start) * 100
        
        distance_start = df['distance_ma'].iloc[:len(df)//3].mean()
        distance_end = df['distance_ma'].iloc[-len(df)//3:].mean()
        distance_change_pct = ((distance_end - distance_start) / distance_start) * 100
        
        # Pace: negative change = improvement (getting faster)
        if pace_change_pct < -2:
            pace_trend = 'improving'
        elif pace_change_pct > 2:
            pace_trend = 'declining'
        
        # Distance: positive change = improvement (running longer)
        if distance_change_pct > 5:
            distance_trend = 'increasing'
        elif distance_change_pct < -5:
            distance_trend = 'decreasing'
    
    return {
        'pace_trend': pace_trend,
        'distance_trend': distance_trend,
        'activities_analyzed': len(sorted_activities),
        'date_range_days': (sorted_activities[-1].start_time - sorted_activities[0].start_time).days,
        'average_weekly_runs': len(sorted_activities) / max(1, (sorted_activities[-1].start_time - sorted_activities[0].start_time).days / 7)
    }


def generate_performance_summary(activities: List[RunActivity]) -> Dict[str, Any]:
    """
    Generate comprehensive performance summary for a collection of activities.
    
    Args:
        activities: List of RunActivity objects
        
    Returns:
        Dictionary containing comprehensive performance analysis
    """
    if not activities:
        return {'error': 'No activities provided'}
    
    # Basic metrics
    pace_metrics = calculate_pace_metrics(activities)
    distance_metrics = calculate_distance_metrics(activities)
    elevation_metrics = calculate_elevation_metrics(activities)
    
    # Categorizations
    type_categories = categorize_activities_by_type(activities)
    distance_categories = categorize_activities_by_distance(activities)
    
    # Advanced analysis
    correlation_analysis = detect_pace_elevation_correlation(activities)
    trend_analysis = calculate_performance_trends(activities)
    
    # Activity frequency
    sorted_activities = sorted(activities, key=lambda x: x.start_time)
    date_range = (sorted_activities[-1].start_time - sorted_activities[0].start_time).days
    
    return {
        'summary': {
            'total_activities': len(activities),
            'date_range_days': date_range,
            'activities_per_week': len(activities) / max(1, date_range / 7),
            'analysis_period': {
                'start_date': sorted_activities[0].start_time.isoformat(),
                'end_date': sorted_activities[-1].start_time.isoformat()
            }
        },
        'pace_metrics': pace_metrics,
        'distance_metrics': distance_metrics,
        'elevation_metrics': elevation_metrics,
        'activity_types': {
            'trail_runs': len(type_categories['trail']),
            'road_runs': len(type_categories['road']),
            'mixed_runs': len(type_categories['mixed'])
        },
        'distance_distribution': {
            'short_runs': len(distance_categories['short']),
            'medium_runs': len(distance_categories['medium']),
            'long_runs': len(distance_categories['long']),
            'ultra_runs': len(distance_categories['ultra'])
        },
        'correlation_analysis': correlation_analysis,
        'trend_analysis': trend_analysis
    }


def format_pace_for_display(pace_seconds_per_km: float) -> str:
    """
    Format pace in seconds per km to MM:SS display format.
    
    Args:
        pace_seconds_per_km: Pace in seconds per kilometer
        
    Returns:
        Formatted pace string (e.g., "05:30")
    """
    minutes = int(pace_seconds_per_km // 60)
    seconds = int(pace_seconds_per_km % 60)
    return f"{minutes:02d}:{seconds:02d}"


def format_duration_for_display(duration_seconds: int) -> str:
    """
    Format duration in seconds to HH:MM:SS display format.
    
    Args:
        duration_seconds: Duration in seconds
        
    Returns:
        Formatted duration string (e.g., "1:23:45")
    """
    hours = duration_seconds // 3600
    minutes = (duration_seconds % 3600) // 60
    seconds = duration_seconds % 60
    return f"{hours:01d}:{minutes:02d}:{seconds:02d}"


def detect_pace_outliers(activities: List[RunActivity], percentile_threshold: float = 95.0) -> Dict[str, Any]:
    """
    Detect pace outliers based on percentile thresholds.
    
    Args:
        activities: List of RunActivity objects
        percentile_threshold: Percentile threshold for outlier detection (default: 95.0)
        
    Returns:
        Dictionary containing outlier analysis
    """
    if not activities:
        return {'outliers': [], 'threshold_pace': 0, 'outlier_count': 0}
    
    paces = [activity.average_pace_seconds_per_km for activity in activities]
    threshold_pace = np.percentile(paces, percentile_threshold)
    
    outliers = []
    for activity in activities:
        if activity.average_pace_seconds_per_km > threshold_pace:
            outliers.append({
                'activity': activity,
                'pace_seconds_per_km': activity.average_pace_seconds_per_km,
                'pace_display': format_pace_for_display(activity.average_pace_seconds_per_km),
                'percentile': (np.sum(np.array(paces) <= activity.average_pace_seconds_per_km) / len(paces)) * 100
            })
    
    return {
        'outliers': outliers,
        'threshold_pace': threshold_pace,
        'threshold_pace_display': format_pace_for_display(threshold_pace),
        'outlier_count': len(outliers),
        'total_activities': len(activities),
        'percentile_threshold': percentile_threshold,
        'outlier_percentage': (len(outliers) / len(activities)) * 100 if activities else 0
    }


def remove_pace_outliers(activities: List[RunActivity], percentile_threshold: float = 95.0) -> Tuple[List[RunActivity], Dict[str, Any]]:
    """
    Remove pace outliers from activities list.
    
    Args:
        activities: List of RunActivity objects
        percentile_threshold: Percentile threshold for outlier removal (default: 95.0)
        
    Returns:
        Tuple of (filtered_activities, outlier_report)
    """
    if not activities:
        return activities, {'removed_count': 0, 'remaining_count': 0}
    
    outlier_analysis = detect_pace_outliers(activities, percentile_threshold)
    
    # Remove outliers
    outlier_activity_ids = {outlier['activity'].activity_id for outlier in outlier_analysis['outliers']}
    filtered_activities = [
        activity for activity in activities 
        if activity.activity_id not in outlier_activity_ids
    ]
    
    report = {
        'removed_count': len(outlier_analysis['outliers']),
        'remaining_count': len(filtered_activities),
        'original_count': len(activities),
        'threshold_pace': outlier_analysis['threshold_pace'],
        'threshold_pace_display': outlier_analysis['threshold_pace_display'],
        'percentile_threshold': percentile_threshold,
        'removed_activities': [
            {
                'name': outlier['activity'].activity_name,
                'date': outlier['activity'].start_time.strftime('%Y-%m-%d'),
                'pace_display': outlier['pace_display'],
                'distance_km': outlier['activity'].distance_km
            }
            for outlier in outlier_analysis['outliers']
        ]
    }
    
    return filtered_activities, report