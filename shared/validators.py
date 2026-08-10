"""
Data validation utilities for the Industry 4.0 Predictive Maintenance System.
"""

import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import pandas as pd

from shared.constants import (
    SENSOR_RANGES, ANOMALY_THRESHOLDS, ALLOWED_FILE_EXTENSIONS,
    MACHINE_STATUS, DATA_SOURCES, USER_LEVELS
)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class DataValidator:
    """Validator for sensor data and user inputs."""
    
    @staticmethod
    def validate_sensor_reading(sensor_type: str, value: float) -> bool:
        """
        Validate sensor reading against defined ranges.
        
        Args:
            sensor_type: Type of sensor (vibration_hz, temperature_c, pressure_bar)
            value: Sensor reading value
            
        Returns:
            True if valid, raises ValidationError otherwise
        """
        if sensor_type not in SENSOR_RANGES:
            raise ValidationError(f"Unknown sensor type: {sensor_type}")
        
        range_config = SENSOR_RANGES[sensor_type]
        if not (range_config["min"] <= value <= range_config["max"]):
            raise ValidationError(
                f"{sensor_type} value {value} out of range "
                f"[{range_config['min']}, {range_config['max']}]"
            )
        
        return True
    
    @staticmethod
    def check_anomaly(sensor_type: str, value: float) -> bool:
        """
        Check if sensor reading indicates an anomaly.
        
        Args:
            sensor_type: Type of sensor
            value: Sensor reading value
            
        Returns:
            True if anomaly detected
        """
        if sensor_type not in ANOMALY_THRESHOLDS:
            return False
        
        return value > ANOMALY_THRESHOLDS[sensor_type]
    
    @staticmethod
    def validate_machine_id(machine_id: str) -> bool:
        """
        Validate machine ID format.
        
        Args:
            machine_id: Machine identifier
            
        Returns:
            True if valid format
        """
        if not machine_id or not isinstance(machine_id, str):
            raise ValidationError("Machine ID must be a non-empty string")
        
        if len(machine_id) > 50:
            raise ValidationError("Machine ID must be 50 characters or less")
        
        # Allow alphanumeric, hyphens, underscores
        if not re.match(r'^[a-zA-Z0-9_-]+$', machine_id):
            raise ValidationError("Machine ID can only contain alphanumeric characters, hyphens, and underscores")
        
        return True
    
    @staticmethod
    def validate_machine_status(status: str) -> bool:
        """
        Validate machine status.
        
        Args:
            status: Machine status string
            
        Returns:
            True if valid status
        """
        if status.upper() not in MACHINE_STATUS:
            raise ValidationError(f"Invalid status: {status}. Must be one of {MACHINE_STATUS}")
        return True
    
    @staticmethod
    def validate_data_source(source: str) -> bool:
        """
        Validate data source type.
        
        Args:
            source: Data source string
            
        Returns:
            True if valid data source
        """
        if source.upper() not in DATA_SOURCES:
            raise ValidationError(f"Invalid data source: {source}. Must be one of {DATA_SOURCES}")
        return True
    
    @staticmethod
    def validate_file_extension(filename: str) -> bool:
        """
        Validate file extension for batch uploads.
        
        Args:
            filename: Name of the file
            
        Returns:
            True if valid extension
        """
        if not filename:
            raise ValidationError("Filename cannot be empty")
        
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED_FILE_EXTENSIONS:
            raise ValidationError(f"Invalid file extension: {ext}. Allowed: {ALLOWED_FILE_EXTENSIONS}")
        
        return True
    
    @staticmethod
    def validate_batch_dataframe(df: pd.DataFrame, required_columns: List[str]) -> Tuple[bool, List[str]]:
        """
        Validate batch upload dataframe structure.
        
        Args:
            df: Pandas DataFrame to validate
            required_columns: List of required column names
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        if df.empty:
            errors.append("DataFrame is empty")
            return False, errors
        
        # Check required columns
        missing_cols = set(required_columns) - set(df.columns)
        if missing_cols:
            errors.append(f"Missing required columns: {missing_cols}")
        
        # Validate sensor readings in each row
        for idx, row in df.iterrows():
            try:
                if 'vibration_hz' in df.columns:
                    DataValidator.validate_sensor_reading('vibration_hz', row['vibration_hz'])
                if 'temperature_c' in df.columns:
                    DataValidator.validate_sensor_reading('temperature_c', row['temperature_c'])
                if 'pressure_bar' in df.columns:
                    DataValidator.validate_sensor_reading('pressure_bar', row['pressure_bar'])
            except ValidationError as e:
                errors.append(f"Row {idx}: {str(e)}")
        
        return len(errors) == 0, errors


class UserValidator:
    """Validator for user-related data."""
    
    @staticmethod
    def validate_username(username: str) -> bool:
        """
        Validate username format.
        
        Args:
            username: Username string
            
        Returns:
            True if valid
        """
        if not username or not isinstance(username, str):
            raise ValidationError("Username must be a non-empty string")
        
        if len(username) < 3 or len(username) > 50:
            raise ValidationError("Username must be between 3 and 50 characters")
        
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            raise ValidationError("Username can only contain alphanumeric characters and underscores")
        
        return True
    
    @staticmethod
    def validate_password(password: str) -> bool:
        """
        Validate password strength.
        
        Args:
            password: Password string
            
        Returns:
            True if valid
        """
        if not password or len(password) < 8:
            raise ValidationError("Password must be at least 8 characters long")
        
        # Check for at least one uppercase, one lowercase, one digit
        if not re.search(r'[A-Z]', password):
            raise ValidationError("Password must contain at least one uppercase letter")
        
        if not re.search(r'[a-z]', password):
            raise ValidationError("Password must contain at least one lowercase letter")
        
        if not re.search(r'\d', password):
            raise ValidationError("Password must contain at least one digit")
        
        return True
    
    @staticmethod
    def validate_user_level(level: int) -> bool:
        """
        Validate user authorization level.
        
        Args:
            level: User level (1-5)
            
        Returns:
            True if valid
        """
        if level not in USER_LEVELS.values():
            raise ValidationError(f"Invalid user level: {level}. Must be one of {list(USER_LEVELS.values())}")
        return True
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """
        Validate email format.
        
        Args:
            email: Email string
            
        Returns:
            True if valid
        """
        if not email:
            return True  # Email is optional
        
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            raise ValidationError("Invalid email format")
        
        return True
