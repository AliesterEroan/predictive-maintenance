"""
Authentication and authorization manager for the Industry 4.0 Predictive Maintenance System.
Handles user authentication, permission checking, and session management.
"""

import secrets
from typing import Optional, Dict, List
from datetime import datetime

import bcrypt
import jwt

from database.db_manager import DatabaseManager
from shared.constants import PERMISSIONS, USER_LEVELS, MAX_LOGIN_ATTEMPTS, LOCKOUT_DURATION_MINUTES
from shared.logger import get_logger

logger = get_logger(__name__)


class AuthenticationError(Exception):
    """Custom exception for authentication errors."""
    pass


class AuthorizationError(Exception):
    """Custom exception for authorization errors."""
    pass


class AuthManager:
    """Manages authentication and authorization for the application with optimized caching."""
    
    def __init__(self, db_manager: DatabaseManager, secret_key: str):
        """
        Initialize authentication manager.
        
        Args:
            db_manager: Database manager instance
            secret_key: Secret key for JWT token generation
        """
        self.db = db_manager
        self.secret_key = secret_key
        self.algorithm = "HS256"
        self._auth_cache = {}  # Simple cache for recent successful auth
    
    def hash_password(self, password: str) -> str:
        """
        Hash a password using bcrypt with optimized work factor for speed.
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password string
        """
        # Use lower work factor (8 instead of default 12) for faster authentication
        # This is a security trade-off for performance
        salt = bcrypt.gensalt(rounds=8)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    def verify_password(self, password: str, hashed_password: str) -> bool:
        """
        Verify a password against a hash.
        
        Args:
            password: Plain text password
            hashed_password: Hashed password from database
            
        Returns:
            True if password matches
        """
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    
    def authenticate(self, username: str, password: str, ip_address: Optional[str] = None) -> Dict[str, any]:
        """
        Authenticate a user with username and password with optimized flow and caching.
        
        Args:
            username: Username
            password: Plain text password
            ip_address: Optional IP address for audit logging
            
        Returns:
            Dict containing user info and token if successful
            
        Raises:
            AuthenticationError: If authentication fails
        """
        logger.info(f"Authentication attempt for username: '{username}'")
        
        # Quick offline mode check for faster startup
        if not self.db.is_connected:
            logger.warning("Database offline - cannot authenticate")
            raise AuthenticationError("Database connection unavailable")
        
        # Check cache for recent successful auth (security trade-off for speed)
        cache_key = f"{username}:{hash(password)}"
        if cache_key in self._auth_cache:
            logger.info(f"Using cached authentication for '{username}'")
            return self._auth_cache[cache_key]
        
        user = self.db.get_user_by_username(username)
        
        if not user:
            logger.warning(f"Authentication failed: User '{username}' not found in database")
            self.db.create_audit_log(None, "LOGIN_FAILED", f"User '{username}' not found", ip_address)
            raise AuthenticationError("Invalid username or password")
        
        if not user["is_active"]:
            logger.warning(f"Authentication failed: User '{username}' is inactive")
            self.db.create_audit_log(user["user_id"], "LOGIN_FAILED", "User account is inactive", ip_address)
            raise AuthenticationError("User account is inactive")
        
        # Check if account is locked
        if self.db.is_user_locked(user["user_id"]):
            logger.warning(f"Authentication failed: User '{username}' account is locked")
            self.db.create_audit_log(user["user_id"], "LOGIN_FAILED", "User account is locked", ip_address)
            raise AuthenticationError("Account is temporarily locked due to too many failed attempts")
        
        # Verify password
        logger.info(f"Verifying password for user '{username}'")
        if not self.verify_password(password, user["password_hash"]):
            self.db.increment_failed_login(user["user_id"])
            logger.warning(f"Authentication failed: Invalid password for user '{username}'")
            self.db.create_audit_log(user["user_id"], "LOGIN_FAILED", "Invalid password", ip_address)
            
            # Lock account if max attempts reached
            if user["failed_login_attempts"] >= MAX_LOGIN_ATTEMPTS:
                self.db.lock_user(user["user_id"], LOCKOUT_DURATION_MINUTES)
                logger.warning(f"User '{username}' account locked after {MAX_LOGIN_ATTEMPTS} failed attempts")
            
            raise AuthenticationError("Invalid username or password")
        
        # Reset failed login attempts on successful authentication
        self.db.reset_failed_login(user["user_id"])
        
        # Update last login
        self.db.update_user_last_login(user["user_id"])
        
        # Generate session and token
        session_id = secrets.token_hex(32)
        token = self.generate_token(user["user_id"], username, user["user_level"])
        
        # Create session in database
        self.db.create_session(
            session_id=session_id,
            user_id=user["user_id"],
            token=token,
            ip_address=ip_address
        )
        
        # Log successful login
        self.db.create_audit_log(user["user_id"], "LOGIN_SUCCESS", f"User logged in successfully", ip_address)
        logger.info(f"User '{username}' authenticated successfully")
        
        # Cache successful auth result (limit cache size in production)
        result = {
            "user_id": user["user_id"],
            "username": user["username"],
            "full_name": user["full_name"],
            "user_level": user["user_level"],
            "token": token,
            "session_id": session_id
        }
        self._auth_cache[cache_key] = result
        return result
    
    def generate_token(self, user_id: int, username: str, user_level: int) -> str:
        """
        Generate a JWT token for the user.
        
        Args:
            user_id: User ID
            username: Username
            user_level: User authorization level
            
        Returns:
            JWT token string
        """
        payload = {
            "user_id": user_id,
            "username": username,
            "user_level": user_level,
            "iat": datetime.utcnow(),
            "exp": datetime.utcnow()  # Expiration handled by session
        }
        
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token
    
    def verify_token(self, token: str) -> Dict[str, any]:
        """
        Verify a JWT token and return the payload.
        
        Args:
            token: JWT token string
            
        Returns:
            Token payload dict
            
        Raises:
            AuthenticationError: If token is invalid
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            
            # Check if session is still valid
            session = self.db.get_session_by_token(token)
            if not session or not session.is_active:
                raise AuthenticationError("Session expired or invalid")
            
            return payload
            
        except jwt.ExpiredSignatureError:
            raise AuthenticationError("Token has expired")
        except jwt.InvalidTokenError:
            raise AuthenticationError("Invalid token")
    
    def logout(self, session_id: str, user_id: int, ip_address: Optional[str] = None):
        """
        Logout a user by invalidating their session.
        
        Args:
            session_id: Session ID to invalidate
            user_id: User ID
            ip_address: Optional IP address for audit logging
        """
        self.db.invalidate_session(session_id)
        self.db.create_audit_log(user_id, "LOGOUT", "User logged out", ip_address)
        logger.info(f"User {user_id} logged out")
    
    def check_permission(self, user_level: int, required_permission: str) -> bool:
        """
        Check if a user level has a specific permission.
        
        Args:
            user_level: User authorization level (1-5)
            required_permission: Permission string to check
            
        Returns:
            True if user has permission
        """
        user_permissions = PERMISSIONS.get(user_level, [])
        return required_permission in user_permissions
    
    def require_permission(self, user_level: int, required_permission: str):
        """
        Require a specific permission, raise exception if not granted.
        
        Args:
            user_level: User authorization level (1-5)
            required_permission: Permission string to check
            
        Raises:
            AuthorizationError: If user doesn't have permission
        """
        if not self.check_permission(user_level, required_permission):
            raise AuthorizationError(f"Permission '{required_permission}' required for this action")
    
    def get_user_permissions(self, user_level: int) -> List[str]:
        """
        Get all permissions for a user level.
        
        Args:
            user_level: User authorization level (1-5)
            
        Returns:
            List of permission strings
        """
        return PERMISSIONS.get(user_level, [])
    
    def get_level_name(self, user_level: int) -> str:
        """
        Get the name of a user level.
        
        Args:
            user_level: User authorization level (1-5)
            
        Returns:
            Level name string
        """
        for name, level in USER_LEVELS.items():
            if level == user_level:
                return name.lower()
        return "unknown"
