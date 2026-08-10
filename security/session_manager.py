"""
Session manager for the Industry 4.0 Predictive Maintenance System.
Handles session lifecycle, validation, and cleanup.
"""

import secrets
from typing import Optional, Dict
from datetime import datetime, timedelta

from database.db_manager import DatabaseManager
from shared.constants import SESSION_TIMEOUT_MINUTES
from shared.logger import get_logger

logger = get_logger(__name__)


class SessionManager:
    """Manages user sessions for the application."""
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize session manager.
        
        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager
        self.timeout_minutes = SESSION_TIMEOUT_MINUTES
    
    def create_session(self, user_id: int, token: str, 
                      ip_address: Optional[str] = None, 
                      user_agent: Optional[str] = None) -> Dict[str, any]:
        """
        Create a new session for a user.
        
        Args:
            user_id: User ID
            token: JWT token
            ip_address: Optional IP address
            user_agent: Optional user agent string
            
        Returns:
            Session information dict
        """
        session_id = secrets.token_hex(32)
        
        session = self.db.create_session(
            session_id=session_id,
            user_id=user_id,
            token=token,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"Session created for user {user_id}: {session_id}")
        
        return {
            "session_id": session_id,
            "user_id": user_id,
            "token": token,
            "expires_at": session.expires_at,
            "created_at": session.created_at
        }
    
    def validate_session(self, session_id: str, token: str) -> Optional[Dict[str, any]]:
        """
        Validate a session.
        
        Args:
            session_id: Session ID
            token: JWT token
            
        Returns:
            Session info if valid, None otherwise
        """
        session = self.db.get_session_by_token(token)
        
        if not session:
            logger.warning(f"Session not found for token")
            return None
        
        if session.session_id != session_id:
            logger.warning(f"Session ID mismatch")
            return None
        
        if not session.is_active:
            logger.warning(f"Session is inactive")
            return None
        
        if datetime.utcnow() > session.expires_at:
            logger.warning(f"Session expired")
            self.invalidate_session(session_id)
            return None
        
        return {
            "session_id": session.session_id,
            "user_id": session.user_id,
            "token": session.token,
            "expires_at": session.expires_at,
            "created_at": session.created_at
        }
    
    def refresh_session(self, session_id: str, token: str) -> Optional[Dict[str, any]]:
        """
        Refresh a session by extending its expiration.
        
        Args:
            session_id: Session ID
            token: JWT token
            
        Returns:
            Updated session info if valid, None otherwise
        """
        session = self.db.get_session_by_token(token)
        
        if not session or session.session_id != session_id or not session.is_active:
            return None
        
        # Extend expiration
        session.expires_at = datetime.utcnow() + timedelta(minutes=self.timeout_minutes)
        
        logger.info(f"Session refreshed: {session_id}")
        
        return {
            "session_id": session.session_id,
            "user_id": session.user_id,
            "token": session.token,
            "expires_at": session.expires_at,
            "created_at": session.created_at
        }
    
    def invalidate_session(self, session_id: str):
        """
        Invalidate a session.
        
        Args:
            session_id: Session ID to invalidate
        """
        self.db.invalidate_session(session_id)
        logger.info(f"Session invalidated: {session_id}")
    
    def invalidate_all_user_sessions(self, user_id: int):
        """
        Invalidate all sessions for a user.
        
        Args:
            user_id: User ID
        """
        with self.db.get_session() as session:
            from database.models import Session as SessionModel
            session.query(SessionModel).filter(
                SessionModel.user_id == user_id,
                SessionModel.is_active == True
            ).update({"is_active": False})
        
        logger.info(f"All sessions invalidated for user {user_id}")
    
    def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions from the database.
        
        Returns:
            Number of sessions cleaned up
        """
        self.db.cleanup_expired_sessions()
        logger.info("Expired sessions cleaned up")
        return 0  # Database manager handles the cleanup
    
    def get_active_sessions(self, user_id: Optional[int] = None) -> list:
        """
        Get active sessions, optionally filtered by user.
        
        Args:
            user_id: Optional user ID to filter by
            
        Returns:
            List of active sessions
        """
        with self.db.get_session() as session:
            from database.models import Session as SessionModel
            query = session.query(SessionModel).filter(SessionModel.is_active == True)
            
            if user_id:
                query = query.filter(SessionModel.user_id == user_id)
            
            return query.all()
    
    def get_session_count(self, user_id: Optional[int] = None) -> int:
        """
        Get count of active sessions.
        
        Args:
            user_id: Optional user ID to filter by
            
        Returns:
            Number of active sessions
        """
        sessions = self.get_active_sessions(user_id)
        return len(sessions)
