from langchain.vectorstores import Chroma
from langchain.schema import Document
from typing import List, Optional
from config.settings import VECTOR_STORE_DIR
from models.embeddings import get_embedding_model
import logging
import chromadb
from chromadb.config import Settings
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VectorStoreManager:
    """Manage vector store operations"""
    
    def __init__(self, department: str = "General"):
        self.department = department
        self.collection_name = f"gov_helpdesk_{department.lower()}"
        self.embeddings = get_embedding_model()
        self.vector_store = None
        
        # ChromaDB client with proper settings
        self.persist_directory = str(VECTOR_STORE_DIR / self.collection_name)
        self.client_settings = Settings(
            anonymized_telemetry=False,
            allow_reset=True
        )
    
    def create_vector_store(self, documents: List[Document]):
        """Create or update vector store with documents"""
        try:
            logger.info(f"Creating vector store for {self.department}...")
            
            if not documents:
                logger.warning(f"No documents provided for {self.department}")
                return
            
            # Create ChromaDB client
            client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=self.client_settings
            )
            
            # Check if collection exists and delete it
            try:
                client.delete_collection(name=self.collection_name)
                logger.info(f"Deleted existing collection: {self.collection_name}")
            except:
                pass
            
            # Create new vector store
            self.vector_store = Chroma.from_documents(
                documents=documents,
                embedding=self.embeddings,
                persist_directory=self.persist_directory,
                collection_name=self.collection_name,
                client_settings=self.client_settings
            )
            
            logger.info(f"✅ Vector store created: {self.persist_directory}")
            logger.info(f"   Documents: {len(documents)}")
            
        except Exception as e:
            logger.error(f"Error creating vector store: {e}")
            raise
    
    def load_vector_store(self):
        """Load existing vector store"""
        try:
            self.vector_store = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings,
                collection_name=self.collection_name,
                client_settings=self.client_settings
            )
            
            logger.info(f"✅ Vector store loaded: {self.collection_name}")
            
        except Exception as e:
            logger.error(f"Error loading vector store: {e}")
            logger.info("Try running setup_script.py again")
            raise
    
    def similarity_search(self, query: str, k: int = 5) -> List[Document]:
        """Search for similar documents"""
        if self.vector_store is None:
            self.load_vector_store()
        
        try:
            results = self.vector_store.similarity_search(query, k=k)
            return results
        except Exception as e:
            logger.error(f"Error in similarity search: {e}")
            return []
    
    def get_retriever(self, k: int = 5):
        """Get retriever for RAG chain"""
        if self.vector_store is None:
            self.load_vector_store()
        
        return self.vector_store.as_retriever(search_kwargs={"k": k})