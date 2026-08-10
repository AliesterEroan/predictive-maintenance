"""
Chat page for the Streamlit web dashboard.
AI agent chat interface.
"""

import streamlit as st
from shared.logger import get_logger

logger = get_logger(__name__)


def show_chat_page():
    """Display the chat page."""
    st.title("💬 AI Assistant")
    
    if "web_engine" not in st.session_state:
        st.error("Web engine not initialized")
        return
    
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    
    engine = st.session_state.web_engine
    user_id = st.session_state.user.get("user_id") if st.session_state.user else None
    
    # Load chat history
    if user_id and not st.session_state.chat_history:
        st.session_state.chat_history = engine.get_chat_history(user_id)
    
    # Display chat history
    chat_container = st.container()
    
    with chat_container:
        for chat in reversed(st.session_state.chat_history):
            # User message
            st.markdown(f"""
            <div style='background-color: #21252D; padding: 10px 15px; border-radius: 8px; margin-bottom: 10px; max-width: 70%; margin-left: auto;'>
                <p style='color: #D0F235; margin: 0; font-weight: bold;'>You</p>
                <p style='color: #FFFFFF; margin: 5px 0;'>{chat['user_message']}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Agent response
            if chat.get("agent_response"):
                st.markdown(f"""
                <div style='background-color: #1B1E24; padding: 10px 15px; border-radius: 8px; margin-bottom: 10px; max-width: 70%;'>
                    <p style='color: #00FF88; margin: 0; font-weight: bold;'>Agent</p>
                    <p style='color: #FFFFFF; margin: 5px 0;'>{chat['agent_response']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # Chat input
    st.markdown("---")
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        message = st.text_input("Type your message...", key="chat_input")
    
    with col2:
        send = st.button("Send", type="primary")
    
    if send and message and user_id:
        # Send message
        result = engine.send_agent_message(user_id, message)
        
        if result.get("success"):
            st.session_state.chat_history.append({
                "user_message": message,
                "agent_response": result.get("agent_response", ""),
                "timestamp": result.get("timestamp", "")
            })
            st.rerun()
        else:
            st.error(f"Error: {result.get('error', 'Unknown error')}")
    
    # Clear history button
    if st.button("Clear History"):
        from engine.agent_interface import AgentInterface
        agent = AgentInterface(engine.engine.db)
        agent.clear_chat_history(user_id)
        st.session_state.chat_history = []
        st.rerun()
