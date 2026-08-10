"""
Logs page for the Streamlit web dashboard.
"""

import streamlit as st
from shared.logger import get_logger

logger = get_logger(__name__)


def show_logs_page():
    """Display the logs page."""
    st.title("📋 Logs & History")
    
    if "web_engine" not in st.session_state:
        st.error("Web engine not initialized")
        return
    
    engine = st.session_state.web_engine
    
    # Filter tabs
    log_type = st.radio(
        "Log Type",
        ["Audit Logs", "System Logs"],
        horizontal=True
    )
    
    if log_type == "Audit Logs":
        logs = engine.get_audit_logs(limit=50)
        
        if logs:
            for log in logs:
                timestamp = log["timestamp"].strftime("%Y-%m-%d %H:%M:%S") if log["timestamp"] else "N/A"
                action = log["action"] or "N/A"
                details = log["details"] or ""
                user = f"User: {log['user_id']}" if log["user_id"] else "System"
                
                st.markdown(f"""
                <div style='background-color: #1B1E24; padding: 15px; border-radius: 8px; border: 1px solid #2C303B; margin-bottom: 10px;'>
                    <p style='color: #D0F235; margin: 0;'>[{timestamp}] {action}</p>
                    <p style='color: #8A909D; margin: 5px 0;'>{user}</p>
                    {f"<p style='color: #FFFFFF; margin: 5px 0;'>{details}</p>" if details else ""}
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No audit logs found")
    
    else:
        # System logs
        try:
            from pathlib import Path
            log_file = Path("logs/system.log")
            
            if log_file.exists():
                with open(log_file, 'r') as f:
                    lines = f.readlines()
                    # Show last 100 lines
                    log_content = ''.join(lines[-100:])
                
                st.code(log_content, language="text")
            else:
                st.info("No system logs found")
        except Exception as e:
            st.error(f"Error loading system logs: {e}")
    
    # Refresh button
    if st.button("Refresh"):
        st.rerun()
