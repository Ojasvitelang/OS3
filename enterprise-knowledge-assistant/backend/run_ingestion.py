"""
Document Ingestion Pipeline
Loads all documents from the uploads folder, chunks them, generates embeddings,
and stores in ChromaDB.

Usage:
    cd backend
    python run_ingestion.py

Requirements:
    - Ollama must be running locally
    - nomic-embed-text model must be pulled: ollama pull nomic-embed-text
    - Documents must be placed in the uploads/ folder
"""
import os
import sys

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.ingestion_service import IngestionService


def main():
    """Run the complete document ingestion pipeline from uploads folder"""

    # Configuration
    backend_dir = os.path.dirname(os.path.abspath(__file__))
    uploads_path = os.path.join(backend_dir, "uploads")
    chroma_db_path = os.path.join(backend_dir, "chroma_db")

    # Ensure uploads directory exists
    os.makedirs(uploads_path, exist_ok=True)

    # Initialize ingestion service
    ingestion_service = IngestionService(
        uploads_directory=uploads_path,
        chunk_size=500,
        chunk_overlap=50,
        persist_directory=chroma_db_path,
        collection_name="knowledge_base"
    )

    # Run ingestion for all documents in uploads folder
    docs_processed, total_chunks, total_embeddings = ingestion_service.ingest_all_from_uploads(
        clear_existing=True
    )

    if docs_processed > 0:
        print("\n" + "=" * 60)
        print("Vector database ready for queries!")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("No documents to process.")
        print("Add PDF or TXT files to the uploads/ folder and run again.")
        print("=" * 60)


if __name__ == "__main__":
    main()
