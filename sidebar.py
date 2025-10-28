import streamlit as st
from config.settings import DEPARTMENTS

def render_sidebar():
    """Render sidebar navigation"""
    
    with st.sidebar:
        st.markdown("### 🏛️ Navigation")
        
        page = st.radio(
            "Select Page",
            ["Chatbot", "Dashboard", "About"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        # Quick stats
        st.markdown("### 📊 Quick Stats")
        
        total_chats = len(st.session_state.get('chat_history', []))
        current_dept = st.session_state.get('current_department', 'General')
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Messages", total_chats)
        with col2:
            st.metric("Dept", current_dept)
        
        st.markdown("---")
        
        # Help section
        st.markdown("### 💡 Tips")
        st.info("""
        **How to get better answers:**
        - Be specific in your questions
        - Mention relevant details
        - Use the correct department
        - Try quick actions first
        """)
        
        st.markdown("---")
        
        # Feedback
        st.markdown("### 📝 Feedback")
        feedback = st.text_area(
            "Share your experience",
            placeholder="Your feedback helps us improve...",
            height=100
        )
        
        if st.button("Submit Feedback", use_container_width=True):
            if feedback:
                st.success("Thank you for your feedback!")
                # Here you would save feedback to database
            else:
                st.warning("Please enter feedback first")
        
        st.markdown("---")
        
        # Footer
        st.markdown("""
        <div style="text-align: center; color: #6B7280; font-size: 0.8rem;">
            <p>GovAssist AI v1.0</p>
            <p>Powered by Mistral-7B</p>
        </div>
        """, unsafe_allow_html=True)
    
    return page
