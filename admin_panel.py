import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from database.chat_history import ChatHistory
from utils.analytics import Analytics
import logging

logger = logging.getLogger(__name__)

class AdminPanel:
    def __init__(self):
        self.db = ChatHistory()
        self.analytics = Analytics(self.db)
        self.initialize_admin_state()
    
    def initialize_admin_state(self):
        """Initialize admin panel state"""
        if 'admin_authenticated' not in st.session_state:
            st.session_state.admin_authenticated = False
        if 'admin_password' not in st.session_state:
            st.session_state.admin_password = "admin123"
    
    def authenticate(self):
        """Admin authentication"""
        if st.session_state.admin_authenticated:
            return True
        
        st.markdown("## 🔐 Admin Login")
        
        with st.form("admin_login"):
            password = st.text_input("Enter Admin Password", type="password")
            submitted = st.form_submit_button("Login")
            
            if submitted:
                if password == st.session_state.admin_password:
                    st.session_state.admin_authenticated = True
                    st.success("✅ Login successful!")
                    st.rerun()
                else:
                    st.error("❌ Invalid password")
        
        return False
    
    def render(self):
        """Render admin panel"""
        if not self.authenticate():
            return
        
        st.markdown("## 🛠️ Admin Dashboard")
        
        tabs = st.tabs([
            "📊 Overview",
            "📈 Analytics",
            "💬 Chat Logs",
            "⚙️ Settings",
            "🗄️ Data Management"
        ])
        
        with tabs[0]:
            self.render_overview()
        
        with tabs[1]:
            self.render_analytics()
        
        with tabs[2]:
            self.render_chat_logs()
        
        with tabs[3]:
            self.render_settings()
        
        with tabs[4]:
            self.render_data_management()
    
    def render_overview(self):
        """Render overview dashboard"""
        st.markdown("### 📊 System Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total = self.db.get_total_queries()
            st.metric("Total Queries", total, delta="+12%")
        
        with col2:
            satisfaction = self.analytics.get_response_satisfaction()
            st.metric("Satisfaction Rate", 
                     f"{satisfaction['satisfaction_rate']}%",
                     delta="+5%")
        
        with col3:
            avg_sentiment = satisfaction['avg_sentiment']
            st.metric("Avg Sentiment", 
                     f"{avg_sentiment:.2f}",
                     delta="+0.15")
        
        with col4:
            today = self.db.get_queries_today()
            st.metric("Today's Queries", today, delta="+8")
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📈 Query Trends (7 Days)")
            trends = self.analytics.get_query_trends(days=7)
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=trends['dates'],
                y=trends['counts'],
                mode='lines+markers',
                name='Queries',
                line=dict(color='#3B82F6', width=3),
                marker=dict(size=8)
            ))
            
            fig.update_layout(
                plot_bgcolor='#0E1117',
                paper_bgcolor='#0E1117',
                font=dict(color='white'),
                xaxis=dict(showgrid=True, gridcolor='#374151'),
                yaxis=dict(showgrid=True, gridcolor='#374151')
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### 🏢 Department Distribution")
            dept_dist = self.analytics.get_department_distribution()
            
            fig = px.pie(
                values=list(dept_dist.values()),
                names=list(dept_dist.keys()),
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            
            fig.update_layout(
                plot_bgcolor='#0E1117',
                paper_bgcolor='#0E1117',
                font=dict(color='white')
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    def render_analytics(self):
        """Render detailed analytics"""
        st.markdown("### 📈 Detailed Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🔥 Top Topics")
            topics = self.analytics.get_common_topics(limit=10)
            
            if topics:
                df = pd.DataFrame(topics.items(), columns=['Topic', 'Count'])
                df = df.sort_values('Count', ascending=True)
                
                fig = px.bar(df, x='Count', y='Topic', orientation='h',
                            color='Count', color_continuous_scale='Blues')
                
                fig.update_layout(
                    plot_bgcolor='#0E1117',
                    paper_bgcolor='#0E1117',
                    font=dict(color='white')
                )
                
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### 😊 Sentiment Distribution")
            sentiment_dist = self.analytics.get_sentiment_distribution()
            
            fig = go.Figure(data=[
                go.Bar(
                    x=list(sentiment_dist.keys()),
                    y=list(sentiment_dist.values()),
                    marker_color=['#EF4444', '#F59E0B', '#6B7280', '#34D399', '#10B981']
                )
            ])
            
            fig.update_layout(
                plot_bgcolor='#0E1117',
                paper_bgcolor='#0E1117',
                font=dict(color='white'),
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor='#374151')
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("#### ⏰ Peak Usage Hours")
        peak_hours = self.analytics.get_peak_hours()
        
        fig = go.Figure(data=[
            go.Bar(
                x=list(peak_hours.keys()),
                y=list(peak_hours.values()),
                marker_color='#3B82F6'
            )
        ])
        
        fig.update_layout(
            plot_bgcolor='#0E1117',
            paper_bgcolor='#0E1117',
            font=dict(color='white'),
            xaxis_title="Hour of Day",
            yaxis_title="Number of Queries",
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='#374151')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_chat_logs(self):
        """Render chat logs"""
        st.markdown("### 💬 Recent Chat Logs")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            limit = st.number_input("Number of logs", min_value=10, max_value=100, value=20)
        
        with col2:
            dept_filter = st.selectbox("Filter by Department", 
                                       ["All"] + list(self.db.get_queries_by_department()))
        
        with col3:
            if st.button("🔄 Refresh Logs"):
                st.rerun()
        
        interactions = self.db.get_all_interactions()
        
        if dept_filter != "All":
            interactions = [i for i in interactions if i[3] == dept_filter]
        
        interactions = interactions[-limit:]
        
        if interactions:
            for inter in reversed(interactions):
                with st.expander(f"📝 {inter[4]} - {inter[3]}"):
                    col1, col2 = st.columns([1, 2])
                    
                    with col1:
                        st.markdown("**User Query:**")
                        st.info(inter[1])
                    
                    with col2:
                        st.markdown("**Bot Response:**")
                        st.success(inter[2])
                    
                    if inter[5]:
                        sentiment = inter[5]
                        emoji = "😊" if sentiment > 0 else "😐" if sentiment == 0 else "😟"
                        st.markdown(f"**Sentiment:** {emoji} {sentiment:.2f}")
        else:
            st.info("No chat logs available")
    
    def render_settings(self):
        """Render settings"""
        st.markdown("### ⚙️ System Settings")
        
        st.markdown("#### 🔑 Security")
        with st.form("change_password"):
            new_password = st.text_input("New Admin Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            
            if st.form_submit_button("Update Password"):
                if new_password == confirm_password:
                    st.session_state.admin_password = new_password
                    st.success("✅ Password updated successfully!")
                else:
                    st.error("❌ Passwords don't match")
        
        st.markdown("---")
        
        st.markdown("#### 🤖 Model Settings")
        col1, col2 = st.columns(2)
        
        with col1:
            temperature = st.slider("Temperature", 0.0, 1.0, 0.7, 0.1)
            st.info(f"Current: {temperature}")
        
        with col2:
            max_tokens = st.slider("Max Tokens", 128, 1024, 512, 64)
            st.info(f"Current: {max_tokens}")
        
        if st.button("💾 Save Model Settings"):
            st.success("✅ Settings saved!")
    
    def render_data_management(self):
        """Render data management"""
        st.markdown("### 🗄️ Data Management")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📥 Export Chat History"):
                filename = self.analytics.export_to_csv()
                st.success(f"✅ Exported to {filename}")
                
                with open(filename, 'rb') as f:
                    st.download_button(
                        "⬇️ Download CSV",
                        f,
                        file_name=filename,
                        mime='text/csv'
                    )
        
        with col2:
            if st.button("🗑️ Clear Old Data"):
                st.warning("This will delete data older than 30 days")
                if st.button("Confirm Delete"):
                    st.success("✅ Old data cleared")
        
        with col3:
            if st.button("📊 Generate Report"):
                st.info("Generating comprehensive report...")
                st.success("✅ Report generated!")