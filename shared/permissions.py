"""
Permission helper module for RBAC.
Provides functions to check user permissions across the application.
"""

from typing import Optional, List
from shared.logger import get_logger

logger = get_logger(__name__)


def _check_permission_by_level(user_level: int, permission_name: str) -> bool:
    """
    Fallback permission check based on user level (for backward compatibility).
    
    Args:
        user_level: User level (1-5)
        permission_name: Permission name to check
        
    Returns:
        True if user level grants permission, False otherwise
    """
    # Define permissions by level
    level_permissions = {
        1: ['view_dashboard', 'view_machines', 'view_sensor_data', 'view_ml_models', 'view_predictions'],
        2: ['view_dashboard', 'view_machines', 'view_sensor_data', 'view_ml_models', 'view_predictions', 'view_logs'],
        3: ['view_dashboard', 'view_machines', 'view_sensor_data', 'view_ml_models', 'view_predictions', 'view_logs'],
        4: ['view_dashboard', 'view_machines', 'view_sensor_data', 'view_ml_models', 'view_predictions', 'view_logs', 'train_ml_models', 'view_settings', 'modify_settings'],
        5: []  # Admin has all permissions (handled separately)
    }
    
    if user_level == 5:
        return True
    
    return permission_name in level_permissions.get(user_level, [])


def check_permission(db_manager, user: dict, permission_name: str) -> bool:
    """
    Check if user has a specific permission.
    
    Args:
        db_manager: Database manager instance
        user: User dictionary with username
        permission_name: Permission name to check
        
    Returns:
        True if user has permission, False otherwise
    """
    try:
        if not user or not user.get('username'):
            return False
        
        # Fallback to user_level check for backward compatibility
        user_level = user.get('user_level', 1)
        
        # Admin (level 5) has all permissions
        if user_level == 5:
            return True
        
        with db_manager.get_session() as session:
            from database.models import User
            db_user = session.query(User).filter_by(username=user['username']).first()
            if db_user:
                return db_user.has_permission(permission_name)
            
            # Fallback to user_level based permission check
            return _check_permission_by_level(user_level, permission_name)
    except Exception as e:
        logger.error(f"Error checking permission {permission_name}: {e}")
        # Fallback to user_level check on error
        user_level = user.get('user_level', 1) if user else 1
        return _check_permission_by_level(user_level, permission_name)


def get_user_permissions(db_manager, user: dict) -> List[str]:
    """
    Get all permissions for a user.
    
    Args:
        db_manager: Database manager instance
        user: User dictionary with username
        
    Returns:
        List of permission names
    """
    try:
        if not user or not user.get('username'):
            return []
        
        with db_manager.get_session() as session:
            from database.models import User
            db_user = session.query(User).filter_by(username=user['username']).first()
            if db_user and db_user.role:
                return [p.permission_name for p in db_user.role.permissions]
            return []
    except Exception as e:
        logger.error(f"Error getting user permissions: {e}")
        return []


def is_admin(db_manager, user: dict) -> bool:
    """
    Check if user is an admin.
    
    Args:
        db_manager: Database manager instance
        user: User dictionary with username
        
    Returns:
        True if user is admin, False otherwise
    """
    try:
        if not user or not user.get('username'):
            return False
        
        # Fallback to user_level check
        if user.get('user_level') == 5:
            return True
        
        with db_manager.get_session() as session:
            from database.models import User
            db_user = session.query(User).filter_by(username=user['username']).first()
            return db_user.is_admin() if db_user else False
    except Exception as e:
        logger.error(f"Error checking admin status: {e}")
        # Fallback to user_level check on error
        if user:
            return user.get('user_level') == 5
        return False


def filter_navigation_items(db_manager, user: dict, all_items: List[dict]) -> List[dict]:
    """
    Filter navigation items based on user permissions.
    
    Args:
        db_manager: Database manager instance
        user: User dictionary with username
        all_items: List of navigation items with 'id', 'label', 'permission' keys
        
    Returns:
        List of navigation items user has permission to access
    """
    try:
        if is_admin(db_manager, user):
            # Admins see everything
            return all_items
        
        user_perms = get_user_permissions(db_manager, user)
        filtered_items = []
        
        for item in all_items:
            required_perm = item.get('permission')
            if not required_perm or required_perm in user_perms:
                filtered_items.append(item)
        
        return filtered_items
    except Exception as e:
        logger.error(f"Error filtering navigation items: {e}")
        # On error, show minimal items
        return [item for item in all_items if not item.get('permission')]


# Permission constants
PERMISSIONS = {
    'view_dashboard': 'view_dashboard',
    'view_machines': 'view_machines',
    'view_sensor_data': 'view_sensor_data',
    'view_ml_models': 'view_ml_models',
    'train_ml_models': 'train_ml_models',
    'view_predictions': 'view_predictions',
    'view_logs': 'view_logs',
    'export_logs': 'export_logs',
    'view_settings': 'view_settings',
    'modify_settings': 'modify_settings',
    'manage_users': 'manage_users',
    'manage_roles': 'manage_roles',
    'view_audit_logs': 'view_audit_logs',
}
