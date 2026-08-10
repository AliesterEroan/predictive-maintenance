"""
Centralized logging configuration for the Industry 4.0 Predictive Maintenance System.
"""

import sys
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from shared.constants import LOG_LEVEL, LOG_FORMAT, LOG_FILE


class SystemLogger:
    """Centralized logger for the application."""
    
    _loggers = {}
    
    @classmethod
    def _get_log_directory(cls):
        """Get the log directory, handling PyInstaller builds."""
        # Try to get the directory of the executable
        if getattr(sys, 'frozen', False):
            # Running as compiled executable
            base_path = Path(sys.executable).parent
        else:
            # Running in development
            base_path = Path(__file__).parent.parent.parent
        
        log_dir = base_path / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        return log_dir
    
    @classmethod
    def _ensure_log_directory(cls):
        """Ensure log directory exists."""
        cls._get_log_directory()
    
    @classmethod
    def get_logger(cls, name: str, log_file: Optional[str] = None) -> logging.Logger:
        """
        Get or create a logger with the specified name.
        
        Args:
            name: Logger name (typically __name__ of the module)
            log_file: Optional specific log file for this logger
            
        Returns:
            Configured logger instance
        """
        if name in cls._loggers:
            return cls._loggers[name]
        
        cls._ensure_log_directory()
        
        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, LOG_LEVEL.upper()))
        
        # Avoid duplicate handlers
        if logger.handlers:
            return logger
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(LOG_FORMAT)
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
        
        # File handler
        log_dir = cls._get_log_directory()
        file_name = Path(log_file or LOG_FILE).name  # Extract just the filename
        file_path = log_dir / file_name
        file_handler = logging.FileHandler(file_path, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(LOG_FORMAT)
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
        
        cls._loggers[name] = logger
        return logger
    
    @classmethod
    def audit_log(cls, action: str, user: str, details: str = ""):
        """
        Log security/audit events.
        
        Args:
            action: Action performed (e.g., "LOGIN", "FILE_UPLOAD", "SETTINGS_CHANGE")
            user: Username who performed the action
            details: Additional details about the action
        """
        audit_logger = cls.get_logger("audit", "logs/audit.log")
        timestamp = datetime.now().isoformat()
        audit_logger.info(f"[{timestamp}] USER: {user} | ACTION: {action} | DETAILS: {details}")
    
    @classmethod
    def error_log(cls, module: str, error: Exception, context: str = ""):
        """
        Log error events with context.
        
        Args:
            module: Module where error occurred
            error: Exception object
            context: Additional context about the error
        """
        error_logger = cls.get_logger("errors", "logs/errors.log")
        timestamp = datetime.now().isoformat()
        error_logger.error(f"[{timestamp}] MODULE: {module} | ERROR: {str(error)} | CONTEXT: {context}")


# Convenience function for getting loggers
def get_logger(name: str) -> logging.Logger:
    """Get a logger instance."""
    return SystemLogger.get_logger(name)
