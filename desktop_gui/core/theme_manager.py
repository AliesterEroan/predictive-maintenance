"""
Theme manager for desktop GUI.
Manages light/dark theme switching and styling with Observer Pattern and asset caching.
"""

import sys
import os
from pathlib import Path
from PIL import Image, ImageOps
import customtkinter as ctk
from typing import Dict, List, Callable, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.theme_config import get_theme, get_customtkinter_theme
from shared.logger import get_logger

logger = get_logger(__name__)


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class DesktopThemeManager:
    """Theme manager for desktop GUI with Observer Pattern and asset caching."""
    
    # Unified design tokens for both themes
    PALETTES = {
        "dark": {
            "bg_primary": "#11111b",
            "bg_secondary": "#181825",
            "bg_tertiary": "#1e1e2e",
            "border_color": "#313244",
            "text_primary": "#cdd6f4",
            "text_secondary": "#a6adc8",
            "accent": "#D0F235",
            "success": "#00FF88",
            "warning": "#FF6B00",
            "error": "#FF4757"
        },
        "light": {
            "bg_primary": "#eff1f5",
            "bg_secondary": "#e6e9ef",
            "bg_tertiary": "#ffffff",
            "border_color": "#dce0e8",
            "text_primary": "#4c4f69",
            "text_secondary": "#6c6f85",
            "accent": "#00A651",
            "success": "#00CC6A",
            "warning": "#FF8C00",
            "error": "#DC2626"
        }
    }
    
    def __init__(self):
        """Initialize desktop theme manager with optimized caching and observers."""
        self.current_theme = "dark"
        self._observers: List[Callable[[str], None]] = []
        self._icon_cache: Dict[str, Dict[str, ctk.CTkImage]] = {}  # {icon_name: {theme: CTkImage}}
        self._color_cache: Dict[str, str] = {}  # Cache for frequently accessed colors
        self._palette_cache: Dict[str, Dict[str, str]] = {}  # Cache for theme palettes
        
        # Initialize assets manager for pre-cached assets
        try:
            from desktop_gui.core.assets_manager import get_assets_manager
            self.assets_manager = get_assets_manager()
            logger.info("Assets manager initialized for theme manager")
        except Exception as e:
            logger.warning(f"Could not initialize assets manager: {e}")
            self.assets_manager = None
        
        logger.info("Desktop Theme Manager initialized with optimized caching and observers")
    
    def set_theme(self, theme: str):
        """
        Set the current theme and notify all observers with cache invalidation.
        
        Args:
            theme: Theme name ('dark' or 'light')
        """
        self.current_theme = theme.lower()
        # Clear caches when theme changes
        self._color_cache.clear()
        self._palette_cache.clear()
        logger.info(f"Theme set to: {self.current_theme}")
        self._notify_observers(self.current_theme)
    
    def register_observer(self, callback: Callable[[str], None]):
        """
        Register an observer to be notified of theme changes.
        
        Args:
            callback: Function to call when theme changes (receives theme name as argument)
        """
        if callback not in self._observers:
            self._observers.append(callback)
            logger.debug(f"Observer registered: {callback.__name__}")
    
    def unregister_observer(self, callback: Callable[[str], None]):
        """
        Unregister an observer.
        
        Args:
            callback: Function to remove from observers
        """
        if callback in self._observers:
            self._observers.remove(callback)
            logger.debug(f"Observer unregistered: {callback.__name__}")
    
    def _notify_observers(self, theme: str):
        """Notify all registered observers of theme change."""
        for observer in self._observers:
            try:
                # Check if observer is a bound method and if its widget still exists
                if hasattr(observer, '__self__') and hasattr(observer.__self__, 'winfo_exists'):
                    if not observer.__self__.winfo_exists():
                        logger.debug(f"Skipping observer for destroyed widget: {observer.__name__}")
                        continue
                observer(theme)
            except Exception as e:
                logger.error(f"Error notifying observer {observer.__name__}: {e}")
    
    def get_current_theme(self) -> str:
        """Get current theme name."""
        return self.current_theme
    
    def get_theme_config(self) -> dict:
        """Get current theme configuration."""
        return get_theme(self.current_theme)
    
    def get_customtkinter_config(self) -> dict:
        """Get CustomTkinter theme configuration."""
        return get_customtkinter_theme(self.current_theme)
    
    def get_color(self, color_name: str) -> str:
        """
        Get a specific color from the current theme palette with caching.
        
        Args:
            color_name: Name of the color (e.g., 'bg_primary', 'accent')
            
        Returns:
            Hex color string
        """
        cache_key = f"{self.current_theme}_{color_name}"
        if cache_key not in self._color_cache:
            palette = self.PALETTES.get(self.current_theme, self.PALETTES["dark"])
            self._color_cache[cache_key] = palette.get(color_name, "#000000")
        return self._color_cache[cache_key]
    
    def get_palette(self) -> Dict[str, str]:
        """
        Get the entire color palette for the current theme with caching.
        
        Returns:
            Dictionary of color name to hex color
        """
        if self.current_theme not in self._palette_cache:
            self._palette_cache[self.current_theme] = self.PALETTES.get(self.current_theme, self.PALETTES["dark"]).copy()
        return self._palette_cache[self.current_theme]
    
    def is_dark_mode(self) -> bool:
        """Check if current theme is dark mode."""
        return self.current_theme == "dark"
    
    def toggle_theme(self) -> str:
        """Toggle between light and dark themes."""
        new_theme = "light" if self.is_dark_mode() else "dark"
        self.set_theme(new_theme)
        return new_theme
    
    def load_icon(self, icon_name: str, size: tuple = (24, 24)) -> ctk.CTkImage:
        """
        Load an icon using explicit ICON_MAPPING with theme-aware resolution.
        
        Args:
            icon_name: Icon key name (e.g., 'monitor', 'database', 'admin_setting')
            size: Target size tuple (width, height)
            
        Returns:
            CustomTkinter CTkImage object
        """
        # Use assets manager with explicit ICON_MAPPING
        if self.assets_manager:
            cached_icon = self.assets_manager.get_icon(icon_name, self.current_theme, size)
            if cached_icon:
                return cached_icon
        
        # Fallback to direct file loading if assets manager fails
        try:
            # Determine filename based on theme using ICON_MAPPING
            from desktop_gui.core.assets_manager import AssetsManager
            icon_key = Path(icon_name).stem
            
            if icon_key in AssetsManager.ICON_MAPPING:
                file_name = AssetsManager.ICON_MAPPING[icon_key][self.current_theme]
            else:
                # Fallback to standard naming convention
                file_name = f"{icon_key}_inverted.png" if self.is_dark_mode() else f"{icon_key}.png"
            
            icon_path = resource_path(f"assets/images/{file_name}")
            
            if not os.path.exists(icon_path):
                logger.warning(f"Icon not found: {icon_path}")
                return self._create_placeholder_icon(size)
            
            # Load image
            img = Image.open(icon_path)
            
            # Resize using LANCZOS for quality
            img = img.resize(size, Image.Resampling.LANCZOS)
            
            # Convert to CTkImage
            ctk_img = ctk.CTkImage(light_image=img, size=size)
            return ctk_img
            
        except Exception as e:
            logger.error(f"Error loading icon {icon_name}: {e}")
            return self._create_placeholder_icon(size)
    
    def load_theme_toggle_icon(self, size: tuple = (24, 24)) -> ctk.CTkImage:
        """
        Load the appropriate theme toggle icon based on current theme.
        
        Args:
            size: Target size tuple (width, height)
            
        Returns:
            CustomTkinter CTkImage object
        """
        if self.is_dark_mode():
            # In dark mode, show light-mode (sun) icon
            return self.load_icon("light-mode.png", size)
        else:
            # In light mode, show dark-mode (moon) icon
            return self.load_icon("dark-mode.png", size)
    
    def _create_placeholder_icon(self, size: tuple) -> ctk.CTkImage:
        """
        Create a placeholder icon when the actual icon is not found.
        
        Args:
            size: Target size tuple (width, height)
            
        Returns:
            CustomTkinter CTkImage object
        """
        try:
            # Create a simple colored square as placeholder
            img = Image.new('RGBA', size, (128, 128, 128, 255))
            return ctk.CTkImage(light_image=img, size=size)
        except Exception as e:
            logger.error(f"Error creating placeholder icon: {e}")
            return None
    
    def clear_caches(self):
        """Clear all theme caches to free memory."""
        self._color_cache.clear()
        self._palette_cache.clear()
        self._icon_cache.clear()
        logger.info("Theme manager caches cleared")
    
    def get_cache_stats(self) -> Dict[str, int]:
        """Get cache statistics for monitoring."""
        return {
            "color_cache_size": len(self._color_cache),
            "palette_cache_size": len(self._palette_cache),
            "icon_cache_size": len(self._icon_cache),
            "total_caches": len(self._color_cache) + len(self._palette_cache) + len(self._icon_cache)
        }
