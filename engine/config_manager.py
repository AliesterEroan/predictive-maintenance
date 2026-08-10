"""
Configuration manager for the Industry 4.0 Predictive Maintenance System.
Handles loading and saving application configurations.
"""

import yaml
import json
import sys
import os
from typing import Dict, Optional, Any
from pathlib import Path

from shared.logger import get_logger

logger = get_logger(__name__)


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller."""
    # Safe PyInstaller path resolution
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class ConfigManager:
    """Manages application configuration from YAML/JSON files."""
    
    def __init__(self, config_dir: str = "config"):
        """
        Initialize configuration manager.
        
        Args:
            config_dir: Directory containing configuration files
        """
        # Use resource_path to handle PyInstaller bundled files
        config_path = resource_path(config_dir)
        self.config_dir = Path(config_path)
        
        # For development, ensure directory exists
        if not (getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS')):
            self.config_dir.mkdir(parents=True, exist_ok=True)
        
        self.config: Dict[str, Any] = {}
        
        logger.info(f"Configuration manager initialized with directory: {config_path}")
    
    def load_config(self, config_file: str = "settings.yaml") -> Dict:
        """
        Load configuration from file.
        
        Args:
            config_file: Name of configuration file
            
        Returns:
            Configuration dict
        """
        config_path = self.config_dir / config_file
        
        if not config_path.exists():
            logger.warning(f"Configuration file not found: {config_path}, using defaults")
            self.config = self._get_default_config()
            self.save_config(config_file)  # Auto-generate the file
            return self.config
        
        try:
            with open(config_path, 'r') as f:
                if config_file.endswith('.yaml') or config_file.endswith('.yml'):
                    self.config = yaml.safe_load(f)
                elif config_file.endswith('.json'):
                    self.config = json.load(f)
                else:
                    raise ValueError(f"Unsupported config file type: {config_file}")
            
            logger.info(f"Configuration loaded from: {config_path}")
            return self.config
            
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            self.config = self._get_default_config()
            self.save_config(config_file)  # Auto-generate on error
            return self.config
    
    def save_config(self, config_file: str = "settings.yaml"):
        """
        Save current configuration to file.
        
        Args:
            config_file: Name of configuration file
        """
        config_path = self.config_dir / config_file
        
        try:
            with open(config_path, 'w') as f:
                if config_file.endswith('.yaml') or config_file.endswith('.yml'):
                    yaml.dump(self.config, f, default_flow_style=False)
                elif config_file.endswith('.json'):
                    json.dump(self.config, f, indent=2)
            
            logger.info(f"Configuration saved to: {config_path}")
            
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value by key (supports nested keys with dot notation).
        
        Args:
            key: Configuration key (e.g., 'database.host')
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """
        Set a configuration value by key (supports nested keys with dot notation).
        
        Args:
            key: Configuration key (e.g., 'database.host')
            value: Value to set
        """
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
        logger.info(f"Configuration updated: {key} = {value}")
    
    def _get_default_config(self) -> Dict:
        """Get default configuration."""
        return {
            "database": {
                "host": "localhost",
                "port": 3306,
                "user": "root",
                "password": "",
                "database": "predictive_maintenance"
            },
            "security": {
                "secret_key": "change-this-in-production",
                "session_timeout_minutes": 30,
                "max_login_attempts": 5,
                "lockout_duration_minutes": 15
            },
            "ingestion": {
                "sensor_simulation_interval": 1.0,
                "anomaly_probability": 0.05
            },
            "ml": {
                "models_dir": "ml_pipeline/models",
                "auto_load_models": True,
                "retrain_interval_hours": 24
            },
            "ui": {
                "theme": "dark",
                "refresh_interval": 1.0
            },
            "logging": {
                "level": "INFO",
                "log_file": "logs/system.log"
            }
        }
    
    def get_database_config(self) -> Dict:
        """Get database configuration."""
        return self.get("database", {})
    
    def get_security_config(self) -> Dict:
        """Get security configuration."""
        return self.get("security", {})
    
    def get_ingestion_config(self) -> Dict:
        """Get data ingestion configuration."""
        return self.get("ingestion", {})
    
    def get_ml_config(self) -> Dict:
        """Get ML configuration."""
        return self.get("ml", {})
    
    def get_ui_config(self) -> Dict:
        """Get UI configuration."""
        return self.get("ui", {})
