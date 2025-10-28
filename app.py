import streamlit as st
from streamlit_chat import message
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from config.settings import PAGE_TITLE, PAGE_ICON, LAYOUT, DEPARTMENTS
from models.rag_chain import RAGChain
from utils.sentiment_analyzer import SentimentAnalyzer
from components.sidebar import render_sidebar
from components.dashboard import render_dashboard
from database.chat_history import ChatHistory
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout=LAYOUT,
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp { background-color: #0E1117; }
    .main-header {
        background: linear-gradient(90deg, #1E3A8A 0%, #3B82F6 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }
    .chat-message {
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        border-left: 5px solid #3B82F6;
    }
    .user-message { background-color: #1F2937; border-left-color: #10B981; }
    .bot-message { background-color: #374151; border-left-color: #3B82F6; }
    .stButton>button {
        background-color: #3B82F6;
        color: white;
        border-radius: 5px;
        padding: 0.5rem 2rem;
        border: none;
        transition: all 0.3s;
    }
    .stButton>button:hover { background-color: #2563EB; transform: translateY(-2px); }
    .metric-card {
        background-color: #1F2937;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #3B82F6;
    }
    .source-box {
        background-color: #1F2937;
        padding: 1rem;
        border-radius: 5px;
        margin-top: 0.5rem;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'rag_chain' not in st.session_state:
        st.session_state.rag_chain = None
    if 'current_department' not in st.session_state:
        st.session_state.current_department = "General"
    if 'sentiment_analyzer' not in st.session_state:
        st.session_state.sentiment_analyzer = SentimentAnalyzer()
    if 'db' not in st.session_state:
        st.session_state.db = ChatHistory()

initialize_session_state()

def main():
    st.markdown("""
    <div class="main-header">
        <h1>🏛️ GovAssist </h1>
        <p style="font-size: 1.2rem; color: #E5E7EB;">Your Intelligent Government Employee Helpdesk</p>
    </div>
    """, unsafe_allow_html=True)
    
    page = render_sidebar()
    
    if page == "Chatbot":
        render_chatbot()
    elif page == "Dashboard":
        render_dashboard()
    elif page == "About":
        render_about()

def render_chatbot():
    col1, col2, col3 = st.columns([2, 2, 1])

    with col1:
        selected_dept = st.selectbox(
        "Select Department",
        options=list(DEPARTMENTS.keys()),
        format_func=lambda x: f"{DEPARTMENTS[x]}",  # Show friendly names
        key="dept_selector"
    )
    
    with col2:
        if st.button("🔄 Switch Department", use_container_width=True):
            if selected_dept != st.session_state.current_department:
                st.session_state.current_department = selected_dept
                st.session_state.rag_chain = None
                st.success(f"Switched to {DEPARTMENTS[selected_dept]}")
    
    with col3:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
    
    if st.session_state.rag_chain is None:
        with st.spinner(f"Loading {DEPARTMENTS[selected_dept]} knowledge base..."):
            try:
                st.session_state.rag_chain = RAGChain(selected_dept)
            except Exception as e:
                st.error(f"Error loading knowledge base: {e}")
                st.stop()
    
    st.markdown("---")
    
    chat_container = st.container()
    with chat_container:
        for i, chat in enumerate(st.session_state.chat_history):
            if chat['role'] == 'user':
                message(chat['content'], is_user=True, key=f"user_{i}")
            else:
                message(chat['content'], key=f"bot_{i}")
                
                if 'sources' in chat and chat['sources']:
                    with st.expander("📚 Sources"):
                        for idx, source in enumerate(chat['sources']):
                            st.markdown(f"""
                            <div class="source-box">
                                <strong>Source {idx + 1}:</strong> {source['source']}<br>
                                <strong>Department:</strong> {source['department']}<br>
                                <em>{source['content']}</em>
                            </div>
                            """, unsafe_allow_html=True)
    
    st.markdown("### 🚀 Quick Actions")
    quick_actions = {
        "Password Reset": "How do I reset my password?",
        "Leave Policy": "What is the annual leave policy?",
        "Expense Claim": "How do I submit an expense claim?",
        "IT Support": "How do I contact IT support?"
    }
    
    cols = st.columns(4)
    for idx, (action, query) in enumerate(quick_actions.items()):
        with cols[idx]:
            if st.button(action, use_container_width=True):
                process_query(query)
                st.rerun()
    
    st.markdown("---")
    user_input = st.chat_input("Type your question here... (e.g., 'How do I apply for leave?')")
    
    if user_input:
        process_query(user_input)
        st.rerun()

def process_query(user_input: str):
    st.session_state.chat_history.append({
        'role': 'user',
        'content': user_input
    })
    
    sentiment_result = st.session_state.sentiment_analyzer.analyze(user_input)
    
    with st.spinner("Thinking..."):
        try:
            result = st.session_state.rag_chain.query(user_input)
            
            response = result['answer']
            if sentiment_result['response_prefix']:
                response = f"{sentiment_result['response_prefix']}\n\n{response}"
            
            st.session_state.chat_history.append({
                'role': 'assistant',
                'content': response,
                'sources': result.get('sources', []),
                'sentiment': sentiment_result['sentiment']
            })
            
            st.session_state.db.save_interaction(
                user_message=user_input,
                bot_response=response,
                department=st.session_state.current_department,
                sentiment=sentiment_result['sentiment']
            )
            
        except Exception as e:
            st.error(f"Error generating response: {e}")
            logger.error(f"Query error: {e}")

def render_about():
    st.markdown("## 📖 About GovAssist AI")
    
    st.markdown("""
    ### 🎯 Mission
    GovAssist AI streamlines government employee support by providing instant, 
    accurate answers to common questions across multiple departments.

    ### ✨ Key Features

    #### 🧠 Intelligent RAG-Powered Responses
    - Uses advanced Retrieval-Augmented Generation technology
    - Powered by Mistral-7B-Instruct language model
    - Retrieves information from official government documentation

    #### 🏢 Multi-Department Support
    - **Human Resources**: Leave policies, benefits, payroll
    - **Information Technology**: Password resets, software support
    - **Finance**: Expense claims, reimbursements
    - **Legal**: Compliance, regulations, ethics
    - **General**: Cross-departmental queries

    #### 😊 Sentiment-Aware Responses
    - Detects urgency, frustration, and confusion
    - Adapts tone based on employee needs
    - Escalates critical issues automatically

    #### 📊 Analytics Dashboard
    - Track common issues and response times
    - Monitor user satisfaction
    - Identify knowledge gaps

    ### 🛠️ Technology Stack
    - Python 3.10+ | LangChain | ChromaDB | Mistral-7B-Instruct
    - Streamlit | Custom dark mode design

    ### 👥 Development Team
    Built with ❤️ for the hackathon

    ---
    *Version 1.0.0 | Last Updated: October 2024*
    """)

if __name__ == "__main__":
    main()