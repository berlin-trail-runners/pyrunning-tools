"""Data models for Garmin Connect activities and filtering."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Union
from enum import Enum


class ActivityType(Enum):
    """Enumeration of supported activity types."""
    RUNNING = "running"
    TRAIL_RUNNING = "trail_running"
    ROAD_RUNNING = "road_running"
    ALL = "all"


@dataclass
class RunActivity:
    """Data class representing a running activity from Garmin Connect."""
    
    # Basic activity information
    activity_id: str
    activity_name: str
    start_time: datetime
    
    # Performance metrics
    distance_km: float
    duration_seconds: int
    average_pace_seconds_per_km: float
    
    # Elevation data
    total_ascent_m: float
    total_descent_m: float
    elevation_coefficient: Optional[float] = None
    
    # Activity categorization
    activity_type: str = "running"
    activity_sub_type: Optional[str] = None
    
    # Additional metrics
    average_heart_rate: Optional[int] = None
    max_heart_rate: Optional[int] = None
    calories: Optional[int] = None
    
    # Weather data (if available)
    temperature_celsius: Optional[float] = None
    weather_condition: Optional[str] = None
    
    def __post_init__(self):
        """Calculate derived metrics after initialization."""
        if self.elevation_coefficient is None:
            self.elevation_coefficient = self.calculate_elevation_coefficient()
    
    def calculate_elevation_coefficient(self) -> float:
        """Calculate elevation coefficient: (total_ascent + total_descent) / distance_km."""
        if self.distance_km <= 0:
            return 0.0
        return (self.total_ascent_m + self.total_descent_m) / self.distance_km
    
    @property
    def pace_per_km_str(self) -> str:
        """Get pace as MM:SS string format."""
        total_pace_seconds = int(self.average_pace_seconds_per_km)
        minutes = total_pace_seconds // 60
        seconds = total_pace_seconds % 60
        return f"{minutes:02d}:{seconds:02d}"
    
    @property
    def duration_str(self) -> str:
        """Get duration as HH:MM:SS string format."""
        total_seconds = int(self.duration_seconds)
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    @property
    def is_trail_run(self) -> bool:
        """Determine if this is likely a trail run based on elevation coefficient and activity data."""
        # Consider it a trail run if:
        # 1. Activity type explicitly indicates trail running
        # 2. High elevation coefficient (>20 m/km) suggests trail terrain
        # 3. Activity name contains trail-related keywords
        
        if self.activity_sub_type and "trail" in self.activity_sub_type.lower():
            return True
            
        if self.elevation_coefficient and self.elevation_coefficient > 20:
            return True
            
        trail_keywords = ["trail", "mountain", "hill", "berg", "forest", "woods", "cross"]
        activity_name_lower = self.activity_name.lower()
        return any(keyword in activity_name_lower for keyword in trail_keywords)
    
    @property
    def is_road_run(self) -> bool:
        """Determine if this is likely a road run."""
        # Consider it a road run if:
        # 1. Activity type explicitly indicates road running
        # 2. Low elevation coefficient (<10 m/km) suggests flat terrain
        # 3. Activity name contains road-related keywords
        
        if self.activity_sub_type and "road" in self.activity_sub_type.lower():
            return True
            
        if self.elevation_coefficient and self.elevation_coefficient < 10:
            road_keywords = ["road", "street", "city", "urban", "marathon", "half"]
            activity_name_lower = self.activity_name.lower()
            if any(keyword in activity_name_lower for keyword in road_keywords):
                return True
                
        return False
    
    def get_distance_category(self) -> str:
        """Categorize run by distance."""
        if self.distance_km < 5:
            return "short"
        elif self.distance_km < 15:
            return "medium"
        elif self.distance_km < 25:
            return "long"
        else:
            return "ultra"


@dataclass
class ActivityFilter:
    """Filter criteria for selecting activities."""
    
    # Date range
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    days_back: Optional[int] = None
    
    # Activity type filtering
    activity_types: List[ActivityType] = None
    include_trail_runs: bool = True
    include_road_runs: bool = True
    
    # Distance filtering
    min_distance_km: Optional[float] = None
    max_distance_km: Optional[float] = None
    
    # Pace filtering
    min_pace_seconds_per_km: Optional[float] = None  # Slowest acceptable pace
    max_pace_seconds_per_km: Optional[float] = None  # Fastest acceptable pace
    
    # Elevation filtering
    min_elevation_coefficient: Optional[float] = None
    max_elevation_coefficient: Optional[float] = None
    
    def __post_init__(self):
        """Set defaults and validate filter criteria."""
        if self.activity_types is None:
            self.activity_types = [ActivityType.ALL]
            
        # If days_back is specified, calculate start_date
        if self.days_back and not self.start_date:
            from datetime import timedelta
            self.start_date = datetime.now() - timedelta(days=self.days_back)
            
        if not self.end_date:
            self.end_date = datetime.now()
    
    def matches_activity(self, activity: RunActivity) -> bool:
        """Check if an activity matches this filter."""
        
        # Date range check
        if self.start_date and activity.start_time < self.start_date:
            return False
        if self.end_date and activity.start_time > self.end_date:
            return False
            
        # Activity type check
        if ActivityType.ALL not in self.activity_types:
            if ActivityType.TRAIL_RUNNING in self.activity_types and not activity.is_trail_run:
                if ActivityType.ROAD_RUNNING not in self.activity_types:
                    return False
            if ActivityType.ROAD_RUNNING in self.activity_types and not activity.is_road_run:
                if ActivityType.TRAIL_RUNNING not in self.activity_types:
                    return False
            if ActivityType.RUNNING in self.activity_types:
                # Generic running includes both trail and road
                pass
        
        # Distance filtering
        if self.min_distance_km and activity.distance_km < self.min_distance_km:
            return False
        if self.max_distance_km and activity.distance_km > self.max_distance_km:
            return False
            
        # Pace filtering
        if self.min_pace_seconds_per_km and activity.average_pace_seconds_per_km < self.min_pace_seconds_per_km:
            return False
        if self.max_pace_seconds_per_km and activity.average_pace_seconds_per_km > self.max_pace_seconds_per_km:
            return False
            
        # Elevation filtering
        if self.min_elevation_coefficient and (activity.elevation_coefficient or 0) < self.min_elevation_coefficient:
            return False
        if self.max_elevation_coefficient and (activity.elevation_coefficient or 0) > self.max_elevation_coefficient:
            return False
            
        return True


def parse_activity_type(type_str: str) -> ActivityType:
    """Parse activity type string to ActivityType enum."""
    type_str = type_str.lower()
    
    if type_str in ["trail", "trail_running", "trail-running"]:
        return ActivityType.TRAIL_RUNNING
    elif type_str in ["road", "road_running", "road-running"]:
        return ActivityType.ROAD_RUNNING
    elif type_str in ["running", "run"]:
        return ActivityType.RUNNING
    elif type_str in ["all", "any"]:
        return ActivityType.ALL
    else:
        raise ValueError(f"Unknown activity type: {type_str}")


def create_date_filter(days_back: int) -> ActivityFilter:
    """Create a simple date-based filter for the last N days."""
    return ActivityFilter(days_back=days_back)


def create_type_filter(activity_type: str, days_back: int = 30) -> ActivityFilter:
    """Create a filter for specific activity type and date range."""
    parsed_type = parse_activity_type(activity_type)
    return ActivityFilter(
        activity_types=[parsed_type],
        days_back=days_back
    )