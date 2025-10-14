#!/usr/bin/env python3
"""
Simple runner script for Garmin analysis tool.

This script provides an easy way to run the Garmin analysis without
needing to remember the full module path.

Usage:
    python run_garmin_analysis.py [options]
    
Examples:
    python run_garmin_analysis.py --days 30 --type trail
    python run_garmin_analysis.py --help
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

from berlin_trail_runners.cli.garmin_analysis import main

if __name__ == '__main__':
    main()