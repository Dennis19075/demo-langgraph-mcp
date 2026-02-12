"""
Streamlit Frontend for Weather Agent
===================================

Simple chat interface to interact with the FastAPI backend agent.
"""

import streamlit as st
import requests
import json
from datetime import datetime
import os

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_ENDPOINT = f"{API_BASE_URL}/api/chat"


def init_session_state():
    """Initialize session state variables"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session_id" not in st.session_state:
        st.session_state.session_id = f"web_session_{datetime.now().timestamp()}"


def send_message(message: str) -> str:
    """Send message to FastAPI backend"""
    try:
        payload = {
            "message": message,
            "session_id": st.session_state.session_id
        }
        
        response = requests.post(
            API_ENDPOINT, 
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()["response"]
        else:
            return f"Error: {response.status_code} - {response.text}"
            
    except requests.exceptions.RequestException as e:
        return f"Connection error: {str(e)}"
    except Exception as e:
        return f"Unexpected error: {str(e)}"


def main():
    """Main Streamlit application"""
    
    # Page configuration
    st.set_page_config(
        page_title="Weather Agent Chat",
        page_icon="🌦️",
        layout="centered",
        initial_sidebar_state="auto"
    )
    
    # Initialize session state
    init_session_state()
    
    # Header
    st.title("🌦️ Weather Agent Chat")
    st.caption("Ask me about weather, satellites, radar, floods, fires, and more!")
    
    # Sidebar with info
    with st.sidebar:
        st.header("ℹ️ Information")
        st.write("**Session ID:**")
        st.code(st.session_state.session_id[-12:], language=None)
        
        st.write("**Backend API:**")
        if API_BASE_URL == "http://localhost:8000":
            st.info("🔧 Development mode")
        else:
            st.success("☁️ Production mode")
        st.code(API_BASE_URL, language=None)
        
        st.write("**Examples to try:**")
        st.code("🌍 What's the weather at coordinates -0.23, -78.52?")
        st.code("🔥 Are there any fires detected nearby?")
        st.code("🌧️ Show me precipitation data for Quito")
        st.code("📡 What satellite data is available?")
        
        # Clear chat button
        if st.button("🗑️ Clear Chat", type="secondary"):
            st.session_state.messages = []
            st.session_state.session_id = f"web_session_{datetime.now().timestamp()}"
            st.experimental_rerun()
    
    # Chat interface
    st.subheader("💬 Chat")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask me anything about weather data..."):
        # Add user message to chat
        st.session_state.messages.append({
            "role": "user", 
            "content": prompt,
            "timestamp": datetime.now().isoformat()
        })
        
        # Display user message
        with st.chat_message("user"):
            st.write(prompt)
        
        # Get response from agent
        with st.chat_message("assistant"):
            with st.spinner("🤔 Agent thinking..."):
                response = send_message(prompt)
            st.write(response)
        
        # Add assistant response to chat
        st.session_state.messages.append({
            "role": "assistant", 
            "content": response,
            "timestamp": datetime.now().isoformat()
        })
    
    # Footer
    st.divider()
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.caption("🚀 Powered by LangGraph")
    with col2:
        st.caption("⚡ FastAPI Backend") 
    with col3:
        st.caption("🎨 Streamlit Frontend")

if __name__ == "__main__":
    main()