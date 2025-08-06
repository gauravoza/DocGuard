import os
import hashlib
from pathlib import Path
from typing import List, Dict, Any
import logging
from datetime import datetime

# Document processing libraries
import PyPDF2
from docx import Document
import chardet

logger = logging.getLogger(__name__)

class DocumentChunk:
    def __init__(self, content: str, metadata: Dict[str, Any]):
        self.content = content
        self.metadata = metadata
        self.id = self._generate_id()
    
    def _generate_id(self) -> str:
        """Generate unique ID for the chunk"""
        content_hash = hashlib.md5(self.content.encode()).hexdigest()
        source_hash = hashlib.md5(str(self.metadata.get('source', '')).encode()).hexdigest()
        return f"{source_hash}_{content_hash[:8]}"

class DocumentIngestor:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.processed_files = set()
    
    def process_directory(self, directory_path: str, supported_formats: List[str]) -> List[DocumentChunk]:
        """Process all supported documents in a directory"""
        chunks = []
        directory_path = Path(directory_path)
        
        if not directory_path.exists():
            logger.error(f"Directory not found: {directory_path}")
            return chunks
        
        for file_path in directory_path.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in supported_formats:
                try:
                    file_chunks = self.process_file(str(file_path))
                    chunks.extend(file_chunks)
                    logger.info(f"Processed {file_path}: {len(file_chunks)} chunks")
                except Exception as e:
                    logger.error(f"Failed to process {file_path}: {e}")
        
        return chunks
    
    def process_file(self, file_path: str) -> List[DocumentChunk]:
        """Process a single file"""
        file_path = Path(file_path)
        
        # Check if file was already processed
        file_hash = self._get_file_hash(file_path)
        if file_hash in self.processed_files:
            logger.info(f"Skipping already processed file: {file_path}")
            return []
        
        # Extract text based on file type
        if file_path.suffix.lower() == '.pdf':
            text = self._extract_pdf_text(file_path)
        elif file_path.suffix.lower() == '.docx':
            text = self._extract_docx_text(file_path)
        elif file_path.suffix.lower() in ['.txt', '.md']:
            text = self._extract_text_file(file_path)
        else:
            logger.warning(f"Unsupported file format: {file_path}")
            return []
        
        if not text.strip():
            logger.warning(f"No text extracted from: {file_path}")
            return []
        
        # Create chunks
        chunks = self._create_chunks(text, file_path)
        self.processed_files.add(file_hash)
        
        return chunks
    
    def _get_file_hash(self, file_path: Path) -> str:
        """Generate hash for file to detect duplicates"""
        with open(file_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    
    def _extract_pdf_text(self, file_path: Path) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            logger.error(f"Error extracting PDF text: {e}")
        return text
    
    def _extract_docx_text(self, file_path: Path) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {e}")
            return ""
    
    def _extract_text_file(self, file_path: Path) -> str:
        """Extract text from plain text file"""
        try:
            # Detect encoding
            with open(file_path, 'rb') as f:
                raw_data = f.read()
                encoding = chardet.detect(raw_data)['encoding']
            
            # Read with detected encoding
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error reading text file: {e}")
            return ""
    
    def _create_chunks(self, text: str, file_path: Path) -> List[DocumentChunk]:
        """Split text into chunks"""
        chunks = []
        words = text.split()
        
        for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = " ".join(chunk_words)
            
            metadata = {
                'source': str(file_path),
                'filename': file_path.name,
                'chunk_index': len(chunks),
                'chunk_size': len(chunk_words),
                'created_at': datetime.now().isoformat()
            }
            
            chunks.append(DocumentChunk(chunk_text, metadata))
        
        return chunks
