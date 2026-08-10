"""
Login page for the Streamlit web dashboard.
"""

import streamlit as st
from shared.logger import get_logger

logger = get_logger(__name__)


def show_login_page():
    """Display the login page."""
    # Login form - simple layout without HTML wrapper issues
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        # Logo
        from pathlib import Path
        BASE_DIR = Path(__file__).resolve().parent.parent
        PROJECT_ROOT = BASE_DIR.parent
        logo_path = BASE_DIR / "assets" / "images" / "maintenance.png"
        if not logo_path.exists():
            logo_path = PROJECT_ROOT / "assets" / "images" / "maintenance.png"
        
        if logo_path.exists():
            st.image(str(logo_path), width=80)
        else:
            st.markdown("<h1 style='text-align: center; color: #D0F235; font-size: 48px;'>🏭</h1>", unsafe_allow_html=True)
        
        st.markdown("<h1 style='text-align: center; color: #FFFFFF;'>Industry 4.0</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #8A909D; font-size: 18px;'>Predictive Maintenance System</p>", unsafe_allow_html=True)
        st.markdown("---")
        
        # Form inputs
        username = st.text_input("Username", placeholder="Enter username")
        password = st.text_input("Password", type="password", placeholder="Enter password")
        
        # Login button
        if st.button("Login", use_container_width=True, type="primary"):
            if username and password:
                if "web_engine" in st.session_state:
                    result = st.session_state.web_engine.authenticate(username, password)
                    
                    if result.get("success"):
                        st.session_state.authenticated = True
                        st.session_state.user = result["data"]
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error(f"Login failed: {result.get('error', 'Invalid credentials')}")
            else:
                st.warning("Please enter username and password")
    
    # Footer
    st.markdown("""
    <div style='text-align: center; padding: 20px; color: #4A505A;'>
        <p>© Aliester Eroan | Industry 4.0 Predictive Maintenance</p>
    </div>
    """, unsafe_allow_html=True)
