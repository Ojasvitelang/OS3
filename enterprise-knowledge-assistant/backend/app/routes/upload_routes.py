"""
Document upload routes
Handles file uploads and triggers the ingestion pipeline.
"""
import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.models.schemas import DocumentUploadResponse
from app.services.ingestion_service import get_ingestion_service


router = APIRouter(prefix="/upload", tags=["upload"])

# Supported file extensions
ALLOWED_EXTENSIONS = {".txt", ".pdf"}

# Upload directory (relative to backend folder)
UPLOAD_DIR = "./uploads"


def get_upload_dir() -> str:
    """Ensure upload directory exists and return its path."""
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    return UPLOAD_DIR


def validate_file_extension(filename: str) -> str:
    """
    Validate that the file has an allowed extension.

    Args:
        filename: Name of the uploaded file

    Returns:
        The file extension (lowercase)

    Raises:
        HTTPException: If extension is not allowed
    """
    _, ext = os.path.splitext(filename)
    ext = ext.lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type '{ext}' not supported. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    return ext


@router.post("", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a document (PDF or TXT) for processing.

    This endpoint:
    1. Validates the file type
    2. Saves the file to the uploads folder
    3. Chunks the document
    4. Generates embeddings
    5. Stores embeddings in ChromaDB

    Args:
        file: The uploaded file (PDF or TXT)

    Returns:
        DocumentUploadResponse with filename, chunks created, and embeddings stored

    Raises:
        HTTPException 400: Invalid file type
        HTTPException 500: Processing error
    """
    # Validate file extension
    ext = validate_file_extension(file.filename)

    # Get upload directory
    upload_dir = get_upload_dir()

    # Create full file path
    file_path = os.path.join(upload_dir, file.filename)

    try:
        # Save uploaded file
        print(f"Saving uploaded file: {file.filename}")
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        print(f"  Saved to: {file_path}")

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save file: {str(e)}"
        )

    try:
        # Get ingestion service and process the file
        ingestion_service = get_ingestion_service()
        chunks_created, embeddings_stored = ingestion_service.ingest_file(file_path)

        print(f"Successfully processed {file.filename}: {chunks_created} chunks, {embeddings_stored} embeddings")

        return DocumentUploadResponse(
            filename=file.filename,
            status="success",
            chunks_created=chunks_created,
            embeddings_stored=embeddings_stored
        )

    except FileNotFoundError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        # Clean up the saved file if processing fails
        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail=f"Failed to process document: {str(e)}"
        )


@router.get("/status")
async def upload_status():
    """
    Get the status of the upload service and vector store.

    Returns:
        Dictionary with service status and document count
    """
    try:
        ingestion_service = get_ingestion_service()
        doc_count = ingestion_service.get_collection_count()

        # List files in uploads directory
        upload_dir = get_upload_dir()
        files = []
        for filename in os.listdir(upload_dir):
            _, ext = os.path.splitext(filename)
            if ext.lower() in ALLOWED_EXTENSIONS:
                files.append(filename)

        return {
            "status": "ready",
            "documents_indexed": doc_count,
            "upload_directory": UPLOAD_DIR,
            "allowed_extensions": list(ALLOWED_EXTENSIONS),
            "files_in_uploads": files
        }

    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


@router.post("/reindex")
async def reindex_all_documents():
    """
    Re-ingest all documents from the uploads folder.

    This clears the existing vector store and reprocesses all documents
    in the uploads folder.

    Returns:
        Dictionary with ingestion results
    """
    try:
        ingestion_service = get_ingestion_service()
        docs_processed, total_chunks, total_embeddings = ingestion_service.ingest_all_from_uploads(
            clear_existing=True
        )

        return {
            "status": "success",
            "documents_processed": docs_processed,
            "chunks_created": total_chunks,
            "embeddings_stored": total_embeddings,
            "collection_size": ingestion_service.get_collection_count()
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to reindex documents: {str(e)}"
        )
