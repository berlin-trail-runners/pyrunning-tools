"""Chart themes and styling configurations for performance visualizations."""

from typing import Dict, Any, Tuple
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from dataclasses import dataclass


@dataclass
class ChartTheme:
    """Chart theme configuration with colors, fonts, and styling options."""
    
    # Color schemes
    primary_color: str
    secondary_color: str
    accent_color: str
    background_color: str
    text_color: str
    grid_color: str
    
    # Color maps for distance scaling
    distance_colormap: str
    trail_color: str
    road_color: str
    mixed_color: str
    
    # Typography
    title_font_size: int
    label_font_size: int
    tick_font_size: int
    legend_font_size: int
    font_family: str
    
    # Chart styling
    figure_dpi: int
    figure_size: Tuple[float, float]
    alpha: float
    marker_size_base: int
    marker_size_scale: float
    line_width: float
    
    # Grid and styling
    grid_alpha: float
    spine_width: float
    show_grid: bool


# Professional theme for presentations and reports
PROFESSIONAL_THEME = ChartTheme(
    # Colors
    primary_color='#2E86AB',      # Professional blue
    secondary_color='#A23B72',    # Accent purple
    accent_color='#F18F01',       # Orange highlight
    background_color='#FFFFFF',   # White background
    text_color='#2D3436',         # Dark gray text
    grid_color='#DDD',            # Light gray grid
    
    # Distance colormap
    distance_colormap='viridis',  # Blue to yellow gradient
    trail_color='#27AE60',        # Green for trail
    road_color='#E74C3C',         # Red for road  
    mixed_color='#95A5A6',        # Gray for mixed
    
    # Typography
    title_font_size=16,
    label_font_size=12,
    tick_font_size=10,
    legend_font_size=10,
    font_family='sans-serif',
    
    # Chart styling
    figure_dpi=300,
    figure_size=(12, 8),
    alpha=0.7,
    marker_size_base=50,
    marker_size_scale=5.0,
    line_width=1.5,
    
    # Grid
    grid_alpha=0.3,
    spine_width=1.0,
    show_grid=True
)


# Dark theme for screen viewing
DARK_THEME = ChartTheme(
    # Colors
    primary_color='#74B9FF',      # Light blue
    secondary_color='#FD79A8',    # Pink
    accent_color='#FDCB6E',       # Yellow
    background_color='#2D3436',   # Dark gray
    text_color='#DDD',            # Light gray text
    grid_color='#636E72',         # Medium gray grid
    
    # Distance colormap
    distance_colormap='plasma',   # Purple to yellow gradient
    trail_color='#00B894',        # Bright green
    road_color='#FF7675',         # Coral red
    mixed_color='#A29BFE',        # Light purple
    
    # Typography  
    title_font_size=16,
    label_font_size=12,
    tick_font_size=10,
    legend_font_size=10,
    font_family='sans-serif',
    
    # Chart styling
    figure_dpi=300,
    figure_size=(12, 8),
    alpha=0.8,
    marker_size_base=50,
    marker_size_scale=5.0,
    line_width=1.5,
    
    # Grid
    grid_alpha=0.4,
    spine_width=1.0,
    show_grid=True
)


# High contrast theme for accessibility
HIGH_CONTRAST_THEME = ChartTheme(
    # Colors
    primary_color='#000000',      # Black
    secondary_color='#FF0000',    # Red
    accent_color='#0000FF',       # Blue
    background_color='#FFFFFF',   # White
    text_color='#000000',         # Black text
    grid_color='#808080',         # Medium gray grid
    
    # Distance colormap
    distance_colormap='gray',     # Grayscale
    trail_color='#00FF00',        # Bright green
    road_color='#FF0000',         # Bright red
    mixed_color='#0000FF',        # Bright blue
    
    # Typography
    title_font_size=18,
    label_font_size=14,
    tick_font_size=12,
    legend_font_size=12,
    font_family='sans-serif',
    
    # Chart styling
    figure_dpi=300,
    figure_size=(12, 8),
    alpha=1.0,
    marker_size_base=60,
    marker_size_scale=6.0,
    line_width=2.0,
    
    # Grid
    grid_alpha=0.5,
    spine_width=2.0,
    show_grid=True
)


# Minimal theme for clean presentations
MINIMAL_THEME = ChartTheme(
    # Colors
    primary_color='#34495E',      # Dark blue-gray
    secondary_color='#E67E22',    # Orange
    accent_color='#3498DB',       # Blue
    background_color='#FFFFFF',   # White
    text_color='#2C3E50',         # Dark gray
    grid_color='#ECF0F1',         # Very light gray
    
    # Distance colormap
    distance_colormap='Blues',    # Blue gradient
    trail_color='#27AE60',        # Green
    road_color='#E74C3C',         # Red
    mixed_color='#95A5A6',        # Gray
    
    # Typography
    title_font_size=14,
    label_font_size=11,
    tick_font_size=9,
    legend_font_size=9,
    font_family='sans-serif',
    
    # Chart styling
    figure_dpi=300,
    figure_size=(10, 6),
    alpha=0.6,
    marker_size_base=40,
    marker_size_scale=4.0,
    line_width=1.0,
    
    # Grid
    grid_alpha=0.2,
    spine_width=0.5,
    show_grid=False
)


# Available themes dictionary
THEMES = {
    'professional': PROFESSIONAL_THEME,
    'dark': DARK_THEME,
    'high_contrast': HIGH_CONTRAST_THEME,
    'minimal': MINIMAL_THEME
}


def apply_theme(theme: ChartTheme):
    """
    Apply a chart theme to matplotlib settings.
    
    Args:
        theme: ChartTheme object with styling configuration
    """
    # Set matplotlib style parameters
    plt.rcParams.update({
        'figure.facecolor': theme.background_color,
        'axes.facecolor': theme.background_color,
        'axes.edgecolor': theme.text_color,
        'axes.labelcolor': theme.text_color,
        'xtick.color': theme.text_color,
        'ytick.color': theme.text_color,
        'text.color': theme.text_color,
        'font.family': theme.font_family,
        'font.size': theme.tick_font_size,
        'axes.titlesize': theme.title_font_size,
        'axes.labelsize': theme.label_font_size,
        'xtick.labelsize': theme.tick_font_size,
        'ytick.labelsize': theme.tick_font_size,
        'legend.fontsize': theme.legend_font_size,
        'figure.dpi': theme.figure_dpi,
        'savefig.dpi': theme.figure_dpi,
        'axes.grid': theme.show_grid,
        'grid.alpha': theme.grid_alpha,
        'grid.color': theme.grid_color,
        'axes.linewidth': theme.spine_width
    })


def get_distance_colors(distances: list, theme: ChartTheme, normalize: bool = True) -> list:
    """
    Generate colors for distance values using the theme's colormap.
    
    Args:
        distances: List of distance values
        theme: ChartTheme object
        normalize: Whether to normalize distances to 0-1 range
        
    Returns:
        List of colors corresponding to distance values
    """
    if not distances:
        return []
        
    # Get colormap
    cmap = plt.get_cmap(theme.distance_colormap)
    
    if normalize:
        # Normalize distances to 0-1 range
        min_dist = min(distances)
        max_dist = max(distances)
        if max_dist == min_dist:
            normalized = [0.5] * len(distances)
        else:
            normalized = [(d - min_dist) / (max_dist - min_dist) for d in distances]
    else:
        normalized = distances
        
    return [cmap(d) for d in normalized]


def get_marker_sizes(distances: list, theme: ChartTheme) -> list:
    """
    Generate marker sizes based on distance values.
    
    Args:
        distances: List of distance values
        theme: ChartTheme object
        
    Returns:
        List of marker sizes
    """
    if not distances:
        return []
        
    # Normalize distances and scale to marker sizes
    min_dist = min(distances)
    max_dist = max(distances)
    
    if max_dist == min_dist:
        return [theme.marker_size_base] * len(distances)
    
    sizes = []
    for dist in distances:
        # Normalize to 0-1, then scale
        normalized = (dist - min_dist) / (max_dist - min_dist)
        size = theme.marker_size_base + (normalized * theme.marker_size_scale * 10)
        sizes.append(size)
        
    return sizes


def create_colorbar_legend(distances: list, theme: ChartTheme, ax, label: str = "Distance (km)"):
    """
    Create a colorbar legend for distance-based coloring.
    
    Args:
        distances: List of distance values
        theme: ChartTheme object
        ax: Matplotlib axes object
        label: Label for the colorbar
    """
    import matplotlib.patches as patches
    
    if not distances:
        return
        
    # Create colormap normalization
    min_dist = min(distances)
    max_dist = max(distances)
    norm = plt.Normalize(vmin=min_dist, vmax=max_dist)
    
    # Create colorbar
    cmap = plt.get_cmap(theme.distance_colormap)
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])
    
    cbar = plt.colorbar(sm, ax=ax, shrink=0.8, aspect=20)
    cbar.set_label(label, fontsize=theme.label_font_size)
    cbar.ax.tick_params(labelsize=theme.tick_font_size)


def format_pace_axis(ax, theme: ChartTheme):
    """
    Format pace axis to show MM:SS format instead of seconds.
    
    Args:
        ax: Matplotlib axes object
        theme: ChartTheme object
    """
    # Custom formatter for pace values
    def pace_formatter(x, pos):
        minutes = int(x // 60)
        seconds = int(x % 60)
        return f"{minutes:02d}:{seconds:02d}"
    
    from matplotlib.ticker import FuncFormatter
    ax.xaxis.set_major_formatter(FuncFormatter(pace_formatter))


def get_theme_by_name(theme_name: str) -> ChartTheme:
    """
    Get theme by name with fallback to professional theme.
    
    Args:
        theme_name: Name of the theme to retrieve
        
    Returns:
        ChartTheme object
    """
    return THEMES.get(theme_name.lower(), PROFESSIONAL_THEME)


def list_available_themes() -> list:
    """
    Get list of available theme names.
    
    Returns:
        List of theme name strings
    """
    return list(THEMES.keys())