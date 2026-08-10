"""
SQLAlchemy ORM models for the Industry 4.0 Predictive Maintenance System.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, Index, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

# RBAC Junction table for Role-Permission many-to-many relationship
role_permission = Table(
    'role_permissions',
    Base.metadata,
    Column('role_id', Integer, ForeignKey('roles.role_id', ondelete='CASCADE'), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permissions.permission_id', ondelete='CASCADE'), primary_key=True)
)


class Role(Base):
    """Role model for RBAC."""
    __tablename__ = 'roles'
    
    role_id = Column(Integer, primary_key=True, autoincrement=True)
    role_name = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(Text)
    is_system_role = Column(Boolean, default=False)  # System roles cannot be deleted
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    users = relationship("User", back_populates="role")
    permissions = relationship("Permission", secondary=role_permission, back_populates="roles")
    
    def __repr__(self):
        return f"<Role(role_name='{self.role_name}')>"


class Permission(Base):
    """Permission model for RBAC."""
    __tablename__ = 'permissions'
    
    permission_id = Column(Integer, primary_key=True, autoincrement=True)
    permission_name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text)
    category = Column(String(50))  # e.g., 'dashboard', 'ml', 'settings', 'logs'
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    roles = relationship("Role", secondary=role_permission, back_populates="permissions")
    
    def __repr__(self):
        return f"<Permission(permission_name='{self.permission_name}', category='{self.category}')>"


class User(Base):
    """User model for authentication and authorization."""
    __tablename__ = 'users'
    
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    email = Column(String(100))
    full_name = Column(String(100))
    user_level = Column(Integer, nullable=False, default=1, index=True)
    role_id = Column(Integer, ForeignKey('roles.role_id', ondelete='SET NULL'), nullable=True, index=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    failed_login_attempts = Column(Integer, default=0)
    locked_until = Column(DateTime, nullable=True)
    
    # Relationships
    role = relationship("Role", back_populates="users")
    sessions = relationship("Session", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")
    maintenance_logs = relationship("MaintenanceLog", back_populates="user")
    system_settings = relationship("SystemSetting", back_populates="updated_by_user")
    agent_chats = relationship("AgentChatHistory", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User(username='{self.username}', level={self.user_level})>"
    
    def has_permission(self, permission_name: str) -> bool:
        """Check if user has a specific permission."""
        if not self.role:
            return False
        return any(p.permission_name == permission_name for p in self.role.permissions)
    
    def is_admin(self) -> bool:
        """Check if user is an admin."""
        return self.role and self.role.role_name == 'ADMIN'


class Session(Base):
    """Session model for session management."""
    __tablename__ = 'sessions'
    
    session_id = Column(String(255), primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False, index=True)
    token = Column(String(255), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False, index=True)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    user = relationship("User", back_populates="sessions")
    
    def __repr__(self):
        return f"<Session(session_id='{self.session_id}', user_id={self.user_id})>"


class AuditLog(Base):
    """Audit log model for security events."""
    __tablename__ = 'audit_logs'
    
    log_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.user_id', ondelete='SET NULL'), nullable=True, index=True)
    action = Column(String(100), nullable=False, index=True)
    details = Column(Text)
    ip_address = Column(String(45))
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")
    
    def __repr__(self):
        return f"<AuditLog(action='{self.action}', timestamp={self.timestamp})>"


class Machine(Base):
    """Machine model for equipment tracking."""
    __tablename__ = 'machines'
    
    machine_id = Column(String(50), primary_key=True)
    name = Column(String(100), nullable=False)
    location = Column(String(100), index=True)
    installation_date = Column(DateTime)
    status = Column(String(20), default='OPERATIONAL', index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    sensor_telemetry = relationship("SensorTelemetry", back_populates="machine", cascade="all, delete-orphan")
    maintenance_logs = relationship("MaintenanceLog", back_populates="machine", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Machine(machine_id='{self.machine_id}', name='{self.name}', status='{self.status}')>"


class SensorTelemetry(Base):
    """Sensor telemetry model for storing sensor readings."""
    __tablename__ = 'sensor_telemetry'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    machine_id = Column(String(50), ForeignKey('machines.machine_id', ondelete='CASCADE'), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    vibration_hz = Column(Float)
    temperature_c = Column(Float)
    pressure_bar = Column(Float)
    anomaly_score = Column(Float)
    predicted_rul_hours = Column(Float)
    is_anomaly = Column(Boolean, default=False, index=True)
    data_source = Column(String(20), default='STREAM', index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    machine = relationship("Machine", back_populates="sensor_telemetry")
    
    def __repr__(self):
        return f"<SensorTelemetry(machine_id='{self.machine_id}', timestamp={self.timestamp}, data_source='{self.data_source}')>"


class MaintenanceLog(Base):
    """Maintenance log model for tracking maintenance activities."""
    __tablename__ = 'maintenance_logs'
    
    log_id = Column(Integer, primary_key=True, autoincrement=True)
    machine_id = Column(String(50), ForeignKey('machines.machine_id', ondelete='CASCADE'), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey('users.user_id', ondelete='SET NULL'), nullable=True, index=True)
    log_date = Column(DateTime, default=datetime.utcnow, index=True)
    technician_name = Column(String(100))
    action_taken = Column(Text)
    notes = Column(Text)
    
    # Relationships
    machine = relationship("Machine", back_populates="maintenance_logs")
    user = relationship("User", back_populates="maintenance_logs")
    
    def __repr__(self):
        return f"<MaintenanceLog(log_id={self.log_id}, machine_id='{self.machine_id}', log_date={self.log_date})>"


class SystemSetting(Base):
    """System settings model for application configuration."""
    __tablename__ = 'system_settings'
    
    setting_id = Column(Integer, primary_key=True, autoincrement=True)
    setting_key = Column(String(100), unique=True, nullable=False, index=True)
    setting_value = Column(Text)
    description = Column(Text)
    updated_by = Column(Integer, ForeignKey('users.user_id', ondelete='SET NULL'))
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    updated_by_user = relationship("User", back_populates="system_settings")
    
    def __repr__(self):
        return f"<SystemSetting(setting_key='{self.setting_key}')>"


class AgentChatHistory(Base):
    """Agent chat history model for AI assistant conversations."""
    __tablename__ = 'agent_chat_history'
    
    chat_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False, index=True)
    message = Column(Text, nullable=False)
    response = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", back_populates="agent_chats")
    
    def __repr__(self):
        return f"<AgentChatHistory(chat_id={self.chat_id}, user_id={self.user_id}, timestamp={self.timestamp})>"
