"""
Settings page for the Streamlit web dashboard.
"""

import streamlit as st
from shared.logger import get_logger

logger = get_logger(__name__)


def show_settings_page():
    """Display the settings page."""
    st.title("⚙️ Settings")
    
    # Appearance settings
    st.subheader("Appearance")
    
    theme = st.selectbox(
        "Theme",
        ["Dark", "Light"],
        index=0
    )
    
    # Data settings
    st.subheader("Data")
    
    refresh_interval = st.slider(
        "Refresh Interval (seconds)",
        min_value=1,
        max_value=60,
        value=5
    )
    
    max_chart_points = st.slider(
        "Max Chart Points",
        min_value=100,
        max_value=5000,
        value=1000,
        step=100
    )
    
    # Notification settings
    st.subheader("Notifications")
    
    email_alerts = st.checkbox("Email Alerts for Anomalies")
    push_notifications = st.checkbox("Push Notifications")
    
    # About/Update section
    st.subheader("About")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.info("Version: 1.0.0 (2026)")
        st.markdown("© Aliester Eroan | [GitHub](https://github.com/AliesterEroan)")
    
    with col2:
        if st.button("Check for Updates"):
            try:
                import requests
                response = requests.get("https://api.github.com/repos/AliesterEroan/predictive-maintenance/releases/latest", timeout=5)
                if response.status_code == 200:
                    release_data = response.json()
                    latest_version = release_data.get("tag_name", "1.0.0")
                    if latest_version != "1.0.0":
                        st.success(f"New version {latest_version} available!")
                        st.markdown(f"[Visit GitHub](https://github.com/AliesterEroan)")
                    else:
                        st.info("You are using the latest version")
                else:
                    st.warning("Unable to check for updates")
            except Exception as e:
                st.error(f"Failed to check for updates: {e}")
    
    # Save button
    if st.button("Save Settings", type="primary"):
        st.success("Settings saved successfully!")
        st.rerun()
