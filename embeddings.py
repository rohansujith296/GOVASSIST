from langchain.embeddings import HuggingFaceEmbeddings
from config.settings import EMBEDDING_MODEL
import logging

logger = logging.getLogger(__name__)

class EmbeddingHandler:
    """Handle document embeddings"""
    
    def __init__(self):
        self.embeddings = None
        self.load_embeddings()
    
    def load_embeddings(self):
        """Load embedding model"""
        try:
            logger.info(f"Loading embedding model: {EMBEDDING_MODEL}")
            
            self.embeddings = HuggingFaceEmbeddings(
                model_name=EMBEDDING_MODEL,
                model_kwargs={'device': 'cpu'},  # Use CPU for embeddings
                encode_kwargs={'normalize_embeddings': True}
            )
            
            logger.info("Embedding model loaded successfully!")
            
        except Exception as e:
            logger.error(f"Error loading embeddings: {e}")
            raise
    
    def get_embeddings(self):
        """Return embeddings instance"""
        return self.embeddings

# Singleton instance
_embedding_handler = None

def get_embedding_model():
    """Get or create embedding handler"""
    global _embedding_handler
    if _embedding_handler is None:
        _embedding_handler = EmbeddingHandler()
    return _embedding_handler.get_embeddings()