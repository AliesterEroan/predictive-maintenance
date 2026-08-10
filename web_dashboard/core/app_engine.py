"""
Web engine for the Streamlit dashboard.
Manages backend integration for web interface.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from engine.core_engine import CoreEngine
from engine.config_manager import ConfigManager
from shared.logger import get_logger

logger = get_logger(__name__)


class WebEngine:
    """Engine for web dashboard backend integration."""
    
    def __init__(self):
        """Initialize web engine."""
        logger.info("Initializing Web Engine")
        
        # Load configuration
        self.config_manager = ConfigManager()
        self.config = self.config_manager.load_config()
        
        # Initialize core engine
        db_config = self.config_manager.get_database_config()
        secret_key = self.config_manager.get("security.secret_key", "default-secret-key")
        
        self.engine = CoreEngine(db_config, secret_key)
        self.engine.start()
        
        logger.info("Web Engine initialized")
    
    def authenticate(self, username: str, password: str) -> dict:
        """Authenticate user."""
        return self.engine.authenticate_user(username, password)
    
    def get_machines(self) -> list:
        """Get all machines."""
        return self.engine.db.get_all_machines()
    
    def get_sensor_readings(self, machine_id: str, limit: int = 100) -> list:
        """Get sensor readings."""
        return self.engine.db.get_sensor_readings(machine_id, limit)
    
    def get_maintenance_logs(self, machine_id: str = None) -> list:
        """Get maintenance logs."""
        return self.engine.db.get_maintenance_logs(machine_id)
    
    def get_audit_logs(self, limit: int = 100) -> list:
        """Get audit logs."""
        return self.engine.db.get_audit_logs(None, limit)
    
    def send_agent_message(self, user_id: int, message: str) -> dict:
        """Send message to AI agent."""
        from engine.agent_interface import AgentInterface
        agent = AgentInterface(self.engine.db)
        return agent.send_message(user_id, message)
    
    def get_chat_history(self, user_id: int) -> list:
        """Get chat history."""
        from engine.agent_interface import AgentInterface
        agent = AgentInterface(self.engine.db)
        return agent.get_chat_history(user_id)
    
    def get_system_status(self) -> dict:
        """Get system status."""
        return self.engine.get_system_status()
    
    def shutdown(self):
        """Shutdown the engine."""
        self.engine.stop()
