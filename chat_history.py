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