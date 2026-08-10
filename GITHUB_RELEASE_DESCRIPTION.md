# 🎉 Industry 4.0 Predictive Maintenance System v1.0.0

## 🏭 Overview

A comprehensive, production-ready predictive maintenance solution for industrial equipment monitoring with real-time anomaly detection, ML-powered RUL prediction, and intelligent AI assistant.

## ✨ What's New in v1.0.0

### 🤖 AI Assistant Integration
- **OpenAI API Integration**: Intelligent conversational agent with context-aware responses
- **Graceful Fallback**: Automatic rule-based responses when API is unavailable
- **System Context**: AI receives real-time machine status and system information
- **Flexible Configuration**: Support for environment variables, config files, and .env files

### 🎨 Enhanced UI/UX
- **Simulation Button Fix**: Stop button now correctly appears/disappears based on simulation state
- **Theme Optimization**: Instant theme switching with in-memory icon caching
- **Cyber-Minimalist Design**: Beautiful dark/light theme with Catppuccin color palette

### 🔧 System Improvements
- **Modular Architecture**: Clean separation of concerns across all components
- **Enhanced Security**: 5-level RBAC with granular permissions
- **Database Flexibility**: Support for both MySQL and SQLite with auto-detection
- **Comprehensive Documentation**: Detailed README with module explanations

## 🚀 Features

### Core Capabilities
- **Real-Time Sensor Monitoring**: Vibration, temperature, and pressure tracking
- **ML-Powered Anomaly Detection**: Isolation Forest and One-Class SVM models
- **RUL Prediction**: XGBoost and Random Forest for remaining useful life estimation
- **Failure Classification**: Predictive maintenance scheduling
- **Batch Data Processing**: CSV, Excel, and JSON file support

### User Interface
- **Desktop GUI**: Modern CustomTkinter interface with cyber-minimalist design
- **Web Dashboard**: Streamlit-based web interface with Plotly visualizations
- **Theme System**: Instant dark/light mode switching
- **Responsive Design**: Works across different screen sizes

### Security
- **5-Level Authorization**: Viewer, Operator, Technician, Engineer, Admin
- **Secure Authentication**: bcrypt password hashing with JWT tokens
- **Audit Logging**: Complete security event tracking
- **Session Management**: Configurable timeouts and automatic cleanup

### AI Assistant
- **Intelligent Responses**: Context-aware conversations using OpenAI GPT
- **Rule-Based Fallback**: Works without API key using predefined responses
- **System Awareness**: Knows current machine status and system health
- **Conversation Memory**: Maintains context across interactions

## 📦 Installation

### Prerequisites
- Python 3.10 or higher
- MySQL 8.0+ (optional, can use SQLite)
- pip (Python package manager)
- OpenAI API Key (optional, for AI assistant)

### Quick Install
```bash
# Clone the repository
git clone https://github.com/AliesterEroan/predictive-maintenance.git
cd predictive-maintenance

# Install dependencies
pip install -r requirements.txt

# Configure AI Assistant (Optional)
export OPENAI_API_KEY=your-openai-api-key-here

# Initialize database
python scripts/init_system.py

# Run desktop application
python desktop_gui/main.py
```

### Standalone EXE
```bash
# Build executable
python scripts/build_exe.py

# Run from dist folder
dist/PredictiveMaintenanceSystem.exe
```

## 🔑 Default Credentials

| Username | Password | Role |
|----------|----------|------|
| admin | Admin123! | Administrator |
| engineer | Engineer123! | Engineer |
| technician | Technician123! | Technician |
| operator | Operator123! | Operator |
| viewer | Viewer123! | Viewer |

⚠️ **Important**: Change default passwords in production!

## 📊 System Requirements

### Minimum
- **OS**: Windows 10+, Linux, macOS
- **RAM**: 4GB
- **Storage**: 500MB
- **Python**: 3.10+

### Recommended
- **OS**: Windows 11, Ubuntu 22.04+, macOS 13+
- **RAM**: 8GB
- **Storage**: 1GB
- **Python**: 3.11+

## 🛠️ Technology Stack

- **Language**: Python 3.10+
- **Desktop GUI**: CustomTkinter
- **Web Framework**: Streamlit
- **ML Framework**: Scikit-learn, XGBoost
- **Database**: SQLAlchemy (MySQL/SQLite)
- **Security**: bcrypt, PyJWT
- **AI**: OpenAI API (optional)
- **Build**: PyInstaller

## 📖 Documentation

- **README.md**: Comprehensive documentation with module explanations
- **Module Breakdown**: Detailed descriptions of all system components
- **Configuration Guide**: Settings and customization options
- **API Integration**: OpenAI setup instructions

## 🐛 Known Issues

None reported in v1.0.0

## 🔮 Roadmap

- [ ] Additional ML algorithms (LSTM, Prophet)
- [ ] Mobile app (React Native)
- [ ] MQTT integration for real IoT devices
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] Docker containerization

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes with clear commit messages
4. Test thoroughly
5. Submit a pull request

## 📄 License

**Custom License - Non-Commercial with Attribution**

- ✅ Users may use, modify, and distribute the software
- ❌ Commercial use and selling is prohibited
- ✅ Attribution to Aliester Eroan is required

## 👤 Author

**Aliester Eroan**
- GitHub: https://github.com/AliesterEroan
- Role: Lead Developer & Architect

## 🙏 Acknowledgments

This project was made possible by:
- CustomTkinter, Streamlit, Scikit-learn, XGBoost communities
- Open-source contributors and Python community
- Industry 4.0 pioneers for inspiration

---

**Built with ❤️ for Industry 4.0**

**Release Date**: August 2026
**Version**: 1.0.0
