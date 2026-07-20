"""
Ingestion service
Orchestrates the document ingestion pipeline: loading, chunking, embedding, and storing.
All documents are loaded exclusively from the uploads folder.
"""
import os
import uuid
from typing import List, Tuple

from app.models.schemas import Document
from app.services.document_loader import DocumentLoader
from app.services.chunking_service import ChunkingService
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore


# Default uploads directory (relative to backend folder)
UPLOADS_DIR = "./uploads"


class IngestionService:
    """Orchestrates the complete document ingestion pipeline"""

    def __init__(
        self,
        uploads_directory: str = UPLOADS_DIR,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        persist_directory: str = "./chroma_db",
        collection_name: str = "knowledge_base"
    ):
        """
        Initialize the ingestion service with all required components.

        Args:
            uploads_directory: Directory containing uploaded documents
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
            persist_directory: ChromaDB persistence directory
            collection_name: Name of the vector store collection
        """
        self.uploads_directory = uploads_directory
        self.chunking_service = ChunkingService(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore(
            persist_directory=persist_directory,
            collection_name=collection_name
        )

    def ingest_document(self, document: Document) -> Tuple[int, int]:
        """
        Ingest a single document through the full pipeline.

        Args:
            document: Document object to ingest

        Returns:
            Tuple of (chunks_created, embeddings_stored)
        """
        # Step 1: Chunk the document
        print(f"Chunking document: {document.filename}")
        chunks = self.chunking_service.chunk_document(document)
        chunks_created = len(chunks)
        print(f"  Created {chunks_created} chunks")

        if chunks_created == 0:
            return 0, 0

        # Step 2: Generate embeddings
        print(f"Generating embeddings...")
        texts = [chunk.text for chunk in chunks]
        embeddings = self.embedding_service.embed_texts(texts)
        print(f"  Generated {len(embeddings)} embeddings")

        # Step 3: Prepare metadata and IDs
        metadatas = [
            {
                "source": chunk.source_document,
                "chunk_index": chunk.chunk_index
            }
            for chunk in chunks
        ]

        # Generate unique IDs using document filename and chunk index
        ids = [
            f"{document.filename}_{chunk.chunk_index}_{uuid.uuid4().hex[:8]}"
            for chunk in chunks
        ]

        # Step 4: Store in vector database
        print(f"Storing in ChromaDB...")
        embeddings_stored = self.vector_store.add_documents(
            texts=texts,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
        print(f"  Stored {embeddings_stored} embeddings")

        return chunks_created, embeddings_stored

    def ingest_file(self, file_path: str) -> Tuple[int, int]:
        """
        Ingest a file from a given path.

        Args:
            file_path: Path to the file to ingest

        Returns:
            Tuple of (chunks_created, embeddings_stored)

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file type is not supported
        """
        # Use DocumentLoader to load the file
        loader = DocumentLoader(directory=os.path.dirname(file_path))
        document = loader.load_single_file(file_path)

        return self.ingest_document(document)

    def ingest_all_from_uploads(self, clear_existing: bool = True) -> Tuple[int, int, int]:
        """
        Ingest all documents from the uploads directory.

        Args:
            clear_existing: Whether to clear existing vectors before ingestion

        Returns:
            Tuple of (documents_processed, total_chunks, total_embeddings)
        """
        print("=" * 60)
        print("Ingesting all documents from uploads folder")
        print("=" * 60)
        print(f"Source: {os.path.abspath(self.uploads_directory)}")

        # Ensure uploads directory exists
        os.makedirs(self.uploads_directory, exist_ok=True)

        # Load all documents from uploads folder
        loader = DocumentLoader(directory=self.uploads_directory)
        documents = loader.load_all_documents()

        if len(documents) == 0:
            print("\nNo documents found in uploads folder.")
            print("Upload PDF or TXT files to get started.")
            return 0, 0, 0

        print(f"\nFound {len(documents)} document(s) to process:")
        for doc in documents:
            print(f"  - {doc.filename}")

        # Clear existing data if requested
        if clear_existing:
            print("\nClearing existing vectors...")
            self.vector_store.clear_collection()

        # Process each document
        total_chunks = 0
        total_embeddings = 0

        print("\n" + "-" * 60)
        print("Processing documents...")
        print("-" * 60)

        for doc in documents:
            print(f"\nIndexing: {doc.filename}")
            chunks, embeddings = self.ingest_document(doc)
            total_chunks += chunks
            total_embeddings += embeddings

        # Summary
        print("\n" + "=" * 60)
        print("Ingestion Complete!")
        print("=" * 60)
        print(f"Documents processed:  {len(documents)}")
        print(f"Total chunks created: {total_chunks}")
        print(f"Total embeddings:     {total_embeddings}")
        print(f"Collection size:      {self.vector_store.get_collection_count()}")

        return len(documents), total_chunks, total_embeddings

    def get_collection_count(self) -> int:
        """Get the total number of documents in the vector store."""
        return self.vector_store.get_collection_count()

    def clear_collection(self) -> None:
        """Clear all vectors from the collection."""
        self.vector_store.clear_collection()


# Module-level singleton for shared use
_ingestion_service = None


def get_ingestion_service() -> IngestionService:
    """
    Get or create the singleton ingestion service instance.

    Returns:
        IngestionService instance
    """
    global _ingestion_service
    if _ingestion_service is None:
        _ingestion_service = IngestionService()
    return _ingestion_service
