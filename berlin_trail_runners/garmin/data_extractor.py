"""Garmin Connect data extraction module for retrieving and processing activity data."""

import logging
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from garminconnect import Garmin

from .models import RunActivity, ActivityFilter, ActivityType
from .authenticator import GarminAuthenticator


class GarminDataExtractor:
    """Extracts and processes running activity data from Garmin Connect."""
    
    def __init__(self, authenticator: GarminAuthenticator):
        """
        Initialize data extractor with authenticated Garmin service.
        
        Args:
            authenticator: Authenticated GarminAuthenticator instance
        """
        self.authenticator = authenticator
        self.service = authenticator.get_service()
        if not self.service:
            raise ValueError("Authenticator must be authenticated before creating data extractor")
            
        self.logger = logging.getLogger(__name__)
        self._activity_cache: Dict[str, RunActivity] = {}
    
    def get_activities_by_date_range(
        self, 
        start_date: datetime, 
        end_date: datetime,
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve activities from Garmin Connect for a specific date range.
        
        Args:
            start_date: Start date for activity search
            end_date: End date for activity search  
            limit: Maximum number of activities to retrieve
            
        Returns:
            List of raw activity dictionaries from Garmin Connect
            
        Raises:
            Exception: If data retrieval fails
        """
        try:
            self.logger.info(f"Retrieving activities from {start_date.date()} to {end_date.date()}")
            
            # Garmin API expects dates in YYYY-MM-DD format
            start_date_str = start_date.strftime('%Y-%m-%d')
            end_date_str = end_date.strftime('%Y-%m-%d')
            
            activities = self.service.get_activities_by_date(
                startdate=start_date_str,
                enddate=end_date_str,
                activitytype=None  # Get all activity types
            )
            
            # Filter for running activities only
            running_activities = []
            for activity in activities:
                activity_type = activity.get('activityType', {}).get('typeKey', '').lower()
                if 'running' in activity_type or 'run' in activity_type:
                    running_activities.append(activity)
                    
            self.logger.info(f"Found {len(running_activities)} running activities out of {len(activities)} total activities")
            
            # Apply limit if specified
            if limit and len(running_activities) > limit:
                running_activities = running_activities[:limit]
                self.logger.info(f"Limited results to {limit} activities")
                
            return running_activities
            
        except Exception as e:
            self.logger.error(f"Error retrieving activities: {e}")
            raise
    
    def get_activities_by_filter(self, activity_filter: ActivityFilter) -> List[Dict[str, Any]]:
        """
        Retrieve activities based on filter criteria.
        
        Args:
            activity_filter: Filter criteria for activity selection
            
        Returns:
            List of raw activity dictionaries matching the filter
        """
        # Use filter dates or default to last 30 days
        end_date = activity_filter.end_date or datetime.now()
        start_date = activity_filter.start_date
        
        if not start_date:
            days_back = activity_filter.days_back or 30
            start_date = end_date - timedelta(days=days_back)
            
        # Get all activities in date range
        activities = self.get_activities_by_date_range(start_date, end_date)
        
        # Apply additional filtering
        filtered_activities = []
        for activity in activities:
            # Convert to RunActivity for filtering
            try:
                run_activity = self._convert_to_run_activity(activity)
                if activity_filter.matches_activity(run_activity):
                    filtered_activities.append(activity)
            except Exception as e:
                self.logger.warning(f"Skipping activity {activity.get('activityId', 'unknown')}: {e}")
                continue
                
        self.logger.info(f"Filtered to {len(filtered_activities)} activities matching criteria")
        return filtered_activities
    
    def extract_run_activities(self, activity_filter: ActivityFilter) -> List[RunActivity]:
        """
        Extract and process running activities based on filter criteria.
        
        Args:
            activity_filter: Filter criteria for activity selection
            
        Returns:
            List of processed RunActivity objects
        """
        raw_activities = self.get_activities_by_filter(activity_filter)
        
        run_activities = []
        for raw_activity in raw_activities:
            try:
                run_activity = self._convert_to_run_activity(raw_activity)
                run_activities.append(run_activity)
                
                # Cache the activity
                self._activity_cache[run_activity.activity_id] = run_activity
                
            except Exception as e:
                activity_id = raw_activity.get('activityId', 'unknown')
                self.logger.error(f"Error processing activity {activity_id}: {e}")
                continue
                
        self.logger.info(f"Successfully processed {len(run_activities)} running activities")
        return run_activities
    
    def _convert_to_run_activity(self, raw_activity: Dict[str, Any]) -> RunActivity:
        """
        Convert raw Garmin activity data to RunActivity object.
        
        Args:
            raw_activity: Raw activity dictionary from Garmin Connect
            
        Returns:
            RunActivity object with processed data
            
        Raises:
            ValueError: If required data is missing or invalid
        """
        try:
            # Extract basic information
            activity_id = str(raw_activity.get('activityId', ''))
            activity_name = raw_activity.get('activityName', 'Unnamed Run')
            
            # Parse start time
            start_time_str = raw_activity.get('startTimeLocal', '')
            if start_time_str:
                # Handle different date formats from Garmin
                try:
                    start_time = datetime.fromisoformat(start_time_str.replace('Z', '+00:00'))
                except ValueError:
                    # Try alternative format
                    start_time = datetime.strptime(start_time_str[:19], '%Y-%m-%d %H:%M:%S')
            else:
                raise ValueError("Missing start time")
                
            # Extract performance metrics
            distance_m = raw_activity.get('distance', 0)
            distance_km = distance_m / 1000.0 if distance_m else 0.0
            
            duration_seconds = raw_activity.get('duration', 0)
            if duration_seconds <= 0:
                raise ValueError("Invalid duration")
                
            # Calculate average pace
            if distance_km > 0:
                average_pace_seconds_per_km = duration_seconds / distance_km
            else:
                raise ValueError("Invalid distance")
                
            # Extract elevation data
            elevation_gain = raw_activity.get('elevationGain', 0) or 0
            elevation_loss = raw_activity.get('elevationLoss', 0) or 0
            
            # Sometimes elevation loss is negative, normalize it
            if elevation_loss < 0:
                elevation_loss = abs(elevation_loss)
                
            # Extract additional metrics
            avg_hr = raw_activity.get('averageHR')
            max_hr = raw_activity.get('maxHR')
            calories = raw_activity.get('calories')
            
            # Extract activity type information
            activity_type_info = raw_activity.get('activityType', {})
            activity_type = activity_type_info.get('typeKey', 'running')
            activity_sub_type = activity_type_info.get('parentTypeKey')
            
            # Create RunActivity object
            run_activity = RunActivity(
                activity_id=activity_id,
                activity_name=activity_name,
                start_time=start_time,
                distance_km=distance_km,
                duration_seconds=duration_seconds,
                average_pace_seconds_per_km=average_pace_seconds_per_km,
                total_ascent_m=float(elevation_gain),
                total_descent_m=float(elevation_loss),
                activity_type=activity_type,
                activity_sub_type=activity_sub_type,
                average_heart_rate=avg_hr,
                max_heart_rate=max_hr,
                calories=calories
            )
            
            return run_activity
            
        except Exception as e:
            activity_id = raw_activity.get('activityId', 'unknown')
            raise ValueError(f"Failed to convert activity {activity_id}: {e}")
    
    def find_activity_by_name_and_date(
        self, 
        activity_date: datetime, 
        activity_name: str
    ) -> Optional[RunActivity]:
        """
        Find a specific activity by date and name (based on your original code pattern).
        
        Args:
            activity_date: Date to search for activities
            activity_name: Exact name of the activity to find
            
        Returns:
            RunActivity if found, None otherwise
        """
        try:
            self.logger.info(f"Searching for activity '{activity_name}' on {activity_date.date()}")
            
            # Get activities for the specific date
            end_date = activity_date + timedelta(days=1)
            activities = self.get_activities_by_date_range(activity_date, end_date)
            
            # Filter by name
            matching_activities = []
            for activity in activities:
                if activity.get('activityName') == activity_name:
                    matching_activities.append(activity)
                    
            if len(matching_activities) == 0:
                self.logger.warning(f"No activity found with name '{activity_name}' on {activity_date.date()}")
                return None
                
            elif len(matching_activities) > 1:
                self.logger.warning(f"Multiple activities found with name '{activity_name}' on {activity_date.date()}")
                return None
                
            else:
                self.logger.info(f"Found activity '{activity_name}' on {activity_date.date()}")
                return self._convert_to_run_activity(matching_activities[0])
                
        except Exception as e:
            self.logger.error(f"Error searching for activity '{activity_name}': {e}")
            return None
    
    def get_cached_activity(self, activity_id: str) -> Optional[RunActivity]:
        """Get a cached activity by ID."""
        return self._activity_cache.get(activity_id)
    
    def clear_cache(self):
        """Clear the activity cache."""
        self._activity_cache.clear()
        self.logger.info("Activity cache cleared")


def create_data_extractor(email: Optional[str] = None, password: Optional[str] = None) -> GarminDataExtractor:
    """
    Factory function to create an authenticated data extractor.
    
    Args:
        email: Optional Garmin Connect email
        password: Optional Garmin Connect password
        
    Returns:
        Authenticated GarminDataExtractor instance
        
    Raises:
        Exception: If authentication fails
    """
    from .authenticator import create_authenticator
    
    authenticator = create_authenticator(email, password)
    return GarminDataExtractor(authenticator)