"""
Ingestion engine for the Industry 4.0 Predictive Maintenance System.
Orchestrates live stream and batch file data ingestion.
"""

from typing import Optional, Callable, Dict, List
from datetime import datetime
from threading import Lock

from database.db_manager import DatabaseManager
from data_ingestion.sensor_simulator import MultiMachineSimulator
from data_ingestion.batch_parser import BatchParser, BatchParserError
from shared.logger import get_logger

logger = get_logger(__name__)


class IngestionEngine:
    """Orchestrates data ingestion from live streams and batch files."""
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize ingestion engine.
        
        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager
        self.simulator = MultiMachineSimulator()
        self.batch_parser = BatchParser()
        self.is_streaming = False
        self.lock = Lock()
        
        # Set callback for simulator
        self.simulator.set_callback(self._handle_stream_reading)
        
        logger.info("Ingestion engine initialized")
    
    def _handle_stream_reading(self, reading: Dict):
        """
        Handle a streaming sensor reading.
        
        Args:
            reading: Sensor reading dict
        """
        try:
            with self.lock:
                self.db.create_sensor_reading(
                    machine_id=reading["machine_id"],
                    timestamp=reading["timestamp"],
                    vibration_hz=reading.get("vibration_hz"),
                    temperature_c=reading.get("temperature_c"),
                    pressure_bar=reading.get("pressure_bar"),
                    anomaly_score=reading.get("anomaly_score"),
                    predicted_rul_hours=reading.get("predicted_rul_hours"),
                    is_anomaly=reading.get("is_anomaly", False),
                    data_source=reading["data_source"]
                )
        except Exception as e:
            logger.error(f"Failed to store stream reading: {e}")
    
    def start_simulation(self, machine_ids: List[str], interval_seconds: float = 1.0,
                        anomaly_probability: float = 0.05):
        """
        Start live sensor simulation for specified machines.
        
        Args:
            machine_ids: List of machine IDs to simulate
            interval_seconds: Interval between readings
            anomaly_probability: Probability of anomalous readings
        """
        with self.lock:
            # Add machines to simulator
            for machine_id in machine_ids:
                self.simulator.add_machine(machine_id, anomaly_probability)
            
            # Start simulation
            self.simulator.start_all(interval_seconds)
            self.is_streaming = True
            
        logger.info(f"Started simulation for {len(machine_ids)} machines")
    
    def stop_simulation(self):
        """Stop live sensor simulation."""
        with self.lock:
            self.simulator.stop_all()
            self.is_streaming = False
        
        logger.info("Stopped sensor simulation")
    
    def add_simulation_machine(self, machine_id: str, anomaly_probability: float = 0.05):
        """
        Add a machine to the running simulation.
        
        Args:
            machine_id: Machine ID to add
            anomaly_probability: Probability of anomalous readings
        """
        with self.lock:
            self.simulator.add_machine(machine_id, anomaly_probability)
            if self.is_streaming:
                self.simulator.simulators[machine_id].start()
        
        logger.info(f"Added machine {machine_id} to simulation")
    
    def remove_simulation_machine(self, machine_id: str):
        """
        Remove a machine from the simulation.
        
        Args:
            machine_id: Machine ID to remove
        """
        with self.lock:
            self.simulator.remove_machine(machine_id)
        
        logger.info(f"Removed machine {machine_id} from simulation")
    
    def is_simulation_running(self) -> bool:
        """Check if simulation is currently running."""
        return self.is_streaming
    
    def get_simulation_status(self) -> Dict[str, any]:
        """
        Get current simulation status.
        
        Returns:
            Dict with simulation status information
        """
        return {
            "is_running": self.is_streaming,
            "machine_count": self.simulator.get_machine_count(),
            "machines": list(self.simulator.simulators.keys())
        }
    
    def process_batch_file(self, file_path: str, user_id: Optional[int] = None) -> Dict[str, any]:
        """
        Process a batch file and ingest data into database.
        
        Args:
            file_path: Path to the batch file
            user_id: Optional user ID for audit logging
            
        Returns:
            Dict with processing results
        """
        try:
            # Parse file
            df, data_source = self.batch_parser.parse_file(file_path)
            
            # Convert to records
            records = self.batch_parser.convert_to_records(df, data_source)
            
            # Insert into database
            inserted_count = 0
            with self.lock:
                for record in records:
                    try:
                        self.db.create_sensor_reading(**record)
                        inserted_count += 1
                    except Exception as e:
                        logger.warning(f"Failed to insert record: {e}")
            
            result = {
                "success": True,
                "file_path": file_path,
                "data_source": data_source,
                "total_records": len(records),
                "inserted_records": inserted_count,
                "failed_records": len(records) - inserted_count
            }
            
            logger.info(f"Batch file processed: {inserted_count}/{len(records)} records inserted")
            return result
            
        except BatchParserError as e:
            logger.error(f"Batch file processing failed: {e}")
            return {
                "success": False,
                "file_path": file_path,
                "error": str(e)
            }
        except Exception as e:
            logger.error(f"Unexpected error processing batch file: {e}")
            return {
                "success": False,
                "file_path": file_path,
                "error": f"Unexpected error: {e}"
            }
    
    def get_file_info(self, file_path: str) -> Dict[str, any]:
        """
        Get information about a batch file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Dict with file information
        """
        return self.batch_parser.get_file_info(file_path)
    
    def create_template_file(self, output_path: str, file_type: str = "csv"):
        """
        Create a template file for batch upload.
        
        Args:
            output_path: Path where template will be saved
            file_type: Type of template (csv, excel, json)
        """
        file_type = file_type.lower()
        
        if file_type == "csv":
            self.batch_parser.create_template_csv(output_path)
        elif file_type in ["excel", "xlsx"]:
            self.batch_parser.create_template_excel(output_path)
        elif file_type == "json":
            self.batch_parser.create_template_json(output_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    def get_ingestion_stats(self) -> Dict[str, any]:
        """
        Get ingestion statistics.
        
        Returns:
            Dict with statistics
        """
        stats = {
            "simulation": {
                "is_running": self.is_streaming,
                "machine_count": self.simulator.get_machine_count()
            },
            "database": {
                "total_readings": 0,  # Would need to query DB
                "stream_readings": 0,
                "batch_readings": 0
            }
        }
        
        return stats
