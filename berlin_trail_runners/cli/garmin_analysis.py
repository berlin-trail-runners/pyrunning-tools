"""Command-line interface for Garmin running data analysis."""

import os
import sys
import click
import logging
from datetime import datetime, timedelta
from typing import Optional

# Add the parent directory to the path to import local modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from berlin_trail_runners.garmin.authenticator import create_authenticator
from berlin_trail_runners.garmin.data_extractor import GarminDataExtractor
from berlin_trail_runners.garmin.models import ActivityFilter, ActivityType, parse_activity_type
from berlin_trail_runners.analysis.performance_analyzer import PerformanceAnalyzer
from berlin_trail_runners.visualization.plotters import PerformancePlotter


def setup_logging(verbose: bool = False):
    """Set up logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('garmin_analysis.log')
        ]
    )


@click.command()
@click.option('--days', default=30, help='Number of days back to analyze (default: 30)')
@click.option('--type', 'activity_type', default='all', 
              type=click.Choice(['all', 'trail', 'road', 'running'], case_sensitive=False),
              help='Type of runs to include (default: all)')
@click.option('--min-distance', type=float, help='Minimum distance in km')
@click.option('--max-distance', type=float, help='Maximum distance in km')
@click.option('--output-dir', default='output', help='Output directory for charts and data (default: output)')
@click.option('--theme', default='professional',
              type=click.Choice(['professional', 'dark', 'minimal', 'high_contrast'], case_sensitive=False),
              help='Chart theme (default: professional)')
@click.option('--interactive', is_flag=True, help='Enable interactive plot features')
@click.option('--show-plot', is_flag=True, help='Display plots in addition to saving them')
@click.option('--verbose', is_flag=True, help='Enable verbose logging')
@click.option('--email', help='Garmin Connect email (or set GARMIN_EMAIL env var)')
@click.option('--password', help='Garmin Connect password (or set GARMIN_PASSWORD env var)')
@click.option('--export-data', is_flag=True, help='Export raw data to CSV')
@click.option('--create-dashboard', is_flag=True, help='Create comprehensive dashboard view')
@click.option('--remove-outliers', is_flag=True, help='Remove pace outliers from analysis')
@click.option('--outlier-percentile', default=95.0, type=float, help='Percentile threshold for outlier removal (default: 95.0)')
def main(days: int, activity_type: str, min_distance: Optional[float], max_distance: Optional[float],
         output_dir: str, theme: str, interactive: bool, show_plot: bool, verbose: bool,
         email: Optional[str], password: Optional[str], export_data: bool, create_dashboard: bool,
         remove_outliers: bool, outlier_percentile: float):
    """
    Analyze Garmin running data and create pace vs elevation visualizations.
    
    This tool extracts running activities from Garmin Connect, analyzes the relationship
    between pace and elevation coefficient, and creates visualizations showing how
    terrain affects your running performance.
    
    Examples:
    
    Basic analysis of last 30 days:
    python -m berlin_trail_runners.cli.garmin_analysis
    
    Trail runs only, last 60 days:
    python -m berlin_trail_runners.cli.garmin_analysis --days 60 --type trail
    
    Runs over 10km with dark theme:
    python -m berlin_trail_runners.cli.garmin_analysis --min-distance 10 --theme dark
    
    Remove pace outliers (slowest 5%):
    python -m berlin_trail_runners.cli.garmin_analysis --remove-outliers
    """
    # Set up logging
    setup_logging(verbose)
    logger = logging.getLogger(__name__)
    
    try:
        # Print welcome message
        click.echo(f"\n🏃 Garmin Running Performance Analysis")
        click.echo(f"{'='*50}")
        click.echo(f"Analyzing last {days} days of {activity_type} runs")
        if min_distance or max_distance:
            distance_filter = f"Distance filter: "
            if min_distance:
                distance_filter += f">= {min_distance}km"
            if max_distance:
                if min_distance:
                    distance_filter += f" and "
                distance_filter += f"<= {max_distance}km"
            click.echo(f"{distance_filter}")
        click.echo(f"Output directory: {output_dir}")
        click.echo(f"Theme: {theme}")
        if remove_outliers:
            click.echo(f"Outlier removal: Remove slowest {100-outlier_percentile:.1f}% (>{outlier_percentile:.1f}th percentile)")
        click.echo()
        
        # Step 1: Authentication
        click.echo("🔐 Authenticating with Garmin Connect...")
        try:
            authenticator = create_authenticator(email, password)
            click.echo("✅ Successfully authenticated to Garmin Connect")
        except Exception as e:
            click.echo(f"❌ Authentication failed: {e}")
            logger.error(f"Authentication error: {e}")
            sys.exit(1)
        
        # Step 2: Data extraction
        click.echo(f"\n📊 Extracting running data...")
        try:
            extractor = GarminDataExtractor(authenticator)
            
            # Create activity filter
            activity_filter = ActivityFilter(
                days_back=days,
                activity_types=[parse_activity_type(activity_type)],
                min_distance_km=min_distance,
                max_distance_km=max_distance
            )
            
            activities = extractor.extract_run_activities(activity_filter)
            click.echo(f"✅ Extracted {len(activities)} running activities")
            
            if not activities:
                click.echo("⚠️  No activities found matching the criteria")
                click.echo("Try adjusting your filters (date range, activity type, distance)")
                sys.exit(0)
                
        except Exception as e:
            click.echo(f"❌ Data extraction failed: {e}")
            logger.error(f"Data extraction error: {e}")
            sys.exit(1)
        
        # Step 3: Analysis
        click.echo(f"\n🔍 Analyzing performance data...")
        try:
            analyzer = PerformanceAnalyzer(activities, remove_outliers=remove_outliers, outlier_percentile=outlier_percentile)
            summary_stats = analyzer.get_summary_stats()
            
            click.echo(f"✅ Analysis complete:")
            click.echo(f"   • Total runs: {summary_stats.get('total_runs', 0)}")
            click.echo(f"   • Total distance: {summary_stats.get('total_distance_km', 0):.1f} km")
            click.echo(f"   • Average pace: {summary_stats.get('avg_pace_per_km', 'N/A')}")
            click.echo(f"   • Average distance: {summary_stats.get('avg_distance_km', 0):.1f} km")
            click.echo(f"   • Date range: {summary_stats.get('date_range', {}).get('days', 0)} days")
            
            # Show outlier removal information
            if remove_outliers and 'outlier_removal' in summary_stats:
                outlier_info = summary_stats['outlier_removal']
                click.echo(f"   • Outliers removed: {outlier_info['removed_count']} out of {outlier_info['original_count']} runs")
                click.echo(f"   • Threshold pace: {outlier_info['threshold_pace_display']} (>{outlier_info['percentile_threshold']:.1f}th percentile)")
            
        except Exception as e:
            click.echo(f"❌ Analysis failed: {e}")
            logger.error(f"Analysis error: {e}")
            sys.exit(1)
        
        # Step 4: Visualization
        click.echo(f"\n📈 Creating visualizations...")
        try:
            plotter = PerformancePlotter(analyzer, theme)
            
            # Create main pace vs elevation chart
            chart_path = plotter.create_pace_elevation_scatter(
                output_dir=os.path.join(output_dir, 'charts'),
                show_plot=show_plot,
                interactive=interactive
            )
            click.echo(f"✅ Main chart saved: {chart_path}")
            
            # Create dashboard if requested
            if create_dashboard:
                dashboard_path = plotter.create_comprehensive_dashboard(
                    output_dir=os.path.join(output_dir, 'charts'),
                    show_plot=show_plot
                )
                click.echo(f"✅ Dashboard saved: {dashboard_path}")
            
        except Exception as e:
            click.echo(f"❌ Visualization failed: {e}")
            logger.error(f"Visualization error: {e}")
            sys.exit(1)
        
        # Step 5: Data export (always export detailed CSV)
        click.echo(f"\n💾 Exporting data...")
        try:
            data_dir = os.path.join(output_dir, 'data')
            os.makedirs(data_dir, exist_ok=True)
            
            today = datetime.now().strftime('%Y-%m-%d')
            
            # Export main detailed CSV with all run information
            csv_path = os.path.join(data_dir, f'detailed_run_data_{today}.csv')
            analyzer.export_to_csv(csv_path)
            click.echo(f"✅ Detailed run data exported: {csv_path}")
            
            # Export outliers CSV if outliers were removed
            if remove_outliers:
                outliers_csv_path = os.path.join(data_dir, f'removed_outliers_{today}.csv')
                analyzer.export_outliers_to_csv(outliers_csv_path)
                click.echo(f"✅ Outliers data exported: {outliers_csv_path}")
            
            # Legacy export for backward compatibility
            if export_data:
                legacy_csv_path = os.path.join(data_dir, f'run_data_export_{today}.csv')
                analyzer.export_to_csv(legacy_csv_path)
                click.echo(f"✅ Legacy export: {legacy_csv_path}")
                
        except Exception as e:
            click.echo(f"❌ Data export failed: {e}")
            logger.error(f"Data export error: {e}")
        
        # Step 6: Summary report
        click.echo(f"\n📋 Generating summary report...")
        try:
            report_dir = os.path.join(output_dir, 'reports')
            os.makedirs(report_dir, exist_ok=True)
            
            today = datetime.now().strftime('%Y-%m-%d')
            report_path = os.path.join(report_dir, f'performance_summary_{today}.txt')
            
            # Generate comprehensive analysis
            comprehensive_analysis = analyzer.generate_comprehensive_analysis()
            
            with open(report_path, 'w') as f:
                f.write("GARMIN RUNNING PERFORMANCE ANALYSIS REPORT\n")
                f.write("=" * 50 + "\n\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Analysis period: {days} days\n")
                f.write(f"Activity type filter: {activity_type}\n")
                if min_distance or max_distance:
                    f.write(f"Distance filter: {min_distance or 0}km - {max_distance or '∞'}km\n")
                if remove_outliers:
                    f.write(f"Outlier removal: >{outlier_percentile:.1f}th percentile\n")
                f.write("\n")
                
                # Summary statistics
                f.write("SUMMARY STATISTICS\n")
                f.write("-" * 20 + "\n")
                summary = comprehensive_analysis.get('summary', {})
                f.write(f"Total activities: {summary.get('total_activities', 0)}\n")
                f.write(f"Date range: {summary.get('date_range_days', 0)} days\n")
                f.write(f"Activities per week: {summary.get('activities_per_week', 0):.1f}\n")
                
                # Add outlier removal information
                if remove_outliers:
                    outlier_report = analyzer.get_outlier_report()
                    if outlier_report:
                        f.write(f"\nOUTLIER REMOVAL\n")
                        f.write("-" * 15 + "\n")
                        f.write(f"Removed activities: {outlier_report['removed_count']}\n")
                        f.write(f"Remaining activities: {outlier_report['remaining_count']}\n")
                        f.write(f"Threshold pace: {outlier_report['threshold_pace_display']}\n")
                        f.write(f"Percentile threshold: {outlier_report['percentile_threshold']:.1f}%\n")
                        
                        if outlier_report['removed_activities']:
                            f.write("\nRemoved activities:\n")
                            for activity in outlier_report['removed_activities']:
                                f.write(f"  • {activity['name']} ({activity['date']}) - {activity['pace_display']}/km, {activity['distance_km']:.1f}km\n")
                f.write("\n")
                
                # Pace metrics
                pace_metrics = comprehensive_analysis.get('pace_metrics', {})
                if pace_metrics:
                    f.write("PACE ANALYSIS\n")
                    f.write("-" * 15 + "\n")
                    avg_pace = pace_metrics.get('average_pace_seconds_per_km', 0)
                    f.write(f"Average pace: {int(avg_pace // 60):02d}:{int(avg_pace % 60):02d} min/km\n")
                    fastest_pace = pace_metrics.get('fastest_pace_seconds_per_km', 0)
                    f.write(f"Fastest pace: {int(fastest_pace // 60):02d}:{int(fastest_pace % 60):02d} min/km\n")
                    slowest_pace = pace_metrics.get('slowest_pace_seconds_per_km', 0)
                    f.write(f"Slowest pace: {int(slowest_pace // 60):02d}:{int(slowest_pace % 60):02d} min/km\n\n")
                
                # Distance metrics
                distance_metrics = comprehensive_analysis.get('distance_metrics', {})
                if distance_metrics:
                    f.write("DISTANCE ANALYSIS\n")
                    f.write("-" * 18 + "\n")
                    f.write(f"Total distance: {distance_metrics.get('total_distance_km', 0):.1f} km\n")
                    f.write(f"Average distance: {distance_metrics.get('average_distance_km', 0):.1f} km\n")
                    f.write(f"Longest run: {distance_metrics.get('longest_run_km', 0):.1f} km\n\n")
                
                # Elevation analysis
                elevation_metrics = comprehensive_analysis.get('elevation_metrics', {})
                if elevation_metrics:
                    f.write("ELEVATION ANALYSIS\n")
                    f.write("-" * 19 + "\n")
                    f.write(f"Average elevation coefficient: {elevation_metrics.get('average_elevation_coefficient', 0):.1f} m/km\n")
                    f.write(f"Max elevation coefficient: {elevation_metrics.get('max_elevation_coefficient', 0):.1f} m/km\n")
                    f.write(f"Total ascent: {elevation_metrics.get('total_ascent_m', 0):.0f} m\n")
                    f.write(f"Total descent: {elevation_metrics.get('total_descent_m', 0):.0f} m\n\n")
                
                # Correlation analysis
                correlation_analysis = comprehensive_analysis.get('correlation_analysis', {})
                if correlation_analysis:
                    f.write("PACE-ELEVATION CORRELATION\n")
                    f.write("-" * 28 + "\n")
                    corr = correlation_analysis.get('correlation', 0)
                    strength = correlation_analysis.get('strength', 'unknown')
                    f.write(f"Correlation coefficient: {corr:.3f}\n")
                    f.write(f"Relationship strength: {strength.replace('_', ' ')}\n")
                    f.write(f"Sample size: {correlation_analysis.get('sample_size', 0)} runs\n\n")
            
            click.echo(f"✅ Report saved: {report_path}")
            
        except Exception as e:
            click.echo(f"❌ Report generation failed: {e}")
            logger.error(f"Report generation error: {e}")
        
        # Final success message
        click.echo(f"\n🎉 Analysis complete!")
        click.echo(f"📁 All outputs saved to: {output_dir}")
        click.echo(f"📈 Main visualization: {chart_path}")
        
        # Provide insights
        try:
            pace_elevation_analysis = comprehensive_analysis.get('pace_elevation_analysis', {})
            correlation_stats = pace_elevation_analysis.get('correlation_stats', {})
            correlation = correlation_stats.get('correlation', 0)
            
            if abs(correlation) > 0.3:
                direction = "positive" if correlation > 0 else "negative"
                strength = correlation_stats.get('strength', '').replace('_', ' ')
                click.echo(f"\n💡 Insight: Found {strength} {direction} correlation between pace and elevation")
                if correlation > 0:
                    click.echo("   Higher elevation typically leads to slower paces")
                else:
                    click.echo("   Interesting: faster paces on higher elevation runs!")
            
        except:
            pass  # Don't fail on insight generation
            
    except KeyboardInterrupt:
        click.echo(f"\n\n⚠️  Analysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        click.echo(f"\n❌ Unexpected error: {e}")
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()