"""Performance visualization module for creating running analysis charts."""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple

from ..analysis.performance_analyzer import PerformanceAnalyzer
from .themes import ChartTheme, apply_theme, get_theme_by_name, get_distance_colors, get_marker_sizes, format_pace_axis, create_colorbar_legend


class PerformancePlotter:
    """Main plotting class for running performance visualizations."""
    
    def __init__(self, analyzer: PerformanceAnalyzer, theme_name: str = 'professional'):
        """
        Initialize plotter with performance analyzer and theme.
        
        Args:
            analyzer: PerformanceAnalyzer instance with running data
            theme_name: Name of the theme to use for styling
        """
        self.analyzer = analyzer
        self.theme = get_theme_by_name(theme_name)
        apply_theme(self.theme)
        
    def create_pace_elevation_scatter(
        self, 
        output_dir: str = 'output/charts',
        filename: Optional[str] = None,
        show_plot: bool = False,
        interactive: bool = False
    ) -> str:
        """
        Create the main pace vs elevation coefficient scatter plot.
        
        Args:
            output_dir: Directory to save the chart
            filename: Custom filename (auto-generated if None)
            show_plot: Whether to display the plot
            interactive: Whether to create interactive plot features
            
        Returns:
            Path to the saved chart file
        """
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
        
        # Get analysis data
        analysis = self.analyzer.analyze_pace_elevation_relationship()
        if 'error' in analysis:
            raise ValueError(f"Analysis error: {analysis['error']}")
            
        scatter_data = analysis['scatter_data']
        if not scatter_data:
            raise ValueError("No data available for plotting")
            
        # Extract data for plotting
        paces = [d['pace_seconds_per_km'] for d in scatter_data]
        elevations = [d['elevation_coefficient'] for d in scatter_data]
        distances = [d['distance_km'] for d in scatter_data]
        
        # Create figure and axis
        fig, ax = plt.subplots(figsize=self.theme.figure_size)
        
        # Get colors and sizes based on distance
        colors = get_distance_colors(distances, self.theme)
        sizes = get_marker_sizes(distances, self.theme)
        
        # Create scatter plot
        scatter = ax.scatter(
            paces, 
            elevations,
            c=colors,
            s=sizes,
            alpha=self.theme.alpha,
            edgecolors=self.theme.text_color,
            linewidths=0.5
        )
        
        # Customize axes
        ax.set_xlabel('Average Pace (min/km)', fontsize=self.theme.label_font_size, fontweight='bold')
        ax.set_ylabel('Elevation Coefficient (m/km)', fontsize=self.theme.label_font_size, fontweight='bold')
        
        # Format pace axis to show MM:SS
        format_pace_axis(ax, self.theme)
        
        # Create title with summary stats
        total_runs = len(scatter_data)
        date_range = analysis.get('date_range', '')
        title = f'Pace vs Elevation Performance Analysis\n{total_runs} runs'
        if hasattr(self.analyzer, 'df') and not self.analyzer.df.empty:
            start_date = self.analyzer.df['date'].min().strftime('%b %Y')
            end_date = self.analyzer.df['date'].max().strftime('%b %Y')
            if start_date != end_date:
                title += f' • {start_date} to {end_date}'
            else:
                title += f' • {start_date}'
        
        ax.set_title(title, fontsize=self.theme.title_font_size, fontweight='bold', pad=20)
        
        # Add correlation information
        corr_stats = analysis.get('correlation_stats', {})
        correlation = corr_stats.get('correlation', 0)
        if abs(correlation) > 0.1:
            corr_text = f'Correlation: {correlation:.2f} ({corr_stats.get("strength", "").replace("_", " ")})'
            ax.text(0.02, 0.98, corr_text, transform=ax.transAxes, 
                   fontsize=self.theme.tick_font_size, ha='left', va='top',
                   bbox=dict(boxstyle='round,pad=0.3', facecolor=self.theme.background_color, 
                           edgecolor=self.theme.text_color, alpha=0.8))
        
        # Create colorbar legend for distance
        create_colorbar_legend(distances, self.theme, ax, "Distance (km)")
        
        # Add activity type legend if there are mixed types
        activity_counts = analysis.get('activity_counts', {})
        if activity_counts.get('trail', 0) > 0 and activity_counts.get('road', 0) > 0:
            legend_elements = []
            if activity_counts.get('trail', 0) > 0:
                legend_elements.append(mpatches.Patch(color=self.theme.trail_color, 
                                                    label=f'Trail runs ({activity_counts["trail"]})'))
            if activity_counts.get('road', 0) > 0:
                legend_elements.append(mpatches.Patch(color=self.theme.road_color,
                                                    label=f'Road runs ({activity_counts["road"]})'))
            if activity_counts.get('mixed', 0) > 0:
                legend_elements.append(mpatches.Patch(color=self.theme.mixed_color,
                                                    label=f'Mixed runs ({activity_counts["mixed"]})'))
            
            ax.legend(handles=legend_elements, loc='upper left', fontsize=self.theme.legend_font_size)
        
        # Style the plot
        ax.grid(True, alpha=self.theme.grid_alpha, color=self.theme.grid_color)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        # Add interactive features if requested
        if interactive:
            self._add_interactive_features(ax, scatter_data, scatter)
        
        # Adjust layout
        plt.tight_layout()
        
        # Generate filename if not provided
        if not filename:
            today = datetime.now().strftime('%Y-%m-%d')
            activity_type = 'all_runs'
            if activity_counts.get('trail', 0) > 0 and activity_counts.get('road', 0) == 0:
                activity_type = 'trail_runs'
            elif activity_counts.get('road', 0) > 0 and activity_counts.get('trail', 0) == 0:
                activity_type = 'road_runs'
            
            days = ''
            if hasattr(self.analyzer, 'df') and not self.analyzer.df.empty:
                date_range_days = (self.analyzer.df['date'].max() - self.analyzer.df['date'].min()).days
                if date_range_days > 0:
                    days = f'_{date_range_days}_days'
            
            filename = f'pace_elevation_analysis_{activity_type}{days}_{today}.png'
        
        # Save the plot
        filepath = os.path.join(output_dir, filename)
        plt.savefig(filepath, dpi=self.theme.figure_dpi, bbox_inches='tight', 
                   facecolor=self.theme.background_color)
        
        if show_plot:
            plt.show()
        else:
            plt.close()
            
        return filepath
    
    def _add_interactive_features(self, ax, scatter_data: List[Dict], scatter):
        """Add interactive hover tooltips and click features."""
        try:
            import matplotlib.widgets as widgets
            
            # Create annotation for hover tooltips
            annot = ax.annotate('', xy=(0,0), xytext=(20,20), textcoords="offset points",
                              bbox=dict(boxstyle="round", fc="w", alpha=0.8),
                              arrowprops=dict(arrowstyle="->"))
            annot.set_visible(False)
            
            def on_hover(event):
                if event.inaxes == ax:
                    cont, ind = scatter.contains(event)
                    if cont:
                        # Get data for hovered point
                        idx = ind["ind"][0]
                        data = scatter_data[idx]
                        
                        # Create tooltip text
                        text = (f"{data['activity_name']}\n"
                               f"Date: {data['date']}\n"
                               f"Pace: {data['pace_display']}/km\n"
                               f"Distance: {data['distance_km']:.1f}km\n"
                               f"Elevation: {data['elevation_coefficient']:.1f}m/km")
                        
                        annot.xy = (data['pace_seconds_per_km'], data['elevation_coefficient'])
                        annot.set_text(text)
                        annot.set_visible(True)
                        ax.figure.canvas.draw_idle()
                    else:
                        annot.set_visible(False)
                        ax.figure.canvas.draw_idle()
            
            ax.figure.canvas.mpl_connect('motion_notify_event', on_hover)
            
        except ImportError:
            # Interactive features not available
            pass
    
    def create_pace_trend_chart(
        self,
        output_dir: str = 'output/charts',
        filename: Optional[str] = None,
        show_plot: bool = False
    ) -> str:
        """
        Create a pace trend chart over time.
        
        Args:
            output_dir: Directory to save the chart
            filename: Custom filename
            show_plot: Whether to display the plot
            
        Returns:
            Path to the saved chart file
        """
        os.makedirs(output_dir, exist_ok=True)
        
        if self.analyzer.df.empty:
            raise ValueError("No data available for trend analysis")
        
        # Sort by date
        df_sorted = self.analyzer.df.sort_values('date')
        
        fig, ax = plt.subplots(figsize=self.theme.figure_size)
        
        # Plot pace trend
        ax.plot(df_sorted['date'], df_sorted['pace_seconds_per_km'], 
               color=self.theme.primary_color, linewidth=self.theme.line_width,
               marker='o', markersize=4, alpha=self.theme.alpha)
        
        # Format axes
        ax.set_xlabel('Date', fontsize=self.theme.label_font_size, fontweight='bold')
        ax.set_ylabel('Average Pace (min/km)', fontsize=self.theme.label_font_size, fontweight='bold')
        ax.set_title('Pace Trend Over Time', fontsize=self.theme.title_font_size, fontweight='bold')
        
        # Format pace axis
        format_pace_axis(ax, self.theme)
        
        # Style
        ax.grid(True, alpha=self.theme.grid_alpha)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        plt.tight_layout()
        
        if not filename:
            today = datetime.now().strftime('%Y-%m-%d')
            filename = f'pace_trend_{today}.png'
        
        filepath = os.path.join(output_dir, filename)
        plt.savefig(filepath, dpi=self.theme.figure_dpi, bbox_inches='tight')
        
        if show_plot:
            plt.show()
        else:
            plt.close()
            
        return filepath
    
    def create_distance_distribution(
        self,
        output_dir: str = 'output/charts', 
        filename: Optional[str] = None,
        show_plot: bool = False
    ) -> str:
        """
        Create a distance distribution histogram.
        
        Args:
            output_dir: Directory to save the chart
            filename: Custom filename
            show_plot: Whether to display the plot
            
        Returns:
            Path to the saved chart file
        """
        os.makedirs(output_dir, exist_ok=True)
        
        if self.analyzer.df.empty:
            raise ValueError("No data available for distance distribution")
        
        fig, ax = plt.subplots(figsize=self.theme.figure_size)
        
        # Create histogram
        distances = self.analyzer.df['distance_km']
        ax.hist(distances, bins=20, color=self.theme.primary_color, 
               alpha=self.theme.alpha, edgecolor=self.theme.text_color)
        
        # Format axes
        ax.set_xlabel('Distance (km)', fontsize=self.theme.label_font_size, fontweight='bold')
        ax.set_ylabel('Number of Runs', fontsize=self.theme.label_font_size, fontweight='bold')
        ax.set_title('Run Distance Distribution', fontsize=self.theme.title_font_size, fontweight='bold')
        
        # Add statistics
        avg_distance = distances.mean()
        ax.axvline(avg_distance, color=self.theme.accent_color, linestyle='--', 
                  linewidth=self.theme.line_width, label=f'Average: {avg_distance:.1f}km')
        
        ax.legend()
        ax.grid(True, alpha=self.theme.grid_alpha)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        plt.tight_layout()
        
        if not filename:
            today = datetime.now().strftime('%Y-%m-%d')
            filename = f'distance_distribution_{today}.png'
        
        filepath = os.path.join(output_dir, filename)
        plt.savefig(filepath, dpi=self.theme.figure_dpi, bbox_inches='tight')
        
        if show_plot:
            plt.show()
        else:
            plt.close()
            
        return filepath
    
    def create_comprehensive_dashboard(
        self,
        output_dir: str = 'output/charts',
        filename: Optional[str] = None,
        show_plot: bool = False
    ) -> str:
        """
        Create a comprehensive dashboard with multiple visualizations.
        
        Args:
            output_dir: Directory to save the chart
            filename: Custom filename
            show_plot: Whether to display the plot
            
        Returns:
            Path to the saved chart file
        """
        os.makedirs(output_dir, exist_ok=True)
        
        # Create figure with subplots
        fig = plt.figure(figsize=(16, 12))
        
        # Main scatter plot (larger, top)
        ax1 = plt.subplot2grid((3, 2), (0, 0), colspan=2, rowspan=2)
        
        # Get analysis data for main plot
        analysis = self.analyzer.analyze_pace_elevation_relationship()
        scatter_data = analysis['scatter_data']
        
        if scatter_data:
            paces = [d['pace_seconds_per_km'] for d in scatter_data]
            elevations = [d['elevation_coefficient'] for d in scatter_data]
            distances = [d['distance_km'] for d in scatter_data]
            
            colors = get_distance_colors(distances, self.theme)
            sizes = get_marker_sizes(distances, self.theme)
            
            ax1.scatter(paces, elevations, c=colors, s=sizes, alpha=self.theme.alpha)
            ax1.set_xlabel('Average Pace (min/km)', fontweight='bold')
            ax1.set_ylabel('Elevation Coefficient (m/km)', fontweight='bold')
            ax1.set_title('Pace vs Elevation Performance Analysis', fontsize=14, fontweight='bold')
            format_pace_axis(ax1, self.theme)
            ax1.grid(True, alpha=self.theme.grid_alpha)
        
        # Distance distribution (bottom left)
        ax2 = plt.subplot2grid((3, 2), (2, 0))
        if not self.analyzer.df.empty:
            distances = self.analyzer.df['distance_km']
            ax2.hist(distances, bins=15, color=self.theme.primary_color, alpha=self.theme.alpha)
            ax2.set_xlabel('Distance (km)')
            ax2.set_ylabel('Count')
            ax2.set_title('Distance Distribution', fontweight='bold')
            ax2.grid(True, alpha=self.theme.grid_alpha)
        
        # Summary statistics (bottom right)
        ax3 = plt.subplot2grid((3, 2), (2, 1))
        ax3.axis('off')
        
        # Add text summary
        summary = self.analyzer.get_summary_stats()
        if summary:
            summary_text = (
                f"Total Runs: {summary.get('total_runs', 0)}\n"
                f"Total Distance: {summary.get('total_distance_km', 0):.0f} km\n"
                f"Total Time: {summary.get('total_time_hours', 0):.0f} hours\n"
                f"Average Pace: {summary.get('avg_pace_per_km', 'N/A')}\n"
                f"Average Distance: {summary.get('avg_distance_km', 0):.1f} km\n"
                f"Period: {summary.get('date_range', {}).get('days', 0)} days"
            )
            
            ax3.text(0.1, 0.9, summary_text, transform=ax3.transAxes, 
                    fontsize=11, verticalalignment='top',
                    bbox=dict(boxstyle='round,pad=0.5', facecolor=self.theme.background_color,
                             edgecolor=self.theme.text_color))
        
        plt.tight_layout()
        
        if not filename:
            today = datetime.now().strftime('%Y-%m-%d')
            filename = f'running_dashboard_{today}.png'
        
        filepath = os.path.join(output_dir, filename)
        plt.savefig(filepath, dpi=self.theme.figure_dpi, bbox_inches='tight')
        
        if show_plot:
            plt.show()
        else:
            plt.close()
            
        return filepath