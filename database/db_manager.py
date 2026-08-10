"""
Database manager for the Industry 4.0 Predictive Maintenance System.
Handles SQLAlchemy connection, session management, and CRUD operations.
"""

from contextlib import contextmanager
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy import create_engine, func, and_, or_
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError

from database.models import Base, User, Session as SessionModel, AuditLog, Machine, SensorTelemetry, MaintenanceLog, SystemSetting, AgentChatHistory
from shared.constants import DEFAULT_DB_CONFIG, SESSION_TIMEOUT_MINUTES
from shared.logger import get_logger

logger = get_logger(__name__)


class DatabaseManager:
    """Central database manager for all database operations with caching."""
    
    def __init__(self, db_config: Optional[Dict[str, Any]] = None):
        """
        Initialize database manager.
        
        Args:
            db_config: Database connection configuration dict
        """
        self.config = db_config or DEFAULT_DB_CONFIG
        self.engine = None
        self.SessionLocal = None
        self.is_connected = False
        self.db_type = self.config.get('type', 'mysql')
        
        # Initialize server manager for auto-starting MySQL (only for MySQL)
        self.server_manager = None
        if self.db_type == 'mysql' and self.config.get('host', 'localhost') == 'localhost':
            from database.server_manager import MySQLServerManager
            port = self.config.get('port', 3306)
            self.server_manager = MySQLServerManager(port=port)
            logger.info("MySQL Server Manager initialized for auto-start")
        
        # Simple query cache
        self._query_cache: Dict[str, Any] = {}
        self._cache_ttl = 300  # 5 minutes TTL
        
        self._initialize_connection()
    
    def _initialize_connection(self):
        """Initialize database connection with SQLite/MySQL support."""
        from sqlalchemy.exc import OperationalError, DatabaseError
        from sqlalchemy import create_engine, text
        import threading
        from pathlib import Path
        
        try:
            if self.db_type == 'sqlite':
                # SQLite connection
                sqlite_path = self.config.get('sqlite_path', 'data/predictive_maintenance.db')
                db_file = Path(sqlite_path)
                db_file.parent.mkdir(parents=True, exist_ok=True)
                
                connection_string = f"sqlite:///{db_file.absolute()}"
                logger.info(f"Using SQLite database: {db_file.absolute()}")
                
                self.engine = create_engine(
                    connection_string,
                    echo=False,
                    pool_pre_ping=True
                )
                
            else:
                # MySQL connection
                # Try to start MySQL server in background if offline (only for localhost)
                if self.server_manager and not self.server_manager.is_server_running():
                    logger.info("MySQL server is offline - attempting to start in background...")
                    # Start server in background thread to avoid blocking
                    server_thread = threading.Thread(
                        target=self._start_server_background,
                        daemon=True
                    )
                    server_thread.start()
                    # Don't wait - proceed with connection attempt immediately
                
                # Ensure password is set
                password = self.config.get('password', '')
                if not password:
                    logger.warning("Database password is empty - using 'root' as default")
                    password = 'root'
                
                connection_string = (
                    f"mysql+pymysql://{self.config['user']}:{password}"
                    f"@{self.config['host']}:{self.config['port']}/{self.config['database']}"
                    f"?charset=utf8mb4"
                )
                
                logger.info(f"Connecting to MySQL database: {self.config['host']}:{self.config['port']}/{self.config['database']}")
                logger.info(f"Database user: {self.config['user']}")
                
                # Optimized connection pooling with fast connection timeout
                self.engine = create_engine(
                    connection_string,
                    pool_pre_ping=True,
                    pool_recycle=3600,
                    pool_size=3,  # Reduced from 5 for faster startup
                    max_overflow=5,  # Reduced from 10
                    pool_timeout=10,  # Reduced from 30 for faster failure
                    connect_args={'connect_timeout': 3},  # 3 second connection timeout
                    echo=False
                )
            
            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine,
                expire_on_commit=False  # Prevent unbound instance errors
            )
            
            # Test connection with timeout
            from sqlalchemy import text
            try:
                with self.engine.connect() as conn:
                    conn.execute(text("SELECT 1"))
                logger.info("Database connection established successfully")
                self.is_connected = True
            except OperationalError:
                logger.warning("Database connection failed - will run in offline mode")
                self.is_connected = False
        except OperationalError as e:
            logger.warning(f"Database connection failed: {e}")
            logger.info("Application will start in offline mode")
            self.is_connected = False
        except DatabaseError as e:
            logger.warning(f"Database error occurred: {e}")
            logger.info("Application will start in offline mode")
            self.is_connected = False
        except Exception as e:
            logger.warning(f"Unexpected error initializing database connection: {e}")
            logger.info("Application will start in offline mode")
            self.is_connected = False
    
    def _start_server_background(self):
        """Start MySQL server in background thread with faster timeout."""
        try:
            # Reduced timeout from 15 to 3 seconds for faster startup
            if self.server_manager.start_server(timeout=3):
                logger.info("MySQL server started successfully in background")
                # Retry connection after server starts
                import time
                time.sleep(1)
                if not self.is_connected:
                    self._retry_connection()
            else:
                logger.warning("Failed to start MySQL server in background")
                logger.info("Application will continue in offline mode")
        except Exception as e:
            logger.error(f"Error in background server start: {e}")
            logger.info("Application will continue in offline mode despite server start failure")
    
    def _retry_connection(self):
        """Retry database connection after server starts."""
        try:
            from sqlalchemy import text
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Database connection established after retry")
            self.is_connected = True
        except Exception as e:
            logger.error(f"Retry connection failed: {e}")
            self.is_connected = False
    
    def _create_database_if_not_exists(self, password: str):
        """Create database if it doesn't exist with improved error handling."""
        try:
            from sqlalchemy import create_engine, text
            
            # Connect to MySQL server without specifying database
            root_connection_string = (
                f"mysql+pymysql://{self.config['user']}:{password}"
                f"@{self.config['host']}:{self.config['port']}"
                f"?charset=utf8mb4"
            )
            
            root_engine = create_engine(root_connection_string)
            
            with root_engine.connect() as conn:
                db_name = self.config['database']
                # Check if database exists
                result = conn.execute(text(f"SHOW DATABASES LIKE '{db_name}'"))
                exists = result.fetchone()
                
                if not exists:
                    logger.info(f"Creating database: {db_name}")
                    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
                    conn.commit()
                    logger.info(f"Database {db_name} created successfully")
                else:
                    logger.info(f"Database {db_name} already exists")
            
            root_engine.dispose()
            
        except Exception as e:
            logger.error(f"Failed to create database: {e}")
            logger.info("Application will attempt to connect to existing database or continue in offline mode")
            # Don't raise - continue with connection attempt
    
    def create_tables(self):
        """Create all tables in the database."""
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create database tables: {e}")
            raise
    
    def drop_tables(self):
        """Drop all tables from the database."""
        try:
            Base.metadata.drop_all(bind=self.engine)
            logger.info("Database tables dropped successfully")
        except Exception as e:
            logger.error(f"Failed to drop database tables: {e}")
            raise
    
    @contextmanager
    def get_session(self) -> Session:
        """
        Context manager for database sessions.
        
        Yields:
            SQLAlchemy Session object
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            session.close()
    
    def _get_cache_key(self, method: str, **kwargs) -> str:
        """Generate cache key for query results."""
        key_parts = [method]
        for k, v in sorted(kwargs.items()):
            key_parts.append(f"{k}={v}")
        return "|".join(key_parts)
    
    def _get_cached(self, cache_key: str) -> Optional[Any]:
        """Get cached result if still valid."""
        if cache_key in self._query_cache:
            result, timestamp = self._query_cache[cache_key]
            if (datetime.now() - timestamp).total_seconds() < self._cache_ttl:
                return result
            else:
                del self._query_cache[cache_key]
        return None
    
    def _set_cache(self, cache_key: str, result: Any):
        """Cache a query result."""
        self._query_cache[cache_key] = (result, datetime.now())
    
    def clear_cache(self):
        """Clear all cached query results."""
        self._query_cache.clear()
        logger.info("Query cache cleared")
    
    # User Operations
    def create_user(self, username: str, password_hash: str, email: Optional[str] = None,
                    full_name: Optional[str] = None, user_level: int = 1) -> User:
        """Create a new user."""
        with self.get_session() as session:
            user = User(
                username=username,
                password_hash=password_hash,
                email=email,
                full_name=full_name,
                user_level=user_level
            )
            session.add(user)
            session.flush()
            return user
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username as a dict to avoid session detachment issues with caching."""
        cache_key = self._get_cache_key("get_user_by_username", username=username)
        cached_result = self._get_cached(cache_key)
        if cached_result is not None:
            return cached_result
        
        with self.get_session() as session:
            user = session.query(User).filter(User.username == username).first()
            if user:
                result = {
                    'user_id': user.user_id,
                    'username': user.username,
                    'password_hash': user.password_hash,
                    'email': user.email,
                    'full_name': user.full_name,
                    'user_level': user.user_level,
                    'is_active': user.is_active,
                    'created_at': user.created_at.isoformat() if user.created_at else None,
                    'role_id': user.role_id,
                    'failed_login_attempts': user.failed_login_attempts,
                    'locked_until': user.locked_until.isoformat() if user.locked_until else None
                }
                self._set_cache(cache_key, result)
                return result
        return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user by ID with caching."""
        cache_key = self._get_cache_key("get_user_by_id", user_id=user_id)
        cached_result = self._get_cached(cache_key)
        if cached_result is not None:
            return cached_result
        
        with self.get_session() as session:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                result = {
                    'user_id': user.user_id,
                    'username': user.username,
                    'email': user.email,
                    'full_name': user.full_name,
                    'user_level': user.user_level,
                    'is_active': user.is_active,
                    'created_at': user.created_at.isoformat() if user.created_at else None,
                    'role_id': user.role_id
                }
                self._set_cache(cache_key, result)
                return result
        return None
    
    def update_user_last_login(self, user_id: int):
        """Update user's last login timestamp."""
        with self.get_session() as session:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                user.last_login = datetime.utcnow()
    
    def increment_failed_login(self, user_id: int):
        """Increment failed login attempts for user."""
        with self.get_session() as session:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                user.failed_login_attempts += 1
    
    def reset_failed_login(self, user_id: int):
        """Reset failed login attempts for user."""
        with self.get_session() as session:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                user.failed_login_attempts = 0
                user.locked_until = None
    
    def lock_user(self, user_id: int, lockout_minutes: int = 15):
        """Lock user account for specified duration."""
        with self.get_session() as session:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                user.locked_until = datetime.utcnow() + timedelta(minutes=lockout_minutes)
    
    def is_user_locked(self, user_id: int) -> bool:
        """Check if user account is locked."""
        with self.get_session() as session:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user and user.locked_until:
                if datetime.utcnow() < user.locked_until:
                    return True
                else:
                    # Lockout expired, reset
                    user.failed_login_attempts = 0
                    user.locked_until = None
                    return False
            return False
    
    # Session Operations
    def create_session(self, session_id: str, user_id: int, token: str,
                      ip_address: Optional[str] = None, user_agent: Optional[str] = None) -> SessionModel:
        """Create a new session."""
        with self.get_session() as session:
            expires_at = datetime.utcnow() + timedelta(minutes=SESSION_TIMEOUT_MINUTES)
            new_session = SessionModel(
                session_id=session_id,
                user_id=user_id,
                token=token,
                expires_at=expires_at,
                ip_address=ip_address,
                user_agent=user_agent
            )
            session.add(new_session)
            session.flush()
            return new_session
    
    def get_session_by_token(self, token: str) -> Optional[SessionModel]:
        """Get session by token."""
        with self.get_session() as session:
            return session.query(SessionModel).filter(
                and_(SessionModel.token == token, SessionModel.is_active == True)
            ).first()
    
    def invalidate_session(self, session_id: str):
        """Invalidate a session."""
        with self.get_session() as session:
            sess = session.query(SessionModel).filter(SessionModel.session_id == session_id).first()
            if sess:
                sess.is_active = False
    
    def cleanup_expired_sessions(self):
        """Clean up expired sessions."""
        with self.get_session() as session:
            session.query(SessionModel).filter(
                or_(SessionModel.expires_at < datetime.utcnow(), SessionModel.is_active == False)
            ).delete()
    
    # Audit Log Operations
    def create_audit_log(self, user_id: Optional[int], action: str, details: str = "",
                         ip_address: Optional[str] = None) -> AuditLog:
        """Create an audit log entry."""
        with self.get_session() as session:
            audit_log = AuditLog(
                user_id=user_id,
                action=action,
                details=details,
                ip_address=ip_address
            )
            session.add(audit_log)
            session.flush()
            return audit_log
    
    def get_audit_logs(self, user_id: Optional[int] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get audit logs as dicts to avoid session detachment issues."""
        with self.get_session() as session:
            query = session.query(AuditLog)
            if user_id:
                query = query.filter(AuditLog.user_id == user_id)
            logs = query.order_by(AuditLog.timestamp.desc()).limit(limit).all()
            return [
                {
                    "log_id": log.log_id,
                    "user_id": log.user_id,
                    "action": log.action,
                    "details": log.details,
                    "ip_address": log.ip_address,
                    "timestamp": log.timestamp
                }
                for log in logs
            ]
    
    # Machine Operations
    def create_machine(self, machine_id: str, name: str, location: Optional[str] = None,
                      installation_date: Optional[datetime] = None, status: str = 'OPERATIONAL') -> Machine:
        """Create a new machine."""
        with self.get_session() as session:
            machine = Machine(
                machine_id=machine_id,
                name=name,
                location=location,
                installation_date=installation_date,
                status=status
            )
            session.add(machine)
            session.flush()
            return machine
    
    def get_machine(self, machine_id: str) -> Optional[Machine]:
        """Get machine by ID."""
        with self.get_session() as session:
            return session.query(Machine).filter(Machine.machine_id == machine_id).first()
    
    def get_all_machines(self) -> List[Dict[str, Any]]:
        """Get all machines as dicts to avoid session detachment issues."""
        with self.get_session() as session:
            machines = session.query(Machine).all()
            return [
                {
                    "machine_id": m.machine_id,
                    "name": m.name,
                    "location": m.location,
                    "status": m.status,
                    "created_at": m.created_at
                }
                for m in machines
            ]
    
    def update_machine_status(self, machine_id: str, status: str):
        """Update machine status."""
        with self.get_session() as session:
            machine = session.query(Machine).filter(Machine.machine_id == machine_id).first()
            if machine:
                machine.status = status
    
    # Sensor Telemetry Operations
    def create_sensor_reading(self, machine_id: str, timestamp: datetime, vibration_hz: Optional[float] = None,
                            temperature_c: Optional[float] = None, pressure_bar: Optional[float] = None,
                            anomaly_score: Optional[float] = None, predicted_rul_hours: Optional[float] = None,
                            is_anomaly: bool = False, data_source: str = 'STREAM') -> SensorTelemetry:
        """Create a new sensor reading."""
        with self.get_session() as session:
            reading = SensorTelemetry(
                machine_id=machine_id,
                timestamp=timestamp,
                vibration_hz=vibration_hz,
                temperature_c=temperature_c,
                pressure_bar=pressure_bar,
                anomaly_score=anomaly_score,
                predicted_rul_hours=predicted_rul_hours,
                is_anomaly=is_anomaly,
                data_source=data_source
            )
            session.add(reading)
            session.flush()
            return reading
    
    def get_sensor_readings(self, machine_id: str, limit: int = 1000,
                           start_time: Optional[datetime] = None, end_time: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Get sensor readings for a machine as dicts to avoid session detachment issues."""
        with self.get_session() as session:
            query = session.query(SensorTelemetry).filter(SensorTelemetry.machine_id == machine_id)
            if start_time:
                query = query.filter(SensorTelemetry.timestamp >= start_time)
            if end_time:
                query = query.filter(SensorTelemetry.timestamp <= end_time)
            readings = query.order_by(SensorTelemetry.timestamp.desc()).limit(limit).all()
            return [
                {
                    "id": r.id,
                    "machine_id": r.machine_id,
                    "timestamp": r.timestamp,
                    "vibration_hz": r.vibration_hz,
                    "temperature_c": r.temperature_c,
                    "pressure_bar": r.pressure_bar,
                    "anomaly_score": r.anomaly_score,
                    "is_anomaly": r.is_anomaly,
                    "data_source": r.data_source
                }
                for r in readings
            ]
    
    def get_latest_reading(self, machine_id: str) -> Optional[SensorTelemetry]:
        """Get the latest sensor reading for a machine."""
        with self.get_session() as session:
            return session.query(SensorTelemetry).filter(
                SensorTelemetry.machine_id == machine_id
            ).order_by(SensorTelemetry.timestamp.desc()).first()
    
    # Maintenance Log Operations
    def create_maintenance_log(self, machine_id: str, user_id: Optional[int], technician_name: str,
                              action_taken: str, notes: Optional[str] = None) -> MaintenanceLog:
        """Create a maintenance log entry."""
        with self.get_session() as session:
            log = MaintenanceLog(
                machine_id=machine_id,
                user_id=user_id,
                technician_name=technician_name,
                action_taken=action_taken,
                notes=notes
            )
            session.add(log)
            session.flush()
            return log
    
    def get_maintenance_logs(self, machine_id: Optional[str] = None, limit: int = 100) -> List[MaintenanceLog]:
        """Get maintenance logs, optionally filtered by machine."""
        with self.get_session() as session:
            query = session.query(MaintenanceLog)
            if machine_id:
                query = query.filter(MaintenanceLog.machine_id == machine_id)
            return query.order_by(MaintenanceLog.log_date.desc()).limit(limit).all()
    
    # System Settings Operations
    def get_setting(self, setting_key: str) -> Optional[SystemSetting]:
        """Get a system setting by key."""
        with self.get_session() as session:
            return session.query(SystemSetting).filter(SystemSetting.setting_key == setting_key).first()
    
    def set_setting(self, setting_key: str, setting_value: str, description: Optional[str] = None,
                    updated_by: Optional[int] = None) -> SystemSetting:
        """Set or update a system setting."""
        with self.get_session() as session:
            setting = session.query(SystemSetting).filter(SystemSetting.setting_key == setting_key).first()
            if setting:
                setting.setting_value = setting_value
                setting.updated_by = updated_by
                if description:
                    setting.description = description
            else:
                setting = SystemSetting(
                    setting_key=setting_key,
                    setting_value=setting_value,
                    description=description,
                    updated_by=updated_by
                )
                session.add(setting)
            session.flush()
            return setting
    
    # Agent Chat Operations
    def create_chat_message(self, user_id: int, message: str, response: Optional[str] = None) -> AgentChatHistory:
        """Create a chat message entry."""
        with self.get_session() as session:
            chat = AgentChatHistory(
                user_id=user_id,
                message=message,
                response=response
            )
            session.add(chat)
            session.flush()
            return chat
    
    def shutdown(self):
        """Shutdown database manager with fast exit - handle SQLite/MySQL differences."""
        logger.info("Shutting down database manager (fast mode)")
        
        # Only stop MySQL server if using MySQL
        if self.db_type == 'mysql' and self.server_manager:
            logger.info("Skipping MySQL server shutdown for faster exit")
        
        # Close engine if exists with timeout
        if self.engine:
            try:
                self.engine.dispose()
                logger.info("Database engine disposed")
            except Exception as e:
                logger.warning(f"Error disposing engine: {e}")
        
        # Clear caches
        self._query_cache.clear()
        logger.info("Database manager shutdown complete")
    
    def get_chat_history(self, user_id: int, limit: int = 50) -> List[Dict[str, Any]]:
        """Get chat history for a user as dicts to avoid session detachment issues."""
        with self.get_session() as session:
            chats = session.query(AgentChatHistory).filter(
                AgentChatHistory.user_id == user_id
            ).order_by(AgentChatHistory.timestamp.desc()).limit(limit).all()
            return [
                {
                    "chat_id": chat.chat_id,
                    "user_id": chat.user_id,
                    "message": chat.message,
                    "response": chat.response,
                    "timestamp": chat.timestamp
                }
                for chat in chats
            ]
    
    def update_chat_response(self, chat_id: int, response: str):
        """Update chat response."""
        with self.get_session() as session:
            chat = session.query(AgentChatHistory).filter(AgentChatHistory.chat_id == chat_id).first()
            if chat:
                chat.response = response
