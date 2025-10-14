import gpxpy
import math
from datetime import datetime, timedelta
from typing import List, Optional, Tuple, Dict, Union
from geopy.distance import geodesic


class AidStation:
    def __init__(self, distance_km: float, name: str = "", time_minutes: Optional[float] = None):
        self.distance_km = distance_km
        self.name = name or f"Aid Station {distance_km:.1f}km"
        self.time_minutes = time_minutes or 3.0


class SegmentGoal:
    def __init__(self, waypoint_km: float, target_duration: str, strategy: float = 0.0, name: str = ""):
        self.waypoint_km = waypoint_km
        self.target_duration = target_duration
        self.strategy = strategy
        self.name = name or f"Goal at {waypoint_km:.1f}km"
    
    @property
    def target_time(self):
        """Legacy property for backward compatibility"""
        return self.target_duration


class PaceStrategy:
    def __init__(self):
        self.gpx_data = None
        self.total_distance = 0.0
        self.elevation_profile = []
        
    def load_gpx(self, gpx_file_path: str) -> None:
        """Load and parse GPX file"""
        with open(gpx_file_path, 'r') as gpx_file:
            self.gpx_data = gpxpy.parse(gpx_file)
        self._calculate_distance_and_elevation()
    
    def _calculate_distance_and_elevation(self) -> None:
        """Calculate total distance and elevation profile from GPX data"""
        if not self.gpx_data:
            raise ValueError("No GPX data loaded")
        
        points = []
        for track in self.gpx_data.tracks:
            for segment in track.segments:
                points.extend(segment.points)
        
        if len(points) < 2:
            raise ValueError("GPX file must contain at least 2 points")
        
        cumulative_distance = 0.0
        self.elevation_profile = [(0.0, points[0].elevation or 0)]
        
        for i in range(1, len(points)):
            prev_point = points[i-1]
            curr_point = points[i]
            
            # Calculate distance between consecutive points
            distance_m = geodesic(
                (prev_point.latitude, prev_point.longitude),
                (curr_point.latitude, curr_point.longitude)
            ).meters
            
            cumulative_distance += distance_m
            self.elevation_profile.append((
                cumulative_distance / 1000.0,  # Convert to km
                curr_point.elevation or 0
            ))
        
        self.total_distance = cumulative_distance / 1000.0  # Convert to km
    
    def _calculate_pace_factor(self, distance_ratio: float, strategy: float) -> float:
        """
        Calculate pace factor based on distance ratio and strategy.
        
        Args:
            distance_ratio: 0.0 to 1.0 (start to finish)
            strategy: -1.0 (negative split) to 1.0 (positive split)
        
        Returns:
            Pace factor (1.0 = target pace, >1.0 = slower, <1.0 = faster)
        """
        if strategy == 0:
            return 1.0  # Neutral pace
        
        # Use sigmoid function for smooth pace transition
        # This creates a more realistic pace curve than linear
        x = (distance_ratio - 0.5) * 10  # Scale to [-5, 5]
        sigmoid = 1 / (1 + math.exp(-x))
        
        if strategy > 0:  # Positive split (fast start, slow finish)
            pace_factor = 0.8 + 0.4 * sigmoid
        else:  # Negative split (slow start, fast finish)
            pace_factor = 1.2 - 0.4 * sigmoid
        
        # Scale by strategy intensity
        intensity = abs(strategy)
        return 1.0 + (pace_factor - 1.0) * intensity
    
    def calculate_race_plan(
        self,
        gpx_file_path: str,
        aid_stations: List[AidStation],
        strategy: float = 0.0,
        target_pace_per_km: Optional[str] = None,
        target_duration: Optional[str] = None,
        start_time: str = "00:00:00",
        default_aid_time_minutes: float = 3.0
    ) -> Dict:
        """
        Calculate complete race plan with pace strategy and aid station times.
        
        Args:
            gpx_file_path: Path to GPX file
            aid_stations: List of AidStation objects
            strategy: -1.0 (negative) to 1.0 (positive), 0.0 = neutral
            target_pace_per_km: Target pace as "MM:SS" (e.g., "06:00")
            target_duration: Target total time as "HH:MM:SS"
            start_time: Race start time as "HH:MM:SS"
            default_aid_time_minutes: Default minutes at aid stations
        
        Returns:
            Dictionary with complete race plan
        """
        # Load GPX data
        self.load_gpx(gpx_file_path)
        
        # Sort aid stations by distance first (needed for aid time calculation)
        aid_stations_sorted = sorted(aid_stations, key=lambda x: x.distance_km)
        
        # Calculate total aid station time
        total_aid_time_seconds = 0
        for station in aid_stations_sorted:
            aid_time_minutes = station.time_minutes if station.time_minutes is not None else default_aid_time_minutes
            total_aid_time_seconds += aid_time_minutes * 60
        
        # Determine target pace
        if target_duration:
            # Calculate average pace from target duration (subtract aid time)
            hours, minutes, seconds = map(int, target_duration.split(':'))
            total_seconds = hours * 3600 + minutes * 60 + seconds
            running_time_seconds = total_seconds - total_aid_time_seconds
            avg_pace_seconds = running_time_seconds / self.total_distance
        elif target_pace_per_km:
            # Parse pace string
            minutes, seconds = map(int, target_pace_per_km.split(':'))
            avg_pace_seconds = minutes * 60 + seconds
        else:
            # Default 6:00/km pace
            avg_pace_seconds = 6 * 60
        
        # Add start and finish points
        segments = [0.0] + [station.distance_km for station in aid_stations_sorted] + [self.total_distance]
        segments = sorted(list(set(segments)))  # Remove duplicates and sort
        
        # Calculate plan for each segment
        plan_segments = []
        cumulative_time = datetime.strptime(start_time, "%H:%M:%S")
        
        for i in range(len(segments) - 1):
            segment_start = segments[i]
            segment_end = segments[i + 1]
            segment_distance = segment_end - segment_start
            
            if segment_distance <= 0:
                continue
            
            # Calculate average pace factor for this segment
            start_ratio = segment_start / self.total_distance
            end_ratio = segment_end / self.total_distance
            mid_ratio = (start_ratio + end_ratio) / 2
            
            pace_factor = self._calculate_pace_factor(mid_ratio, strategy)
            segment_pace_seconds = avg_pace_seconds * pace_factor
            
            # Calculate running time for this segment
            segment_running_time = segment_distance * segment_pace_seconds
            segment_running_duration = timedelta(seconds=segment_running_time)
            
            # Find aid station at segment end
            aid_station = None
            aid_time_minutes = 0.0
            
            for station in aid_stations_sorted:
                if abs(station.distance_km - segment_end) < 0.1:  # Within 100m
                    aid_station = station
                    aid_time_minutes = station.time_minutes or default_aid_time_minutes
                    break
            
            # Calculate arrival time at segment end
            arrival_time = cumulative_time + segment_running_duration
            departure_time = arrival_time + timedelta(minutes=aid_time_minutes)
            
            segment_info = {
                'segment': i + 1,
                'start_km': segment_start,
                'end_km': segment_end,
                'distance_km': segment_distance,
                'pace_per_km': f"{int(segment_pace_seconds // 60):02d}:{int(segment_pace_seconds % 60):02d}",
                'running_time': str(segment_running_duration).split('.')[0],  # Remove microseconds
                'arrival_time': arrival_time.strftime("%H:%M:%S"),
                'aid_station': aid_station.name if aid_station else None,
                'aid_time_minutes': aid_time_minutes,
                'departure_time': departure_time.strftime("%H:%M:%S") if aid_time_minutes > 0 else None
            }
            
            plan_segments.append(segment_info)
            cumulative_time = departure_time
        
        # Calculate total times
        total_running_time = 0
        for seg in plan_segments:
            time_parts = seg['running_time'].split(':')
            if len(time_parts) == 3:
                hours, minutes, seconds = map(int, time_parts)
                total_running_time += hours * 3600 + minutes * 60 + seconds
        
        total_aid_time = sum(seg['aid_time_minutes'] for seg in plan_segments)
        
        return {
            'race_plan': plan_segments,
            'summary': {
                'total_distance_km': self.total_distance,
                'strategy': strategy,
                'strategy_description': self._get_strategy_description(strategy),
                'average_pace_per_km': f"{int(avg_pace_seconds // 60):02d}:{int(avg_pace_seconds % 60):02d}",
                'total_running_time': str(timedelta(seconds=total_running_time)),
                'total_aid_time_minutes': total_aid_time,
                'estimated_finish_time': (cumulative_time - timedelta(minutes=total_aid_time if plan_segments[-1]['aid_time_minutes'] == 0 else 0)).strftime("%H:%M:%S"),
                'start_time': start_time
            }
        }
    
    def _get_strategy_description(self, strategy: float) -> str:
        """Get human-readable description of pace strategy"""
        if strategy == 0:
            return "Neutral (even pace throughout)"
        elif strategy > 0:
            intensity = "Strong" if strategy > 0.5 else "Moderate"
            return f"{intensity} positive split (faster start, slower finish)"
        else:
            intensity = "Strong" if strategy < -0.5 else "Moderate"
            return f"{intensity} negative split (slower start, faster finish)"


class MultiGoalPaceStrategy(PaceStrategy):
    def __init__(self):
        super().__init__()
    
    def _parse_time_string(self, time_str: str) -> int:
        """Convert time string HH:MM:SS to seconds"""
        parts = time_str.split(':')
        if len(parts) == 2:  # MM:SS format
            return int(parts[0]) * 60 + int(parts[1])
        elif len(parts) == 3:  # HH:MM:SS format
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
        else:
            raise ValueError(f"Invalid time format: {time_str}")
    
    def _seconds_to_time_string(self, seconds: int) -> str:
        """Convert seconds to HH:MM:SS format"""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def _calculate_segment_pace(self, segment_distance: float, available_time_seconds: int, 
                              distance_ratio_start: float, distance_ratio_end: float, 
                              strategy: float) -> float:
        """Calculate required pace for a segment with time constraint"""
        avg_distance_ratio = (distance_ratio_start + distance_ratio_end) / 2
        pace_factor = self._calculate_pace_factor(avg_distance_ratio, strategy)
        
        # Calculate base pace needed to meet time constraint
        base_pace_seconds = available_time_seconds / segment_distance
        
        # Apply strategy factor
        return base_pace_seconds * pace_factor
    
    def calculate_race_plan_with_goals(
        self,
        gpx_file_path: str,
        aid_stations: List[AidStation],
        segment_goals: List[SegmentGoal],
        start_time: str = "00:00:00",
        target_finish_duration: Optional[str] = None,
        default_aid_time_minutes: float = 3.0
    ) -> Dict:
        """
        Calculate race plan with multiple segment goals.
        
        Args:
            gpx_file_path: Path to GPX file
            aid_stations: List of AidStation objects
            segment_goals: List of SegmentGoal objects with waypoints and time targets
            start_time: Race start time as "HH:MM:SS"
            target_finish_duration: Optional target finish duration as "HH:MM:SS" from start - auto-creates finish goal
            default_aid_time_minutes: Default minutes at aid stations
        
        Returns:
            Dictionary with complete race plan
        """
        # Load GPX data
        self.load_gpx(gpx_file_path)
        
        # Create a copy of segment_goals to avoid modifying the original
        goals_list = list(segment_goals)
        
        # Auto-create finish goal if target_finish_duration is provided
        if target_finish_duration:
            # Check if there's already a goal at the finish
            finish_goal_exists = any(abs(goal.waypoint_km - self.total_distance) < 0.1 for goal in goals_list)
            
            if not finish_goal_exists:
                # Determine strategy for finish goal based on last intermediate goal
                finish_strategy = 0.0  # Default neutral
                if goals_list:
                    # Use same strategy as the last goal, or slightly more conservative
                    last_goal_strategy = goals_list[-1].strategy
                    finish_strategy = max(-0.5, last_goal_strategy - 0.1)  # Slightly more conservative
                
                finish_goal = SegmentGoal(
                    waypoint_km=self.total_distance,
                    target_duration=target_finish_duration,
                    strategy=finish_strategy,
                    name=f"Finish within {target_finish_duration}"
                )
                goals_list.append(finish_goal)
        
        # Sort aid stations and goals by distance
        aid_stations_sorted = sorted(aid_stations, key=lambda x: x.distance_km)
        goals_sorted = sorted(goals_list, key=lambda x: x.waypoint_km)
        
        # Create segments based on goals and aid stations
        waypoints = [0.0]  # Start point
        waypoints.extend([goal.waypoint_km for goal in goals_sorted])
        waypoints.extend([station.distance_km for station in aid_stations_sorted])
        waypoints.append(self.total_distance)  # End point
        
        # Remove duplicates and sort
        waypoints = sorted(list(set(waypoints)))
        
        # Calculate total aid station time for time planning
        total_aid_time_seconds = 0
        for station in aid_stations_sorted:
            aid_time_minutes = station.time_minutes if station.time_minutes is not None else default_aid_time_minutes
            total_aid_time_seconds += aid_time_minutes * 60
        
        # Plan each segment
        plan_segments = []
        cumulative_time = datetime.strptime(start_time, "%H:%M:%S")
        
        for i in range(len(waypoints) - 1):
            segment_start = waypoints[i]
            segment_end = waypoints[i + 1]
            segment_distance = segment_end - segment_start
            
            if segment_distance <= 0:
                continue
            
            # Find applicable goal for this segment
            applicable_goal = None
            for goal in goals_sorted:
                if goal.waypoint_km >= segment_end:
                    applicable_goal = goal
                    break
            
            # Calculate available time and strategy for this segment
            if applicable_goal:
                # Calculate time available from current position to goal
                goal_time_seconds = self._parse_time_string(applicable_goal.target_duration)
                start_time_seconds = (cumulative_time.hour * 3600 + 
                                    cumulative_time.minute * 60 + 
                                    cumulative_time.second)
                
                # Calculate remaining distance and aid time to goal
                remaining_distance = applicable_goal.waypoint_km - segment_start
                remaining_aid_time = 0
                for station in aid_stations_sorted:
                    if segment_start < station.distance_km <= applicable_goal.waypoint_km:
                        station_aid_time = station.time_minutes if station.time_minutes is not None else default_aid_time_minutes
                        remaining_aid_time += station_aid_time * 60
                
                available_running_time = goal_time_seconds - start_time_seconds - remaining_aid_time
                strategy = applicable_goal.strategy
                
                # Calculate base pace needed to reach the goal
                if available_running_time > 0 and remaining_distance > 0:
                    base_pace_seconds = available_running_time / remaining_distance
                    
                    # Apply strategy to this segment only
                    distance_ratio = (segment_start + segment_end) / (2 * self.total_distance)
                    pace_factor = self._calculate_pace_factor(distance_ratio, strategy)
                    segment_pace_seconds = base_pace_seconds * pace_factor
                else:
                    segment_pace_seconds = 6 * 60  # Default fallback
                
            else:
                # No specific goal, use neutral strategy with reasonable pace
                segment_pace_seconds = 6 * 60  # 6:00/km default
                strategy = 0.0
            
            # Ensure positive pace
            segment_pace_seconds = max(180, segment_pace_seconds)  # Minimum 3:00/km pace
            
            # Calculate running time for this segment
            segment_running_time = max(0, segment_distance * segment_pace_seconds)
            segment_running_duration = timedelta(seconds=segment_running_time)
            
            # Find aid station at segment end
            aid_station = None
            aid_time_minutes = 0.0
            
            for station in aid_stations_sorted:
                if abs(station.distance_km - segment_end) < 0.1:  # Within 100m
                    aid_station = station
                    aid_time_minutes = station.time_minutes or default_aid_time_minutes
                    break
            
            # Calculate arrival time at segment end
            arrival_time = cumulative_time + segment_running_duration
            departure_time = arrival_time + timedelta(minutes=aid_time_minutes)
            
            # Check if this segment ends at a goal waypoint
            goal_at_end = None
            for goal in goals_sorted:
                if abs(goal.waypoint_km - segment_end) < 0.1:
                    goal_at_end = goal
                    break
            
            segment_info = {
                'segment': i + 1,
                'start_km': segment_start,
                'end_km': segment_end,
                'distance_km': segment_distance,
                'pace_per_km': f"{int(segment_pace_seconds // 60):02d}:{int(segment_pace_seconds % 60):02d}",
                'running_time': str(segment_running_duration).split('.')[0],  # Remove microseconds
                'arrival_time': arrival_time.strftime("%H:%M:%S"),
                'aid_station': aid_station.name if aid_station else None,
                'aid_time_minutes': aid_time_minutes,
                'departure_time': departure_time.strftime("%H:%M:%S") if aid_time_minutes > 0 else None,
                'goal': goal_at_end.name if goal_at_end else None,
                'goal_target_duration': goal_at_end.target_duration if goal_at_end else None,
                'strategy': strategy,
                'strategy_description': self._get_strategy_description(strategy)
            }
            
            plan_segments.append(segment_info)
            cumulative_time = departure_time
        
        # Calculate total times
        total_running_time = 0
        for seg in plan_segments:
            time_parts = seg['running_time'].split(':')
            if len(time_parts) == 3:
                hours, minutes, seconds = map(int, time_parts)
                total_running_time += hours * 3600 + minutes * 60 + seconds
        
        total_aid_time = sum(seg['aid_time_minutes'] for seg in plan_segments)
        
        return {
            'race_plan': plan_segments,
            'summary': {
                'total_distance_km': self.total_distance,
                'segment_goals': [{'waypoint_km': g.waypoint_km, 'target_duration': g.target_duration, 
                                 'strategy': g.strategy, 'name': g.name} for g in goals_sorted],
                'total_running_time': str(timedelta(seconds=total_running_time)),
                'total_aid_time_minutes': total_aid_time,
                'estimated_finish_time': (cumulative_time - timedelta(minutes=total_aid_time if plan_segments[-1]['aid_time_minutes'] == 0 else 0)).strftime("%H:%M:%S"),
                'start_time': start_time
            }
        }