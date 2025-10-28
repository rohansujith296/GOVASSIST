import sys
from pathlib import Path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import pdfplumber
import PyPDF2
from typing import List, Dict
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from config.settings import CHUNK_SIZE, CHUNK_OVERLAP, RAW_DATA_DIR
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Process and chunk documents for RAG"""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        """Extract text from PDF file using multiple methods"""
        text = ""
        
        # Convert string path to Path object if needed
        if isinstance(pdf_path, str):
            pdf_path = Path(pdf_path)
        
        logger.info(f"📄 Extracting from: {pdf_path.name}")
        
        # Try pdfplumber first (better for structured PDFs)
        try:
            with pdfplumber.open(pdf_path) as pdf:
                total_pages = len(pdf.pages)
                logger.info(f"   Found {total_pages} pages")
                
                for i, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
                    
                    if i % 10 == 0:  # Progress indicator every 10 pages
                        logger.info(f"   Processed {i}/{total_pages} pages...")
            
            if text.strip():
                logger.info(f"✅ Extracted {len(text)} chars using pdfplumber")
                return text
        
        except Exception as e:
            logger.warning(f"⚠️  pdfplumber failed: {e}")
        
        # Fallback to PyPDF2
        try:
            logger.info(f"   Trying PyPDF2 method...")
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                total_pages = len(pdf_reader.pages)
                logger.info(f"   Found {total_pages} pages")
                
                for i, page in enumerate(pdf_reader.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
                    
                    if i % 10 == 0:
                        logger.info(f"   Processed {i}/{total_pages} pages...")
            
            if text.strip():
                logger.info(f"✅ Extracted {len(text)} chars using PyPDF2")
                return text
        
        except Exception as e:
            logger.error(f"❌ PyPDF2 also failed: {e}")
        
        logger.error(f"❌ Failed to extract any text from {pdf_path.name}")
        return text
    
    def get_folder_name_mapping(self, folder_name: str) -> str:
        """Map actual folder names to department keys"""
        # Handle folder names with spaces or special chars
        folder_map = {
            "hr": "HR",
            "it": "IT",
            "it resources": "IT_Resources",
            "it_resources": "IT_Resources",
            "finance": "Finance",
            "legal": "Legal",
            "general": "General",
            "pay slip": "Pay_Slip",
            "pay_slip": "Pay_Slip",
            "payslip": "Pay_Slip",
            "leave": "Leave"
        }
        
        folder_lower = folder_name.lower().replace(" ", "_")
        return folder_map.get(folder_lower, folder_name)
    
    def discover_folders(self) -> List[str]:
        """Auto-discover all folders in data/raw/"""
        if not RAW_DATA_DIR.exists():
            logger.error(f"❌ Directory not found: {RAW_DATA_DIR}")
            return []
        
        folders = []
        for item in RAW_DATA_DIR.iterdir():
            if item.is_dir():
                # Map folder name to department key
                dept_key = self.get_folder_name_mapping(item.name)
                folders.append(dept_key)
                logger.info(f"📁 Discovered folder: {item.name} → {dept_key}")
        
        return folders
    
    def process_directory(self, department: str) -> List[Document]:
        """Process all PDFs in a department directory"""
        
        # Find the actual folder name
        dept_dir = None
        for item in RAW_DATA_DIR.iterdir():
            if item.is_dir():
                mapped_name = self.get_folder_name_mapping(item.name)
                if mapped_name == department:
                    dept_dir = item
                    break
        
        if not dept_dir or not dept_dir.exists():
            logger.warning(f"⚠️  Directory not found for {department}")
            return []
        
        documents = []
        pdf_files = list(dept_dir.glob("**/*.pdf"))
        
        if not pdf_files:
            logger.warning(f"⚠️  No PDF files found in {dept_dir}")
            return []
        
        logger.info(f"📚 Found {len(pdf_files)} PDF(s) in {department}")
        
        for file_path in pdf_files:
            logger.info(f"\n{'='*70}")
            logger.info(f"Processing: {file_path.name}")
            logger.info(f"Size: {file_path.stat().st_size / 1024:.2f} KB")
            logger.info(f"{'='*70}")
            
            text = self.extract_text_from_pdf(file_path)
            
            if text and len(text.strip()) > 100:  # Ensure meaningful content
                # Create document with metadata
                doc = Document(
                    page_content=text,
                    metadata={
                        "source": file_path.name,
                        "department": department,
                        "file_path": str(file_path),
                        "file_size_kb": file_path.stat().st_size / 1024,
                        "folder": dept_dir.name
                    }
                )
                documents.append(doc)
                logger.info(f"✅ Successfully processed: {file_path.name}")
                logger.info(f"   Text length: {len(text)} characters")
            else:
                logger.warning(f"⚠️  Insufficient text extracted from: {file_path.name}")
                logger.warning(f"   Only got {len(text)} characters")
        
        return documents
    
    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into chunks"""
        if not documents:
            logger.warning("⚠️  No documents to chunk")
            return []
        
        logger.info(f"\n🔪 Chunking {len(documents)} document(s)...")
        chunks = self.text_splitter.split_documents(documents)
        logger.info(f"✅ Created {len(chunks)} chunks")
        
        # Show chunk statistics
        if chunks:
            chunk_lengths = [len(chunk.page_content) for chunk in chunks]
            avg_length = sum(chunk_lengths) / len(chunk_lengths)
            logger.info(f"   Average chunk size: {avg_length:.0f} characters")
            logger.info(f"   Min chunk size: {min(chunk_lengths)} characters")
            logger.info(f"   Max chunk size: {max(chunk_lengths)} characters")
        
        return chunks
    
    def process_all_departments(self) -> Dict[str, List[Document]]:
        """Process documents from ALL discovered folders"""
        
        all_chunks = {}
        
        logger.info("\n" + "="*70)
        logger.info("🔍 AUTO-DISCOVERING FOLDERS IN data/raw/")
        logger.info("="*70)
        
        # Discover all folders
        discovered_folders = self.discover_folders()
        
        if not discovered_folders:
            logger.error("❌ No folders found in data/raw/")
            return all_chunks
        
        logger.info(f"\n✅ Found {len(discovered_folders)} folder(s): {discovered_folders}\n")
        
        # Process each discovered folder
        for dept_key in discovered_folders:
            logger.info(f"\n{'='*70}")
            logger.info(f"🏢 PROCESSING DEPARTMENT: {dept_key}")
            logger.info(f"{'='*70}")
            
            # Process documents
            docs = self.process_directory(dept_key)
            
            if docs:
                # Chunk documents
                chunks = self.chunk_documents(docs)
                all_chunks[dept_key] = chunks
                
                logger.info(f"\n✅ {dept_key} SUMMARY:")
                logger.info(f"   Documents processed: {len(docs)}")
                logger.info(f"   Chunks created: {len(chunks)}")
            else:
                logger.warning(f"\n⚠️  {dept_key}: No documents were successfully processed")
                all_chunks[dept_key] = []
        
        # Final Summary
        logger.info("\n" + "="*70)
        logger.info("📊 PROCESSING COMPLETE - SUMMARY")
        logger.info("="*70)
        total_docs = sum(len(chunks) for chunks in all_chunks.values())
        
        for dept, chunks in all_chunks.items():
            status = "✅" if chunks else "⚠️"
            logger.info(f"{status} {dept}: {len(chunks)} chunks")
        
        logger.info(f"\n📈 Total chunks across all departments: {total_docs}")
        logger.info("="*70 + "\n")
        
        return all_chunks
    
    def verify_folders(self):
        """Verify and list all folders and their PDFs"""
        logger.info("\n🔍 VERIFYING FOLDER STRUCTURE...")
        logger.info("="*70)
        
        if not RAW_DATA_DIR.exists():
            logger.error(f"❌ Directory not found: {RAW_DATA_DIR}")
            return
        
        folders_found = False
        
        for item in RAW_DATA_DIR.iterdir():
            if item.is_dir():
                folders_found = True
                pdf_files = list(item.glob("**/*.pdf"))
                dept_key = self.get_folder_name_mapping(item.name)
                
                logger.info(f"\n📁 Folder: {item.name}")
                logger.info(f"   Mapped to: {dept_key}")
                logger.info(f"   PDFs found: {len(pdf_files)}")
                
                if pdf_files:
                    for pdf in pdf_files:
                        size_kb = pdf.stat().st_size / 1024
                        logger.info(f"   ✅ {pdf.name} ({size_kb:.2f} KB)")
                else:
                    logger.warning(f"   ⚠️  No PDFs found in this folder")
        
        if not folders_found:
            logger.error("❌ No folders found in data/raw/")
        
        logger.info("\n" + "="*70 + "\n")


# Test function
def test_extraction():
    """Test function to verify PDF extraction works"""
    processor = DocumentProcessor()
    
    # Verify folder structure
    processor.verify_folders()


if __name__ == "__main__":
    # Run test when this file is executed directly
    test_extraction()