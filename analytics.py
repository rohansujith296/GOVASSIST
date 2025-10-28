import pandas as pd
from datetime import datetime, timedelta
from collections import Counter
import logging

logger = logging.getLogger(__name__)

class Analytics:
    def __init__(self, db):
        self.db = db
    
    def get_query_trends(self, days=7):
        """Get query trends over the last N days"""
        interactions = self.db.get_all_interactions()
        
        date_counts = {}
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        for interaction in interactions:
            timestamp = datetime.fromisoformat(interaction[4])
            if start_date <= timestamp <= end_date:
                date_key = timestamp.strftime('%Y-%m-%d')
                date_counts[date_key] = date_counts.get(date_key, 0) + 1
        
        dates = [(start_date + timedelta(days=i)).strftime('%Y-%m-%d') 
                 for i in range(days + 1)]
        counts = [date_counts.get(date, 0) for date in dates]
        
        return {'dates': dates, 'counts': counts}
    
    def get_department_distribution(self):
        """Get distribution of queries by department"""
        interactions = self.db.get_all_interactions()
        departments = [inter[3] for inter in interactions]
        
        dept_counts = Counter(departments)
        return dict(dept_counts)
    
    def get_sentiment_distribution(self):
        """Get distribution of sentiment scores"""
        interactions = self.db.get_all_interactions()
        sentiments = [inter[5] for inter in interactions if inter[5]]
        
        sentiment_categories = {
            'Very Negative': 0,
            'Negative': 0,
            'Neutral': 0,
            'Positive': 0,
            'Very Positive': 0
        }
        
        for sent in sentiments:
            if sent <= -0.5:
                sentiment_categories['Very Negative'] += 1
            elif sent <= -0.2:
                sentiment_categories['Negative'] += 1
            elif sent <= 0.2:
                sentiment_categories['Neutral'] += 1
            elif sent <= 0.5:
                sentiment_categories['Positive'] += 1
            else:
                sentiment_categories['Very Positive'] += 1
        
        return sentiment_categories
    
    def get_common_topics(self, limit=10):
        """Extract common topics from user queries"""
        interactions = self.db.get_all_interactions()
        
        keywords = {
            'password': ['password', 'reset', 'login', 'access'],
            'leave': ['leave', 'vacation', 'time off', 'holiday'],
            'expense': ['expense', 'claim', 'reimbursement', 'receipt'],
            'payroll': ['salary', 'payroll', 'payment', 'compensation'],
            'it_support': ['computer', 'laptop', 'software', 'hardware'],
            'email': ['email', 'outlook', 'inbox', 'mail'],
            'benefits': ['benefits', 'insurance', 'health', 'medical'],
            'training': ['training', 'course', 'learning', 'workshop'],
            'policy': ['policy', 'rule', 'regulation', 'guideline'],
            'remote_work': ['remote', 'work from home', 'wfh', 'hybrid']
        }
        
        topic_counts = {topic: 0 for topic in keywords.keys()}
        
        for interaction in interactions:
            user_msg = interaction[1].lower()
            for topic, words in keywords.items():
                if any(word in user_msg for word in words):
                    topic_counts[topic] += 1
        
        sorted_topics = sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)
        return dict(sorted_topics[:limit])
    
    def get_response_satisfaction(self):
        """Calculate satisfaction metrics based on sentiment"""
        interactions = self.db.get_all_interactions()
        sentiments = [inter[5] for inter in interactions if inter[5]]
        
        if not sentiments:
            return {'avg_sentiment': 0, 'satisfaction_rate': 0}
        
        avg_sentiment = sum(sentiments) / len(sentiments)
        positive_count = sum(1 for s in sentiments if s > 0)
        satisfaction_rate = (positive_count / len(sentiments)) * 100
        
        return {
            'avg_sentiment': round(avg_sentiment, 2),
            'satisfaction_rate': round(satisfaction_rate, 2),
            'total_interactions': len(sentiments)
        }
    
    def get_peak_hours(self):
        """Get peak usage hours"""
        interactions = self.db.get_all_interactions()
        
        hour_counts = {i: 0 for i in range(24)}
        
        for interaction in interactions:
            timestamp = datetime.fromisoformat(interaction[4])
            hour = timestamp.hour
            hour_counts[hour] += 1
        
        return hour_counts
    
    def get_avg_response_length(self):
        """Get average response length"""
        interactions = self.db.get_all_interactions()
        
        response_lengths = [len(inter[2].split()) for inter in interactions]
        
        if not response_lengths:
            return 0
        
        return round(sum(response_lengths) / len(response_lengths), 2)
    
    def export_to_csv(self, filename='analytics_report.csv'):
        """Export analytics data to CSV"""
        interactions = self.db.get_all_interactions()
        
        df = pd.DataFrame(interactions, columns=[
            'ID', 'User Message', 'Bot Response', 'Department', 
            'Timestamp', 'Sentiment'
        ])
        
        df.to_csv(filename, index=False)
        logger.info(f"Analytics exported to {filename}")
        return filename