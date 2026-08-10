"""
Scheduler for the Industry 4.0 Predictive Maintenance System.
Manages scheduled tasks like sensor simulation and batch ML jobs.
"""

import threading
import time
from typing import Dict, Optional, Callable
from datetime import datetime, timedelta
from enum import Enum

from shared.logger import get_logger

logger = get_logger(__name__)


class TaskStatus(Enum):
    """Task execution status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ScheduledTask:
    """Represents a scheduled task."""
    
    def __init__(self, task_id: str, name: str, callback: Callable, 
                 interval_seconds: Optional[float] = None, 
                 run_at: Optional[datetime] = None):
        """
        Initialize scheduled task.
        
        Args:
            task_id: Unique task identifier
            name: Task name
            callback: Function to execute
            interval_seconds: Interval for recurring tasks (None for one-time)
            run_at: Specific time to run (None for immediate)
        """
        self.task_id = task_id
        self.name = name
        self.callback = callback
        self.interval_seconds = interval_seconds
        self.run_at = run_at
        self.status = TaskStatus.PENDING
        self.last_run: Optional[datetime] = None
        self.next_run: Optional[datetime] = run_at or datetime.utcnow()
        self.error_count = 0
        self.max_errors = 3
    
    def should_run(self) -> bool:
        """Check if task should run now."""
        if self.status in [TaskStatus.FAILED, TaskStatus.CANCELLED]:
            return False
        
        if self.status == TaskStatus.RUNNING:
            return False
        
        return datetime.utcnow() >= self.next_run
    
    def execute(self):
        """Execute the task callback."""
        try:
            self.status = TaskStatus.RUNNING
            logger.info(f"Executing task: {self.name}")
            
            self.callback()
            
            self.status = TaskStatus.COMPLETED
            self.last_run = datetime.utcnow()
            self.error_count = 0
            
            # Schedule next run if recurring
            if self.interval_seconds:
                self.next_run = self.last_run + timedelta(seconds=self.interval_seconds)
            else:
                self.next_run = None
            
            logger.info(f"Task completed: {self.name}")
            
        except Exception as e:
            self.status = TaskStatus.FAILED
            self.error_count += 1
            logger.error(f"Task failed: {self.name} - {e}")
            
            # Cancel if too many errors
            if self.error_count >= self.max_errors:
                self.status = TaskStatus.CANCELLED
                logger.error(f"Task cancelled due to errors: {self.name}")


class Scheduler:
    """Manages scheduled tasks for the system."""
    
    def __init__(self):
        """Initialize scheduler."""
        self.tasks: Dict[str, ScheduledTask] = {}
        self.is_running = False
        self.scheduler_thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()
        
        logger.info("Scheduler initialized")
    
    def add_task(self, task_id: str, name: str, callback: Callable,
                 interval_seconds: Optional[float] = None,
                 run_at: Optional[datetime] = None) -> ScheduledTask:
        """
        Add a scheduled task.
        
        Args:
            task_id: Unique task identifier
            name: Task name
            callback: Function to execute
            interval_seconds: Interval for recurring tasks
            run_at: Specific time to run
            
        Returns:
            ScheduledTask object
        """
        if task_id in self.tasks:
            logger.warning(f"Task {task_id} already exists, updating")
        
        task = ScheduledTask(task_id, name, callback, interval_seconds, run_at)
        self.tasks[task_id] = task
        logger.info(f"Task added: {name} (ID: {task_id})")
        
        return task
    
    def remove_task(self, task_id: str):
        """
        Remove a scheduled task.
        
        Args:
            task_id: Task identifier
        """
        if task_id in self.tasks:
            del self.tasks[task_id]
            logger.info(f"Task removed: {task_id}")
    
    def get_task(self, task_id: str) -> Optional[ScheduledTask]:
        """Get a task by ID."""
        return self.tasks.get(task_id)
    
    def start(self):
        """Start the scheduler."""
        if self.is_running:
            logger.warning("Scheduler is already running")
            return
        
        self.is_running = True
        self.stop_event.clear()
        
        self.scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
        self.scheduler_thread.start()
        
        logger.info("Scheduler started")
    
    def stop(self):
        """Stop the scheduler."""
        if not self.is_running:
            return
        
        self.is_running = False
        self.stop_event.set()
        
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        
        logger.info("Scheduler stopped")
    
    def _scheduler_loop(self):
        """Main scheduler loop."""
        while not self.stop_event.is_set():
            try:
                # Check each task
                for task in list(self.tasks.values()):
                    if task.should_run():
                        # Execute task in separate thread
                        thread = threading.Thread(target=task.execute, daemon=True)
                        thread.start()
                
                # Sleep for a short interval
                self.stop_event.wait(0.1)
                
            except Exception as e:
                logger.error(f"Scheduler loop error: {e}")
        
        logger.info("Scheduler loop stopped")
    
    def get_status(self) -> Dict:
        """
        Get scheduler status.
        
        Returns:
            Dict with scheduler status
        """
        task_statuses = {}
        for task_id, task in self.tasks.items():
            task_statuses[task_id] = {
                "name": task.name,
                "status": task.status.value,
                "last_run": task.last_run.isoformat() if task.last_run else None,
                "next_run": task.next_run.isoformat() if task.next_run else None,
                "error_count": task.error_count
            }
        
        return {
            "is_running": self.is_running,
            "task_count": len(self.tasks),
            "tasks": task_statuses
        }
    
    def pause_task(self, task_id: str):
        """Pause a task."""
        task = self.get_task(task_id)
        if task:
            task.status = TaskStatus.PENDING
            logger.info(f"Task paused: {task_id}")
    
    def resume_task(self, task_id: str):
        """Resume a paused task."""
        task = self.get_task(task_id)
        if task:
            task.status = TaskStatus.PENDING
            task.next_run = datetime.utcnow()
            logger.info(f"Task resumed: {task_id}")
    
    def cancel_task(self, task_id: str):
        """Cancel a task."""
        task = self.get_task(task_id)
        if task:
            task.status = TaskStatus.CANCELLED
            logger.info(f"Task cancelled: {task_id}")
