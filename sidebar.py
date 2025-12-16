import streamlit as st
from config.settings import DEPARTMENTS
from database.chat_history import ChatHistory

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

        rating = st.slider(
            "Rate your experience",
            min_value=1,
            max_value=5,
            value=5,
            help="1 = Poor, 5 = Excellent"
        )

        feedback = st.text_area(
            "Share your experience",
            placeholder="Your feedback helps us improve...",
            height=100,
            key="feedback_text"
        )

        if st.button("Submit Feedback", use_container_width=True):
            if feedback.strip():
                try:
                    db = st.session_state.get('db', ChatHistory())

                    # Get the most recent interaction ID
                    recent = db.get_recent_interactions(limit=1)
                    interaction_id = None
                    if recent:
                        # Get the ID from the database
                        import sqlite3
                        conn = sqlite3.connect(db.db_path)
                        cursor = conn.cursor()
                        cursor.execute('SELECT MAX(id) FROM interactions')
                        result = cursor.fetchone()
                        interaction_id = result[0] if result[0] else None
                        conn.close()

                    # Save feedback
                    db.save_feedback(
                        interaction_id=interaction_id,
                        rating=rating,
                        comment=feedback.strip()
                    )

                    st.success(f"✅ Thank you for your {rating}-star feedback!")
                    st.balloons()

                except Exception as e:
                    st.error(f"Error saving feedback: {e}")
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
