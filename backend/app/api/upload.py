from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from typing import List
import os
import uuid
import logging
from app.models.schemas import FileUploadResponse, ErrorResponse
from app.services.pdf_processor import PDFProcessor
from app.services.chatbot_service import ChatbotService
from app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

# Global service instances
pdf_processor = PDFProcessor()

def get_chatbot_service() -> ChatbotService:
    from app.api.chat import chatbot_service
    return chatbot_service

@router.post("/upload/pdf", response_model=FileUploadResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    chatbot_service: ChatbotService = Depends(get_chatbot_service)
):
    """Upload and process a PDF file for the knowledge base"""
    
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )
    
    # Validate file size
    file_content = await file.read()
    if len(file_content) > settings.max_file_size:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds maximum allowed size of {settings.max_file_size} bytes"
        )
    
    try:
        # Generate unique file ID
        file_id = str(uuid.uuid4())
        safe_filename = f"{file_id}_{file.filename}"
        
        # Save file to uploads directory
        file_path = os.path.join(settings.upload_dir, safe_filename)
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # Process PDF and extract chunks
        processed_data = pdf_processor.process_and_chunk_pdf(file_content, file.filename)
        
        # Add to knowledge base
        success = chatbot_service.add_knowledge_base(processed_data['chunks'])
        
        if not success:
            # Clean up file if processing failed
            if os.path.exists(file_path):
                os.remove(file_path)
            raise HTTPException(
                status_code=500,
                detail="Failed to add document to knowledge base"
            )
        
        logger.info(f"Successfully processed PDF: {file.filename} with {processed_data['total_chunks']} chunks")
        
        return FileUploadResponse(
            filename=file.filename,
            file_id=file_id,
            message="PDF uploaded and processed successfully",
            pages_processed=processed_data['processed_pages']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing PDF upload: {str(e)}")
        
        # Clean up file if it was saved
        try:
            file_path = os.path.join(settings.upload_dir, safe_filename)
            if os.path.exists(file_path):
                os.remove(file_path)
        except:
            pass
        
        raise HTTPException(
            status_code=500,
            detail=f"Error processing PDF: {str(e)}"
        )

@router.delete("/upload/source/{source_name}")
async def remove_knowledge_source(
    source_name: str,
    chatbot_service: ChatbotService = Depends(get_chatbot_service)
):
    """Remove all documents from a specific source from the knowledge base"""
    try:
        success = chatbot_service.remove_knowledge_source(source_name)
        
        if success:
            # Also try to remove the physical file
            try:
                for filename in os.listdir(settings.upload_dir):
                    if filename.endswith(f"_{source_name}"):
                        file_path = os.path.join(settings.upload_dir, filename)
                        os.remove(file_path)
                        logger.info(f"Removed physical file: {filename}")
            except Exception as e:
                logger.warning(f"Could not remove physical file for {source_name}: {str(e)}")
            
            return {"message": f"Successfully removed source: {source_name}"}
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Source not found: {source_name}"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error removing knowledge source: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error removing source: {str(e)}"
        )

@router.get("/upload/sources")
async def list_knowledge_sources(
    chatbot_service: ChatbotService = Depends(get_chatbot_service)
):
    """List all available knowledge sources"""
    try:
        stats = chatbot_service.get_service_stats()
        
        # Get list of uploaded files
        uploaded_files = []
        if os.path.exists(settings.upload_dir):
            for filename in os.listdir(settings.upload_dir):
                if filename.endswith('.pdf'):
                    file_path = os.path.join(settings.upload_dir, filename)
                    file_stats = os.stat(file_path)
                    uploaded_files.append({
                        'filename': filename,
                        'size': file_stats.st_size,
                        'uploaded_at': file_stats.st_mtime
                    })
        
        return {
            'total_documents': stats['vector_store']['total_documents'],
            'uploaded_files': uploaded_files
        }
        
    except Exception as e:
        logger.error(f"Error listing knowledge sources: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error listing sources: {str(e)}"
        )