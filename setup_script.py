"""
Setup script to prepare the project environment
Run this to process PDFs and create vector stores
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from utils.document_processor import DocumentProcessor
from utils.vector_store import VectorStoreManager
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def setup_vector_stores():
    """Process documents and create vector stores"""
    
    print("\n" + "="*70)
    print("🏛️  GOVASSIST AI - DOCUMENT PROCESSING & VECTOR STORE SETUP")
    print("="*70)
    
    processor = DocumentProcessor()
    
    # Step 1: Verify folder structure
    print("\n📋 Step 1: Verifying folder structure...")
    processor.verify_folders()
    
    # Step 2: Process all discovered folders
    print("\n📄 Step 2: Extracting text from all PDFs...")
    all_chunks = processor.process_all_departments()
    
    if not any(all_chunks.values()):
        print("\n❌ ERROR: No documents were successfully processed!")
        print("Please check:")
        print("  1. PDFs are placed in data/raw/[FOLDER_NAME]/ directories")
        print("  2. PDFs are not password-protected or corrupted")
        print("  3. PDFs contain extractable text (not just images)")
        return False
    
    # Step 3: Create vector stores
    print("\n🗄️  Step 3: Creating vector stores...")
    success_count = 0
    
    for dept_key, chunks in all_chunks.items():
        if not chunks:
            print(f"⚠️  Skipping {dept_key} - no chunks created")
            continue
        
        try:
            print(f"\n🔧 Creating vector store for {dept_key}...")
            print(f"   Processing {len(chunks)} chunks...")
            
            vector_manager = VectorStoreManager(dept_key)
            vector_manager.create_vector_store(chunks)
            
            print(f"✅ {dept_key} vector store created successfully!")
            success_count += 1
        
        except Exception as e:
            print(f"❌ Error creating vector store for {dept_key}: {e}")
            import traceback
            traceback.print_exc()
    
    return success_count > 0

def main():
    """Main setup function"""
    
    print("\n" + "="*70)
    print("🏛️  GOVASSIST AI - AUTOMATED SETUP")
    print("="*70)
    
    print("\n📂 This script will:")
    print("   1. Auto-discover all folders in data/raw/")
    print("   2. Extract text from all PDFs")
    print("   3. Create vector stores for AI search")
    print("\n⚠️  Make sure your PDFs are placed in:")
    print("   data/raw/HR/")
    print("   data/raw/IT/")
    print("   data/raw/IT Resources/")  # Your new folder
    print("   data/raw/Pay Slip/")      # Your new folder
    print("   data/raw/Leave/")         # Your new folder
    print("   data/raw/General/")
    print("   ... (any other folders)")
    
    input("\n⏸️  Press ENTER to start processing...")
    
    success = setup_vector_stores()
    
    if success:
        print("\n" + "="*70)
        print("✅ SETUP COMPLETE!")
        print("="*70)
        print("\n📝 Next steps:")
        print("1. Your PDFs have been processed and indexed")
        print("2. Vector stores are ready for all departments")
        print("3. Start the application: streamlit run app.py")
        print("\n💡 Tips:")
        print("   - Select department from dropdown in the app")
        print("   - Ask questions about policies, procedures, etc.")
        print("   - The AI will search through your PDF documents")
        print("\n🎯 Available departments:")
        
        from config.settings import DEPARTMENTS
        for key, name in DEPARTMENTS.items():
            print(f"   • {name}")
        
        print("\n🚀 Good luck with your hackathon!\n")
    else:
        print("\n" + "="*70)
        print("❌ SETUP FAILED")
        print("="*70)
        print("\nPlease check the errors above and try again.")
        print("\nCommon issues:")
        print("1. No PDFs found in data/raw/ folders")
        print("2. PDFs are password-protected")
        print("3. PDFs contain only scanned images (need OCR)")
        print("4. Missing dependencies (run: pip install -r requirements.txt)")
        print("\n")

if __name__ == "__main__":
    main()