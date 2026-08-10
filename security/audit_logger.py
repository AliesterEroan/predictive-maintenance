"""
Audit logger for the Industry 4.0 Predictive Maintenance System.
Logs security-related events and user actions.
"""

from typing import Optional
from datetime import datetime

from database.db_manager import DatabaseManager
from shared.logger import get_logger

logger = get_logger(__name__)


class AuditEventType:
    """Constants for audit event types."""
    LOGIN_SUCCESS = "LOGIN_SUCCESS"
    LOGIN_FAILED = "LOGIN_FAILED"
    LOGOUT = "LOGOUT"
    PASSWORD_CHANGE = "PASSWORD_CHANGE"
    USER_CREATED = "USER_CREATED"
    USER_UPDATED = "USER_UPDATED"
    USER_DELETED = "USER_DELETED"
    PERMISSION_GRANTED = "PERMISSION_GRANTED"
    PERMISSION_REVOKED = "PERMISSION_REVOKED"
    SETTINGS_CHANGED = "SETTINGS_CHANGED"
    FILE_UPLOADED = "FILE_UPLOADED"
    FILE_DOWNLOADED = "FILE_DOWNLOADED"
    MODEL_RETRAINED = "MODEL_RETRAINED"
    DATA_EXPORTED = "DATA_EXPORTED"
    SYSTEM_START = "SYSTEM_START"
    SYSTEM_STOP = "SYSTEM_STOP"
    SECURITY_ALERT = "SECURITY_ALERT"


class AuditLogger:
    """Manages audit logging for security events."""
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize audit logger.
        
        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager
    
    def log_event(self, user_id: Optional[int], event_type: str, 
                  details: str = "", ip_address: Optional[str] = None):
        """
        Log an audit event.
        
        Args:
            user_id: User ID (None for system events)
            event_type: Type of event (use AuditEventType constants)
            details: Additional details about the event
            ip_address: Optional IP address
        """
        try:
            self.db.create_audit_log(
                user_id=user_id,
                action=event_type,
                details=details,
                ip_address=ip_address
            )
            logger.info(f"Audit log: {event_type} - User: {user_id} - {details}")
        except Exception as e:
            logger.error(f"Failed to log audit event: {e}")
    
    def log_login_success(self, user_id: int, username: str, ip_address: Optional[str] = None):
        """Log successful login."""
        self.log_event(user_id, AuditEventType.LOGIN_SUCCESS, 
                      f"User '{username}' logged in successfully", ip_address)
    
    def log_login_failed(self, username: str, reason: str, ip_address: Optional[str] = None):
        """Log failed login attempt."""
        self.log_event(None, AuditEventType.LOGIN_FAILED, 
                      f"Failed login attempt for '{username}': {reason}", ip_address)
    
    def log_logout(self, user_id: int, username: str, ip_address: Optional[str] = None):
        """Log logout."""
        self.log_event(user_id, AuditEventType.LOGOUT, 
                      f"User '{username}' logged out", ip_address)
    
    def log_password_change(self, user_id: int, username: str):
        """Log password change."""
        self.log_event(user_id, AuditEventType.PASSWORD_CHANGE, 
                      f"User '{username}' changed password")
    
    def log_user_created(self, admin_id: int, new_username: str, new_user_level: int):
        """Log user creation."""
        self.log_event(admin_id, AuditEventType.USER_CREATED, 
                      f"Created user '{new_username}' with level {new_user_level}")
    
    def log_user_updated(self, admin_id: int, username: str, changes: str):
        """Log user update."""
        self.log_event(admin_id, AuditEventType.USER_UPDATED, 
                      f"Updated user '{username}': {changes}")
    
    def log_user_deleted(self, admin_id: int, username: str):
        """Log user deletion."""
        self.log_event(admin_id, AuditEventType.USER_DELETED, 
                      f"Deleted user '{username}'")
    
    def log_settings_changed(self, user_id: int, setting_key: str, old_value: str, new_value: str):
        """Log settings change."""
        self.log_event(user_id, AuditEventType.SETTINGS_CHANGED, 
                      f"Changed setting '{setting_key}' from '{old_value}' to '{new_value}'")
    
    def log_file_uploaded(self, user_id: int, filename: str, file_type: str):
        """Log file upload."""
        self.log_event(user_id, AuditEventType.FILE_UPLOADED, 
                      f"Uploaded file '{filename}' of type '{file_type}'")
    
    def log_file_downloaded(self, user_id: int, filename: str):
        """Log file download."""
        self.log_event(user_id, AuditEventType.FILE_DOWNLOADED, 
                      f"Downloaded file '{filename}'")
    
    def log_model_retrained(self, user_id: int, model_name: str):
        """Log model retraining."""
        self.log_event(user_id, AuditEventType.MODEL_RETRAINED, 
                      f"Retrained ML model '{model_name}'")
    
    def log_data_exported(self, user_id: int, export_type: str, record_count: int):
        """Log data export."""
        self.log_event(user_id, AuditEventType.DATA_EXPORTED, 
                      f"Exported {record_count} records of type '{export_type}'")
    
    def log_system_start(self):
        """Log system start."""
        self.log_event(None, AuditEventType.SYSTEM_START, "System started")
    
    def log_system_stop(self):
        """Log system stop."""
        self.log_event(None, AuditEventType.SYSTEM_STOP, "System stopped")
    
    def log_security_alert(self, details: str, ip_address: Optional[str] = None):
        """Log security alert."""
        self.log_event(None, AuditEventType.SECURITY_ALERT, details, ip_address)
    
    def get_user_audit_logs(self, user_id: int, limit: int = 100) -> list:
        """
        Get audit logs for a specific user.
        
        Args:
            user_id: User ID
            limit: Maximum number of logs to retrieve
            
        Returns:
            List of audit log entries
        """
        return self.db.get_audit_logs(user_id, limit)
    
    def get_all_audit_logs(self, limit: int = 1000) -> list:
        """
        Get all audit logs.
        
        Args:
            limit: Maximum number of logs to retrieve
            
        Returns:
            List of audit log entries
        """
        return self.db.get_audit_logs(None, limit)
