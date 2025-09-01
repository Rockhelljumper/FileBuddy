import os
import hashlib
import aiofiles
from typing import Optional, Tuple
import PyPDF2
from pdfminer.high_level import extract_text
import logging
from pathlib import Path
from docx import Document

logger = logging.getLogger(__name__)

class FileProcessor:
    """Handles file content extraction and processing"""
    
    @staticmethod
    async def extract_content(file_path: str) -> Tuple[str, str]:
        """
        Extract text content from a file
        Returns: (content, file_type)
        """
        file_path = Path(file_path)
        file_extension = file_path.suffix.lower()
        
        try:
            if file_extension == '.txt':
                return await FileProcessor._extract_txt_content(file_path), 'txt'
            elif file_extension == '.pdf':
                return await FileProcessor._extract_pdf_content(file_path), 'pdf'
            elif file_extension in ['.docx', '.doc']:
                return await FileProcessor._extract_docx_content(file_path), 'docx'
            else:
                logger.warning(f"Unsupported file type: {file_extension}")
                return f"Unsupported file type: {file_extension}", 'unknown'
        except Exception as e:
            logger.error(f"Failed to extract content from {file_path}: {e}")
            return f"Error extracting content: {str(e)}", 'error'
    
    @staticmethod
    async def _extract_txt_content(file_path: Path) -> str:
        """Extract content from text file"""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as file:
                content = await file.read()
                return content.strip()
        except UnicodeDecodeError:
            # Try with different encoding
            async with aiofiles.open(file_path, 'r', encoding='latin-1') as file:
                content = await file.read()
                return content.strip()
    
    @staticmethod
    async def _extract_pdf_content(file_path: Path) -> str:
        """Extract content from PDF file"""
        try:
            # First try with pdfminer (more robust)
            content = extract_text(str(file_path))
            if content.strip():
                return content.strip()
            
            # Fallback to PyPDF2
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                content = ""
                for page in pdf_reader.pages:
                    content += page.extract_text() + "\n"
                return content.strip()
                
        except Exception as e:
            logger.error(f"PDF extraction failed for {file_path}: {e}")
            return f"PDF extraction failed: {str(e)}"
    
    @staticmethod
    async def _extract_docx_content(file_path: Path) -> str:
        """Extract content from DOCX/DOC file"""
        try:
            document = Document(file_path)
            content = []
            
            # Extract text from paragraphs
            for paragraph in document.paragraphs:
                if paragraph.text.strip():
                    content.append(paragraph.text.strip())
            
            # Extract text from tables
            for table in document.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            content.append(cell.text.strip())
            
            return '\n'.join(content)
            
        except Exception as e:
            logger.error(f"DOCX extraction failed for {file_path}: {e}")
            return f"DOCX extraction failed: {str(e)}"
    
    @staticmethod
    async def calculate_file_hash(file_path: str) -> str:
        """Calculate SHA-256 hash of file content"""
        try:
            hash_sha256 = hashlib.sha256()
            async with aiofiles.open(file_path, 'rb') as file:
                while chunk := await file.read(8192):
                    hash_sha256.update(chunk)
            return hash_sha256.hexdigest()
        except Exception as e:
            logger.error(f"Failed to calculate hash for {file_path}: {e}")
            return ""
    
    @staticmethod
    async def get_file_size(file_path: str) -> int:
        """Get file size in bytes"""
        try:
            return os.path.getsize(file_path)
        except Exception as e:
            logger.error(f"Failed to get file size for {file_path}: {e}")
            return 0
    
    @staticmethod
    async def move_file(source_path: str, destination_path: str) -> bool:
        """Move file from source to destination"""
        try:
            source = Path(source_path)
            destination = Path(destination_path)
            
            # Create destination directory if it doesn't exist
            destination.parent.mkdir(parents=True, exist_ok=True)
            
            # Move the file
            source.rename(destination)
            logger.info(f"File moved from {source_path} to {destination_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to move file from {source_path} to {destination_path}: {e}")
            return False
    
    @staticmethod
    async def copy_file(source_path: str, destination_path: str) -> bool:
        """Copy file from source to destination"""
        try:
            source = Path(source_path)
            destination = Path(destination_path)
            
            # Create destination directory if it doesn't exist
            destination.parent.mkdir(parents=True, exist_ok=True)
            
            # Copy the file
            async with aiofiles.open(source, 'rb') as src:
                async with aiofiles.open(destination, 'wb') as dst:
                    while chunk := await src.read(8192):
                        await dst.write(chunk)
            
            logger.info(f"File copied from {source_path} to {destination_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to copy file from {source_path} to {destination_path}: {e}")
            return False
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitize filename for filesystem compatibility"""
        # Remove or replace invalid characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        
        # Remove leading/trailing spaces and dots
        filename = filename.strip(' .')
        
        # Ensure filename is not empty
        if not filename:
            filename = "unnamed_file"
        
        # Limit length
        if len(filename) > 255:
            name, ext = os.path.splitext(filename)
            filename = name[:255-len(ext)] + ext
        
        return filename
    
    @staticmethod
    def sanitize_path(path: str) -> str:
        """Sanitize path for filesystem compatibility"""
        # Split path into components
        parts = path.replace('\\', '/').split('/')
        
        # Sanitize each part
        sanitized_parts = []
        for part in parts:
            if part:  # Skip empty parts
                sanitized_part = FileProcessor.sanitize_filename(part)
                sanitized_parts.append(sanitized_part)
        
        return '/'.join(sanitized_parts)
