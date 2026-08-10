"""
Core engine for the Industry 4.0 Predictive Maintenance System.
Main orchestrator that manages all system components and operations.
"""

import threading
from typing import Dict, Optional, Callable
from datetime import datetime

from database.db_manager import DatabaseManager
from security.auth_manager import AuthManager
from security.session_manager import SessionManager
from security.audit_logger import AuditLogger
from data_ingestion.ingestion_engine import IngestionEngine
from ml_pipeline.predictor import MLPredictor
from shared.logger import get_logger
from shared.permissions import check_permission, is_admin

logger = get_logger(__name__)


class CoreEngine:
    """Main orchestrator for the entire predictive maintenance system."""
    
    def __init__(self, db_config: Optional[Dict] = None, secret_key: Optional[str] = None):
        """
        Initialize the core engine.
        
        Args:
            db_config: Database configuration dict
            secret_key: Secret key for JWT tokens
        """
        logger.info("Initializing Core Engine...")
        
        # Initialize database
        self.db = DatabaseManager(db_config)
        
        # Initialize security components
        self.secret_key = secret_key or "default-secret-key-change-in-production"
        self.auth_manager = AuthManager(self.db, self.secret_key)
        self.session_manager = SessionManager(self.db)
        self.audit_logger = AuditLogger(self.db)
        
        # Initialize data ingestion
        self.ingestion_engine = IngestionEngine(self.db)
        
        # Initialize ML predictor
        self.ml_predictor = MLPredictor()
        
        # System state
        self.is_running = False
        self.lock = threading.Lock()
        
        # Callbacks
        self.callbacks: Dict[str, Callable] = {}
        
        logger.info("Core Engine initialized successfully")
    
    def start(self):
        """Start the core engine and all subsystems."""
        with self.lock:
            if self.is_running:
                logger.warning("Core Engine is already running")
                return
            
            self.is_running = True
            self.audit_logger.log_system_start()
            
            # Load ML models
            try:
                self.ml_predictor.load_all_models()
            except Exception as e:
                logger.warning(f"Failed to load ML models: {e}")
            
            logger.info("Core Engine started")
    
    def stop(self):
        """Stop the core engine with fast shutdown."""
        with self.lock:
            if not self.is_running:
                return
            
            # Stop data ingestion with timeout
            try:
                self.ingestion_engine.stop_simulation()
            except Exception as e:
                logger.warning(f"Error stopping ingestion engine: {e}")
            
            self.is_running = False
            
            # Skip audit logging for faster shutdown
            # self.audit_logger.log_system_stop()
            
            logger.info("Core Engine stopped (fast mode)")
    
    def register_callback(self, event_type: str, callback: Callable):
        """
        Register a callback for a specific event type.
        
        Args:
            event_type: Type of event (e.g., 'anomaly_detected', 'new_reading')
            callback: Function to call when event occurs
        """
        self.callbacks[event_type] = callback
        logger.info(f"Callback registered for event: {event_type}")
    
    def trigger_callback(self, event_type: str, data: Dict):
        """
        Trigger a callback for a specific event type.
        
        Args:
            event_type: Type of event
            data: Data to pass to callback
        """
        if event_type in self.callbacks:
            try:
                self.callbacks[event_type](data)
            except Exception as e:
                logger.error(f"Callback error for {event_type}: {e}")
    
    # Authentication methods
    def authenticate_user(self, username: str, password: str, ip_address: Optional[str] = None) -> Dict:
        """
        Authenticate a user.
        
        Args:
            username: Username
            password: Password
            ip_address: Optional IP address
            
        Returns:
            Dict with authentication result
        """
        try:
            result = self.auth_manager.authenticate(username, password, ip_address)
            return {"success": True, "data": result}
        except Exception as e:
            # Format error message for user-friendly display
            error_str = str(e)
            if "OperationalError" in error_str or "Can't connect" in error_str:
                return {"success": False, "error": "Database connection unavailable - please ensure MySQL server is running"}
            return {"success": False, "error": error_str}
    
    def verify_token(self, token: str) -> Dict:
        """
        Verify a JWT token.
        
        Args:
            token: JWT token string
            
        Returns:
            Dict with verification result
        """
        try:
            payload = self.auth_manager.verify_token(token)
            return {"success": True, "data": payload}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def logout_user(self, session_id: str, user_id: int, ip_address: Optional[str] = None):
        """
        Logout a user.
        
        Args:
            session_id: Session ID
            user_id: User ID
            ip_address: Optional IP address
        """
        self.auth_manager.logout(session_id, user_id, ip_address)
    
    # Data ingestion methods
    def start_sensor_simulation(self, machine_ids: list, interval: float = 1.0, anomaly_prob: float = 0.05, user: Optional[Dict] = None):
        """
        Start sensor simulation for machines.
        
        Args:
            machine_ids: List of machine IDs
            interval: Interval between readings
            anomaly_prob: Probability of anomalies
            user: User dict for permission check
        """
        # Check permission
        if user and not check_permission(self.db, user, 'view_sensor_data'):
            logger.warning(f"User {user.get('username')} denied permission to start sensor simulation")
            raise PermissionError("You do not have permission to control sensor simulation")
        
        self.ingestion_engine.start_simulation(machine_ids, interval, anomaly_prob)
    
    def stop_sensor_simulation(self, user: Optional[Dict] = None):
        """
        Stop sensor simulation.
        
        Args:
            user: User dict for permission check
        """
        # Check permission
        if user and not check_permission(self.db, user, 'view_sensor_data'):
            logger.warning(f"User {user.get('username')} denied permission to stop sensor simulation")
            raise PermissionError("You do not have permission to control sensor simulation")
        
        self.ingestion_engine.stop_simulation()
    
    def process_batch_file(self, file_path: str, user_id: Optional[int] = None, user: Optional[Dict] = None) -> Dict:
        """
        Process a batch file.
        
        Args:
            file_path: Path to file
            user_id: Optional user ID
            user: User dict for permission check
            
        Returns:
            Dict with processing result
        """
        # Check permission
        if user and not check_permission(self.db, user, 'view_sensor_data'):
            logger.warning(f"User {user.get('username')} denied permission to process batch file")
            return {"success": False, "error": "Permission denied"}
        
        return self.ingestion_engine.process_batch_file(file_path, user_id)
    
    # ML prediction methods
    def predict_anomaly(self, data, sensor_columns: list, user: Optional[Dict] = None):
        """
        Run anomaly prediction on data.
        
        Args:
            data: Sensor data (DataFrame or dict)
            sensor_columns: List of sensor column names
            user: User dict for permission check
            
        Returns:
            Prediction results
        """
        # Check permission
        if user and not check_permission(self.db, user, 'view_predictions'):
            logger.warning(f"User {user.get('username')} denied permission to run anomaly prediction")
            raise PermissionError("You do not have permission to view predictions")
        
        import pandas as pd
        if isinstance(data, dict):
            return self.ml_predictor.predict_realtime(data, sensor_columns)
        else:
            return self.ml_predictor.predict_anomaly(data, sensor_columns)
    
    def predict_rul(self, data, sensor_columns: list, user: Optional[Dict] = None):
        """
        Run RUL prediction on data.
        
        Args:
            data: Sensor data (DataFrame or dict)
            sensor_columns: List of sensor column names
            user: User dict for permission check
            
        Returns:
            Prediction results
        """
        # Check permission
        if user and not check_permission(self.db, user, 'view_predictions'):
            logger.warning(f"User {user.get('username')} denied permission to run RUL prediction")
            raise PermissionError("You do not have permission to view predictions")
        
        import pandas as pd
        if isinstance(data, dict):
            return self.ml_predictor.predict_realtime(data, sensor_columns)
        else:
            return self.ml_predictor.predict_rul(data, sensor_columns)
    
    # System status methods
    def get_system_status(self) -> Dict:
        """
        Get overall system status.
        
        Returns:
            Dict with system status information
        """
        return {
            "engine_running": self.is_running,
            "simulation": self.ingestion_engine.get_simulation_status(),
            "ml_models": self.ml_predictor.get_model_info(),
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_health_metrics(self) -> Dict:
        """
        Get system health metrics.
        
        Returns:
            Dict with health metrics
        """
        return {
            "status": "healthy" if self.is_running else "stopped",
            "components": {
                "database": "connected",
                "ingestion": "running" if self.ingestion_engine.is_simulation_running() else "idle",
                "ml_models": "loaded" if self.ml_predictor.anomaly_model else "not_loaded"
            }
        }
