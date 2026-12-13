# 🏭 Industry 4.0 Predictive Maintenance System v1.0.0

<div align="center">
  <img src="assets/icon.png" alt="predictive_maintenance Icon" width="128">
</div>


![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Architecture](https://img.shields.io/badge/architecture-modular-success.svg)
![Python](https://img.shields.io/badge/python-3.10+-yellow.svg)
![License](https://img.shields.io/badge/license-Custom-orange.svg)
![UI](https://img.shields.io/badge/UI-Desktop%20%2B%20Web-informational.svg)

> 🚀 A full-stack Industry 4.0 Predictive Maintenance System with cyber-minimalist UI, real-time anomaly detection, ML-powered RUL prediction, and multi-level security. Built with Python, featuring both desktop (CustomTkinter) and web (Streamlit) interfaces.

---

## 📜 Table of Contents

- [✨ Features](#-features)
- [📁 Project Architecture](#-project-architecture)
- [🔍 Module Responsibilities Breakdown](#-module-responsibilities-breakdown)
- [🎨 Recent Architectural Improvements](#-recent-architectural-improvements)
- [🚀 Quick Start](#-quick-start)
- [📦 Building Standalone Executable](#-building-standalone-executable)
- [🎨 UI/UX Design System](#-ux-design-system)
- [👥 User Authorization Levels](#-user-authorization-levels)
- [🔒 Security Features](#-security-features)
- [🧪 Testing](#-testing)
- [📊 Database Schema](#-database-schema)
- [🤖 ML Models](#-ml-models)
- [📝 Default Credentials](#-default-credentials)
- [🛠️ Troubleshooting](#️-troubleshooting)
- [📄 License](#-license)
- [👤 Author](#-author)
- [🙏 Acknowledgments](#-acknowledgments)
- [📞 Support](#-support)
- [🗺️ Roadmap](#️-roadmap)

---

## ✨ Features

### 🔐 Security & Authentication
- **5-Level Authorization System** - Viewer, Operator, Technician, Engineer, and Admin with granular permissions
- **Secure Authentication** - bcrypt password hashing, JWT session tokens, and audit logging
- **Session Management** - Configurable session timeouts and automatic cleanup
- **Account Lockout** - Automatic lockout after failed login attempts
- **Data Encryption** - AES-256 encryption for sensitive data storage

### 📊 Data Ingestion
- **Real-Time Sensor Simulation** - Live telemetry generation with configurable anomaly rates
- **Batch File Processing** - Support for CSV, Excel (.xlsx), and JSON imports with schema validation
- **Multi-Source Tagging** - Automatic data source tracking (STREAM, CSV, EXCEL, JSON)
- **Template Generation** - Auto-generated file templates for batch uploads

### 🤖 Machine Learning Pipeline
- **Anomaly Detection** - Isolation Forest and One-Class SVM for real-time anomaly identification
- **RUL Prediction** - XGBoost and Random Forest models for Remaining Useful Life estimation
- **Failure Classification** - Predictive failure probability calculation
- **Feature Engineering** - Time-based, rolling window, lag features, and PCA
- **Model Management** - Save, load, and version trained models with metadata

### 🖥️ Desktop GUI (EXE)
- **Cyber-Minimalist Dark Theme** - Industrial UI with neon accents (#D0F235)
- **Light/Dark Mode Toggle** - Switch between themes dynamically with instant switching
- **Simplified Asset Pipeline** - Uses `_inverted.png` naming convention for zero-lag theme transitions
- **Observer Pattern Architecture** - Centralized theme management with automatic UI updates
- **Persistent Simulation State** - Simulation continues running across page navigation
- **In-Memory Icon Caching** - Pre-loads all icons on startup for instant theme switching
- **PyInstaller Path Safety** - Safe attribute detection for sys._MEIPASS to prevent crashes
- **5 Dedicated Pages** - Login, Dashboard, ML Models, Settings, Logs & History, Agent Chat, Data Diagnostics
- **Real-Time Gauges** - Analog dials, radial gauges, and progress bars
- **Floating Card Overlays** - Interactive telemetry cards with warning banners
- **Drag-and-Drop Upload** - Easy batch file processing
- **Admin Page** - User management and role assignment (Admin only)
- **ML Models Page** - Model training, evaluation, and retraining
- **Data Diagnostics Page** - Batch file validation and data quality checks
- **Web Dashboard Launcher** - One-click Streamlit dashboard launch with browser auto-open

### 🌐 Web Dashboard
- **Streamlit-Based** - Modern web interface with Plotly visualizations
- **Fleet Health Heatmaps** - Visual overview of all machine statuses
- **Historical Trend Charts** - Time-series visualization of sensor data
- **Responsive Design** - Works on desktop and tablet devices
- **Real-Time Updates** - Live data refresh with configurable intervals

### 🤖 AI Agent Integration
- **Conversational Assistant** - Built-in chat interface for system queries
- **Context-Aware Responses** - Understands system state and machine context
- **Chat History** - Persistent conversation history per user

### ⚙️ System Management
- **Central Engine** - Orchestrates all system components
- **Task Scheduler** - Automated task execution for ML jobs and data collection
- **System Monitor** - Real-time CPU, memory, and disk usage tracking
- **Audit Logging** - Comprehensive security event logging
- **Configuration Management** - YAML-based configuration with hot-reload support
- **MySQL Auto-Start** - Automatic MySQL server detection and startup (supports MySQL84, MySQL80, MySQL, MySQL57, MySQL56)
- **Connection Status Indicator** - Real-time visual database connection status in GUI
- **Graceful Offline Mode** - Application runs without crashing when MySQL is offline
- **Non-Blocking Operations** - Fast startup and shutdown with background server management

---

## 📁 Project Architecture

```text
predictive_maintenance/
├── .github/
│   ├── FUNDING.yml
│   ├── SECURITY.md
│   └── workflows/
│       └── ci-cd.yml
├── docs/
│   ├── architecture.md
│   ├── api_reference.md
│   └── user_guide.md
├── engine/                          # Core orchestration
│   ├── core_engine.py              # Main system orchestrator
│   ├── config_manager.py           # Configuration loader/saver
│   ├── scheduler.py                # Task scheduling engine
│   ├── monitor.py                  # System health monitoring
│   └── agent_interface.py          # AI agent integration
├── security/                        # Security layer
│   ├── auth_manager.py             # Authentication & authorization
│   ├── encryption.py               # AES-256 data encryption
│   ├── session_manager.py          # Session lifecycle management
│   ├── password_hasher.py          # bcrypt password hashing
│   └── audit_logger.py             # Security event logging
├── database/                        # Database layer
│   ├── schema.sql                  # MySQL schema definition
│   ├── db_manager.py               # SQLAlchemy ORM & CRUD
│   ├── server_manager.py           # MySQL server lifecycle management
│   ├── init_db.py                  # Database initialization
│   └── models.py                   # SQLAlchemy ORM models
├── data_ingestion/                  # Data ingestion
│   ├── sensor_simulator.py         # Real-time sensor simulation
│   ├── batch_parser.py             # CSV/Excel/JSON parser
│   └── ingestion_engine.py         # Ingestion orchestrator
├── ml_pipeline/                     # ML pipeline
│   ├── models/                     # Trained model storage
│   ├── trainer.py                  # Model training & evaluation
│   ├── predictor.py                # Batch & real-time inference
│   ├── feature_engineering.py      # Feature creation & scaling
│   └── utils.py                    # ML utilities
├── shared/                          # Shared utilities
│   ├── constants.py                # System constants & configs
│   ├── validators.py               # Data validation
│   ├── logger.py                   # Centralized logging
│   └── theme_config.py             # Theme definitions
├── desktop_gui/                     # Desktop application
│   ├── core/                       # Core GUI logic
│   │   ├── app_controller.py       # Main application controller with simulation manager
│   │   ├── auth_manager.py         # GUI authentication wrapper
│   │   ├── settings_manager.py     # Settings management
│   │   ├── theme_manager.py        # Theme switching logic with observer pattern
│   │   └── assets_manager.py      # Simplified asset loading with _inverted naming
│   ├── ui/                         # UI components & pages
│   │   ├── login_screen.py         # Login interface
│   │   ├── main_window.py          # Main window with navigation
│   │   ├── dashboard_page.py       # Dashboard view
│   │   ├── ml_page.py              # ML models management
│   │   ├── settings_page.py        # Settings configuration
│   │   ├── logs_page.py            # Logs and history
│   │   ├── admin_page.py           # User management (Admin only)
│   │   ├── chat_page.py            # AI agent chat
│   │   └── data_diagnostics_page.py # Data validation and diagnostics
│   └── main.py                     # Entry point
├── web_dashboard/                   # Web application
│   ├── core/                       # Core web logic
│   ├── ui/                         # UI components & pages
│   ├── services/                   # Web service layer
│   └── app.py                      # Streamlit entry point
├── config/                          # Configuration files
│   ├── settings.yaml               # Main settings
│   ├── permissions.yaml            # User permissions
│   └── themes.yaml                 # Theme configurations
├── scripts/                         # Utility scripts
│   ├── build_exe.py                # EXE packaging script
│   ├── init_system.py              # System initialization
│   ├── seed_database.py            # Database seeding
│   ├── generate_test_data.py       # Test data generation
│   ├── generate_inverted_icons.py  # Generate inverted PNG icons for dark mode
│   ├── check_db.py                 # Database connection checker
│   ├── check_permissions.py         # Permission verification
│   ├── create_admin.py             # Admin user creation
│   └── fix_admin_role.py           # Admin role assignment fix
├── tests/                           # Test suite
│   ├── unit/                       # Unit tests
│   ├── integration/                # Integration tests
│   └── fixtures/                   # Test data & fixtures
├── assets/                          # Static assets
│   ├── icons/                      # UI icons
│   ├── fonts/                      # Custom fonts
│   └── images/                     # Images & logos
├── requirements.txt                 # Python dependencies
├── setup.py                         # Package setup
├── README.md                        # This file
├── LICENSE                          # Custom license
└── .gitignore                       # Git ignore rules
```

---

## 🔍 Module Responsibilities Breakdown

### 📂 engine/ - Core System Orchestration

**core_engine.py**
- Main system orchestrator managing all components
- Handles authentication, data ingestion, and ML predictions
- Provides unified API for desktop and web interfaces
- Manages system lifecycle (start/stop)
- Event callback system for real-time notifications

**config_manager.py**
- Loads and saves YAML/JSON configuration files
- Provides dot-notation access to nested config values
- Manages database, security, ML, and UI configurations
- Hot-reload support for configuration changes
- PyInstaller path safety with safe sys._MEIPASS attribute detection

**scheduler.py**
- Task scheduling for automated operations
- Supports recurring and one-time tasks
- Thread-safe task execution
- Task status tracking and error handling

**monitor.py**
- Real-time system health monitoring
- CPU, memory, and disk usage tracking
- Configurable alert thresholds
- Historical metrics aggregation

**agent_interface.py**
- AI agent conversation management
- Context-aware response generation
- Chat history persistence
- System and machine context retrieval

---

### 🔒 security/ - Authentication & Security Layer

**auth_manager.py**
- User authentication with bcrypt password hashing
- JWT token generation and verification
- 5-level authorization system with permission checking
- Failed login attempt tracking and account lockout
- Authentication caching for optimized performance

**password_hasher.py**
- bcrypt password hashing and verification
- Secure password storage
- Password strength validation

**session_manager.py**
- Session lifecycle management
- Session validation and refresh
- Multi-session support per user
- Automatic expired session cleanup

**encryption.py**
- AES-256 encryption for sensitive data
- Key derivation using PBKDF2
- Dictionary encryption/decryption utilities
- Secure data storage helpers

**audit_logger.py**
- Security event logging (LOGIN, LOGOUT, SETTINGS_CHANGE, etc.)
- User action tracking
- IP address logging
- Audit log retrieval and filtering

---

### 🗄️ database/ - Database Management Layer

**db_manager.py**
- SQLAlchemy connection and session management
- CRUD operations for all tables
- User, session, machine, telemetry, and maintenance log operations
- Transaction management with automatic rollback
- Graceful offline mode when MySQL is unavailable
- Background server auto-start integration
- Connection retry logic with exponential backoff
- Query result caching for performance optimization

**server_manager.py**
- MySQL server lifecycle management
- Windows service detection (MySQL84, MySQL80, MySQL, MySQL57, MySQL56)
- Direct executable fallback for local MySQL installations
- Non-blocking server startup and shutdown
- Connection polling with configurable timeout
- Detailed logging to dist/logs/system.log

**models.py**
- SQLAlchemy ORM models for all database tables
- Relationship definitions between entities
- User, Session, AuditLog, Machine, SensorTelemetry, MaintenanceLog, SystemSetting, AgentChatHistory models

**init_db.py**
- Database initialization and schema creation
- Default data seeding
- Migration support

**schema.sql**
- Complete MySQL schema definition
- Table structures and relationships
- Indexes and constraints

---

### 📊 data_ingestion/ - Data Collection & Processing

**sensor_simulator.py**
- Real-time sensor data generation with realistic variation
- Configurable anomaly probability
- Realistic data drift simulation for authentic patterns
- Multi-machine simulation support
- Background thread-based simulation
- Callback-based data delivery

**batch_parser.py**
- CSV, Excel, and JSON file parsing with pandas
- Schema validation with detailed error reporting
- Template file generation for proper data structure
- File info and validation utilities
- Encoding detection (UTF-8, Latin-1)
- Data source tagging (STREAM, CSV, EXCEL, JSON)

**ingestion_engine.py**
- Orchestrates live stream and batch ingestion
- Database integration for sensor readings
- Batch file processing with progress tracking
- Simulation status management
- Multi-machine coordination

---

### 🤖 ml_pipeline/ - Machine Learning Pipeline

**trainer.py**
- Anomaly detection model training (Isolation Forest, One-Class SVM)
- RUL prediction model training (XGBoost, Random Forest)
- Failure classification model training
- Hyperparameter tuning with GridSearchCV
- Model metadata management with feature tracking
- Training metrics calculation and reporting

**predictor.py**
- Real-time anomaly detection inference
- RUL prediction for individual readings
- Batch prediction for datasets
- Threshold-based fallback detection when models unavailable
- Model loading and management with joblib
- Real-time and batch prediction modes

**feature_engineering.py**
- Time-based feature creation (hour, day, month, weekend)
- Rolling window features (mean, std, min, max) with configurable windows
- Lag features for time series with configurable periods
- Statistical features (ratios, rate of change)
- Anomaly-related features based on thresholds
- Feature scaling (StandardScaler, MinMaxScaler) with fit/inference modes
- PCA for dimensionality reduction with variance threshold

**utils.py**
- Model save/load with joblib
- Time series data splitting
- Sequence creation for LSTM/RNN
- Dataset balancing (undersample/oversample)
- Outlier detection (IQR, Z-score)
- RUL calculation from failure indicators
- Evaluation metrics calculation

**test_models.py**
- Model testing and validation utilities
- Performance benchmarking
- Model comparison tools

**train_models.py**
- Standalone script for model training
- Command-line interface for training operations
- Model versioning support

---

### 🖥️ desktop_gui/ - Desktop Application (CustomTkinter)

**core/app_controller.py**
- Main application controller with simulation manager
- Central coordination for all GUI components
- Simulation state persistence across pages
- Thread-safe UI updates with after() callbacks
- Database connection status management

**core/theme_manager.py**
- Theme switching logic with observer pattern
- Centralized theme management with automatic UI updates
- Dark/Light mode support with instant switching
- Theme change notifications to all observers

**core/settings_manager.py**
- Settings persistence and management
- User preference storage
- Configuration file handling

**core/auth_manager.py**
- GUI authentication wrapper
- Login/logout coordination
- Session management for desktop

**core/assets_manager.py**
- Simplified asset loading with _inverted naming convention
- In-memory icon caching for instant theme switching
- PyInstaller path safety for resource loading

**ui/login_screen.py**
- Login interface with cyber-minimalist design
- Username/password authentication
- Error handling and user feedback
- Connection status indicator

**ui/main_window.py**
- Main window with navigation sidebar
- Page routing and navigation management
- User info display
- Theme toggle integration

**ui/dashboard_page.py**
- Dashboard view with real-time gauges
- Machine status cards
- Floating telemetry overlays
- Warning banners for anomalies
- Real-time data visualization

**ui/ml_page.py**
- ML models management interface
- Model training controls
- Model performance metrics display
- Retraining operations

**ui/settings_page.py**
- Settings configuration interface
- System parameter adjustment
- Theme selection
- Database settings

**ui/logs_page.py**
- Logs and history viewer
- Audit log display
- System event timeline
- Filtering and search

**ui/admin_page.py**
- User management (Admin only)
- Role assignment interface
- User creation and modification
- Permission management

**ui/chat_page.py**
- AI agent chat interface
- Conversation history display
- Context-aware responses
- Message input and display

**ui/data_diagnostics_page.py**
- Data validation and diagnostics
- Batch file validation
- Data quality checks
- Error reporting and visualization

**main.py**
- Entry point for desktop application
- Application lifecycle management
- Window configuration
- Fast shutdown implementation

---

### 🌐 web_dashboard/ - Web Application (Streamlit)

**app.py**
- Streamlit entry point
- Page configuration and routing
- Custom CSS application for cyber-minimalist theme
- Session state management
- Authentication flow coordination

**core/app_engine.py**
- Web engine for backend coordination
- Database integration for web
- ML prediction coordination
- Session management

**ui/dashboard_page.py**
- Web dashboard with Plotly visualizations
- Fleet health heatmaps
- Historical trend charts
- Real-time data updates

**ui/admin_page.py**
- Web admin interface
- User management
- System configuration

**ui/settings_page.py**
- Web settings interface
- Configuration management

**ui/logs_page.py**
- Web logs viewer
- Audit log display

**ui/chat_page.py**
- Web chat interface
- AI agent integration

**ui/login_page.py**
- Web login interface
- Authentication flow

---

### 🛠️ shared/ - Shared Utilities

**constants.py**
- System constants and configurations
- User authorization levels (1-5)
- Permission definitions
- Data source types
- Sensor data ranges and thresholds
- Database configuration defaults
- Session and security settings

**permissions.py**
- RBAC permission checking utilities
- User permission retrieval
- Admin status verification
- Navigation item filtering based on permissions

**theme_config.py**
- Dark and light theme configurations
- CustomTkinter theme mappings
- Plotly template configurations
- Theme switching utilities
- Color palette definitions

**validators.py**
- Sensor data validation with range checking
- User input validation (username, password, email)
- Batch file validation with schema checking
- Machine ID and status validation
- Anomaly detection thresholds
- Custom ValidationError exceptions

**logger.py**
- Centralized logging configuration
- Log file management
- Log level configuration
- Formatted logging output

---

### ⚙️ config/ - Configuration Files

**settings.yaml**
- Main system configuration
- Database connection settings
- Security parameters
- ML model settings
- UI preferences
- Logging configuration

**permissions.yaml**
- User permission definitions
- Role-based access control rules
- Authorization level mappings

**themes.yaml**
- Theme color definitions
- Dark and light mode palettes
- UI component styling

---

### 📜 scripts/ - Utility Scripts

**build_exe.py**
- PyInstaller build automation
- EXE packaging script
- Resource bundling

**init_system.py**
- System initialization
- Database setup
- Default user creation

**seed_database.py**
- Database seeding with sample data
- Test data generation

**generate_test_data.py**
- Test data generation for testing
- Sample sensor data creation

**generate_inverted_icons.py**
- Generate inverted PNG icons for dark mode
- Asset preprocessing

**check_db.py**
- Database connection checker
- Diagnostic tool

**check_permissions.py**
- Permission verification tool
- Security audit utility

**create_admin.py**
- Admin user creation script
- Recovery tool

**fix_admin_role.py**
- Admin role assignment fix
- Permission repair utility

---

## 🎨 Recent Architectural Improvements

### Theme System Optimization
- **Simplified Asset Pipeline**: Replaced complex theme cache directories with direct `_inverted.png` naming convention
- **In-Memory Icon Caching**: Pre-loads all icons on startup for instant theme switching with zero lag
- **Observer Pattern Architecture**: Centralized theme management with automatic UI updates across all components
- **Catppuccin Color Palettes**: Standardized color tokens for both dark and light modes
- **Zero Runtime Processing**: No PIL transformations during theme switches - all assets pre-generated

### Simulation State Management
- **Persistent Simulation Engine**: Moved simulation manager to app controller level for cross-page persistence
- **Thread-Safe UI Updates**: Uses `after()` callbacks for proper UI synchronization
- **State Query on Render**: Dashboard checks simulation state on page navigation to maintain consistent UI

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- MySQL 8.0+ (optional, can use SQLite)
- pip (Python package manager)
- OpenAI API Key (optional, for AI assistant features)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/AliesterEroan/predictive-maintenance.git
   cd predictive-maintenance
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the system**
   ```bash
   # Edit config/settings.yaml to configure database, security, and other settings
   # Default database is SQLite (no MySQL required for basic usage)
   ```

4. **Configure AI Assistant (Optional)**
   ```bash
   # Option 1: Set environment variable
   export OPENAI_API_KEY=your-openai-api-key-here

   # Option 2: Add to config/settings.yaml
   # ai:
   #   enabled: true
   #   api_key: "your-openai-api-key-here"

   # Option 3: Create .env file
   cp .env.example .env
   # Edit .env and add your API key
   ```

   💡 **Note**: The AI assistant will work with rule-based responses even without an API key. Configure OpenAI API for enhanced intelligent responses.

5. **Initialize the database**
   ```bash
   python scripts/init_system.py
   ```

6. **Run the desktop application**
   ```bash
   python desktop_gui/main.py
   ```

7. **Run the web dashboard (optional)**
   ```bash
   streamlit run web_dashboard/app.py
   ```

### Default Credentials

- **Username**: `admin`
- **Password**: `admin123`
- **Role**: Administrator (full access)

⚠️ **Important**: Change the default credentials immediately after first login!

### Default User Accounts

The system automatically creates 5 default user accounts with the following credentials and permission levels:

| Username | Password | Level | Role | Permissions |
|----------|----------|-------|------|-------------|
| admin | Admin123! | 5 | Administrator | Full system access, admin page, user management, security settings |
| engineer | Engineer123! | 4 | Engineer | Retrain ML models, system settings modification, plus all technician permissions |
| technician | Technician123! | 3 | Technician | Add maintenance logs, batch file upload, plus all operator permissions |
| operator | Operator123! | 2 | Operator | ML predictions view, maintenance logs access, plus all viewer permissions |
| viewer | Viewer123! | 1 | Viewer | Read-only dashboard access (machines, sensor data, ML models, predictions) |

**⚠️ IMPORTANT:** Change default passwords in production environments!

### Permission Levels

- **Level 1 (Viewer)**: Read-only dashboard access
- **Level 2 (Operator)**: Level 1 + ML predictions view & maintenance logs access
- **Level 3 (Technician)**: Level 2 + Add maintenance logs & batch file upload
- **Level 4 (Engineer)**: Level 3 + Retrain ML models & system settings modification
- **Level 5 (Admin)**: Full system access, admin page, user management, and security settings

### Running the Application

#### Desktop GUI (Development Mode)

```bash
cd desktop_gui
python main.py
```

#### Web Dashboard

```bash
cd web_dashboard
streamlit run app.py
```

#### Build Standalone EXE

```bash
python scripts/build_exe.py
```

The compiled EXE will be saved in `dist/PredictiveMaintenanceSystem.exe`

**Note:** The build script uses `python -m PyInstaller` to avoid PATH issues. PyInstaller must be installed via pip.

---

## 📦 Building Standalone Executable

### Automated Build Script (Recommended)

```bash
python scripts/build_exe.py
```

### Manual PyInstaller Build

```bash
# Install PyInstaller
pip install pyinstaller

# Build single-file executable (Windows)
python -m PyInstaller --onefile --noconsole --name="PredictiveMaintenanceSystem" \
  --icon="assets/images/maintenance.png" \
  --add-data "config;config" \
  --add-data "ml_pipeline/models;ml_pipeline/models" \
  --add-data "assets;assets" \
  --hidden-import=customtkinter \
  --hidden-import=PIL \
  --hidden-import=pandas \
  --hidden-import=numpy \
  --hidden-import=sklearn \
  --hidden-import=xgboost \
  --hidden-import=sqlalchemy \
  --hidden-import=pymysql \
  desktop_gui/main.py
```

The compiled binary will be saved in the `dist/` directory.

**Note:** On Windows, use `python -m PyInstaller` instead of `pyinstaller` to avoid PATH issues.

---

## 🎨 UI/UX Design System

### Dark Mode (Default - Cyber-Minimalist)

- **Background Primary:** `#0F1115` (Ultra-dark charcoal)
- **Container Fill:** `#1B1E24` (Translucent dark gray)
- **Accent Primary:** `#D0F235` (Electric Lime / Neon Yellow)
- **Accent Danger:** `#FF6B00` (Neon Amber/Orange)
- **Text Primary:** `#FFFFFF` (Crisp White)
- **Text Secondary:** `#8A909D` (Muted silver-gray)

### Light Mode

- **Background Primary:** `#F5F5F7` (Light gray)
- **Container Fill:** `#FFFFFF` (White)
- **Accent Primary:** `#00A651` (Green)
- **Accent Danger:** `#FF5722` (Orange)
- **Text Primary:** `#1A1A1A` (Dark gray)
- **Text Secondary:** `#666666` (Medium gray)

### UI Components

- **Vertical Sidebar Navigation** - Icon-based with rounded active pills
- **Top Header Bar** - Real-time KPIs in compact dark badges
- **Floating Card Overlays** - Telemetry cards with gauges and warning banners
- **Analog Dial Gauges** - Custom speedometer-style with neon ticks
- **Radial/Liquid Fill Gauges** - Circular percentage displays
- **Toggle Switches** - Pill-shaped with vibrant active indicators
- **Filter Pills** - Horizontal buttons with count badges

---

## 👥 User Authorization Levels

### Level 1 - Viewer
- View dashboard only
- Read-only access to machine status
- No ML predictions access

### Level 2 - Operator
- All Level 1 permissions
- View ML predictions
- View maintenance logs
- Basic filtering

### Level 3 - Technician
- All Level 2 permissions
- Add maintenance logs
- Upload batch files
- View detailed telemetry

### Level 4 - Engineer
- All Level 3 permissions
- Retrain ML models
- Modify system settings
- Access logs and history

### Level 5 - Admin
- Full system access
- Manage users and permissions
- Configure security settings
- System-level operations

---

## 🔒 Security Features

- **bcrypt Password Hashing** - Industry-standard password hashing
- **JWT Session Tokens** - Secure stateless authentication
- **AES-256 Encryption** - Data encryption at rest
- **Audit Logging** - Complete security event tracking
- **Session Management** - Configurable timeouts and cleanup
- **Account Lockout** - Automatic lockout after failed attempts
- **Input Validation** - Strict validation on all inputs
- **SQL Injection Prevention** - SQLAlchemy ORM usage

---

## 🧪 Testing

### Run Unit Tests

```bash
pytest tests/unit/
```

### Run Integration Tests

```bash
pytest tests/integration/
```

### Generate Test Coverage

```bash
pytest --cov=. --cov-report=html
```

### Generate Test Data

```bash
python scripts/generate_test_data.py
```

---

## 📊 Database Schema

### Core Tables

- **users** - User accounts with authorization levels
- **sessions** - Session management
- **audit_logs** - Security event logging
- **machines** - Machine metadata
- **sensor_telemetry** - Sensor readings with ML predictions
- **maintenance_logs** - Maintenance activity tracking
- **system_settings** - Configuration storage
- **agent_chat_history** - AI agent conversations

See `database/schema.sql` for complete schema definition.

---

## 🤖 ML Models

### Supported Algorithms

- **Anomaly Detection:** Isolation Forest, One-Class SVM
- **RUL Prediction:** XGBoost Regressor, Random Forest Regressor
- **Failure Classification:** XGBoost Classifier, Random Forest Classifier

### Model Storage

Models are saved in `ml_pipeline/models/` with:
- Model file (.pkl)
- Metadata file (_metadata.pkl)
- Training metrics
- Feature list

---

## 📝 Default Credentials

⚠️ **IMPORTANT:** Change these passwords in production!

| Username | Password | Level |
|----------|----------|-------|
| admin | Admin123! | 5 (Admin) |
| viewer | Viewer123! | 1 (Viewer) |
| operator | Operator123! | 2 (Operator) |
| technician | Technician123! | 3 (Technician) |
| engineer | Engineer123! | 4 (Engineer) |

---

## 🛠️ Troubleshooting

### Database Connection Issues

```bash
# Check MySQL is running
mysql -u root -p

# Verify database exists
USE predictive_maintenance;
SHOW TABLES;
```

**Auto-Start Feature:** The application automatically attempts to start MySQL if it's offline. It checks for Windows services (MySQL84, MySQL80, MySQL, MySQL57, MySQL56) and falls back to direct executable paths. Check `dist/logs/system.log` for detailed startup logs.

### Admin User Issues

If you encounter issues with the admin user or missing permissions:

```bash
# Create admin user
python scripts/create_admin.py

# Fix admin role assignment
python scripts/fix_admin_role.py

# Check database connection
python scripts/check_db.py

# Verify permissions
python scripts/check_permissions.py
```

### Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### EXE Build Issues

```bash
# Install PyInstaller separately
pip install pyinstaller

# Try building without one-file mode
pyinstaller --onedir --noconsole desktop_gui/main.py
```

---

## 📄 License

**Custom License - Non-Commercial with Attribution**

- Users may use, modify, and distribute the software
- Commercial use and selling is prohibited
- Attribution to Aliester Eroan is required

See LICENSE file for full terms.

---

## 👤 Author

**Aliester Eroan**

GitHub: https://github.com/AliesterEroan

---

## 🙏 Acknowledgments

- CustomTkinter for the modern desktop UI framework
- Streamlit for the web dashboard framework
- Scikit-learn and XGBoost for ML capabilities
- SQLAlchemy for database ORM
- Plotly for data visualization

---

## 📞 Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check the documentation in `docs/`
- Review the architecture in `docs/architecture.md`

---

## 🗺️ Roadmap

- [ ] Additional ML algorithms (LSTM, Prophet)
- [ ] Mobile app (React Native)
- [ ] MQTT integration for real IoT devices
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] Docker containerization
- [ ] Kubernetes deployment guides

---

## 🏆 Project Overview

This **Industry 4.0 Predictive Maintenance System** is a comprehensive, production-ready solution for monitoring industrial equipment, predicting failures, and optimizing maintenance schedules. The system combines real-time sensor data ingestion, machine learning-powered anomaly detection, and a modern dual-interface (desktop + web) dashboard.

### 🎯 Key Objectives

- **Predictive Maintenance**: Anticipate equipment failures before they occur
- **Real-Time Monitoring**: Continuous sensor data streaming and analysis
- **ML-Powered Insights**: Advanced anomaly detection and RUL prediction
- **Multi-Level Security**: Role-based access control for enterprise environments
- **Modern UX**: Cyber-minimalist design with dark/light theme support
- **Dual Interface**: Desktop (CustomTkinter) and Web (Streamlit) applications

### 💡 Use Cases

- Manufacturing plant equipment monitoring
- Industrial IoT sensor data analysis
- Predictive maintenance scheduling
- Failure probability estimation
- Fleet health management
- Maintenance log tracking
- Real-time anomaly alerting

---

## 🛠️ Technology Stack

### Core Technologies

| Category | Technology | Purpose |
|----------|-----------|---------|
| **Language** | Python 3.10+ | Core application logic |
| **Database** | MySQL 8.0+ / SQLite | Data persistence |
| **ORM** | SQLAlchemy | Database abstraction |
| **Desktop GUI** | CustomTkinter | Modern desktop interface |
| **Web Framework** | Streamlit | Web dashboard |
| **ML Framework** | Scikit-learn | Machine learning models |
| **ML Framework** | XGBoost | Gradient boosting models |
| **Data Processing** | Pandas | Data manipulation |
| **Numerical Computing** | NumPy | Numerical operations |
| **Visualization** | Plotly | Interactive charts |
| **Security** | bcrypt | Password hashing |
| **Security** | PyJWT | JWT token management |
| **Security** | cryptography | Data encryption |
| **Build Tool** | PyInstaller | EXE packaging |

### Architecture Patterns

- **MVC Pattern**: Separation of concerns in GUI components
- **Observer Pattern**: Theme management and event notifications
- **Repository Pattern**: Database abstraction layer
- **Factory Pattern**: Model creation and management
- **Strategy Pattern**: Different ML algorithms and data sources

---

## 📁 Folder Structure & Explanations

### 📂 Root Level

```
predictive_maintenance/
├── .github/              # GitHub workflows and configurations
├── assets/               # Static assets (icons, fonts, images)
├── build/                # PyInstaller build artifacts
├── config/               # System configuration files
├── data/                 # Database files and data storage
├── desktop_gui/          # Desktop application (CustomTkinter)
├── docs/                 # Documentation files
├── engine/               # Core system orchestration
├── logs/                 # Application logs
├── ml_pipeline/          # Machine learning pipeline
├── scripts/              # Utility and maintenance scripts
├── security/             # Authentication and security
├── shared/               # Shared utilities and constants
├── tests/                # Test suite
├── web_dashboard/        # Web application (Streamlit)
├── requirements.txt      # Python dependencies
├── README.md            # This file
└── LICENSE              # Custom license
```

### 📂 engine/ - Core System Orchestration

This folder contains the central orchestration layer that coordinates all system components. The `core_engine.py` acts as the main hub, managing authentication, data ingestion, ML predictions, and providing a unified API for both desktop and web interfaces.

**Key Functions:**
- System lifecycle management (start/stop)
- Component initialization and coordination
- Event callback system for real-time notifications
- Permission checking for all operations

### 📂 security/ - Authentication & Security Layer

Comprehensive security implementation with 5-level RBAC, secure password hashing, JWT session management, and audit logging. This layer ensures that all system operations are properly authenticated and authorized.

**Key Functions:**
- User authentication with bcrypt
- JWT token generation and verification
- Session lifecycle management
- AES-256 data encryption
- Security event audit logging

### 📂 database/ - Database Management Layer

SQLAlchemy-based database abstraction with support for both MySQL and SQLite. Includes automatic MySQL server detection and startup, graceful offline mode, and query result caching for performance.

**Key Functions:**
- Database connection management
- CRUD operations for all entities
- Transaction management with rollback
- MySQL server lifecycle management
- Query result caching

### 📂 data_ingestion/ - Data Collection & Processing

Handles both real-time sensor simulation and batch file processing. The sensor simulator generates realistic data with configurable anomaly rates, while the batch parser supports CSV, Excel, and JSON formats with strict schema validation.

**Key Functions:**
- Real-time sensor data simulation
- Multi-machine simulation support
- Batch file parsing (CSV, Excel, JSON)
- Schema validation and error reporting
- Data source tagging

### 📂 ml_pipeline/ - Machine Learning Pipeline

Complete ML pipeline for anomaly detection, RUL prediction, and failure classification. Includes feature engineering, model training, hyperparameter tuning, and real-time inference with fallback mechanisms.

**Key Functions:**
- Anomaly detection (Isolation Forest, One-Class SVM)
- RUL prediction (XGBoost, Random Forest)
- Failure classification
- Feature engineering (time, rolling, lag features)
- Model training and evaluation
- Real-time and batch inference

### 📂 desktop_gui/ - Desktop Application (CustomTkinter)

Modern desktop application with cyber-minimalist design, featuring real-time gauges, theme switching, and persistent simulation state. Uses observer pattern for theme management and simplified asset pipeline with _inverted naming convention.

**Key Functions:**
- Login/authentication interface
- Dashboard with real-time gauges
- ML models management
- Settings configuration
- Logs and history viewer
- Admin user management
- AI agent chat interface
- Data diagnostics

### 📂 web_dashboard/ - Web Application (Streamlit)

Web-based dashboard with Plotly visualizations, fleet health heatmaps, and historical trend charts. Provides responsive design and real-time data updates.

**Key Functions:**
- Web-based dashboard
- Fleet health visualization
- Historical trend analysis
- User management interface
- Settings configuration

### 📂 shared/ - Shared Utilities

Common utilities used across the entire application, including constants, validators, theme configurations, and logging setup.

**Key Functions:**
- System constants and configurations
- Permission checking utilities
- Theme configuration
- Data validation
- Centralized logging

### 📂 config/ - Configuration Files

YAML-based configuration files for system settings, permissions, and themes. Supports hot-reload for configuration changes.

**Key Functions:**
- Database connection settings
- Security parameters
- ML model settings
- UI preferences
- Theme definitions

### 📂 scripts/ - Utility Scripts

Maintenance and utility scripts for system initialization, database management, EXE building, and administrative tasks.

**Key Functions:**
- System initialization
- Database seeding
- EXE packaging
- Admin user creation
- Permission verification
- Icon generation

---

## 👨‍💻 Credits & Contributors

### 👤 Author

**Aliester Eroan**
- GitHub: https://github.com/AliesterEroan
- Role: Lead Developer & Architect

### 🙏 Acknowledgments

This project was made possible by the following open-source libraries and frameworks:

- **CustomTkinter** - Modern desktop UI framework
- **Streamlit** - Web dashboard framework
- **Scikit-learn** - Machine learning capabilities
- **XGBoost** - Gradient boosting framework
- **SQLAlchemy** - Database ORM
- **Plotly** - Data visualization
- **PyInstaller** - EXE packaging
- **bcrypt** - Password hashing
- **PyJWT** - JWT token management
- **Pandas** - Data manipulation
- **NumPy** - Numerical computing
- **PyYAML** - Configuration management

### 🌟 Special Thanks

- The Python community for excellent documentation and libraries
- The open-source contributors who made these frameworks possible
- Industry 4.0 pioneers for inspiration and best practices

---

## 📄 License

**Custom License - Non-Commercial with Attribution**

- ✅ Users may use, modify, and distribute the software
- ❌ Commercial use and selling is prohibited
- ✅ Attribution to Aliester Eroan is required

See LICENSE file for full terms and conditions.

---

## 📞 Support & Community

### Getting Help

- 📖 Review this README for comprehensive documentation
- 🏗️ Check the **Module Responsibilities Breakdown** section for detailed component explanations
- 🐛 Open an issue on GitHub for bugs
- 💡 Submit feature requests via GitHub issues
- 📧 Contact the author for specific questions

### Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes with clear commit messages
4. Test thoroughly
5. Submit a pull request

### Reporting Issues

When reporting issues, please include:
- Python version
- Operating system
- Steps to reproduce
- Expected vs actual behavior
- Relevant logs or screenshots

---

## 🎯 Conclusion

This Industry 4.0 Predictive Maintenance System represents a comprehensive solution for modern industrial monitoring and maintenance. With its modular architecture, robust security, ML-powered insights, and dual-interface design, it provides a solid foundation for predictive maintenance operations in industrial environments.

**Built with ❤️ by Aliester Eroan**
