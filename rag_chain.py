from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from models.llm_handler import get_llm
from utils.vector_store import VectorStoreManager
from config.prompts import RAG_PROMPT_TEMPLATE, SYSTEM_PROMPT, DEPARTMENT_PROMPTS
from config.settings import TOP_K_RETRIEVAL
import logging
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
logger = logging.getLogger(__name__)

class RAGChain:
    """RAG chain for question answering"""
    
    def __init__(self, department: str = "General"):
        self.department = department
        self.llm = get_llm()
        self.vector_store_manager = VectorStoreManager(department)
        self.qa_chain = None
        self._build_chain()
    
    def _build_chain(self):
        """Build the RAG QA chain"""
        try:
            # Get retriever
            retriever = self.vector_store_manager.get_retriever(k=TOP_K_RETRIEVAL)
            
            # Create prompt template
            dept_context = DEPARTMENT_PROMPTS.get(self.department, "")
            full_system_prompt = f"{SYSTEM_PROMPT}\n\n{dept_context}"
            
            prompt = PromptTemplate(
                template=f"{full_system_prompt}\n\n{RAG_PROMPT_TEMPLATE}",
                input_variables=["context", "question"]
            )
            
            # Build QA chain
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=retriever,
                return_source_documents=True,
                chain_type_kwargs={"prompt": prompt}
            )
            
            logger.info(f"RAG chain built for {self.department}")
            
        except Exception as e:
            logger.error(f"Error building RAG chain: {e}")
            raise
    
    def query(self, question: str) -> dict:
        """Query the RAG chain"""
        try:
            result = self.qa_chain({"query": question})
            
            return {
                "answer": result["result"],
                "sources": [
                    {
                        "content": doc.page_content[:200] + "...",
                        "source": doc.metadata.get("source", "Unknown"),
                        "department": doc.metadata.get("department", "Unknown")
                    }
                    for doc in result.get("source_documents", [])
                ]
            }
            
        except Exception as e:
            logger.error(f"Error querying RAG chain: {e}")
            return {
                "answer": "I apologize, but I encountered an error processing your question. Please try again or contact support.",
                "sources": []
            }