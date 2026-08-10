"""
Theme configuration for Industry 4.0 Predictive Maintenance System.
Supports light and dark modes with Catppuccin aesthetic.
"""

# Dark Mode (Catppuccin Mocha)
DARK_THEME = {
    "name": "dark",
    "background_primary": "#11111b",  # Main window background
    "background_secondary": "#181825",  # Secondary background
    "container_fill": "#1e1e2e",  # Container/card frames
    "container_fill_alt": "#181825",  # Alternative container
    "border_color": "#313244",  # Borders
    "accent_primary": "#D0F235",  # Electric Lime / Neon Yellow
    "accent_secondary": "#CCFF00",  # Alternative Neon Yellow
    "accent_danger": "#FF6B00",  # Neon Amber/Orange
    "accent_warning": "#FFA500",
    "accent_success": "#00FF88",
    "text_primary": "#cdd6f4",  # Primary text
    "text_secondary": "#a6adc8",  # Secondary text
    "text_disabled": "#6c7086",  # Disabled text
    "text_inverse": "#11111b",  # Inverse text
    "shadow": "rgba(0, 0, 0, 0.3)",
    "glass_opacity": 0.85,
    "border_radius": 12,
    "border_radius_large": 16,
    "border_radius_small": 8
}

# Light Mode (Catppuccin Latte)
LIGHT_THEME = {
    "name": "light",
    "background_primary": "#eff1f5",  # Main window background
    "background_secondary": "#e6e9ef",  # Secondary background
    "container_fill": "#ffffff",  # Container/card frames
    "container_fill_alt": "#e6e9ef",  # Alternative container
    "border_color": "#ccd0da",  # Borders
    "accent_primary": "#00A651",  # Green
    "accent_secondary": "#00C853",
    "accent_danger": "#FF5722",  # Orange
    "accent_warning": "#FF9800",
    "accent_success": "#4CAF50",
    "text_primary": "#4c4f69",  # Primary text
    "text_secondary": "#6c6f85",  # Secondary text
    "text_disabled": "#9ca0b0",  # Disabled text
    "text_inverse": "#eff1f5",  # Inverse text
    "shadow": "rgba(0, 0, 0, 0.1)",
    "glass_opacity": 0.95,
    "border_radius": 12,
    "border_radius_large": 16,
    "border_radius_small": 8
}

# Theme mapping
THEMES = {
    "dark": DARK_THEME,
    "light": LIGHT_THEME
}

# CustomTkinter Theme Mapping (for Desktop GUI)
CUSTOMTKINTER_DARK_THEME = {
    "fg_color": "#0F1115",
    "fg_color_frame": "#1B1E24",
    "fg_color_button": "#D0F235",
    "fg_color_button_hover": "#E0F345",
    "text_color": "#FFFFFF",
    "text_color_button": "#0F1115",
    "border_color": "#2C303B",
    "progress_color": "#D0F235"
}

CUSTOMTKINTER_LIGHT_THEME = {
    "fg_color": "#F5F5F7",
    "fg_color_frame": "#FFFFFF",
    "fg_color_button": "#00A651",
    "fg_color_button_hover": "#00B857",
    "text_color": "#1A1A1A",
    "text_color_button": "#FFFFFF",
    "border_color": "#E0E0E0",
    "progress_color": "#00A651"
}

# Plotly Dark Template (for Web Dashboard)
PLOTLY_DARK_TEMPLATE = {
    "layout": {
        "paper_bgcolor": "#0F1115",
        "plot_bgcolor": "#121418",
        "font": {"color": "#FFFFFF"},
        "xaxis": {
            "gridcolor": "#2C303B",
            "zerolinecolor": "#2C303B"
        },
        "yaxis": {
            "gridcolor": "#2C303B",
            "zerolinecolor": "#2C303B"
        }
    }
}

# Plotly Light Template
PLOTLY_LIGHT_TEMPLATE = {
    "layout": {
        "paper_bgcolor": "#F5F5F7",
        "plot_bgcolor": "#FFFFFF",
        "font": {"color": "#1A1A1A"},
        "xaxis": {
            "gridcolor": "#E0E0E0",
            "zerolinecolor": "#E0E0E0"
        },
        "yaxis": {
            "gridcolor": "#E0E0E0",
            "zerolinecolor": "#E0E0E0"
        }
    }
}


def get_theme(theme_name: str = "dark") -> dict:
    """Get theme configuration by name."""
    return THEMES.get(theme_name.lower(), DARK_THEME)


def get_customtkinter_theme(theme_name: str = "dark") -> dict:
    """Get CustomTkinter theme configuration."""
    if theme_name.lower() == "light":
        return CUSTOMTKINTER_LIGHT_THEME
    return CUSTOMTKINTER_DARK_THEME


def get_plotly_template(theme_name: str = "dark") -> dict:
    """Get Plotly template configuration."""
    if theme_name.lower() == "light":
        return PLOTLY_LIGHT_TEMPLATE
    return PLOTLY_DARK_TEMPLATE
