# rag_core.py
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_community.llms import LlamaCpp
import os

# --- Configuration ---
VECTOR_DB_PATH = "./faiss_index"
POLICY_DOC_PATH = "./data/policies.pdf"
# Hugging Face Model: Mistral 7B (highly efficient and optimized for M2 GGUF)
# ➡️ IMPORTANT: You must download the GGUF file for Mistral 7B Instruct v0.2
MODEL_NAME = "Mistral-7B-Instruct-v0.2" 
MODEL_FILE = "mistral-7b-instruct-v0.2.Q4_K_M.gguf" 

def load_and_process_policies():
    """Loads PDF policies, splits them, and creates/loads a FAISS vector store."""
    embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

    if os.path.exists(VECTOR_DB_PATH):
        print("-> Loading existing FAISS index.")
        vectorstore = FAISS.load_local(VECTOR_DB_PATH, embeddings, allow_dangerous_deserialization=True)
        return vectorstore
        
    if not os.path.exists(POLICY_DOC_PATH):
        print(f"Error: Policy document not found at {POLICY_DOC_PATH}.")
        return None

    # 1. Load Documents
    loader = PyPDFLoader(POLICY_DOC_PATH)
    documents = loader.load()

    # 2. Split Documents into Chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len
    )
    chunks = text_splitter.split_documents(documents)

    # 3. Create FAISS Vector Store [1]
    print(f"-> Creating new FAISS index from {len(chunks)} chunks.")
    vectorstore = FAISS.from_documents(chunks, embeddings)
    vectorstore.save_local(VECTOR_DB_PATH) # Persist the index
    
    return vectorstore

def create_rag_chain(vectorstore):
    """Initializes the LLM and creates the traceable RAG chain."""

    # 1. Load the Local LLM (Optimized for M2 via LlamaCpp)
    # The 'n_gpu_layers' is typically set for macOS Metal support if enabled during installation.
    try:
        llm = LlamaCpp(
            model_path=MODEL_FILE,
            n_gpu_layers=1, # Set based on your M2 GPU memory availability (usually 1 is safe)
            n_batch=512,
            n_ctx=4096,
            verbose=False,
            temperature=0.1 
        )
    except Exception as e:
        print(f"Warning: Could not load local LLM ({MODEL_FILE}). Ensure GGUF is downloaded and llama-cpp-python is installed correctly. Error: {e}")
        # Fallback for hackathon continuity
        from langchain_core.language_models import BaseChatModel
        class PlaceholderLLM(BaseChatModel):
            def invoke(self, input, **kwargs): return (
                "POLICY NOT FOUND: Placeholder response. Please check local LLM setup. "
                "The actual answer must be authoritative and cited, like this: "
                "The travel policy for airfare states the use of economy class is mandatory."
            )
        llm = PlaceholderLLM()

    # 2. Custom Prompt Template for Traceability (The Winning Feature)
    template = """
    You are the GovAssist Policy Oracle, a secure, Federal Compliance Advisor.
    Your task is to answer the user's question using ONLY the provided policy context.
    If the context does not contain the exact answer, state that the information requires manual review.

    CRITICAL CONSTRAINT: You MUST cite the source document, chapter, or section for every piece of information you provide.
    Append the citation in brackets at the end of the relevant sentence.
    
    Context: {context}
    
    Question: {question}
    
    Answer (must be clear, authoritative, and cited):
    """
    prompt = ChatPromptTemplate.from_template(template)

    # 3. RAG Chain Setup
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    rag_chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return rag_chain

# Global function to initialize the app's RAG system
def initialize_rag_system():
    vectorstore = load_and_process_policies()
    if vectorstore:
        return create_rag_chain(vectorstore)
    return None