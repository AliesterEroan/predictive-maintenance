"""
Database initialization script for the Industry 4.0 Predictive Maintenance System.
"""

import sys
from pathlib import Path
from sqlalchemy import create_engine, text

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.db_manager import DatabaseManager
from database.models import Base, Role, Permission, User
from shared.constants import DEFAULT_DB_CONFIG
from shared.logger import get_logger

logger = get_logger(__name__)


def create_database_if_not_exists(db_config):
    """
    Create the database if it doesn't exist (SQLite/MySQL support).
    
    Args:
        db_config: Database configuration dict
    """
    try:
        db_type = db_config.get('type', 'mysql')
        
        if db_type == 'sqlite':
            # SQLite - just ensure the file exists (tables will be created later)
            sqlite_path = db_config.get('sqlite_path', 'data/predictive_maintenance.db')
            from pathlib import Path
            db_file = Path(sqlite_path)
            db_file.parent.mkdir(parents=True, exist_ok=True)
            logger.info(f"SQLite database will be created at: {db_file.absolute()}")
            return
        
        # MySQL - connect to server without specifying database
        connection_string = (
            f"mysql+pymysql://{db_config['user']}:{db_config['password']}"
            f"@{db_config['host']}:{db_config['port']}"
            f"?charset=utf8mb4"
        )
        
        engine = create_engine(connection_string)
        
        with engine.connect() as conn:
            # Check if database exists
            db_name = db_config['database']
            result = conn.execute(text(f"SHOW DATABASES LIKE '{db_name}'"))
            exists = result.fetchone()
            
            if not exists:
                logger.info(f"Creating database: {db_name}")
                conn.execute(text(f"CREATE DATABASE {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
                conn.commit()
                logger.info(f"Database {db_name} created successfully")
            else:
                logger.info(f"Database {db_name} already exists")
        
        engine.dispose()
        
    except Exception as e:
        logger.error(f"Failed to create database: {e}")
        raise


def initialize_database(db_config=None):
    """
    Initialize the database by creating all tables and seeding RBAC data (SQLite/MySQL support).
    
    Args:
        db_config: Optional database configuration dict
    """
    try:
        logger.info("Starting database initialization...")
        
        config = db_config or DEFAULT_DB_CONFIG
        
        # Ensure password is set for MySQL
        if config.get('type', 'mysql') == 'mysql' and not config.get('password'):
            config['password'] = 'root'
            logger.warning("Database password was empty, using 'root' as default")
        
        # Create database if it doesn't exist
        create_database_if_not_exists(config)
        
        db_manager = DatabaseManager(config)
        db_manager.create_tables()
        
        # Seed RBAC data
        seed_rbac_data(db_manager)
        
        logger.info("Database initialization completed successfully")
        return True
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        return False


def seed_rbac_data(db_manager: DatabaseManager):
    """Seed default roles and permissions for RBAC."""
    try:
        from security.password_hasher import PasswordHasher
        
        with db_manager.get_session() as session:
            # Create default permissions
            permissions_data = [
                ("view_dashboard", "View dashboard page", "dashboard"),
                ("view_machines", "View machine list", "dashboard"),
                ("view_sensor_data", "View sensor telemetry", "dashboard"),
                ("view_ml_models", "View ML models page", "ml"),
                ("train_ml_models", "Train ML models", "ml"),
                ("view_predictions", "View ML predictions", "ml"),
                ("view_logs", "View system logs", "logs"),
                ("export_logs", "Export system logs", "logs"),
                ("view_settings", "View settings page", "settings"),
                ("modify_settings", "Modify system settings", "settings"),
                ("manage_users", "Manage user accounts", "admin"),
                ("manage_roles", "Manage roles and permissions", "admin"),
                ("view_audit_logs", "View audit logs", "admin"),
            ]
            
            for perm_name, desc, category in permissions_data:
                existing = session.query(Permission).filter_by(permission_name=perm_name).first()
                if not existing:
                    perm = Permission(
                        permission_name=perm_name,
                        description=desc,
                        category=category
                    )
                    session.add(perm)
            
            # Create default roles for all 5 user levels
            roles_data = [
                ("ADMIN", "Administrator with full access", True),
                ("ENGINEER", "System engineer with advanced access", False),
                ("TECHNICIAN", "Maintenance technician with operational access", False),
                ("OPERATOR", "Machine operator with limited access", False),
                ("VIEWER", "Read-only access", False),
            ]
            
            for role_name, desc, is_system in roles_data:
                existing = session.query(Role).filter_by(role_name=role_name).first()
                if not existing:
                    role = Role(
                        role_name=role_name,
                        description=desc,
                        is_system_role=is_system
                    )
                    session.add(role)
            
            session.flush()
            
            # Assign permissions to roles
            admin_role = session.query(Role).filter_by(role_name="ADMIN").first()
            engineer_role = session.query(Role).filter_by(role_name="ENGINEER").first()
            technician_role = session.query(Role).filter_by(role_name="TECHNICIAN").first()
            operator_role = session.query(Role).filter_by(role_name="OPERATOR").first()
            viewer_role = session.query(Role).filter_by(role_name="VIEWER").first()
            
            all_permissions = session.query(Permission).all()
            
            # Admin (Level 5): Full system access
            if admin_role:
                admin_role.permissions = all_permissions
            
            # Engineer (Level 4): Level 3 + Retrain ML models & system settings modification
            if engineer_role:
                engineer_perms = session.query(Permission).filter(
                    Permission.permission_name.in_([
                        "view_dashboard", "view_machines", "view_sensor_data",
                        "view_ml_models", "view_predictions", "view_logs",
                        "train_ml_models", "view_settings", "modify_settings"
                    ])
                ).all()
                engineer_role.permissions = engineer_perms
            
            # Technician (Level 3): Level 2 + Add maintenance logs & batch file upload
            if technician_role:
                technician_perms = session.query(Permission).filter(
                    Permission.permission_name.in_([
                        "view_dashboard", "view_machines", "view_sensor_data",
                        "view_ml_models", "view_predictions", "view_logs"
                    ])
                ).all()
                technician_role.permissions = technician_perms
            
            # Operator (Level 2): Level 1 + ML predictions view & maintenance logs access
            if operator_role:
                operator_perms = session.query(Permission).filter(
                    Permission.permission_name.in_([
                        "view_dashboard", "view_machines", "view_sensor_data",
                        "view_ml_models", "view_predictions", "view_logs"
                    ])
                ).all()
                operator_role.permissions = operator_perms
            
            # Viewer (Level 1): Read-only dashboard access
            if viewer_role:
                viewer_perms = session.query(Permission).filter(
                    Permission.permission_name.in_([
                        "view_dashboard", "view_machines", "view_sensor_data",
                        "view_ml_models", "view_predictions"
                    ])
                ).all()
                viewer_role.permissions = viewer_perms
            
            # Create default users with correct passwords and levels
            password_hasher = PasswordHasher()
            default_users = [
                ("admin", "Admin123!", 5, "System Administrator", admin_role),
                ("engineer", "Engineer123!", 4, "System Engineer", engineer_role),
                ("technician", "Technician123!", 3, "Maintenance Technician", technician_role),
                ("operator", "Operator123!", 2, "Machine Operator", operator_role),
                ("viewer", "Viewer123!", 1, "System Viewer", viewer_role),
            ]
            
            for username, password, level, full_name, role in default_users:
                existing_user = session.query(User).filter_by(username=username).first()
                if not existing_user:
                    password_hash = password_hasher.hash_password(password)
                    user = User(
                        username=username,
                        password_hash=password_hash,
                        full_name=full_name,
                        user_level=level,
                        role_id=role.role_id if role else None,
                        is_active=True
                    )
                    session.add(user)
                    logger.info(f"Created user: {username} (Level {level})")
                else:
                    # Update role if user exists but has no role
                    if existing_user.role_id is None and role:
                        existing_user.role_id = role.role_id
                        logger.info(f"Updated role for existing user: {username}")
            
            session.commit()
            logger.info("RBAC data seeded successfully")
            
    except Exception as e:
        logger.error(f"Failed to seed RBAC data: {e}")
        raise


def reset_database(db_config=None):
    """
    Reset the database by dropping and recreating all tables.
    
    Args:
        db_config: Optional database configuration dict
        
    Warning: This will delete all existing data!
    """
    try:
        logger.warning("Starting database reset (this will delete all data)...")
        
        db_manager = DatabaseManager(db_config or DEFAULT_DB_CONFIG)
        db_manager.drop_tables()
        db_manager.create_tables()
        
        # Seed RBAC data after reset
        seed_rbac_data(db_manager)
        
        logger.warning("Database reset completed successfully")
        return True
        
    except Exception as e:
        logger.error(f"Database reset failed: {e}")
        return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Initialize or reset the database")
    parser.add_argument("--reset", action="store_true", help="Reset database (deletes all data)")
    parser.add_argument("--host", default="localhost", help="Database host")
    parser.add_argument("--port", type=int, default=3306, help="Database port")
    parser.add_argument("--user", default="root", help="Database user")
    parser.add_argument("--password", default="", help="Database password")
    parser.add_argument("--database", default="predictive_maintenance", help="Database name")
    
    args = parser.parse_args()
    
    config = {
        "host": args.host,
        "port": args.port,
        "user": args.user,
        "password": args.password,
        "database": args.database
    }
    
    if args.reset:
        success = reset_database(config)
    else:
        success = initialize_database(config)
    
    sys.exit(0 if success else 1)
