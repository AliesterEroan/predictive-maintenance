"""
System initialization script for the Industry 4.0 Predictive Maintenance System.
Initializes database, creates default users, and sets up configuration.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.db_manager import DatabaseManager
from database.init_db import initialize_database
from security.auth_manager import AuthManager
from shared.constants import DEFAULT_DB_CONFIG
from shared.logger import get_logger

logger = get_logger(__name__)


def init_system():
    """Initialize the complete system."""
    
    print("=" * 60)
    print("Industry 4.0 Predictive Maintenance System - Initialization")
    print("=" * 60)
    
    # Step 1: Initialize database
    print("\n[1/4] Initializing database...")
    try:
        initialize_database(DEFAULT_DB_CONFIG)
        print("[OK] Database initialized successfully")
    except Exception as e:
        print(f"[FAIL] Database initialization failed: {e}")
        return False
    
    # Step 2: Create additional default users
    print("\n[2/4] Creating default users...")
    try:
        db = DatabaseManager(DEFAULT_DB_CONFIG)
        auth = AuthManager(db, "default-secret-key")
        
        # Create test users for each level
        test_users = [
            ("viewer", "Viewer123!", 1, "Test Viewer"),
            ("operator", "Operator123!", 2, "Test Operator"),
            ("technician", "Technician123!", 3, "Test Technician"),
            ("engineer", "Engineer123!", 4, "Test Engineer"),
        ]
        
        for username, password, level, full_name in test_users:
            try:
                # Check if user already exists
                existing_user = db.get_user_by_username(username)
                if existing_user:
                    print(f"  - User {username} already exists (Level {level})")
                    continue
                
                password_hash = auth.hash_password(password)
                db.create_user(username, password_hash, full_name=full_name, user_level=level)
                print(f"  [OK] Created user: {username} (Level {level})")
            except Exception as e:
                print(f"  - User {username} may already exist: {e}")
        
        print("[OK] Default users created")
    except Exception as e:
        print(f"[FAIL] User creation failed: {e}")
        return False
    
    # Step 3: Create sample machines
    print("\n[3/4] Creating sample machines...")
    try:
        sample_machines = [
            ("MACHINE-001", "CNC Milling Machine A", "Workshop A", "OPERATIONAL"),
            ("MACHINE-002", "CNC Lathe Machine B", "Workshop A", "OPERATIONAL"),
            ("MACHINE-003", "Hydraulic Press C", "Workshop B", "MAINTENANCE"),
            ("MACHINE-004", "Assembly Robot D", "Assembly Line", "OPERATIONAL"),
            ("MACHINE-005", "Quality Scanner E", "QC Station", "OPERATIONAL"),
        ]
        
        for machine_id, name, location, status in sample_machines:
            try:
                # Check if machine already exists
                existing_machine = db.get_machine_by_id(machine_id)
                if existing_machine:
                    print(f"  - Machine {machine_id} already exists")
                    continue
                
                db.create_machine(machine_id, name, location, status=status)
                print(f"  [OK] Created machine: {machine_id}")
            except Exception as e:
                print(f"  - Machine {machine_id} may already exist: {e}")
        
        print("[OK] Sample machines created")
    except Exception as e:
        print(f"[FAIL] Machine creation failed: {e}")
        return False
    
    # Step 4: Verify configuration
    print("\n[4/4] Verifying configuration...")
    config_dir = Path("config")
    if config_dir.exists():
        print("  [OK] Configuration directory exists")
        config_files = ["settings.yaml", "permissions.yaml", "themes.yaml"]
        for cf in config_files:
            if (config_dir / cf).exists():
                print(f"  [OK] {cf} found")
            else:
                print(f"  [MISSING] {cf} missing")
    else:
        print("  [MISSING] Configuration directory missing")
    
    print("\n" + "=" * 60)
    print("System initialization completed successfully!")
    print("=" * 60)
    print("\nDefault credentials:")
    print("  Admin: admin / Admin123!")
    print("  Viewer: viewer / Viewer123!")
    print("  Operator: operator / Operator123!")
    print("  Technician: technician / Technician123!")
    print("  Engineer: engineer / Engineer123!")
    print("\n[WARNING] IMPORTANT: Change default passwords in production!")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    success = init_system()
    sys.exit(0 if success else 1)
