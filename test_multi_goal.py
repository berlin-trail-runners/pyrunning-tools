#!/usr/bin/env python3
"""
Test script for multi-goal pace strategy functionality
"""

import tempfile
import os
from berlin_trail_runners import MultiGoalPaceStrategy, SegmentGoal, AidStation


def create_test_gpx():
    """Create a simple test GPX file - roughly 50km route"""
    gpx_content = '''<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="test">
  <trk>
    <name>Test Route</name>
    <trkseg>'''
    
    # Create points for roughly 50km route
    for i in range(50):
        lat = 52.5200 + (i * 0.01)  # Each step ~1.1km
        lon = 13.4050 + (i * 0.01)
        ele = 50 + i
        gpx_content += f'      <trkpt lat="{lat:.4f}" lon="{lon:.4f}"><ele>{ele}</ele></trkpt>\n'
    
    gpx_content += '''    </trkseg>
  </trk>
</gpx>'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.gpx', delete=False) as f:
        f.write(gpx_content)
        return f.name


def test_multi_goal_functionality():
    """Test the multi-goal pace strategy functionality"""
    print("Testing Multi-Goal Pace Strategy...")
    
    # Create test GPX file
    gpx_file = create_test_gpx()
    
    try:
        # Initialize multi-goal pace strategy
        pace_calc = MultiGoalPaceStrategy()
        
        # Define aid stations
        aid_stations = [
            AidStation(distance_km=10.0, name="Checkpoint 1", time_minutes=5.0),
            AidStation(distance_km=25.0, name="Main Aid Station", time_minutes=10.0),
            AidStation(distance_km=40.0, name="Final Aid", time_minutes=8.0),
        ]
        
        # Define segment goals - your scenario: 25km within 12h, with auto finish goal
        segment_goals = [
            SegmentGoal(waypoint_km=25.0, target_duration="12:00:00", strategy=-0.3, 
                       name="Reach 25km within 12 hours")
        ]
        
        # Calculate race plan with goals and auto finish time
        plan = pace_calc.calculate_race_plan_with_goals(
            gpx_file_path=gpx_file,
            aid_stations=aid_stations,
            segment_goals=segment_goals,
            start_time="06:00:00",
            target_finish_duration="20:00:00"  # Auto-creates finish goal
        )
        
        # Print results
        print("\n=== MULTI-GOAL RACE PLAN ===")
        print(f"Total Distance: {plan['summary']['total_distance_km']:.1f} km")
        print(f"Start Time: {plan['summary']['start_time']}")
        print(f"Estimated Finish: {plan['summary']['estimated_finish_time']}")
        print(f"Total Running Time: {plan['summary']['total_running_time']}")
        print(f"Total Aid Time: {plan['summary']['total_aid_time_minutes']:.1f} minutes")
        
        print("\n=== SEGMENT GOALS ===")
        for goal in plan['summary']['segment_goals']:
            print(f"• {goal['name']}: {goal['waypoint_km']:.1f}km within {goal['target_duration']} "
                  f"(Strategy: {goal['strategy']})")
        
        print("\n=== DETAILED RACE PLAN ===")
        for segment in plan['race_plan']:
            print(f"\nSegment {segment['segment']}: {segment['start_km']:.1f}-{segment['end_km']:.1f}km")
            print(f"  Distance: {segment['distance_km']:.1f}km")
            print(f"  Pace: {segment['pace_per_km']} min/km")
            print(f"  Strategy: {segment['strategy_description']}")
            print(f"  Running Time: {segment['running_time']}")
            print(f"  Arrival: {segment['arrival_time']}")
            
            if segment['aid_station']:
                print(f"  Aid Station: {segment['aid_station']} ({segment['aid_time_minutes']:.0f} min)")
                print(f"  Departure: {segment['departure_time']}")
            
            if segment['goal']:
                print(f"  🎯 GOAL: {segment['goal']} (Target: within {segment['goal_target_duration']})")
        
        print("\n=== TEST VALIDATION ===")
        
        # Validate goal achievement
        for segment in plan['race_plan']:
            if segment['goal_target_duration']:
                arrival_time = segment['arrival_time']
                target_duration = segment['goal_target_duration']
                print(f"Goal Check: Arrive at {segment['end_km']:.1f}km at {arrival_time} "
                      f"(Target: within {target_duration}) - {'✅ ACHIEVED' if arrival_time <= target_duration else '❌ MISSED'}")
        
        print("\n✅ Multi-goal functionality test completed successfully!")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Clean up test file
        if os.path.exists(gpx_file):
            os.unlink(gpx_file)


def test_comparison_with_single_goal():
    """Compare multi-goal with traditional single-goal approach"""
    print("\n" + "="*60)
    print("COMPARISON: Multi-Goal vs Single-Goal Approach")
    print("="*60)
    
    gpx_file = create_test_gpx()
    
    try:
        # Test traditional approach
        from berlin_trail_runners import PaceStrategy
        
        traditional_calc = PaceStrategy()
        aid_stations = [
            AidStation(distance_km=25.0, name="Main Aid Station", time_minutes=10.0),
        ]
        
        traditional_plan = traditional_calc.calculate_race_plan(
            gpx_file_path=gpx_file,
            aid_stations=aid_stations,
            strategy=-0.4,
            target_duration="20:00:00",
            start_time="06:00:00"
        )
        
        # Test multi-goal approach
        multi_calc = MultiGoalPaceStrategy()
        segment_goals = [
            SegmentGoal(waypoint_km=25.0, target_duration="12:00:00", strategy=-0.3),
            SegmentGoal(waypoint_km=50.0, target_duration="20:00:00", strategy=-0.5)
        ]
        
        multi_plan = multi_calc.calculate_race_plan_with_goals(
            gpx_file_path=gpx_file,
            aid_stations=aid_stations,
            segment_goals=segment_goals,
            start_time="06:00:00"
        )
        
        print("\nTRADITIONAL APPROACH:")
        print(f"Finish Time: {traditional_plan['summary']['estimated_finish_time']}")
        print(f"Strategy: {traditional_plan['summary']['strategy_description']}")
        
        print("\nMULTI-GOAL APPROACH:")
        print(f"Finish Time: {multi_plan['summary']['estimated_finish_time']}")
        print("Segment Strategies:")
        for segment in multi_plan['race_plan']:
            if segment['distance_km'] > 0:
                print(f"  {segment['start_km']:.1f}-{segment['end_km']:.1f}km: {segment['strategy_description']}")
        
    except Exception as e:
        print(f"Comparison test failed: {e}")
    
    finally:
        if os.path.exists(gpx_file):
            os.unlink(gpx_file)


def test_auto_finish_goal():
    """Test the auto-finish goal functionality"""
    print("\n" + "="*60)
    print("TESTING AUTO-FINISH GOAL FUNCTIONALITY")
    print("="*60)
    
    gpx_file = create_test_gpx()
    
    try:
        pace_calc = MultiGoalPaceStrategy()
        
        aid_stations = [
            AidStation(distance_km=25.0, name="Checkpoint", time_minutes=8.0),
        ]
        
        # Test with single intermediate goal + auto finish
        print("\n--- Single Goal + Auto Finish ---")
        single_goal = [
            SegmentGoal(waypoint_km=25.0, target_duration="12:00:00", strategy=-0.3)
        ]
        
        plan = pace_calc.calculate_race_plan_with_goals(
            gpx_file_path=gpx_file,
            aid_stations=aid_stations,
            segment_goals=single_goal,
            start_time="06:00:00",
            target_finish_duration="20:00:00"  # Auto-creates finish goal
        )
        
        print(f"Goals created: {len(plan['summary']['segment_goals'])}")
        for goal in plan['summary']['segment_goals']:
            print(f"  • {goal['name']}: {goal['waypoint_km']:.1f}km within {goal['target_duration']}")
        
        print(f"Finish Time: {plan['summary']['estimated_finish_time']}")
        
        # Test without auto finish (for comparison)
        print("\n--- Single Goal WITHOUT Auto Finish ---")
        plan_no_auto = pace_calc.calculate_race_plan_with_goals(
            gpx_file_path=gpx_file,
            aid_stations=aid_stations,
            segment_goals=single_goal,
            start_time="06:00:00"
            # No target_finish_duration
        )
        
        print(f"Goals created: {len(plan_no_auto['summary']['segment_goals'])}")
        for goal in plan_no_auto['summary']['segment_goals']:
            print(f"  • {goal['name']}: {goal['waypoint_km']:.1f}km within {goal['target_duration']}")
        
        print(f"Finish Time: {plan_no_auto['summary']['estimated_finish_time']}")
        
    except Exception as e:
        print(f"Auto-finish test failed: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if os.path.exists(gpx_file):
            os.unlink(gpx_file)


if __name__ == "__main__":
    test_multi_goal_functionality()
    test_comparison_with_single_goal()
    test_auto_finish_goal()