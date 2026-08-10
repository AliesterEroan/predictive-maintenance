"""
Authentication manager for desktop GUI.
Handles user authentication and session management.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.logger import get_logger

logger = get_logger(__name__)


class DesktopAuthManager:
    """Authentication manager for desktop GUI."""
    
    def __init__(self, app_controller):
        """
        Initialize desktop auth manager.
        
        Args:
            app_controller: Application controller instance
        """
        self.app = app_controller
        logger.info("Desktop Auth Manager initialized")
    
    def authenticate(self, username: str, password: str) -> tuple[bool, str, Optional[dict]]:
        """
        Authenticate a user.
        
        Args:
            username: Username
            password: Password
            
        Returns:
            Tuple of (success, message, user_data)
        """
        result = self.app.login(username, password)
        
        if result["success"]:
            user_data = result["data"]
            return True, "Login successful", user_data
        else:
            return False, result.get("error", "Login failed"), None
    
    def logout(self):
        """Logout current user."""
        self.app.logout()
    
    def get_current_user(self) -> Optional[dict]:
        """Get current user data."""
        return self.app.current_user
    
    def get_user_level(self) -> int:
        """Get current user's authorization level."""
        if self.app.current_user:
            return self.app.current_user.get("user_level", 1)
        return 1
    
    def get_user_level_name(self) -> str:
        """Get current user's level name."""
        from shared.constants import USER_LEVELS
        level = self.get_user_level()
        for name, lvl in USER_LEVELS.items():
            if lvl == level:
                return name
        return "Viewer"
    
    def has_permission(self, permission: str) -> bool:
        """Check if current user has a specific permission."""
        return self.app.check_permission(permission)
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated."""
        return self.app.current_user is not None
