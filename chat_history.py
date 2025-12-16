import sqlite3
from datetime import datetime
from config.settings import DB_PATH
import logging

logger = logging.getLogger(__name__)

class ChatHistory:
    """Manage chat history in SQLite database"""
    
    def __init__(self):
        self.db_path = DB_PATH
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        try:
            DB_PATH.parent.mkdir(parents=True, exist_ok=True)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create interactions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS interactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    user_message TEXT NOT NULL,
                    bot_response TEXT NOT NULL,
                    department TEXT,
                    sentiment TEXT,
                    session_id TEXT
                )
            ''')
            
            # Create feedback table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    interaction_id INTEGER,
                    timestamp TEXT NOT NULL,
                    rating INTEGER,
                    comment TEXT,
                    FOREIGN KEY (interaction_id) REFERENCES interactions(id)
                )
            ''')
            
            conn.commit()
            conn.close()
            
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
    
    def save_interaction(
        self,
        user_message: str,
        bot_response: str,
        department: str = "General",
        sentiment: str = "neutral",
        session_id: str = None
    ):
        """Save chat interaction"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO interactions 
                (timestamp, user_message, bot_response, department, sentiment, session_id)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                datetime.now().isoformat(),
                user_message,
                bot_response,
                department,
                sentiment,
                session_id
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Error saving interaction: {e}")
    
    def save_feedback(self, interaction_id: int, rating: int, comment: str = ""):
        """Save user feedback"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO feedback (interaction_id, timestamp, rating, comment)
                VALUES (?, ?, ?, ?)
            ''', (
                interaction_id,
                datetime.now().isoformat(),
                rating,
                comment
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Error saving feedback: {e}")
    
    def get_recent_interactions(self, limit: int = 10):
        """Get recent interactions"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT timestamp, department, user_message, bot_response, sentiment
                FROM interactions
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))

            results = cursor.fetchall()
            conn.close()

            return results

        except Exception as e:
            logger.error(f"Error retrieving interactions: {e}")
            return []

    def get_feedback_statistics(self):
        """Get feedback statistics including average rating and count"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Get average rating and total feedback count
            cursor.execute('''
                SELECT
                    COUNT(*) as total_feedback,
                    AVG(rating) as avg_rating,
                    MIN(rating) as min_rating,
                    MAX(rating) as max_rating
                FROM feedback
            ''')

            result = cursor.fetchone()

            # Get rating distribution
            cursor.execute('''
                SELECT rating, COUNT(*) as count
                FROM feedback
                GROUP BY rating
                ORDER BY rating
            ''')

            distribution = cursor.fetchall()
            conn.close()

            return {
                'total_feedback': result[0] if result[0] else 0,
                'avg_rating': round(result[1], 2) if result[1] else 0.0,
                'min_rating': result[2] if result[2] else 0,
                'max_rating': result[3] if result[3] else 0,
                'distribution': {rating: count for rating, count in distribution}
            }

        except Exception as e:
            logger.error(f"Error retrieving feedback statistics: {e}")
            return {
                'total_feedback': 0,
                'avg_rating': 0.0,
                'min_rating': 0,
                'max_rating': 0,
                'distribution': {}
            }

    def get_recent_feedback(self, limit: int = 10):
        """Get recent feedback with associated interactions"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT
                    f.timestamp,
                    f.rating,
                    f.comment,
                    i.department,
                    i.user_message
                FROM feedback f
                LEFT JOIN interactions i ON f.interaction_id = i.id
                ORDER BY f.timestamp DESC
                LIMIT ?
            ''', (limit,))

            results = cursor.fetchall()
            conn.close()

            return results

        except Exception as e:
            logger.error(f"Error retrieving recent feedback: {e}")
            return []