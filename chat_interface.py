import streamlit as st
from streamlit_chat import message
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ChatInterface:
    def __init__(self):
        self.initialize_state()
    
    def initialize_state(self):
        """Initialize chat interface state"""
        if 'messages' not in st.session_state:
            st.session_state.messages = []
        if 'chat_mode' not in st.session_state:
            st.session_state.chat_mode = 'text'
        if 'show_sources' not in st.session_state:
            st.session_state.show_sources = True
    
    def render_chat_settings(self):
        """Render chat interface settings"""
        with st.expander("⚙️ Chat Settings"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.session_state.chat_mode = st.radio(
                    "Input Mode",
                    ['text', 'voice'],
                    format_func=lambda x: '💬 Text' if x == 'text' else '🎤 Voice'
                )
            
            with col2:
                st.session_state.show_sources = st.checkbox(
                    "Show Sources",
                    value=True,
                    help="Display source documents for responses"
                )
    
    def render_message(self, message_data, index):
        """Render a single chat message"""
        if message_data['role'] == 'user':
            message(
                message_data['content'],
                is_user=True,
                key=f"user_msg_{index}",
                avatar_style="avataaars"
            )
        else:
            message(
                message_data['content'],
                is_user=False,
                key=f"bot_msg_{index}",
                avatar_style="bottts"
            )
            
            if st.session_state.show_sources and 'sources' in message_data:
                self.render_sources(message_data['sources'], index)
            
            if 'sentiment' in message_data:
                self.render_sentiment_badge(message_data['sentiment'])
    
    def render_sources(self, sources, msg_index):
        """Render source documents"""
        if not sources:
            return
        
        with st.expander(f"📚 View {len(sources)} Sources"):
            for idx, source in enumerate(sources):
                st.markdown(f"""
                <div style='background-color: #1F2937; padding: 1rem; 
                     border-radius: 8px; margin-bottom: 0.5rem; 
                     border-left: 3px solid #3B82F6;'>
                    <strong style='color: #3B82F6;'>Source {idx + 1}</strong><br>
                    <strong>Document:</strong> {source.get('source', 'Unknown')}<br>
                    <strong>Department:</strong> {source.get('department', 'N/A')}<br>
                    <em style='color: #9CA3AF;'>{source.get('content', '')[:150]}...</em>
                </div>
                """, unsafe_allow_html=True)
    
    def render_sentiment_badge(self, sentiment):
        """Render sentiment badge"""
        sentiment_colors = {
            'very_positive': '#10B981',
            'positive': '#34D399',
            'neutral': '#6B7280',
            'negative': '#F59E0B',
            'very_negative': '#EF4444'
        }
        
        sentiment_emojis = {
            'very_positive': '😄',
            'positive': '🙂',
            'neutral': '😐',
            'negative': '😟',
            'very_negative': '😢'
        }
        
        color = sentiment_colors.get(sentiment, '#6B7280')
        emoji = sentiment_emojis.get(sentiment, '😐')
        
        st.markdown(f"""
        <div style='display: inline-block; background-color: {color}; 
             padding: 0.25rem 0.75rem; border-radius: 12px; 
             font-size: 0.8rem; color: white; margin-top: 0.5rem;'>
            {emoji} {sentiment.replace('_', ' ').title()}
        </div>
        """, unsafe_allow_html=True)
    
    def render_typing_indicator(self):
        """Show typing indicator"""
        st.markdown("""
        <div style='padding: 1rem; background-color: #374151; 
             border-radius: 10px; width: fit-content;'>
            <span style='animation: blink 1.4s infinite;'>●</span>
            <span style='animation: blink 1.4s infinite 0.2s;'>●</span>
            <span style='animation: blink 1.4s infinite 0.4s;'>●</span>
        </div>
        <style>
            @keyframes blink {
                0%, 60%, 100% { opacity: 0; }
                30% { opacity: 1; }
            }
        </style>
        """, unsafe_allow_html=True)
    
    def render_quick_replies(self, department):
        """Render contextual quick reply buttons"""
        quick_replies = {
            "Human Resources": [
                "📅 Leave Balance",
                "💰 Payroll Query",
                "📋 Benefits Info",
                "🔄 Transfer Request"
            ],
            "Information Technology": [
                "🔑 Password Reset",
                "💻 Software Request",
                "📧 Email Issues",
                "🔒 VPN Access"
            ],
            "Finance": [
                "💳 Expense Claim",
                "📊 Budget Query",
                "💵 Reimbursement",
                "📝 Invoice Help"
            ],
            "Legal": [
                "⚖️ Policy Info",
                "📜 Compliance",
                "🔐 Data Privacy",
                "📋 Contract Review"
            ],
            "General": [
                "❓ General Query",
                "📞 Contact Info",
                "🏢 Office Location",
                "⏰ Working Hours"
            ]
        }
        
        replies = quick_replies.get(department, quick_replies["General"])
        
        st.markdown("### ⚡ Quick Actions")
        cols = st.columns(len(replies))
        
        for idx, reply in enumerate(replies):
            with cols[idx]:
                if st.button(reply, use_container_width=True, key=f"quick_{idx}"):
                    return reply.split(' ', 1)[1] if ' ' in reply else reply
        
        return None
    
    def export_chat_history(self):
        """Export chat history to text file"""
        if not st.session_state.messages:
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"chat_history_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("=== GovAssist AI Chat History ===\n\n")
            for msg in st.session_state.messages:
                role = "USER" if msg['role'] == 'user' else "ASSISTANT"
                f.write(f"{role}: {msg['content']}\n\n")
        
        return filename
    
    def clear_chat(self):
        """Clear chat history"""
        st.session_state.messages = []
        logger.info("Chat history cleared")
    
    def get_chat_statistics(self):
        """Get statistics about current chat"""
        total_messages = len(st.session_state.messages)
        user_messages = sum(1 for m in st.session_state.messages if m['role'] == 'user')
        bot_messages = total_messages - user_messages
        
        return {
            'total': total_messages,
            'user': user_messages,
            'bot': bot_messages
        }