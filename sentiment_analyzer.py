from textblob import TextBlob
from typing import Dict
from config.prompts import SENTIMENT_RESPONSES

class SentimentAnalyzer:
    """Analyze user message sentiment"""
    
    def analyze(self, text: str) -> Dict:
        """Analyze sentiment and detect emotion"""
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        
        # Detect urgency indicators
        urgent_words = ['urgent', 'asap', 'emergency', 'critical', 'immediately', 'help']
        is_urgent = any(word in text.lower() for word in urgent_words)
        
        # Detect frustration
        frustrated_words = ['frustrated', 'annoyed', 'angry', 'ridiculous', 'terrible']
        is_frustrated = any(word in text.lower() for word in frustrated_words)
        
        # Detect confusion
        confused_words = ['confused', 'don\'t understand', 'unclear', 'complicated']
        is_confused = any(word in text.lower() for word in confused_words)
        
        # Determine primary sentiment
        if is_urgent:
            sentiment = "urgent"
        elif is_frustrated or polarity < -0.3:
            sentiment = "frustrated"
        elif is_confused:
            sentiment = "confused"
        elif polarity > 0.3:
            sentiment = "satisfied"
        else:
            sentiment = "neutral"
        
        return {
            "sentiment": sentiment,
            "polarity": polarity,
            "response_prefix": SENTIMENT_RESPONSES.get(sentiment, "")
        }