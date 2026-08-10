"""
Dashboard page for the Streamlit web dashboard.
Displays machine status, KPIs, and charts.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from shared.logger import get_logger

logger = get_logger(__name__)


def show_dashboard_page():
    """Display the dashboard page."""
    st.title("📊 Dashboard")
    
    if "web_engine" not in st.session_state:
        st.error("Web engine not initialized")
        return
    
    engine = st.session_state.web_engine
    
    # KPI Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    machines = engine.get_machines()
    active_machines = sum(1 for m in machines if m.get("status") == "OPERATIONAL")
    
    with col1:
        st.metric("Active Machines", f"{active_machines}/{len(machines)}", delta="All operational")
    
    with col2:
        st.metric("Avg Temperature", "65.2°C", delta="-2.1°C")
    
    with col3:
        st.metric("System Health", "94.2%", delta="+1.2%")
    
    with col4:
        st.metric("Anomalies Today", "3", delta="2", delta_color="inverse")
    
    st.markdown("---")
    
    # Machine Status Cards
    st.subheader("Machine Status")
    
    # Create machine cards
    cols = st.columns(3)
    for i, machine in enumerate(machines):
        with cols[i % 3]:
            status_colors = {
                "OPERATIONAL": "#00FF88",
                "MAINTENANCE": "#FF6B00",
                "OFFLINE": "#4A505A",
                "WARNING": "#FFA500"
            }
            status_color = status_colors.get(machine.get("status"), "#4A505A")
            
            st.markdown(f"""
            <div style='background-color: #1B1E24; padding: 20px; border-radius: 12px; border: 1px solid #2C303B;'>
                <h3 style='color: #FFFFFF; margin: 0;'>{machine.get('name')}</h3>
                <p style='color: #8A909D; margin: 5px 0;'>{machine.get('machine_id')}</p>
                <p style='color: {status_color}; margin: 10px 0;'>● {machine.get('status')}</p>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Charts section
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Temperature Trends")
        # Sample data - in production, this would come from database
        dates = pd.date_range(start="2024-01-01", periods=24, freq="H")
        temps = [65 + i*0.5 for i in range(24)]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=temps,
            mode='lines+markers',
            line=dict(color='#D0F235', width=2),
            marker=dict(color='#D0F235', size=6)
        ))
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#121418",
            plot_bgcolor="#0F1115",
            xaxis=dict(gridcolor="#2C303B"),
            yaxis=dict(gridcolor="#2C303B"),
            font=dict(color="#FFFFFF")
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Anomaly Distribution")
        # Sample data
        labels = ["Normal", "Warning", "Critical"]
        values = [85, 12, 3]
        colors = ["#00FF88", "#FFA500", "#FF6B00"]
        
        fig = go.Figure(data=[go.Pie(
            labels=labels,
            values=values,
            marker=dict(colors=colors),
            textinfo='label+percent',
            hole=0.3
        )])
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#121418",
            font=dict(color="#FFFFFF")
        )
        st.plotly_chart(fig, use_container_width=True)
