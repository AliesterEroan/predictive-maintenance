"""
Settings manager for desktop GUI.
Manages application settings and preferences.
"""

import sys
from pathlib import Path
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.logger import get_logger

logger = get_logger(__name__)


class DesktopSettingsManager:
    """Settings manager for desktop GUI."""
    
    def __init__(self, app_controller):
        """
        Initialize desktop settings manager.
        
        Args:
            app_controller: Application controller instance
        """
        self.app = app_controller
        self.settings_file = Path("desktop_gui/settings.json")
        self.local_settings = self._load_local_settings()
        logger.info("Desktop Settings Manager initialized")
    
    def _load_local_settings(self) -> dict:
        """Load local GUI settings from JSON file."""
        if self.settings_file.exists():
            try:
                with open(self.settings_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load local settings: {e}")
        
        # Default local settings
        return {
            "theme": "dark",
            "window_geometry": None,
            "refresh_interval": 1.0,
            "show_gauges": True,
            "show_anomalies_only": False,
            "chart_points": 100
        }
    
    def _save_local_settings(self):
        """Save local GUI settings to JSON file."""
        try:
            self.settings_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.settings_file, 'w') as f:
                json.dump(self.local_settings, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save local settings: {e}")
    
    def get(self, key: str, default=None):
        """Get a local setting value."""
        return self.local_settings.get(key, default)
    
    def set(self, key: str, value):
        """Set a local setting value."""
        self.local_settings[key] = value
        self._save_local_settings()
    
    def get_theme(self) -> str:
        """Get current theme."""
        return self.get("theme", "dark")
    
    def set_theme(self, theme: str):
        """Set current theme."""
        self.set("theme", theme)
    
    def get_refresh_interval(self) -> float:
        """Get data refresh interval."""
        return self.get("refresh_interval", 1.0)
    
    def set_refresh_interval(self, interval: float):
        """Set data refresh interval."""
        self.set("refresh_interval", interval)
    
    def get_system_setting(self, key: str):
        """Get a system setting from the database."""
        setting = self.app.engine.db.get_setting(key)
        return setting.setting_value if setting else None
    
    def set_system_setting(self, key: str, value: str):
        """Set a system setting in the database."""
        user_id = self.app.current_user["user_id"] if self.app.current_user else None
        self.app.engine.db.set_setting(key, value, updated_by=user_id)
    
    def get_all_settings(self) -> dict:
        """Get all settings (local + system)."""
        return {
            "local": self.local_settings,
            "system": self.app.config
        }
