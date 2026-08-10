"""
MySQL Server Manager for automatic lifecycle management.
Handles checking, starting, and stopping the MySQL server process.
"""

import subprocess
import socket
import time
import sys
import os
from pathlib import Path
from typing import Optional, List
from shared.logger import get_logger

logger = get_logger(__name__)


class MySQLServerManager:
    """Manages MySQL server lifecycle for the application."""
    
    def __init__(self, mysql_path: Optional[str] = None, port: int = 3306):
        """
        Initialize MySQL server manager.
        
        Args:
            mysql_path: Path to mysqld.exe (auto-detected if None)
            port: MySQL server port (default 3306)
        """
        self.port = port
        self.mysql_path = mysql_path or self._find_mysql_path()
        self.server_process: Optional[subprocess.Popen] = None
        self.managed_by_us = False  # Track if we started the server
        
        logger.info(f"MySQL Server Manager initialized (port: {port}, path: {self.mysql_path})")
    
    def _find_mysql_path(self) -> Optional[str]:
        """Auto-detect MySQL installation path."""
        # Check relative paths first (project directory)
        script_dir = Path(__file__).parent.parent.parent
        relative_paths = [
            script_dir / "mysql_data" / "bin" / "mysqld.exe",
            script_dir / "bin" / "mysqld.exe",
            script_dir / "mysql" / "bin" / "mysqld.exe",
        ]
        
        for path in relative_paths:
            if path.exists():
                logger.info(f"MySQL found at relative path: {path}")
                return str(path)
        
        # Common MySQL installation paths on Windows
        possible_paths = [
            r"C:\Program Files\MySQL\MySQL Server 8.4\bin\mysqld.exe",
            r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqld.exe",
            r"C:\Program Files\MySQL\MySQL Server 5.7\bin\mysqld.exe",
            r"C:\Program Files\MySQL\MySQL Server 5.6\bin\mysqld.exe",
            r"C:\xampp\mysql\bin\mysqld.exe",
            r"C:\wamp64\bin\mysql\mysql8.0.xx\bin\mysqld.exe",
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                logger.info(f"MySQL found at: {path}")
                return str(path)
        
        logger.warning("MySQL installation not found in common locations")
        return None
    
    def _log_to_file(self, message: str):
        """Log message to dist/logs/system.log."""
        try:
            log_dir = Path(__file__).parent.parent.parent / "dist" / "logs"
            log_dir.mkdir(parents=True, exist_ok=True)
            log_file = log_dir / "system.log"
            
            with open(log_file, "a", encoding="utf-8") as f:
                timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                f.write(f"[{timestamp}] {message}\n")
        except Exception as e:
            logger.error(f"Failed to write to system log: {e}")
    
    def _try_start_service(self, service_name: str) -> bool:
        """Try to start MySQL Windows service."""
        try:
            # Check if service exists
            check_cmd = ["sc", "query", service_name]
            result = subprocess.run(check_cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Service '{service_name}' found, attempting to start...")
                self._log_to_file(f"Attempting to start Windows service: {service_name}")
                
                # Try net start
                start_cmd = ["net", "start", service_name]
                result = subprocess.run(start_cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    logger.info(f"Service '{service_name}' started successfully via net start")
                    self._log_to_file(f"Service '{service_name}' started successfully via net start")
                    return True
                else:
                    # Try PowerShell as fallback
                    ps_cmd = ["powershell", "-Command", f"Start-Service -Name '{service_name}' -ErrorAction SilentlyContinue"]
                    result = subprocess.run(ps_cmd, capture_output=True, text=True)
                    
                    if result.returncode == 0:
                        logger.info(f"Service '{service_name}' started successfully via PowerShell")
                        self._log_to_file(f"Service '{service_name}' started successfully via PowerShell")
                        return True
                    else:
                        logger.warning(f"Failed to start service '{service_name}': {result.stderr}")
                        self._log_to_file(f"Failed to start service '{service_name}': {result.stderr}")
            else:
                logger.info(f"Service '{service_name}' not found")
                self._log_to_file(f"Service '{service_name}' not found")
        except Exception as e:
            logger.error(f"Error starting service '{service_name}': {e}")
            self._log_to_file(f"Error starting service '{service_name}': {e}")
        
        return False
    
    def is_server_running(self) -> bool:
        """Check if MySQL server is running on the configured port."""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                result = s.connect_ex(('localhost', self.port))
                return result == 0
        except Exception as e:
            logger.error(f"Error checking server status: {e}")
            return False
    
    def start_server(self, timeout: int = 10) -> bool:
        """
        Start MySQL server if not already running.
        
        Args:
            timeout: Maximum seconds to wait for server to start
            
        Returns:
            True if server is running (was already running or started successfully)
        """
        # Check if already running
        if self.is_server_running():
            logger.info("MySQL server is already running")
            self._log_to_file("MySQL server is already running")
            return True
        
        self._log_to_file("Attempting to start MySQL server...")
        
        # Try Windows services first (MySQL84, MySQL80, MySQL)
        service_names = ["MySQL84", "MySQL80", "MySQL", "MySQL57", "MySQL56"]
        for service_name in service_names:
            if self._try_start_service(service_name):
                # Wait and check if server is now running
                if self._wait_for_server(timeout):
                    return True
        
        # If services failed, try direct executable
        if not self.mysql_path:
            logger.error("Cannot start MySQL - no service found and path not found")
            self._log_to_file("Cannot start MySQL - no service found and mysqld.exe path not found")
            return False
        
        logger.info(f"Starting MySQL server from: {self.mysql_path}")
        self._log_to_file(f"Starting MySQL server from: {self.mysql_path}")
        
        try:
            # Start MySQL server in background
            creation_flags = 0
            if sys.platform == 'win32':
                creation_flags = subprocess.CREATE_NO_WINDOW
            
            self.server_process = subprocess.Popen(
                [self.mysql_path],
                creationflags=creation_flags,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.managed_by_us = True
            logger.info(f"MySQL server process started (PID: {self.server_process.pid})")
            self._log_to_file(f"MySQL server process started (PID: {self.server_process.pid})")
            
            # Wait for server to become available
            if self._wait_for_server(timeout):
                return True
            
            logger.error(f"MySQL server did not start within {timeout} seconds")
            self._log_to_file(f"MySQL server did not start within {timeout} seconds")
            self.stop_server()  # Clean up failed start
            return False
            
        except Exception as e:
            logger.error(f"Failed to start MySQL server: {e}")
            self._log_to_file(f"Failed to start MySQL server: {e}")
            return False
    
    def _wait_for_server(self, timeout: int) -> bool:
        """
        Wait for MySQL server to become available.
        
        Args:
            timeout: Maximum seconds to wait
            
        Returns:
            True if server is running
        """
        start_time = time.time()
        poll_interval = 0.5  # 500ms
        
        while time.time() - start_time < timeout:
            if self.is_server_running():
                logger.info("MySQL server is now accepting connections")
                self._log_to_file("MySQL server is now accepting connections")
                return True
            time.sleep(poll_interval)
        
        return False
    
    def stop_server(self) -> bool:
        """
        Stop MySQL server if we started it (non-blocking).
        
        Returns:
            True if stop command was issued successfully
        """
        if not self.managed_by_us:
            logger.info("MySQL server was not started by us - not stopping")
            return True
        
        if not self.server_process:
            logger.info("No server process to stop")
            return True
        
        try:
            logger.info("Stopping MySQL server (non-blocking)...")
            self.server_process.terminate()
            self.server_process = None
            self.managed_by_us = False
            logger.info("MySQL server stop command issued")
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop MySQL server: {e}")
            return False
    
    def get_status(self) -> dict:
        """
        Get current server status.
        
        Returns:
            Dict with status information
        """
        is_running = self.is_server_running()
        return {
            "running": is_running,
            "managed_by_us": self.managed_by_us,
            "process_id": self.server_process.pid if self.server_process else None,
            "port": self.port
        }
