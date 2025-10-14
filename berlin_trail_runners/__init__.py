"""
Berlin Trail Runners - Running tools for pace strategy, race planning, and Garmin data analysis
"""

from .pace_strategy import PaceStrategy, AidStation, SegmentGoal, MultiGoalPaceStrategy

# Garmin analysis modules
from .garmin import GarminAuthenticator, GarminDataExtractor, RunActivity, ActivityFilter
from .analysis import PerformanceAnalyzer
from .visualization import PerformancePlotter, ChartTheme

__version__ = "0.2.0"
__all__ = [
    # Pace strategy tools
    "PaceStrategy", "AidStation", "SegmentGoal", "MultiGoalPaceStrategy",
    # Garmin analysis tools
    "GarminAuthenticator", "GarminDataExtractor", "RunActivity", "ActivityFilter",
    "PerformanceAnalyzer", "PerformancePlotter", "ChartTheme"
]