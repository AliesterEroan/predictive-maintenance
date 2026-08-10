"""
Shared constants for the Industry 4.0 Predictive Maintenance System.
"""

# Application Metadata
APP_NAME = "Industry 4.0 Predictive Maintenance System"
APP_VERSION = "1.0.0"
AUTHOR = "Aliester Eroan"
GITHUB_URL = "https://github.com/AliesterEroan"

# User Authorization Levels
USER_LEVELS = {
    "VIEWER": 1,
    "OPERATOR": 2,
    "TECHNICIAN": 3,
    "ENGINEER": 4,
    "ADMIN": 5
}

# Permission Definitions
PERMISSIONS = {
    1: ["view_dashboard"],
    2: ["view_dashboard", "view_predictions", "view_maintenance_logs", "basic_filtering"],
    3: ["view_dashboard", "view_predictions", "view_maintenance_logs", "basic_filtering", 
         "add_maintenance_logs", "upload_batch_files", "view_detailed_telemetry"],
    4: ["view_dashboard", "view_predictions", "view_maintenance_logs", "basic_filtering",
         "add_maintenance_logs", "upload_batch_files", "view_detailed_telemetry",
         "retrain_models", "modify_settings", "access_logs"],
    5: ["view_dashboard", "view_predictions", "view_maintenance_logs", "basic_filtering",
         "add_maintenance_logs", "upload_batch_files", "view_detailed_telemetry",
         "retrain_models", "modify_settings", "access_logs", "manage_users",
         "configure_security", "system_operations"]
}

# Data Source Types
DATA_SOURCES = ["STREAM", "CSV", "EXCEL", "JSON"]

# Machine Status
MACHINE_STATUS = ["OPERATIONAL", "MAINTENANCE", "OFFLINE", "WARNING"]

# Sensor Data Ranges
SENSOR_RANGES = {
    "vibration_hz": {"min": 0, "max": 1000, "unit": "Hz"},
    "temperature_c": {"min": -20, "max": 150, "unit": "°C"},
    "pressure_bar": {"min": 0, "max": 100, "unit": "bar"}
}

# Anomaly Thresholds
ANOMALY_THRESHOLDS = {
    "vibration_hz": 800,
    "temperature_c": 120,
    "pressure_bar": 85
}

# File Extensions
ALLOWED_FILE_EXTENSIONS = [".csv", ".xlsx", ".json"]

# Database Configuration
DEFAULT_DB_CONFIG = {
    "type": "sqlite",
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "root",
    "database": "predictive_maintenance",
    "sqlite_path": "data/predictive_maintenance.db"
}

# Session Configuration
SESSION_TIMEOUT_MINUTES = 30
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 15

# ML Model Configuration
MODEL_UPDATE_INTERVAL_HOURS = 24
MIN_TRAINING_SAMPLES = 1000

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = "logs/system.log"
