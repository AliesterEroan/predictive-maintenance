-- Industry 4.0 Predictive Maintenance System Database Schema
-- MySQL 8.0+

CREATE DATABASE IF NOT EXISTS predictive_maintenance;
USE predictive_maintenance;

-- Roles table for RBAC
CREATE TABLE IF NOT EXISTS roles (
    role_id INT AUTO_INCREMENT PRIMARY KEY,
    role_name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    is_system_role BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_role_name (role_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Permissions table for RBAC
CREATE TABLE IF NOT EXISTS permissions (
    permission_id INT AUTO_INCREMENT PRIMARY KEY,
    permission_name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    category VARCHAR(50),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_permission_name (permission_name),
    INDEX idx_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Role-Permission junction table for many-to-many relationship
CREATE TABLE IF NOT EXISTS role_permissions (
    role_id INT NOT NULL,
    permission_id INT NOT NULL,
    PRIMARY KEY (role_id, permission_id),
    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE CASCADE,
    FOREIGN KEY (permission_id) REFERENCES permissions(permission_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Users table for authentication and authorization
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100),
    full_name VARCHAR(100),
    user_level INT NOT NULL DEFAULT 1,
    role_id INT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME,
    failed_login_attempts INT DEFAULT 0,
    locked_until DATETIME NULL,
    INDEX idx_username (username),
    INDEX idx_user_level (user_level),
    INDEX idx_role_id (role_id),
    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Sessions table for session management
CREATE TABLE IF NOT EXISTS sessions (
    session_id VARCHAR(255) PRIMARY KEY,
    user_id INT NOT NULL,
    token VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    expires_at DATETIME NOT NULL,
    ip_address VARCHAR(45),
    user_agent TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_token (token),
    INDEX idx_expires_at (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Audit log table for security events
CREATE TABLE IF NOT EXISTS audit_logs (
    log_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    action VARCHAR(100) NOT NULL,
    details TEXT,
    ip_address VARCHAR(45),
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_user_id (user_id),
    INDEX idx_action (action),
    INDEX idx_timestamp (timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Machines table
CREATE TABLE IF NOT EXISTS machines (
    machine_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    location VARCHAR(100),
    installation_date DATE,
    status VARCHAR(20) DEFAULT 'OPERATIONAL',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_location (location)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Sensor telemetry table
CREATE TABLE IF NOT EXISTS sensor_telemetry (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    machine_id VARCHAR(50),
    timestamp DATETIME NOT NULL,
    vibration_hz FLOAT,
    temperature_c FLOAT,
    pressure_bar FLOAT,
    anomaly_score FLOAT,
    predicted_rul_hours FLOAT,
    is_anomaly BOOLEAN DEFAULT FALSE,
    data_source VARCHAR(20) DEFAULT 'STREAM',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (machine_id) REFERENCES machines(machine_id) ON DELETE CASCADE,
    INDEX idx_machine_id (machine_id),
    INDEX idx_timestamp (timestamp),
    INDEX idx_data_source (data_source),
    INDEX idx_is_anomaly (is_anomaly)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Maintenance logs table
CREATE TABLE IF NOT EXISTS maintenance_logs (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    machine_id VARCHAR(50),
    user_id INT,
    log_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    technician_name VARCHAR(100),
    action_taken TEXT,
    notes TEXT,
    FOREIGN KEY (machine_id) REFERENCES machines(machine_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_machine_id (machine_id),
    INDEX idx_user_id (user_id),
    INDEX idx_log_date (log_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- System settings table
CREATE TABLE IF NOT EXISTS system_settings (
    setting_id INT AUTO_INCREMENT PRIMARY KEY,
    setting_key VARCHAR(100) UNIQUE NOT NULL,
    setting_value TEXT,
    description TEXT,
    updated_by INT,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (updated_by) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_setting_key (setting_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Agent chat history table
CREATE TABLE IF NOT EXISTS agent_chat_history (
    chat_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    message TEXT NOT NULL,
    response TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_timestamp (timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insert default roles
INSERT INTO roles (role_name, description, is_system_role) VALUES
('ADMIN', 'Full system access with all permissions', TRUE),
('ENGINEER', 'Advanced user with ML and configuration access', TRUE),
('TECHNICIAN', 'Maintenance and sensor data access', TRUE),
('OPERATOR', 'Basic monitoring and dashboard access', TRUE),
('VIEWER', 'Read-only access to dashboards', TRUE)
ON DUPLICATE KEY UPDATE role_name=role_name;

-- Insert default permissions
INSERT INTO permissions (permission_name, description, category) VALUES
('view_dashboard', 'View main dashboard', 'dashboard'),
('view_sensor_data', 'View sensor telemetry data', 'dashboard'),
('control_simulation', 'Start/stop sensor simulation', 'dashboard'),
('view_predictions', 'View ML predictions and RUL', 'ml'),
('train_models', 'Train and retrain ML models', 'ml'),
('manage_users', 'Manage user accounts and roles', 'admin'),
('view_logs', 'View system and audit logs', 'logs'),
('modify_settings', 'Modify system settings', 'settings'),
('view_chat', 'Access AI agent chat', 'chat'),
('upload_data', 'Upload batch data files', 'data')
ON DUPLICATE KEY UPDATE permission_name=permission_name;

-- Assign permissions to roles
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.role_id, p.permission_id
FROM roles r, permissions p
WHERE r.role_name = 'ADMIN'
ON DUPLICATE KEY UPDATE role_id=role_id;

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.role_id, p.permission_id
FROM roles r, permissions p
WHERE r.role_name = 'ENGINEER' 
AND p.permission_name IN ('view_dashboard', 'view_sensor_data', 'view_predictions', 'train_models', 'view_logs', 'view_chat', 'upload_data')
ON DUPLICATE KEY UPDATE role_id=role_id;

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.role_id, p.permission_id
FROM roles r, permissions p
WHERE r.role_name = 'TECHNICIAN'
AND p.permission_name IN ('view_dashboard', 'view_sensor_data', 'view_predictions', 'view_logs', 'view_chat')
ON DUPLICATE KEY UPDATE role_id=role_id;

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.role_id, p.permission_id
FROM roles r, permissions p
WHERE r.role_name = 'OPERATOR'
AND p.permission_name IN ('view_dashboard', 'view_sensor_data', 'view_predictions')
ON DUPLICATE KEY UPDATE role_id=role_id;

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.role_id, p.permission_id
FROM roles r, permissions p
WHERE r.role_name = 'VIEWER'
AND p.permission_name IN ('view_dashboard')
ON DUPLICATE KEY UPDATE role_id=role_id;

-- Insert default admin user (password: Admin123! - should be changed after first login)
-- Password hash is bcrypt hash of "Admin123!"
INSERT INTO users (username, password_hash, email, full_name, user_level, role_id) 
SELECT 'admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5NU7yXGX7d0y6', 'admin@example.com', 'System Administrator', 5, role_id
FROM roles WHERE role_name = 'ADMIN'
ON DUPLICATE KEY UPDATE username=username;

-- Insert default system settings
INSERT INTO system_settings (setting_key, setting_value, description) VALUES
('sensor_simulation_interval', '1', 'Interval in seconds for sensor simulation'),
('ml_model_update_interval', '24', 'Interval in hours for ML model updates'),
('anomaly_threshold_vibration', '800', 'Vibration threshold for anomaly detection (Hz)'),
('anomaly_threshold_temperature', '120', 'Temperature threshold for anomaly detection (°C)'),
('anomaly_threshold_pressure', '85', 'Pressure threshold for anomaly detection (bar)'),
('session_timeout', '30', 'Session timeout in minutes'),
('max_login_attempts', '5', 'Maximum failed login attempts before lockout'),
('lockout_duration', '15', 'Lockout duration in minutes after max failed attempts')
ON DUPLICATE KEY UPDATE setting_key=setting_key;
