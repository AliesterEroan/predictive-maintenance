"""
Main entry point for the Industry 4.0 Predictive Maintenance System Web Dashboard.
Built with Streamlit with cyber-minimalist dark theme.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from web_dashboard.core.app_engine import WebEngine
from shared.logger import get_logger

logger = get_logger(__name__)

# Base directories
BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

# Resolve asset path (check local folder first, then project root)
logo_path = BASE_DIR / "assets" / "images" / "maintenance.png"
if not logo_path.exists():
    logo_path = PROJECT_ROOT / "assets" / "images" / "maintenance.png"

# Page configuration
st.set_page_config(
    page_title="Industry 4.0 Predictive Maintenance",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Set logo in sidebar with safe path resolution
if logo_path.exists():
    st.sidebar.image(str(logo_path), width=120)
else:
    st.sidebar.title("🏭 Industry 4.0")

# Custom CSS for cyber-minimalist theme
def apply_custom_css():
    """Apply custom CSS styling."""
    st.markdown("""
    <style>
    /* Dark theme colors */
    :root {
        --bg-primary: #0F1115;
        --bg-secondary: #121418;
        --container-fill: #1B1E24;
        --border-color: #2C303B;
        --accent-primary: #D0F235;
        --accent-danger: #FF6B00;
        --text-primary: #FFFFFF;
        --text-secondary: #8A909D;
    }
    
    /* Main background */
    .stApp {
        background-color: var(--bg-primary);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: var(--bg-secondary);
        border-right: 1px solid var(--border-color);
    }
    
    /* Headers */
    h1, h2, h3 {
        color: var(--text-primary) !important;
    }
    
    /* Cards/containers */
    div[data-testid="stVerticalBlock"] > div[style*="flex-direction: column"] > div > div > div {
        background-color: var(--container-fill);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 20px;
    }
    
    /* Buttons */
    .stButton > button {
        background-color: var(--accent-primary);
        color: var(--bg-primary);
        border-radius: 8px;
        border: none;
        font-weight: bold;
    }
    
    .stButton > button:hover {
        background-color: #E0F345;
    }
    
    /* Inputs */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background-color: var(--container-fill);
        color: var(--text-primary);
        border: 1px solid var(--border-color);
        border-radius: 8px;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        color: var(--accent-primary);
    }
    </style>
    """, unsafe_allow_html=True)


def main():
    """Main application entry point."""
    apply_custom_css()
    
    # Initialize session state
    if "web_engine" not in st.session_state:
        st.session_state.web_engine = WebEngine()
    
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    
    if "user" not in st.session_state:
        st.session_state.user = None
    
    # Check authentication
    if not st.session_state.authenticated:
        from web_dashboard.ui.login_page import show_login_page
        show_login_page()
    else:
        # Show main app with navigation
        # Get user permissions
        nav_options = ["📊 Dashboard", "📋 Logs", "💬 Chat"]
        
        # Add Admin option if user has admin permission
        if _has_admin_permission():
            nav_options.append("⚙️ Admin")
        
        nav_options.append("⚙️ Settings")
        
        page = st.sidebar.radio(
            "Navigation",
            nav_options,
            label_visibility="collapsed"
        )
        
        # User info in sidebar
        if st.session_state.user:
            st.sidebar.markdown("---")
            st.sidebar.markdown(f"**{st.session_state.user.get('full_name', 'User')}**")
            st.sidebar.markdown(f"Level: {st.session_state.user.get('user_level', 1)}")
            
            if st.sidebar.button("Logout"):
                st.session_state.authenticated = False
                st.session_state.user = None
                st.rerun()
        
        # Show selected page
        if page == "📊 Dashboard":
            from web_dashboard.ui.dashboard_page import show_dashboard_page
            show_dashboard_page()
        elif page == "⚙️ Admin":
            from web_dashboard.ui.admin_page import show_admin_page
            show_admin_page()
        elif page == "⚙️ Settings":
            from web_dashboard.ui.settings_page import show_settings_page
            show_settings_page()
        elif page == "📋 Logs":
            from web_dashboard.ui.logs_page import show_logs_page
            show_logs_page()
        elif page == "💬 Chat":
            from web_dashboard.ui.chat_page import show_chat_page
            show_chat_page()


def _has_admin_permission() -> bool:
    """Check if current user has admin permission."""
    try:
        if "user" not in st.session_state:
            return False
        
        user = st.session_state.user
        if "web_engine" not in st.session_state:
            return False
        
        # Fallback to user_level check (level 5 is admin)
        if user.get('user_level') == 5:
            return True
        
        db_manager = st.session_state.web_engine.db_manager
        with db_manager.get_session() as session:
            from database.models import User
            db_user = session.query(User).filter_by(username=user.get('username')).first()
            return db_user.is_admin() if db_user else False
    except Exception as e:
        logger.error(f"Error checking admin permission: {e}")
        # Fallback to user_level check on error
        if "user" in st.session_state:
            return st.session_state.user.get('user_level') == 5
        return False


if __name__ == "__main__":
    main()
