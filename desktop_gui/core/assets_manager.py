"""
Assets Manager for desktop GUI.
Simplified asset loading using _inverted naming convention for theme switching.
"""

import sys
import os
from pathlib import Path
from PIL import Image
from typing import Dict, Optional, Tuple
import customtkinter as ctk

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.logger import get_logger

logger = get_logger(__name__)


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller."""
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class AssetsManager:
    """Manages icon assets with simplified _inverted naming convention and optimized caching."""
    
    # Explicit icon mapping for clarity and validation
    ICON_MAPPING = {
        "admin_setting": {"light": "admin_setting.png", "dark": "admin_setting_inverted.png"},
        "browser": {"light": "browser.png", "dark": "browser_inverted.png"},
        "chat-ai": {"light": "chat-ai.png", "dark": "chat-ai_inverted.png"},
        "dark-mode": {"light": "dark-mode.png", "dark": "dark-mode_inverted.png"},
        "database": {"light": "database.png", "dark": "database_inverted.png"},
        "factory": {"light": "factory.png", "dark": "factory_inverted.png"},
        "generative": {"light": "generative.png", "dark": "generative_inverted.png"},
        "light-mode": {"light": "light-mode.png", "dark": "light-mode_inverted.png"},
        "logs": {"light": "logs.png", "dark": "logs_inverted.png"},
        "monitor": {"light": "monitor.png", "dark": "monitor_inverted.png"},
        "no-connection": {"light": "no-connection.png", "dark": "no-connection_inverted.png"},
        "predictions": {"light": "predictions.png", "dark": "predictions_inverted.png"},
        "settings": {"light": "settings.png", "dark": "settings_inverted.png"},
        "sign-out": {"light": "sign-out.png", "dark": "sign-out_inverted.png"},
        "training": {"light": "training.png", "dark": "training_inverted.png"},
        "maintenance": {"light": "maintenance.png", "dark": "maintenance_inverted.png"},
    }
    
    def __init__(self):
        """Initialize assets manager with optimized lazy loading."""
        self.assets_dir = Path(resource_path("assets/images"))
        
        # In-memory cache for PIL Images (original resolution)
        self._memory_cache: Dict[str, Dict[str, Image.Image]] = {}
        
        # Cache for resized CTkImages (key: icon_name_theme_size)
        self._resized_cache: Dict[str, ctk.CTkImage] = {}
        
        # Pre-load only essential icons into memory
        logger.info("Loading essential icons into memory cache...")
        self._load_essential_icons()
        logger.info("Essential icon loading completed")
    
    def _load_essential_icons(self):
        """Load only essential icons into memory for faster startup."""
        try:
            # Essential icons that are used frequently
            essential_icons = ["monitor", "database", "settings", "sign-out", "factory"]
            
            for icon_key in essential_icons:
                if icon_key in self.ICON_MAPPING:
                    try:
                        self._memory_cache[icon_key] = {}
                        theme_files = self.ICON_MAPPING[icon_key]
                        
                        # Load light mode version
                        light_file = self.assets_dir / theme_files["light"]
                        if light_file.exists():
                            self._memory_cache[icon_key]["light"] = Image.open(light_file)
                        
                        # Load dark mode version
                        dark_file = self.assets_dir / theme_files["dark"]
                        if dark_file.exists():
                            self._memory_cache[icon_key]["dark"] = Image.open(dark_file)
                        elif light_file.exists():
                            self._memory_cache[icon_key]["dark"] = Image.open(light_file)
                            
                    except Exception as e:
                        logger.warning(f"Failed to load essential icon {icon_key}: {e}")
            
            logger.info(f"Loaded {len(self._memory_cache)} essential icons into memory cache")
        except Exception as e:
            logger.error(f"Failed to load essential icons: {e}")
    
    def _load_icon_lazy(self, icon_key: str, theme: str) -> Optional[Image.Image]:
        """Lazy load an icon when first requested."""
        try:
            if icon_key in self.ICON_MAPPING:
                theme_files = self.ICON_MAPPING[icon_key]
                file_name = theme_files[theme]
            else:
                file_name = f"{icon_key}_inverted.png" if theme == "dark" else f"{icon_key}.png"
            
            icon_path = self.assets_dir / file_name
            if icon_path.exists():
                img = Image.open(icon_path)
                if icon_key not in self._memory_cache:
                    self._memory_cache[icon_key] = {}
                self._memory_cache[icon_key][theme] = img
                return img
            return None
        except Exception as e:
            logger.warning(f"Failed to lazy load icon {icon_key}: {e}")
            return None
    
    def get_icon(self, icon_name: str, theme: str, size: Tuple[int, int] = (24, 24)) -> Optional[ctk.CTkImage]:
        """
        Get an icon from cache with lazy loading and resized caching.
        
        Args:
            icon_name: Icon key name (e.g., 'monitor', 'database', 'admin_setting')
            theme: Theme (dark or light)
            size: Target size
            
        Returns:
            CTkImage or None if not found
        """
        try:
            # Remove extension for cache lookup
            icon_key = Path(icon_name).stem
            
            # Create cache key for resized version
            cache_key = f"{icon_key}_{theme}_{size[0]}x{size[1]}"
            
            # Check resized cache first
            if cache_key in self._resized_cache:
                return self._resized_cache[cache_key]
            
            # Check if original image exists in memory cache
            if icon_key not in self._memory_cache or theme not in self._memory_cache[icon_key]:
                # Lazy load the icon
                img = self._load_icon_lazy(icon_key, theme)
                if not img:
                    # Fallback to direct load
                    return self._load_icon_directly(icon_name, theme, size)
            else:
                img = self._memory_cache[icon_key][theme]
            
            if img:
                # Resize and cache the result
                resized_img = img.resize(size, Image.Resampling.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=resized_img, size=size)
                self._resized_cache[cache_key] = ctk_img
                return ctk_img
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get icon {icon_name}: {e}")
            return None
    
    def _load_icon_directly(self, icon_name: str, theme: str, size: Tuple[int, int]) -> Optional[ctk.CTkImage]:
        """
        Fallback method to load icon directly from file system.
        
        Args:
            icon_name: Icon key name
            theme: Theme (dark or light)
            size: Target size
            
        Returns:
            CTkImage or None if not found
        """
        try:
            icon_key = Path(icon_name).stem
            
            # Use ICON_MAPPING to determine file name
            if icon_key in self.ICON_MAPPING:
                file_name = self.ICON_MAPPING[icon_key][theme]
            else:
                # Fallback to standard naming convention
                file_name = f"{icon_key}_inverted.png" if theme == "dark" else f"{icon_key}.png"
            
            icon_path = self.assets_dir / file_name
            
            if not icon_path.exists():
                # Try alternative naming
                if theme == "dark" and not icon_path.exists():
                    icon_path = self.assets_dir / f"{icon_key}.png"
                if not icon_path.exists():
                    logger.warning(f"Icon file not found: {icon_path}")
                    return None
            
            img = Image.open(icon_path)
            resized_img = img.resize(size, Image.Resampling.LANCZOS)
            return ctk.CTkImage(light_image=resized_img, size=size)
            
        except Exception as e:
            logger.error(f"Failed to load icon directly {icon_name}: {e}")
            return None
    
    def clear_resized_cache(self):
        """Clear the resized CTkImage cache to free memory."""
        self._resized_cache.clear()
        logger.info("Resized icon cache cleared")
    
    def clear_memory_cache(self):
        """Clear all icon caches to free memory."""
        self._memory_cache.clear()
        self._resized_cache.clear()
        logger.info("All icon caches cleared")
    
    def get_cache_stats(self) -> Dict[str, int]:
        """Get cache statistics for monitoring."""
        return {
            "memory_cache_size": len(self._memory_cache),
            "resized_cache_size": len(self._resized_cache),
            "total_icons_cached": len(self._memory_cache) + len(self._resized_cache)
        }


# Global assets manager instance
_assets_manager: Optional[AssetsManager] = None


def get_assets_manager() -> AssetsManager:
    """Get the global assets manager instance."""
    global _assets_manager
    if _assets_manager is None:
        _assets_manager = AssetsManager()
    return _assets_manager
