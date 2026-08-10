"""
System monitor for the Industry 4.0 Predictive Maintenance System.
Monitors system health and performance metrics.
"""

import psutil
import threading
from typing import Dict, Optional
from datetime import datetime, timedelta

from shared.logger import get_logger

logger = get_logger(__name__)


class SystemMonitor:
    """Monitors system health and performance."""
    
    def __init__(self, check_interval: float = 5.0):
        """
        Initialize system monitor.
        
        Args:
            check_interval: Interval between health checks in seconds
        """
        self.check_interval = check_interval
        self.is_monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()
        
        # Metrics storage
        self.metrics: Dict = {
            "cpu_percent": [],
            "memory_percent": [],
            "disk_percent": [],
            "timestamps": []
        }
        
        # Alerts
        self.alerts: list = []
        
        # Thresholds
        self.thresholds = {
            "cpu_percent": 80,
            "memory_percent": 85,
            "disk_percent": 90
        }
        
        logger.info("System monitor initialized")
    
    def start(self):
        """Start system monitoring."""
        if self.is_monitoring:
            logger.warning("System monitor is already running")
            return
        
        self.is_monitoring = True
        self.stop_event.clear()
        
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        
        logger.info("System monitor started")
    
    def stop(self):
        """Stop system monitoring."""
        if not self.is_monitoring:
            return
        
        self.is_monitoring = False
        self.stop_event.set()
        
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        
        logger.info("System monitor stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop."""
        while not self.stop_event.is_set():
            try:
                self._collect_metrics()
                self._check_thresholds()
                
                # Keep only last 100 data points
                for key in self.metrics:
                    if isinstance(self.metrics[key], list) and len(self.metrics[key]) > 100:
                        self.metrics[key] = self.metrics[key][-100:]
                
            except Exception as e:
                logger.error(f"Monitor loop error: {e}")
            
            self.stop_event.wait(self.check_interval)
        
        logger.info("Monitor loop stopped")
    
    def _collect_metrics(self):
        """Collect system metrics."""
        timestamp = datetime.utcnow()
        
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        self.metrics["cpu_percent"].append(cpu_percent)
        
        # Memory metrics
        memory = psutil.virtual_memory()
        self.metrics["memory_percent"].append(memory.percent)
        
        # Disk metrics
        disk = psutil.disk_usage('/')
        self.metrics["disk_percent"].append(disk.percent)
        
        # Timestamp
        self.metrics["timestamps"].append(timestamp.isoformat())
    
    def _check_thresholds(self):
        """Check if metrics exceed thresholds and generate alerts."""
        if self.metrics["cpu_percent"]:
            current_cpu = self.metrics["cpu_percent"][-1]
            if current_cpu > self.thresholds["cpu_percent"]:
                self._add_alert("CPU", f"CPU usage {current_cpu}% exceeds threshold {self.thresholds['cpu_percent']}%")
        
        if self.metrics["memory_percent"]:
            current_memory = self.metrics["memory_percent"][-1]
            if current_memory > self.thresholds["memory_percent"]:
                self._add_alert("Memory", f"Memory usage {current_memory}% exceeds threshold {self.thresholds['memory_percent']}%")
        
        if self.metrics["disk_percent"]:
            current_disk = self.metrics["disk_percent"][-1]
            if current_disk > self.thresholds["disk_percent"]:
                self._add_alert("Disk", f"Disk usage {current_disk}% exceeds threshold {self.thresholds['disk_percent']}%")
    
    def _add_alert(self, alert_type: str, message: str):
        """Add an alert."""
        alert = {
            "type": alert_type,
            "message": message,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.alerts.append(alert)
        
        # Keep only last 50 alerts
        if len(self.alerts) > 50:
            self.alerts = self.alerts[-50:]
        
        logger.warning(f"System alert: {alert_type} - {message}")
    
    def get_current_metrics(self) -> Dict:
        """
        Get current system metrics.
        
        Returns:
            Dict with current metrics
        """
        return {
            "cpu_percent": self.metrics["cpu_percent"][-1] if self.metrics["cpu_percent"] else 0,
            "memory_percent": self.metrics["memory_percent"][-1] if self.metrics["memory_percent"] else 0,
            "disk_percent": self.metrics["disk_percent"][-1] if self.metrics["disk_percent"] else 0,
            "timestamp": self.metrics["timestamps"][-1] if self.metrics["timestamps"] else None
        }
    
    def get_average_metrics(self, minutes: int = 5) -> Dict:
        """
        Get average metrics over specified time period.
        
        Args:
            minutes: Number of minutes to average over
            
        Returns:
            Dict with average metrics
        """
        if not self.metrics["timestamps"]:
            return {}
        
        # Calculate cutoff time
        cutoff = datetime.utcnow() - timedelta(minutes=minutes)
        
        # Filter metrics within time period
        filtered_indices = [
            i for i, ts in enumerate(self.metrics["timestamps"])
            if datetime.fromisoformat(ts) >= cutoff
        ]
        
        if not filtered_indices:
            return {}
        
        return {
            "cpu_percent": sum(self.metrics["cpu_percent"][i] for i in filtered_indices) / len(filtered_indices),
            "memory_percent": sum(self.metrics["memory_percent"][i] for i in filtered_indices) / len(filtered_indices),
            "disk_percent": sum(self.metrics["disk_percent"][i] for i in filtered_indices) / len(filtered_indices),
            "sample_count": len(filtered_indices)
        }
    
    def get_alerts(self, limit: int = 10) -> list:
        """
        Get recent alerts.
        
        Args:
            limit: Maximum number of alerts to return
            
        Returns:
            List of alerts
        """
        return self.alerts[-limit:]
    
    def clear_alerts(self):
        """Clear all alerts."""
        self.alerts = []
        logger.info("Alerts cleared")
    
    def set_threshold(self, metric: str, value: float):
        """
        Set alert threshold for a metric.
        
        Args:
            metric: Metric name (cpu_percent, memory_percent, disk_percent)
            value: Threshold value
        """
        if metric in self.thresholds:
            self.thresholds[metric] = value
            logger.info(f"Threshold updated: {metric} = {value}")
    
    def get_health_status(self) -> Dict:
        """
        Get overall system health status.
        
        Returns:
            Dict with health status
        """
        current = self.get_current_metrics()
        
        status = "healthy"
        issues = []
        
        if current["cpu_percent"] > self.thresholds["cpu_percent"]:
            status = "warning"
            issues.append(f"High CPU usage: {current['cpu_percent']}%")
        
        if current["memory_percent"] > self.thresholds["memory_percent"]:
            status = "warning"
            issues.append(f"High memory usage: {current['memory_percent']}%")
        
        if current["disk_percent"] > self.thresholds["disk_percent"]:
            status = "warning"
            issues.append(f"High disk usage: {current['disk_percent']}%")
        
        return {
            "status": status,
            "issues": issues,
            "current_metrics": current,
            "alert_count": len(self.alerts)
        }
