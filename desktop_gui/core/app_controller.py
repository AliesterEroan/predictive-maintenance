"""
Application controller for the desktop GUI.
Connects UI events to backend logic.
"""

import sys
import subprocess
import threading
from pathlib import Path
from typing import Optional, Dict, Any

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from engine.core_engine import CoreEngine
from engine.config_manager import ConfigManager
from shared.logger import get_logger

logger = get_logger(__name__)


class AppController:
    """Controller for the desktop application."""
    
    def __init__(self):
        """Initialize application controller."""
        logger.info("Initializing App Controller")
        
        # Load configuration
        self.config_manager = ConfigManager()
        self.config = self.config_manager.load_config()
        
        # Initialize core engine
        db_config = self.config_manager.get_database_config()
        secret_key = self.config_manager.get("security.secret_key", "default-secret-key")
        
        try:
            self.engine = CoreEngine(db_config, secret_key)
            self.engine.start()
            self.db_connected = True
            # Set db_manager reference for User Management view
            self.db_manager = self.engine.db
            logger.info("Core engine started successfully")
            
            # Initialize database schema and seed data if needed
            self._initialize_database_if_needed()
        except Exception as e:
            logger.error(f"Failed to initialize core engine: {e}")
            logger.warning("Application will run in offline mode - database features will be unavailable")
            self.engine = None
            self.db_manager = None
            self.db_connected = False
        
        # Current user session
        self.current_user: Optional[Dict] = None
        self.current_session: Optional[Dict] = None
        
        # Streamlit web dashboard process
        self.streamlit_process: Optional[subprocess.Popen] = None
        
        # Simulation manager for persistent simulation state
        self.simulation_manager = None
        self._simulation_running = False
        
        logger.info("App Controller initialized")
    
    def login(self, username: str, password: str, ip_address: Optional[str] = None) -> Dict[str, Any]:
        """
        Authenticate user login.
        
        Args:
            username: Username
            password: Password
            ip_address: Optional IP address
            
        Returns:
            Dict with login result
        """
        if not self.db_connected or not self.engine:
            return {"success": False, "error": "Database connection unavailable - please ensure MySQL server is running"}
        
        result = self.engine.authenticate_user(username, password, ip_address)
        
        if result["success"]:
            self.current_user = result["data"]
            self.current_session = {
                "session_id": result["data"]["session_id"],
                "token": result["data"]["token"]
            }
            logger.info(f"User logged in: {username}")
        
        return result
    
    def logout(self):
        """Logout current user."""
        if self.current_user and self.current_session:
            self.engine.logout_user(
                self.current_session["session_id"],
                self.current_user["user_id"]
            )
            self.current_user = None
            self.current_session = None
            logger.info("User logged out")
    
    def get_user_permissions(self) -> list:
        """Get current user's permissions."""
        if not self.current_user:
            return []
        
        from shared.constants import PERMISSIONS
        return PERMISSIONS.get(self.current_user["user_level"], [])
    
    def check_permission(self, permission: str) -> bool:
        """Check if current user has a specific permission."""
        return permission in self.get_user_permissions()
    
    def get_system_status(self) -> Dict:
        """Get current system status."""
        return self.engine.get_system_status()
    
    def start_sensor_simulation(self, machine_ids: list):
        """Start sensor simulation."""
        self.engine.start_sensor_simulation(machine_ids)
    
    def stop_sensor_simulation(self):
        """Stop sensor simulation."""
        self.engine.stop_sensor_simulation()
    
    def start_simulation_manager(self, callback=None):
        """Start the simulation manager at app controller level."""
        if self.simulation_manager is None:
            from data_ingestion.sensor_simulator import MultiMachineSimulator
            self.simulation_manager = MultiMachineSimulator()
        
        # Set up database callback to store sensor readings
        def store_reading(reading):
            """Callback to store sensor readings in database."""
            try:
                self.db_manager.create_sensor_reading(
                    machine_id=reading["machine_id"],
                    timestamp=reading["timestamp"],
                    vibration_hz=reading.get("vibration_hz"),
                    temperature_c=reading.get("temperature_c"),
                    pressure_bar=reading.get("pressure_bar"),
                    anomaly_score=reading.get("anomaly_score"),
                    predicted_rul_hours=reading.get("predicted_rul_hours"),
                    is_anomaly=reading.get("is_anomaly", False),
                    data_source=reading.get("data_source", "SIMULATION")
                )
            except Exception as e:
                logger.error(f"Failed to store sensor reading: {e}")
        
        self.simulation_manager.set_callback(store_reading)
        
        # Get machines from database
        machines = self.get_machines()
        
        if not machines:
            # Create sample machines if none exist
            logger.info("No machines found, creating sample machines")
            sample_machines = [
                ("MACHINE-001", "CNC Milling Machine A", "Workshop A", "OPERATIONAL"),
                ("MACHINE-002", "CNC Lathe Machine B", "Workshop A", "OPERATIONAL"),
                ("MACHINE-003", "Hydraulic Press C", "Workshop B", "MAINTENANCE"),
                ("MACHINE-004", "Assembly Robot D", "Assembly Line", "OPERATIONAL"),
                ("MACHINE-005", "Quality Scanner E", "QC Station", "OPERATIONAL"),
            ]
            
            for machine_id, name, location, status in sample_machines:
                try:
                    self.db_manager.create_machine(machine_id, name, location, status=status)
                    logger.info(f"Created machine: {machine_id}")
                except Exception as e:
                    logger.warning(f"Machine {machine_id} may already exist: {e}")
            
            machines = self.get_machines()
        
        # Add machines to simulator
        for machine in machines:
            machine_id = machine.get("machine_id") if isinstance(machine, dict) else machine.machine_id
            if machine_id not in self.simulation_manager.simulators:
                self.simulation_manager.add_machine(machine_id, anomaly_probability=0.05)
        
        # Start all simulations
        self.simulation_manager.start_all(interval_seconds=1.0)
        
        # Set additional callback for UI updates if provided
        if callback:
            # Store the original callback and call both
            original_callback = callback
            def combined_callback(reading):
                store_reading(reading)  # Always store to database
                original_callback(reading)  # Then call UI callback
            self.simulation_manager.set_callback(combined_callback)
        
        self._simulation_running = True
        logger.info(f"Simulation started for {len(machines)} machines")
    
    def stop_simulation_manager(self):
        """Stop the simulation manager."""
        if self.simulation_manager:
            self.simulation_manager.stop_all()
            self._simulation_running = False
            logger.info("Simulation stopped")
    
    def is_simulation_running(self) -> bool:
        """Check if simulation is running."""
        return self._simulation_running
    
    def get_simulation_manager(self):
        """Get the simulation manager instance."""
        return self.simulation_manager
    
    def process_batch_file(self, file_path: str) -> Dict:
        """Process a batch file."""
        user_id = self.current_user["user_id"] if self.current_user else None
        return self.engine.process_batch_file(file_path, user_id)
    
    def send_agent_message(self, message: str) -> Dict:
        """Send message to AI agent."""
        if not self.current_user:
            return {"success": False, "error": "Not logged in"}
        
        from engine.agent_interface import AgentInterface
        agent = AgentInterface(self.engine.db, self.config_manager)
        return agent.send_message(self.current_user["user_id"], message)
    
    def get_chat_history(self) -> list:
        """Get chat history for current user."""
        if not self.current_user:
            return []
        
        from engine.agent_interface import AgentInterface
        agent = AgentInterface(self.engine.db, self.config_manager)
        return agent.get_chat_history(self.current_user["user_id"])
    
    def get_machines(self) -> list:
        """Get all machines."""
        return self.engine.db.get_all_machines()
    
    def get_sensor_readings(self, machine_id: str, limit: int = 100) -> list:
        """Get sensor readings for a machine."""
        return self.engine.db.get_sensor_readings(machine_id, limit)
    
    def get_maintenance_logs(self, machine_id: Optional[str] = None) -> list:
        """Get maintenance logs."""
        return self.engine.db.get_maintenance_logs(machine_id)
    
    def add_maintenance_log(self, machine_id: str, technician_name: str, 
                          action_taken: str, notes: str) -> bool:
        """Add a maintenance log."""
        try:
            user_id = self.current_user["user_id"] if self.current_user else None
            self.engine.db.create_maintenance_log(
                machine_id, user_id, technician_name, action_taken, notes
            )
            return True
        except Exception as e:
            logger.error(f"Failed to add maintenance log: {e}")
            return False
    
    def get_audit_logs(self, limit: int = 100) -> list:
        """Get audit logs."""
        return self.engine.db.get_audit_logs(None, limit)
    
    def get_settings(self) -> Dict:
        """Get system settings."""
        return self.config
    
    def update_setting(self, key: str, value: Any):
        """Update a system setting."""
        self.config_manager.set(key, value)
        self.config_manager.save_config()
    
    def _initialize_database_if_needed(self):
        """Initialize database schema and seed default data if needed."""
        try:
            from database.init_db import initialize_database
            from database.db_manager import DatabaseManager
            from shared.constants import DEFAULT_DB_CONFIG
            
            # Check if admin user exists (indicates some initialization)
            try:
                with self.engine.db.get_session() as session:
                    from database.models import User
                    admin_user = session.query(User).filter_by(username="admin").first()
                    if admin_user:
                        logger.info(f"Database already initialized with admin user")
                        return
            except Exception as e:
                logger.info(f"Database tables may not exist, initializing: {e}")
            
            # Initialize database (includes user creation with roles)
            logger.info("Running database initialization...")
            db_config = self.config_manager.get_database_config()
            if initialize_database(db_config):
                logger.info("Database initialized successfully with users and roles")
                
                # Create sample machines only (users are already created by init_db)
                try:
                    db = DatabaseManager(db_config)
                    sample_machines = [
                        ("MACHINE-001", "CNC Milling Machine A", "Workshop A", "OPERATIONAL"),
                        ("MACHINE-002", "CNC Lathe Machine B", "Workshop A", "OPERATIONAL"),
                        ("MACHINE-003", "Hydraulic Press C", "Workshop B", "MAINTENANCE"),
                        ("MACHINE-004", "Assembly Robot D", "Assembly Line", "OPERATIONAL"),
                        ("MACHINE-005", "Quality Scanner E", "QC Station", "OPERATIONAL"),
                    ]
                    
                    for machine_id, name, location, status in sample_machines:
                        try:
                            existing_machine = db.get_machine_by_id(machine_id)
                            if not existing_machine:
                                db.create_machine(machine_id, name, location, status=status)
                                logger.info(f"Created machine: {machine_id}")
                        except Exception as e:
                            logger.warning(f"Machine {machine_id} may already exist: {e}")
                except Exception as e:
                    logger.warning(f"Failed to create sample machines: {e}")
            else:
                logger.warning("Database initialization failed")
                
        except Exception as e:
            logger.error(f"Error in database initialization: {e}")
    
    def launch_web_dashboard(self):
        """Launch the Streamlit web dashboard if not already running."""
        if self.streamlit_process and self.streamlit_process.poll() is None:
            logger.info("Streamlit web dashboard is already running")
            return True
        
        try:
            project_root = Path(__file__).parent.parent.parent
            web_dashboard_path = project_root / "web_dashboard" / "app.py"
            
            if not web_dashboard_path.exists():
                logger.error(f"Web dashboard not found at {web_dashboard_path}")
                return False
            
            # Launch Streamlit in background
            cmd = [
                sys.executable, "-m", "streamlit", "run",
                str(web_dashboard_path),
                "--port", "8501",
                "--server.headless", "true",
                "--server.enableCORS", "false"
            ]
            
            self.streamlit_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            
            logger.info(f"Streamlit web dashboard launched on http://localhost:8501")
            return True
            
        except Exception as e:
            logger.error(f"Failed to launch Streamlit web dashboard: {e}")
            return False
    
    def stop_web_dashboard(self):
        """Stop the Streamlit web dashboard if running."""
        if self.streamlit_process and self.streamlit_process.poll() is None:
            try:
                self.streamlit_process.terminate()
                self.streamlit_process.wait(timeout=5)
                logger.info("Streamlit web dashboard stopped")
            except subprocess.TimeoutExpired:
                self.streamlit_process.kill()
                logger.warning("Streamlit web dashboard force-killed")
            except Exception as e:
                logger.error(f"Error stopping Streamlit web dashboard: {e}")
            self.streamlit_process = None
    
    def shutdown(self):
        """Shutdown the application with fast exit."""
        logger.info("Shutting down App Controller (fast mode)")
        
        # Stop Streamlit web dashboard with timeout
        try:
            self.stop_web_dashboard()
        except Exception as e:
            logger.warning(f"Error stopping web dashboard: {e}")
        
        # Stop engine with timeout
        if self.engine:
            try:
                self.engine.stop()
            except Exception as e:
                logger.warning(f"Error stopping engine: {e}")
            
            # Shutdown database manager (fast mode)
            if hasattr(self.engine, 'db') and self.engine.db:
                try:
                    self.engine.db.shutdown()
                except Exception as e:
                    logger.warning(f"Error shutting down database: {e}")
        
        logger.info("App Controller shutdown complete")
