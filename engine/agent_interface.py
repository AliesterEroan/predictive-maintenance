"""
Agent interface for the Industry 4.0 Predictive Maintenance System.
Handles interaction with the AI conversational agent.
"""

from typing import Dict, Optional, List
from datetime import datetime
import os

from database.db_manager import DatabaseManager
from shared.logger import get_logger

logger = get_logger(__name__)

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI library not available, AI assistant will use rule-based responses only")


class AgentInterface:
    """Interface for AI agent interactions."""
    
    def __init__(self, db_manager: DatabaseManager, config_manager=None):
        """
        Initialize agent interface.
        
        Args:
            db_manager: Database manager instance
            config_manager: Optional config manager for AI settings
        """
        self.db = db_manager
        self.config_manager = config_manager
        self.ai_enabled = False
        self.openai_client = None
        self.ai_model = "gpt-3.5-turbo"
        self.fallback_to_rules = True
        
        # Load AI configuration
        self._load_ai_config()
        
        logger.info("Agent interface initialized")
    
    def _load_ai_config(self):
        """Load AI configuration from config manager or environment variables."""
        try:
            # Try to get from config manager first
            if self.config_manager:
                self.ai_enabled = self.config_manager.get("ai.enabled", False)
                self.ai_model = self.config_manager.get("ai.model", "gpt-3.5-turbo")
                self.fallback_to_rules = self.config_manager.get("ai.fallback_to_rules", True)
                api_key = self.config_manager.get("ai.api_key", "")
            
            # Fall back to environment variable if no API key in config
            if not api_key:
                api_key = os.environ.get("OPENAI_API_KEY", "")
            
            # Initialize OpenAI client if enabled and API key is available
            if self.ai_enabled and OPENAI_AVAILABLE and api_key:
                try:
                    self.openai_client = openai.OpenAI(api_key=api_key)
                    logger.info("OpenAI client initialized successfully")
                except Exception as e:
                    logger.warning(f"Failed to initialize OpenAI client: {e}")
                    if self.fallback_to_rules:
                        logger.info("Will use rule-based responses as fallback")
            elif self.ai_enabled and not OPENAI_AVAILABLE:
                logger.warning("AI enabled but OpenAI library not available")
                if self.fallback_to_rules:
                    logger.info("Will use rule-based responses as fallback")
            elif self.ai_enabled and not api_key:
                logger.warning("AI enabled but no API key provided")
                if self.fallback_to_rules:
                    logger.info("Will use rule-based responses as fallback")
            else:
                logger.info("AI disabled, using rule-based responses only")
                
        except Exception as e:
            logger.error(f"Error loading AI configuration: {e}")
            if self.fallback_to_rules:
                logger.info("Will use rule-based responses as fallback")
    
    def send_message(self, user_id: int, message: str) -> Dict:
        """
        Send a message to the agent and get response.
        
        Args:
            user_id: User ID
            message: User message
            
        Returns:
            Dict with response
        """
        try:
            # Store user message
            chat_entry = self.db.create_chat_message(user_id, message)
            
            # Generate agent response
            response = self._generate_response(message, user_id)
            
            # Update chat entry with response
            self.db.update_chat_response(chat_entry.chat_id, response)
            
            logger.info(f"Agent message processed for user {user_id}")
            
            return {
                "success": True,
                "user_message": message,
                "agent_response": response,
                "timestamp": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Error processing agent message: {e}")
            return {
                "success": False,
                "error": str(e),
                "user_message": message,
                "agent_response": None,
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def _generate_response(self, message: str, user_id: int) -> str:
        """
        Generate agent response using AI API or rule-based fallback.
        
        Args:
            message: User message
            user_id: User ID
            
        Returns:
            Agent response string
        """
        # Try to use OpenAI API if enabled and available
        if self.ai_enabled and self.openai_client and OPENAI_AVAILABLE:
            try:
                return self._generate_ai_response(message, user_id)
            except Exception as e:
                logger.error(f"OpenAI API call failed: {e}")
                if self.fallback_to_rules:
                    logger.info("Falling back to rule-based responses")
                    return self._generate_rule_based_response(message, user_id)
                else:
                    return "I apologize, but I'm currently unable to process your request. Please try again later or contact support."
        
        # Use rule-based responses as fallback or if AI is disabled
        return self._generate_rule_based_response(message, user_id)
    
    def _generate_ai_response(self, message: str, user_id: int) -> str:
        """
        Generate response using OpenAI API with system context.
        
        Args:
            message: User message
            user_id: User ID
            
        Returns:
            AI-generated response string
        """
        # Get system context for the AI
        system_context = self.get_system_context()
        
        # Create system prompt with context
        system_prompt = f"""You are an AI assistant for an Industry 4.0 Predictive Maintenance System. Your role is to help users understand and operate the predictive maintenance system.

Current System Context:
- Total Machines: {system_context['total_machines']}
- Operational Machines: {system_context['operational_machines']}
- Machines in Maintenance: {system_context['maintenance_machines']}
- Offline Machines: {system_context['offline_machines']}

System Capabilities:
- Real-time sensor monitoring (vibration, temperature, pressure)
- Anomaly detection using ML models (Isolation Forest, One-Class SVM)
- Remaining Useful Life (RUL) prediction (XGBoost, Random Forest)
- Maintenance logging and tracking
- Multi-level user authorization (Viewer, Operator, Technician, Engineer, Admin)

Key Information:
- Anomaly thresholds: Vibration > 800 Hz, Temperature > 120°C, Pressure > 85 bar
- ML models typically achieve 85-95% accuracy
- The system uses both desktop (CustomTkinter) and web (Streamlit) interfaces

Provide helpful, accurate, and context-aware responses. Be concise but informative. If you don't know specific details about the current system state, suggest the user check the dashboard for real-time information."""

        # Get recent chat history for context
        chat_history = self.get_chat_history(user_id, limit=5)
        conversation_history = []
        for chat in reversed(chat_history):
            conversation_history.append({"role": "user", "content": chat["user_message"]})
            if chat["agent_response"]:
                conversation_history.append({"role": "assistant", "content": chat["agent_response"]})
        
        # Add current message
        conversation_history.append({"role": "user", "content": message})
        
        # Call OpenAI API
        try:
            response = self.openai_client.chat.completions.create(
                model=self.ai_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    *conversation_history[-10:]  # Limit to last 10 messages to save tokens
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            ai_response = response.choices[0].message.content.strip()
            logger.info("OpenAI API response generated successfully")
            return ai_response
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise
    
    def _generate_rule_based_response(self, message: str, user_id: int) -> str:
        """
        Generate rule-based response with system context (fallback).
        
        Args:
            message: User message
            user_id: User ID
            
        Returns:
            Agent response string
        """
        message_lower = message.lower()
        
        # Get system context for intelligent responses
        system_context = self.get_system_context()
        
        # Greeting responses
        if "hello" in message_lower or "hi" in message_lower or "hey" in message_lower:
            return f"Hello! I'm your predictive maintenance assistant. I'm currently monitoring {system_context['total_machines']} machines ({system_context['operational_machines']} operational, {system_context['maintenance_machines']} in maintenance). How can I help you today?"
        
        # Anomaly-related queries
        elif "anomaly" in message_lower:
            return self._handle_anomaly_query(message_lower, system_context)
        
        # RUL-related queries
        elif "rul" in message_lower or "remaining useful life" in message_lower:
            return self._handle_rul_query(message_lower, system_context)
        
        # Maintenance-related queries
        elif "maintenance" in message_lower:
            return self._handle_maintenance_query(message_lower, system_context)
        
        # Status/health queries
        elif "status" in message_lower or "health" in message_lower:
            return self._handle_status_query(message_lower, system_context)
        
        # Machine-specific queries
        elif "machine" in message_lower:
            return self._handle_machine_query(message_lower, system_context)
        
        # Sensor data queries
        elif "sensor" in message_lower or "vibration" in message_lower or "temperature" in message_lower or "pressure" in message_lower:
            return self._handle_sensor_query(message_lower, system_context)
        
        # Help queries
        elif "help" in message_lower or "what can you do" in message_lower:
            return self._handle_help_query()
        
        # Prediction queries
        elif "predict" in message_lower or "prediction" in message_lower:
            return self._handle_prediction_query(message_lower, system_context)
        
        # Default response
        else:
            return self._handle_general_query(message, system_context)
    
    def _handle_anomaly_query(self, message: str, context: Dict) -> str:
        """Handle anomaly-related queries."""
        if "how" in message and "detect" in message:
            return "Anomalies are detected using ML models (Isolation Forest and One-Class SVM) that analyze sensor patterns. The system monitors vibration, temperature, and pressure readings against learned normal patterns to identify deviations that may indicate potential failures."
        elif "threshold" in message:
            return "Current anomaly thresholds: Vibration > 800 Hz, Temperature > 120°C, Pressure > 85 bar. These can be adjusted in the system settings based on your equipment specifications."
        else:
            return f"Anomaly detection is currently active across {context['total_machines']} machines. The system uses ML models to identify abnormal sensor patterns that may indicate equipment issues. Check the dashboard for real-time anomaly alerts."
    
    def _handle_rul_query(self, message: str, context: Dict) -> str:
        """Handle RUL-related queries."""
        if "how" in message and "calculate" in message:
            return "RUL (Remaining Useful Life) is calculated using XGBoost and Random Forest models trained on historical sensor data. The models analyze patterns in vibration, temperature, and pressure to predict when equipment might fail."
        elif "accuracy" in message:
            return "Our RUL models typically achieve 85-95% accuracy depending on data quality and equipment type. Regular model retraining with fresh data improves prediction accuracy."
        else:
            return "Remaining Useful Life (RUL) estimates how long a machine can operate before failure. Our ML models predict RUL based on historical sensor data patterns. Machines with low RUL are flagged for priority maintenance scheduling."
    
    def _handle_maintenance_query(self, message: str, context: Dict) -> str:
        """Handle maintenance-related queries."""
        if "log" in message or "add" in message:
            return "You can add maintenance logs through the Maintenance Logs page. Include the machine ID, technician name, action taken, and any notes. This helps track equipment history and improve future predictions."
        elif "schedule" in message:
            return f"Currently {context['maintenance_machines']} machines are in maintenance. Use the dashboard to view maintenance schedules and prioritize based on RUL predictions and anomaly alerts."
        else:
            return "Maintenance logs track all repair activities performed on machines. This historical data is crucial for training ML models and improving prediction accuracy. You can view and add logs through the system interface."
    
    def _handle_status_query(self, message: str, context: Dict) -> str:
        """Handle status/health queries."""
        operational_pct = (context['operational_machines'] / context['total_machines'] * 100) if context['total_machines'] > 0 else 0
        
        status_report = f"""System Health Report:
- Total Machines: {context['total_machines']}
- Operational: {context['operational_machines']} ({operational_pct:.1f}%)
- In Maintenance: {context['maintenance_machines']}
- Offline: {context['offline_machines']}

Overall system health is {'Good' if operational_pct > 80 else 'Fair' if operational_pct > 50 else 'Poor'}. Check the dashboard for detailed machine status and real-time metrics."""
        
        return status_report
    
    def _handle_machine_query(self, message: str, context: Dict) -> str:
        """Handle machine-specific queries."""
        if "list" in message or "all" in message:
            machines = self.db.get_all_machines()
            machine_list = "\n".join([f"- {m['machine_id']}: {m['name']} ({m['status']})" for m in machines[:5]])
            if len(machines) > 5:
                machine_list += f"\n... and {len(machines) - 5} more"
            return f"Currently monitoring {len(machines)} machines:\n{machine_list}"
        elif "add" in message:
            return "To add a new machine, use the Admin page (requires Admin permissions) or contact your system administrator. You'll need to provide the machine ID, name, location, and initial status."
        else:
            return f"The system is monitoring {context['total_machines']} machines. You can view detailed machine information on the Dashboard, including real-time sensor readings, status, and RUL predictions."
    
    def _handle_sensor_query(self, message: str, context: Dict) -> str:
        """Handle sensor data queries."""
        if "vibration" in message:
            return "Vibration sensors measure equipment vibration frequency in Hz. Normal range is 0-800 Hz. High vibration often indicates bearing wear, imbalance, or misalignment. The system uses vibration data for anomaly detection and RUL prediction."
        elif "temperature" in message:
            return "Temperature sensors measure equipment temperature in °C. Normal operating range is typically -20 to 120°C. Rising temperature can indicate friction, cooling system issues, or electrical problems. Temperature trends are key predictors of equipment health."
        elif "pressure" in message:
            return "Pressure sensors measure hydraulic/pneumatic pressure in bar. Normal range is 0-85 bar. Pressure deviations can indicate leaks, pump failures, or valve issues. Pressure data is used for anomaly detection and predictive maintenance."
        else:
            return "The system monitors three main sensor types: Vibration (Hz), Temperature (°C), and Pressure (bar). These sensors provide real-time data for anomaly detection, RUL prediction, and equipment health assessment."
    
    def _handle_help_query(self) -> str:
        """Handle help queries."""
        return """I can help you with:

📊 **System Information**
- Machine status and health reports
- Sensor data explanations
- Anomaly detection details
- RUL prediction information

🔧 **Maintenance Operations**
- Maintenance logging guidance
- Scheduling recommendations
- Equipment troubleshooting tips

🤖 **AI & ML**
- How anomaly detection works
- RUL calculation methods
- Model training information
- Prediction accuracy details

💡 **General Assistance**
- System navigation help
- Feature explanations
- Best practices for predictive maintenance

Try asking about specific machines, sensor readings, or maintenance tasks!"""
    
    def _handle_prediction_query(self, message: str, context: Dict) -> str:
        """Handle prediction queries."""
        if "accuracy" in message:
            return "Our ML models achieve 85-95% accuracy depending on data quality. Anomaly detection uses Isolation Forest and One-Class SVM. RUL prediction uses XGBoost and Random Forest. Regular retraining with fresh data maintains accuracy."
        elif "retrain" in message or "train" in message:
            return "Model retraining is available on the ML Models page (requires Engineer or Admin permissions). The system automatically suggests retraining when prediction accuracy drops or new data patterns emerge."
        else:
            return "The system uses ML models for real-time predictions: anomaly detection identifies abnormal sensor patterns, RUL prediction estimates remaining equipment life, and failure classification predicts specific failure types. All predictions are displayed on the dashboard."
    
    def _handle_general_query(self, message: str, context: Dict) -> str:
        """Handle general queries."""
        return f"I understand you're asking about: \"{message}\". For specific system operations, please use the dashboard interface. I can provide information about machines, sensors, maintenance, predictions, and system status. Type 'help' to see what I can assist with."
    
    def get_chat_history(self, user_id: int, limit: int = 50) -> List[Dict]:
        """
        Get chat history for a user.
        
        Args:
            user_id: User ID
            limit: Maximum number of messages to retrieve
            
        Returns:
            List of chat message dicts
        """
        chats = self.db.get_chat_history(user_id, limit)
        
        return [
            {
                "chat_id": chat["chat_id"],
                "user_message": chat["message"],
                "agent_response": chat["response"],
                "timestamp": chat["timestamp"].isoformat() if chat["timestamp"] else None
            }
            for chat in chats
        ]
    
    def clear_chat_history(self, user_id: int):
        """
        Clear chat history for a user.
        
        Args:
            user_id: User ID
        """
        with self.db.get_session() as session:
            from database.models import AgentChatHistory
            session.query(AgentChatHistory).filter(
                AgentChatHistory.user_id == user_id
            ).delete()
        
        logger.info(f"Chat history cleared for user {user_id}")
    
    def get_system_context(self) -> Dict:
        """
        Get system context for agent responses.
        
        Returns:
            Dict with system information
        """
        machines = self.db.get_all_machines()
        
        return {
            "total_machines": len(machines),
            "operational_machines": sum(1 for m in machines if m.status == "OPERATIONAL"),
            "maintenance_machines": sum(1 for m in machines if m.status == "MAINTENANCE"),
            "offline_machines": sum(1 for m in machines if m.status == "OFFLINE"),
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_machine_context(self, machine_id: str) -> Optional[Dict]:
        """
        Get context for a specific machine.
        
        Args:
            machine_id: Machine ID
            
        Returns:
            Dict with machine information or None
        """
        machine = self.db.get_machine(machine_id)
        if not machine:
            return None
        
        latest_reading = self.db.get_latest_reading(machine_id)
        
        return {
            "machine_id": machine.machine_id,
            "name": machine.name,
            "location": machine.location,
            "status": machine.status,
            "latest_reading": {
                "timestamp": latest_reading.timestamp.isoformat() if latest_reading else None,
                "vibration_hz": latest_reading.vibration_hz if latest_reading else None,
                "temperature_c": latest_reading.temperature_c if latest_reading else None,
                "pressure_bar": latest_reading.pressure_bar if latest_reading else None,
                "anomaly_score": latest_reading.anomaly_score if latest_reading else None
            } if latest_reading else None
        }
