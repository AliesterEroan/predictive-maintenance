"""
Database seeding script for the Industry 4.0 Predictive Maintenance System.
Populates the database with sample data for testing and demonstration.
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.db_manager import DatabaseManager
from shared.constants import DEFAULT_DB_CONFIG, SENSOR_RANGES
from shared.logger import get_logger

logger = get_logger(__name__)


def seed_sensor_data(machine_id: str, days: int = 7, readings_per_hour: int = 6):
    """
    Generate and insert sample sensor data for a machine.
    
    Args:
        machine_id: Machine ID
        days: Number of days of data to generate
        readings_per_hour: Number of readings per hour
    """
    db = DatabaseManager(DEFAULT_DB_CONFIG)
    
    print(f"Generating sensor data for {machine_id}...")
    
    start_time = datetime.utcnow() - timedelta(days=days)
    total_readings = days * 24 * readings_per_hour
    
    for i in range(total_readings):
        timestamp = start_time + timedelta(minutes=i * (60 // readings_per_hour))
        
        # Generate realistic sensor readings
        vibration = random.uniform(300, 600)
        temperature = random.uniform(50, 80)
        pressure = random.uniform(30, 60)
        
        # Occasionally generate anomalies
        if random.random() < 0.05:  # 5% anomaly rate
            vibration += random.uniform(200, 300)
            temperature += random.uniform(20, 30)
        
        # Calculate simple anomaly score
        anomaly_score = min(1.0, (vibration / 800 + temperature / 120) / 2)
        
        db.create_sensor_reading(
            machine_id=machine_id,
            timestamp=timestamp,
            vibration_hz=round(vibration, 2),
            temperature_c=round(temperature, 2),
            pressure_bar=round(pressure, 2),
            anomaly_score=round(anomaly_score, 4),
            is_anomaly=anomaly_score > 0.7,
            data_source="STREAM"
        )
    
    print(f"  [OK] Generated {total_readings} readings for {machine_id}")


def seed_maintenance_logs():
    """Generate sample maintenance logs."""
    db = DatabaseManager(DEFAULT_DB_CONFIG)
    
    print("Generating maintenance logs...")
    
    # Get machine IDs directly
    from database.models import Machine
    from sqlalchemy import select
    with db.get_session() as session:
        result = session.execute(select(Machine.machine_id)).all()
        machine_ids = [row[0] for row in result]
    
    actions = [
        "Routine inspection completed",
        "Replaced worn bearings",
        "Calibrated sensors",
        "Updated firmware",
        "Cleaned filters",
        "Lubrication performed",
        "Safety check completed"
    ]
    
    for machine_id in machine_ids:
        # Generate 1-3 maintenance logs per machine
        num_logs = random.randint(1, 3)
        
        for _ in range(num_logs):
            log_date = datetime.utcnow() - timedelta(days=random.randint(1, 30))
            action = random.choice(actions)
            
            db.create_maintenance_log(
                machine_id=machine_id,
                user_id=1,  # Admin user
                technician_name="System Admin",
                action_taken=action,
                notes="Routine maintenance activity"
            )
    
    print("  [OK] Generated maintenance logs")


def seed_database():
    """Seed the database with sample data."""
    
    print("=" * 60)
    print("Database Seeding - Industry 4.0 Predictive Maintenance")
    print("=" * 60)
    
    try:
        db = DatabaseManager(DEFAULT_DB_CONFIG)
        
        # Get existing machine IDs directly
        from database.models import Machine
        from sqlalchemy import select
        with db.get_session() as session:
            result = session.execute(select(Machine.machine_id)).all()
            machine_ids = [row[0] for row in result]
        
        if not machine_ids:
            print("No machines found. Run init_system.py first.")
            return False
        
        print(f"\nFound {len(machine_ids)} machines in database")
        
        # Generate sensor data for each machine
        print("\nGenerating sensor data...")
        for machine_id in machine_ids:
            seed_sensor_data(machine_id, days=7, readings_per_hour=6)
        
        # Generate maintenance logs
        print()
        seed_maintenance_logs()
        
        print("\n" + "=" * 60)
        print("Database seeding completed successfully!")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n[FAIL] Database seeding failed: {e}")
        logger.error(f"Database seeding error: {e}")
        return False


if __name__ == "__main__":
    success = seed_database()
    sys.exit(0 if success else 1)
