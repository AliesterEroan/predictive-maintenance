"""
Sensor simulator for the Industry 4.0 Predictive Maintenance System.
Generates real-time simulated sensor telemetry data for testing and demonstration.
"""

import random
import time
from typing import Dict, Optional, Callable
from datetime import datetime
from threading import Thread, Event

from shared.constants import SENSOR_RANGES, ANOMALY_THRESHOLDS
from shared.logger import get_logger

logger = get_logger(__name__)


class SensorSimulator:
    """Simulates real-time sensor data for machines."""
    
    def __init__(self, machine_id: str, anomaly_probability: float = 0.05):
        """
        Initialize sensor simulator for a machine.
        
        Args:
            machine_id: Machine identifier
            anomaly_probability: Probability of generating anomalous readings (0-1)
        """
        self.machine_id = machine_id
        self.anomaly_probability = anomaly_probability
        self.is_running = False
        self.stop_event = Event()
        self.simulation_thread: Optional[Thread] = None
        self.callback: Optional[Callable] = None
        
        # Base values for realistic simulation
        self.base_values = {
            "vibration_hz": 450.0,
            "temperature_c": 65.0,
            "pressure_bar": 45.0
        }
        
        logger.info(f"Sensor simulator initialized for machine {machine_id}")
    
    def set_callback(self, callback: Callable):
        """
        Set callback function to be called with each generated reading.
        
        Args:
            callback: Function that accepts a dict with sensor data
        """
        self.callback = callback
    
    def _generate_reading(self) -> Dict[str, any]:
        """
        Generate a single sensor reading with realistic variation.
        
        Returns:
            Dict containing sensor data
        """
        # Determine if this should be an anomaly
        is_anomaly = random.random() < self.anomaly_probability
        
        # Generate readings with random variation
        vibration = self.base_values["vibration_hz"] + random.gauss(0, 50)
        temperature = self.base_values["temperature_c"] + random.gauss(0, 5)
        pressure = self.base_values["pressure_bar"] + random.gauss(0, 3)
        
        # Apply anomaly if triggered
        if is_anomaly:
            vibration += random.uniform(200, 400)
            temperature += random.uniform(20, 40)
            pressure += random.uniform(15, 30)
        
        # Clamp to valid ranges
        vibration = max(SENSOR_RANGES["vibration_hz"]["min"], 
                      min(SENSOR_RANGES["vibration_hz"]["max"], vibration))
        temperature = max(SENSOR_RANGES["temperature_c"]["min"], 
                        min(SENSOR_RANGES["temperature_c"]["max"], temperature))
        pressure = max(SENSOR_RANGES["pressure_bar"]["min"], 
                     min(SENSOR_RANGES["pressure_bar"]["max"], pressure))
        
        # Calculate anomaly score (0-1)
        anomaly_score = self._calculate_anomaly_score(vibration, temperature, pressure)
        
        return {
            "machine_id": self.machine_id,
            "timestamp": datetime.utcnow(),
            "vibration_hz": round(vibration, 2),
            "temperature_c": round(temperature, 2),
            "pressure_bar": round(pressure, 2),
            "anomaly_score": round(anomaly_score, 4),
            "is_anomaly": anomaly_score > 0.7,
            "data_source": "STREAM"
        }
    
    def _calculate_anomaly_score(self, vibration: float, temperature: float, pressure: float) -> float:
        """
        Calculate anomaly score based on threshold proximity.
        
        Args:
            vibration: Vibration reading
            temperature: Temperature reading
            pressure: Pressure reading
            
        Returns:
            Anomaly score between 0 and 1
        """
        # Calculate how close each reading is to its threshold
        vib_score = min(1.0, vibration / ANOMALY_THRESHOLDS["vibration_hz"])
        temp_score = min(1.0, temperature / ANOMALY_THRESHOLDS["temperature_c"])
        press_score = min(1.0, pressure / ANOMALY_THRESHOLDS["pressure_bar"])
        
        # Weighted average (vibration is most critical)
        anomaly_score = (vib_score * 0.5 + temp_score * 0.3 + press_score * 0.2)
        return anomaly_score
    
    def start(self, interval_seconds: float = 1.0):
        """
        Start the sensor simulation in a background thread.
        
        Args:
            interval_seconds: Interval between readings in seconds
        """
        if self.is_running:
            logger.warning(f"Sensor simulator for {self.machine_id} is already running")
            return
        
        self.is_running = True
        self.stop_event.clear()
        
        self.simulation_thread = Thread(
            target=self._simulation_loop,
            args=(interval_seconds,),
            daemon=True
        )
        self.simulation_thread.start()
        
        logger.info(f"Sensor simulation started for machine {self.machine_id}")
    
    def _simulation_loop(self, interval_seconds: float):
        """
        Main simulation loop running in background thread.
        
        Args:
            interval_seconds: Interval between readings
        """
        while not self.stop_event.is_set():
            try:
                reading = self._generate_reading()
                
                if self.callback:
                    self.callback(reading)
                
                # Gradually drift base values for realism
                self._drift_base_values()
                
            except Exception as e:
                logger.error(f"Error in simulation loop: {e}")
            
            # Wait for interval or stop event
            self.stop_event.wait(interval_seconds)
        
        logger.info(f"Simulation loop stopped for machine {self.machine_id}")
    
    def _drift_base_values(self):
        """Gradually drift base values for more realistic simulation."""
        drift_amount = 0.5
        
        self.base_values["vibration_hz"] += random.uniform(-drift_amount, drift_amount)
        self.base_values["temperature_c"] += random.uniform(-drift_amount/2, drift_amount/2)
        self.base_values["pressure_bar"] += random.uniform(-drift_amount/3, drift_amount/3)
        
        # Keep base values in reasonable range
        self.base_values["vibration_hz"] = max(300, min(600, self.base_values["vibration_hz"]))
        self.base_values["temperature_c"] = max(50, min(80, self.base_values["temperature_c"]))
        self.base_values["pressure_bar"] = max(30, min(60, self.base_values["pressure_bar"]))
    
    def stop(self):
        """Stop the sensor simulation."""
        if not self.is_running:
            return
        
        self.is_running = False
        self.stop_event.set()
        
        if self.simulation_thread:
            self.simulation_thread.join(timeout=5)
        
        logger.info(f"Sensor simulation stopped for machine {self.machine_id}")
    
    def generate_batch(self, count: int) -> list:
        """
        Generate a batch of sensor readings without starting the simulation.
        
        Args:
            count: Number of readings to generate
            
        Returns:
            List of sensor reading dicts
        """
        readings = []
        for _ in range(count):
            reading = self._generate_reading()
            readings.append(reading)
            self._drift_base_values()
        
        logger.info(f"Generated {count} batch readings for machine {self.machine_id}")
        return readings


class MultiMachineSimulator:
    """Manages multiple machine simulators."""
    
    def __init__(self):
        """Initialize multi-machine simulator manager."""
        self.simulators: Dict[str, SensorSimulator] = {}
        self.callback: Optional[Callable] = None
        logger.info("Multi-machine simulator initialized")
    
    def set_callback(self, callback: Callable):
        """
        Set callback function for all simulators.
        
        Args:
            callback: Function that accepts sensor reading dict
        """
        self.callback = callback
        for simulator in self.simulators.values():
            simulator.set_callback(callback)
    
    def add_machine(self, machine_id: str, anomaly_probability: float = 0.05):
        """
        Add a machine to simulate.
        
        Args:
            machine_id: Machine identifier
            anomaly_probability: Probability of anomalous readings
        """
        if machine_id in self.simulators:
            logger.warning(f"Machine {machine_id} already exists in simulator")
            return
        
        simulator = SensorSimulator(machine_id, anomaly_probability)
        if self.callback:
            simulator.set_callback(self.callback)
        
        self.simulators[machine_id] = simulator
        logger.info(f"Added machine {machine_id} to simulator")
    
    def remove_machine(self, machine_id: str):
        """
        Remove a machine from simulation.
        
        Args:
            machine_id: Machine identifier
        """
        if machine_id in self.simulators:
            self.simulators[machine_id].stop()
            del self.simulators[machine_id]
            logger.info(f"Removed machine {machine_id} from simulator")
    
    def start_all(self, interval_seconds: float = 1.0):
        """
        Start simulation for all machines.
        
        Args:
            interval_seconds: Interval between readings
        """
        for simulator in self.simulators.values():
            simulator.start(interval_seconds)
        logger.info(f"Started simulation for {len(self.simulators)} machines")
    
    def stop_all(self):
        """Stop simulation for all machines."""
        for simulator in self.simulators.values():
            simulator.stop()
        logger.info("Stopped simulation for all machines")
    
    def get_machine_count(self) -> int:
        """Get number of machines being simulated."""
        return len(self.simulators)
