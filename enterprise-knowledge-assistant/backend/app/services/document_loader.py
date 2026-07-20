"""
Document loading service
Loads .txt and .pdf files from a directory and returns structured Document objects.
"""
import os
from typing import List
from app.models.schemas import Document
from langchain_community.document_loaders import PyPDFLoader


SUPPORTED_EXTENSIONS = {".txt", ".pdf"}


class DocumentLoader:
    """Load text and PDF documents from a directory"""

    def __init__(self, directory: str):
        """
        Initialize the document loader.

        Args:
            directory: Path to the folder containing documents
        """
        self.directory = directory

    def _load_txt_file(self, file_path: str) -> Document:
        """
        Load a single .txt file and return a Document object.

        Args:
            file_path: Full path to the .txt file

        Returns:
            Document object with filename, content, and source path
        """
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        filename = os.path.basename(file_path)

        return Document(
            filename=filename,
            content=content,
            source_path=file_path
        )

    def _load_pdf_file(self, file_path: str) -> Document:
        """
        Load a single .pdf file and return a Document object.

        Args:
            file_path: Full path to the .pdf file

        Returns:
            Document object with filename, combined page content, and source path
        """
        loader = PyPDFLoader(file_path)
        pages = loader.load()

        num_pages = len(pages)
        print(f"  PDF has {num_pages} page(s)")

        content = "\n\n".join(page.page_content for page in pages)
        filename = os.path.basename(file_path)

        return Document(
            filename=filename,
            content=content,
            source_path=file_path
        )

    def load_single_file(self, file_path: str) -> Document:
        """
        Load a single file based on its extension.

        Args:
            file_path: Full path to the file

        Returns:
            Document object with filename, content, and source path

        Raises:
            ValueError: If file extension is not supported
            FileNotFoundError: If file does not exist
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        _, ext = os.path.splitext(file_path)
        ext = ext.lower()

        if ext not in SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported file extension: {ext}. Supported: {SUPPORTED_EXTENSIONS}")

        if ext == ".txt":
            return self._load_txt_file(file_path)
        elif ext == ".pdf":
            return self._load_pdf_file(file_path)

    def load_all_documents(self) -> List[Document]:
        """
        Load all supported files (.txt, .pdf) from the directory.

        Returns:
            List of Document objects
        """
        documents = []

        if not os.path.exists(self.directory):
            print(f"Directory not found: {self.directory}")
            return documents

        for filename in os.listdir(self.directory):
            _, ext = os.path.splitext(filename)
            ext = ext.lower()

            if ext in SUPPORTED_EXTENSIONS:
                file_path = os.path.join(self.directory, filename)

                try:
                    print(f"Loading: {filename}")
                    doc = self.load_single_file(file_path)
                    documents.append(doc)
                    print(f"  Successfully loaded: {filename}")
                except Exception as e:
                    print(f"  Error loading {filename}: {e}")

        return documents
