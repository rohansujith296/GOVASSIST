import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
from database.chat_history import ChatHistory

def render_dashboard():
    """Render analytics dashboard"""
    
    st.markdown("## 📊 Analytics Dashboard")
    
    db = st.session_state.get('db', ChatHistory())
    
    # Time filter
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        time_filter = st.selectbox(
            "Time Period",
            ["Last 24 Hours", "Last 7 Days", "Last 30 Days", "All Time"]
        )
    
    with col2:
        dept_filter = st.selectbox(
            "Department",
            ["All"] + list(st.session_state.get('DEPARTMENTS', {}).keys())
        )
    
    with col3:
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    
    st.markdown("---")
    
    # Key metrics
    st.markdown("### 🎯 Key Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h2 style="color: #3B82F6;">1,247</h2>
            <p>Total Queries</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h2 style="color: #10B981;">94.3%</h2>
            <p>Resolution Rate</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h2 style="color: #F59E0B;">2.3s</h2>
            <p>Avg Response Time</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="metric-card">
            <h2 style="color: #8B5CF6;">4.6/5</h2>
            <p>User Satisfaction</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📈 Query Trends")
        
        # Sample data - replace with real data
        dates = pd.date_range(end=datetime.now(), periods=7, freq='D')
        queries = [45, 62, 58, 73, 89, 95, 112]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=queries,
            mode='lines+markers',
            line=dict(color='#3B82F6', width=3),
            marker=dict(size=8),
            fill='tozeroy',
            fillcolor='rgba(59, 130, 246, 0.2)'
        ))
        
        fig.update_layout(
            plot_bgcolor='#0E1117',
            paper_bgcolor='#0E1117',
            font=dict(color='#E5E7EB'),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='#374151'),
            height=300
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 🏢 Department Distribution")
        
        # Sample data
        departments = ['HR', 'IT', 'Finance', 'Legal', 'General']
        values = [35, 28, 18, 12, 7]
        
        fig = go.Figure(data=[go.Pie(
            labels=departments,
            values=values,
            hole=.4,
            marker=dict(colors=['#3B82F6', '#10B981', '#F59E0B', '#8B5CF6', '#EC4899'])
        )])
        
        fig.update_layout(
            plot_bgcolor='#0E1117',
            paper_bgcolor='#0E1117',
            font=dict(color='#E5E7EB'),
            height=300,
            showlegend=True
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Top queries
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🔥 Top 5 Queries")
        
        top_queries = [
            "How do I reset my password?",
            "What is the leave policy?",
            "How to submit expense claims?",
            "VPN connection issues",
            "Performance review schedule"
        ]
        
        for idx, query in enumerate(top_queries, 1):
            st.markdown(f"""
            <div class="source-box">
                <strong>{idx}.</strong> {query}
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("### 😊 Sentiment Analysis")
        
        sentiments = ['Satisfied', 'Neutral', 'Frustrated', 'Urgent', 'Confused']
        counts = [450, 320, 180, 95, 202]
        
        df = pd.DataFrame({'Sentiment': sentiments, 'Count': counts})
        
        fig = px.bar(
            df,
            x='Sentiment',
            y='Count',
            color='Sentiment',
            color_discrete_map={
                'Satisfied': '#10B981',
                'Neutral': '#6B7280',
                'Frustrated': '#EF4444',
                'Urgent': '#F59E0B',
                'Confused': '#8B5CF6'
            }
        )
        
        fig.update_layout(
            plot_bgcolor='#0E1117',
            paper_bgcolor='#0E1117',
            font=dict(color='#E5E7EB'),
            showlegend=False,
            height=300
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Recent interactions
    st.markdown("### 💬 Recent Interactions")

    recent_data = {
        'Time': ['2 min ago', '5 min ago', '12 min ago', '23 min ago', '1 hour ago'],
        'Department': ['IT', 'HR', 'Finance', 'IT', 'Legal'],
        'Query': [
            'Password reset help',
            'Annual leave balance',
            'Expense reimbursement',
            'Software installation',
            'Policy clarification'
        ],
        'Status': ['✅ Resolved', '✅ Resolved', '✅ Resolved', '⏳ Pending', '✅ Resolved']
    }

    st.dataframe(
        pd.DataFrame(recent_data),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    # User Feedback Section
    st.markdown("### ⭐ User Feedback")

    feedback_stats = db.get_feedback_statistics()
    recent_feedback = db.get_recent_feedback(limit=5)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📊 Feedback Summary")

        feedback_col1, feedback_col2 = st.columns(2)
        with feedback_col1:
            st.markdown(f"""
            <div class="metric-card">
                <h2 style="color: #F59E0B;">{feedback_stats['avg_rating']}/5</h2>
                <p>Average Rating</p>
            </div>
            """, unsafe_allow_html=True)

        with feedback_col2:
            st.markdown(f"""
            <div class="metric-card">
                <h2 style="color: #3B82F6;">{feedback_stats['total_feedback']}</h2>
                <p>Total Feedback</p>
            </div>
            """, unsafe_allow_html=True)

        # Rating distribution
        if feedback_stats['distribution']:
            st.markdown("#### Rating Distribution")
            dist_df = pd.DataFrame([
                {'Rating': f"{rating} ⭐", 'Count': count}
                for rating, count in sorted(feedback_stats['distribution'].items(), reverse=True)
            ])

            fig = px.bar(
                dist_df,
                x='Rating',
                y='Count',
                color='Count',
                color_continuous_scale='Blues'
            )

            fig.update_layout(
                plot_bgcolor='#0E1117',
                paper_bgcolor='#0E1117',
                font=dict(color='#E5E7EB'),
                showlegend=False,
                height=250
            )

            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### 💬 Recent Feedback")

        if recent_feedback:
            for timestamp, rating, comment, department, user_msg in recent_feedback:
                stars = "⭐" * rating
                st.markdown(f"""
                <div class="source-box">
                    <strong>{stars}</strong> ({rating}/5)<br>
                    <strong>Department:</strong> {department or 'N/A'}<br>
                    <em>"{comment}"</em><br>
                    <small style="color: #6B7280;">{timestamp}</small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No feedback submitted yet. Users can submit feedback from the sidebar!")