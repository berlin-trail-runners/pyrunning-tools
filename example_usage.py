#!/usr/bin/env python3
"""
Example usage of Berlin Trail Runners pace strategy tools
"""

from berlin_trail_runners import PaceStrategy, AidStation
import json


def main():
    # Initialize pace strategy calculator
    pace_calc = PaceStrategy()
    
    # Define aid stations (example for a 100km race)
    aid_stations = [
        AidStation(distance_km=10.0, name="Village Aid", time_minutes=5.0),
        AidStation(distance_km=25.0, name="Forest Station", time_minutes=8.0),
        AidStation(distance_km=42.0, name="Mountain Top", time_minutes=10.0),
        AidStation(distance_km=60.0, name="Valley Station", time_minutes=8.0),
        AidStation(distance_km=80.0, name="Final Push", time_minutes=5.0),
    ]
    
    # Example: Calculate race plan with different strategies
    strategies = [
        {"strategy": 0.0, "name": "Neutral Pace"},
        {"strategy": -0.5, "name": "Moderate Negative Split"},
        {"strategy": 0.3, "name": "Light Positive Split"}
    ]
    
    gpx_file = "race_route.gpx"  # Replace with actual GPX file path
    
    print("Berlin Trail Runners - Pace Strategy Calculator")
    print("=" * 50)
    
    for strategy_info in strategies:
        print(f"\n{strategy_info['name']} (Strategy: {strategy_info['strategy']})")
        print("-" * 30)
        
        try:
            # Calculate race plan
            plan = pace_calc.calculate_race_plan(
                gpx_file_path=gpx_file,
                aid_stations=aid_stations,
                strategy=strategy_info["strategy"],
                target_pace_per_km="06:30",  # 6:30 per km target
                start_time="06:00:00"
            )
            
            # Print summary
            summary = plan['summary']
            print(f"Total Distance: {summary['total_distance_km']:.1f} km")
            print(f"Average Pace: {summary['average_pace_per_km']} min/km")
            print(f"Strategy: {summary['strategy_description']}")
            print(f"Estimated Finish: {summary['estimated_finish_time']}")
            print(f"Total Running Time: {summary['total_running_time']}")
            
            # Print first few segments as example
            print("\nFirst 3 Segments:")
            for i, segment in enumerate(plan['race_plan'][:3]):
                print(f"  {segment['start_km']:.1f}-{segment['end_km']:.1f}km: "
                      f"{segment['pace_per_km']} pace, "
                      f"arrive at {segment['arrival_time']}")
                if segment['aid_station']:
                    print(f"    Aid Station: {segment['aid_station']} "
                          f"({segment['aid_time_minutes']:.0f} min)")
        
        except FileNotFoundError:
            print("Please provide a valid GPX file path to see results")
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()