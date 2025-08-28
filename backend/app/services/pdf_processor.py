import PyPDF2
import os
from typing import List, Dict
from io import BytesIO
import logging

logger = logging.getLogger(__name__)

class PDFProcessor:
    def __init__(self):
        self.processed_files: Dict[str, Dict] = {}
    
    def extract_text_from_pdf(self, file_content: bytes, filename: str) -> Dict[str, any]:
        """Extract text from PDF file"""
        try:
            pdf_file = BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            text_content = []
            page_count = len(pdf_reader.pages)
            
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text.strip():
                        text_content.append({
                            'page': page_num + 1,
                            'content': page_text.strip()
                        })
                except Exception as e:
                    logger.warning(f"Error extracting text from page {page_num + 1} of {filename}: {str(e)}")
                    continue
            
            result = {
                'filename': filename,
                'total_pages': page_count,
                'processed_pages': len(text_content),
                'content': text_content,
                'full_text': ' '.join([page['content'] for page in text_content])
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing PDF {filename}: {str(e)}")
            raise ValueError(f"Failed to process PDF: {str(e)}")
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into overlapping chunks for better vector search"""
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings within the last 100 characters
                sentence_end = text.rfind('.', start, end)
                if sentence_end > start + chunk_size - 100:
                    end = sentence_end + 1
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - overlap
            if start >= len(text):
                break
        
        return chunks
    
    def process_and_chunk_pdf(self, file_content: bytes, filename: str) -> Dict[str, any]:
        """Process PDF and return chunked text ready for vector storage"""
        pdf_data = self.extract_text_from_pdf(file_content, filename)
        
        # Create chunks from the full text
        chunks = self.chunk_text(pdf_data['full_text'])
        
        # Add metadata to chunks
        chunked_data = []
        for i, chunk in enumerate(chunks):
            chunked_data.append({
                'chunk_id': f"{filename}_chunk_{i}",
                'content': chunk,
                'source': filename,
                'chunk_index': i,
                'total_chunks': len(chunks)
            })
        
        result = {
            'filename': filename,
            'total_pages': pdf_data['total_pages'],
            'processed_pages': pdf_data['processed_pages'],
            'total_chunks': len(chunks),
            'chunks': chunked_data
        }
        
        return result