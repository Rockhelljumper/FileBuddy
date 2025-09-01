from fastapi import FastAPI, Depends, HTTPException, UploadFile, File as FastAPIFile, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil
from pathlib import Path
import logging

from database import get_db, test_connection, init_db
from models import File, AISuggestion, Version, Setting
from schemas import (
    FileResponse, FileWithSuggestions, UploadResponse, ProcessRequest,
    ToggleRequest, AIProviderRequest, FileStatus, AISuggestionResponse,
    VersionResponse, SettingResponse, SettingUpdate, FileCreate,
    PromptUpdate, PromptResponse
)
from db_service import DatabaseService
from queue_service import queue_service
from file_processor import FileProcessor
from config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="FileBuddy API",
    description="Automated file management system with AI-driven classification",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3002", "http://frontend:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    try:
        # Test database connection
        if not await test_connection():
            raise Exception("Database connection failed")
        
        # Initialize database tables
        init_db()
        
        # Connect to Redis
        await queue_service.connect()
        
        # Ensure input/output directories exist
        os.makedirs(settings.input_folder, exist_ok=True)
        os.makedirs(settings.output_folder, exist_ok=True)
        os.makedirs(settings.temp_folder, exist_ok=True)
        
        logger.info("FileBuddy API started successfully")
        
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    await queue_service.disconnect()
    logger.info("FileBuddy API shutdown complete")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    db_status = await test_connection()
    queue_status = await queue_service.get_queue_status()
    
    return {
        "status": "healthy" if db_status else "unhealthy",
        "database": "connected" if db_status else "disconnected",
        "queue": queue_status
    }

# File management endpoints
@app.post("/files/upload", response_model=UploadResponse)
async def upload_files(
    files: List[UploadFile] = FastAPIFile(...),
    priority: int = 0,
    db: Session = Depends(get_db)
):
    """Upload files and add them to processing queue"""
    try:
        uploaded_files = []
        
        for file in files:
            # Validate file type
            file_extension = Path(file.filename).suffix.lower()
            if file_extension not in ['.txt', '.pdf', '.docx', '.doc']:
                raise HTTPException(status_code=400, detail=f"Unsupported file type: {file_extension}")
            
            # Save file to input folder
            file_path = Path(settings.input_folder) / file.filename
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            # Calculate file metadata
            file_size = await FileProcessor.get_file_size(str(file_path))
            file_hash = await FileProcessor.calculate_file_hash(str(file_path))
            
            # Create database record
            file_data = FileCreate(
                OriginalName=file.filename,
                CurrentName=file.filename,
                FileType=file_extension[1:],  # Remove the dot
                InputPath=str(file_path),
                Priority=priority,
                FileSize=file_size,
                ContentHash=file_hash
            )
            
            db_file = DatabaseService.create_file(db, file_data)
            
            # Add to processing queue
            await queue_service.add_file_to_queue(db_file.FileID, priority)
            
            uploaded_files.append(file.filename)
        
        return UploadResponse(
            message=f"Successfully uploaded {len(uploaded_files)} files",
            files_processed=len(uploaded_files),
            files_queued=uploaded_files
        )
        
    except Exception as e:
        logger.error(f"File upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/files/list", response_model=List[FileWithSuggestions])
async def list_files(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List files with their AI suggestions and version history"""
    try:
        files = DatabaseService.get_files(db, skip, limit, status)
        
        result = []
        for file in files:
            suggestions = DatabaseService.get_file_suggestions(db, file.FileID)
            versions = DatabaseService.get_file_versions(db, file.FileID)
            
            file_with_suggestions = FileWithSuggestions(
                **file.__dict__,
                ai_suggestions=[AISuggestionResponse(**s.__dict__) for s in suggestions],
                versions=[VersionResponse(**v.__dict__) for v in versions]
            )
            result.append(file_with_suggestions)
        
        return result
        
    except Exception as e:
        logger.error(f"Failed to list files: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/files/{file_id}", response_model=FileWithSuggestions)
async def get_file_details(file_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a specific file"""
    try:
        file = DatabaseService.get_file(db, file_id)
        if not file:
            raise HTTPException(status_code=404, detail="File not found")
        
        suggestions = DatabaseService.get_file_suggestions(db, file_id)
        versions = DatabaseService.get_file_versions(db, file_id)
        
        return FileWithSuggestions(
            **file.__dict__,
            ai_suggestions=[AISuggestionResponse(**s.__dict__) for s in suggestions],
            versions=[VersionResponse(**v.__dict__) for v in versions]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get file details for {file_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/files/process")
async def process_files(
    request: ProcessRequest,
    db: Session = Depends(get_db)
):
    """Trigger batch processing of files"""
    try:
        if request.file_ids:
            # Process specific files
            for file_id in request.file_ids:
                file = DatabaseService.get_file(db, file_id)
                if file and file.Status == "pending":
                    await queue_service.add_file_to_queue(file_id, request.priority or file.Priority)
            
            return {"message": f"Queued {len(request.file_ids)} files for processing"}
        else:
            # Process all pending files
            pending_files = DatabaseService.get_files(db, status="pending", limit=1000)
            queued_count = 0
            
            for file in pending_files:
                await queue_service.add_file_to_queue(file.FileID, request.priority or file.Priority)
                queued_count += 1
            
            return {"message": f"Queued {queued_count} pending files for processing"}
            
    except Exception as e:
        logger.error(f"Failed to process files: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Settings endpoints
@app.post("/toggle/auto_apply")
async def toggle_auto_apply(request: ToggleRequest, db: Session = Depends(get_db)):
    """Toggle auto-apply AI suggestions"""
    try:
        setting_update = SettingUpdate(SettingValue=str(request.enabled).lower())
        DatabaseService.update_setting(db, "auto_apply_suggestions", setting_update)
        
        return {"message": f"Auto-apply suggestions {'enabled' if request.enabled else 'disabled'}"}
        
    except Exception as e:
        logger.error(f"Failed to toggle auto-apply: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/toggle/continuous_monitor")
async def toggle_continuous_monitor(request: ToggleRequest, db: Session = Depends(get_db)):
    """Toggle continuous folder monitoring"""
    try:
        setting_update = SettingUpdate(SettingValue=str(request.enabled).lower())
        DatabaseService.update_setting(db, "continuous_monitoring", setting_update)
        
        return {"message": f"Continuous monitoring {'enabled' if request.enabled else 'disabled'}"}
        
    except Exception as e:
        logger.error(f"Failed to toggle continuous monitoring: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ai/provider")
async def set_ai_provider(request: AIProviderRequest, db: Session = Depends(get_db)):
    """Set the AI provider"""
    try:
        setting_update = SettingUpdate(SettingValue=request.provider.value)
        DatabaseService.update_setting(db, "ai_provider", setting_update)
        
        return {"message": f"AI provider set to: {request.provider.value}"}
        
    except Exception as e:
        logger.error(f"Failed to set AI provider: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/settings", response_model=List[SettingResponse])
async def get_settings(db: Session = Depends(get_db)):
    """Get all application settings"""
    try:
        settings_list = DatabaseService.get_all_settings(db)
        return [SettingResponse(**setting.__dict__) for setting in settings_list]
        
    except Exception as e:
        logger.error(f"Failed to get settings: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/queue/status")
async def get_queue_status():
    """Get current queue status"""
    try:
        return await queue_service.get_queue_status()
    except Exception as e:
        logger.error(f"Failed to get queue status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_statistics(db: Session = Depends(get_db)):
    """Get application statistics"""
    try:
        file_stats = DatabaseService.get_file_stats(db)
        queue_stats = await queue_service.get_queue_status()
        
        return {
            "files": file_stats,
            "queue": queue_stats
        }
        
    except Exception as e:
        logger.error(f"Failed to get statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/files/search")
async def search_files(q: str, limit: int = 50, db: Session = Depends(get_db)):
    """Search files by name"""
    try:
        files = DatabaseService.search_files(db, q, limit)
        return [FileResponse(**file.__dict__) for file in files]
        
    except Exception as e:
        logger.error(f"Failed to search files: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# AI Prompt Management Endpoints
@app.get("/prompts", response_model=PromptResponse)
async def get_prompts(db: Session = Depends(get_db)):
    """Get current AI prompts"""
    try:
        # Get system prompt
        system_setting = DatabaseService.get_setting(db, "ai_system_prompt")
        system_prompt = system_setting.SettingValue if system_setting else "You are a file organization assistant. Analyze the provided file content and suggest an appropriate filename and folder structure."
        
        # Get user prompt template
        template_setting = DatabaseService.get_setting(db, "ai_user_prompt_template")
        user_template = template_setting.SettingValue if template_setting else """Analyze this {file_type} file and provide organization suggestions.

Original filename: {filename}
File type: {file_type}
Content preview:
{content}

Please provide your response in this exact JSON format:
{{
    "suggested_name": "descriptive_filename_with_extension",
    "suggested_path": "category/subcategory",
    "tags": "tag1, tag2, tag3",
    "summary": "Brief description of file content"
}}

Guidelines:
- Use descriptive, professional filenames
- Create logical folder hierarchies (max 3 levels deep)
- Suggest relevant tags for searchability
- Keep summary concise (1-2 sentences)
- Use lowercase with underscores for filenames
- Common categories: documents, reports, invoices, contracts, personal, work, etc."""
        
        return PromptResponse(
            system_prompt=system_prompt,
            user_prompt_template=user_template
        )
        
    except Exception as e:
        logger.error(f"Failed to get prompts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/prompts", response_model=PromptResponse)
async def update_prompts(request: PromptUpdate, db: Session = Depends(get_db)):
    """Update AI prompts"""
    try:
        # Update system prompt if provided
        if request.system_prompt is not None:
            system_update = SettingUpdate(
                SettingValue=request.system_prompt,
                Description="System prompt for AI file analysis"
            )
            DatabaseService.update_setting(db, "ai_system_prompt", system_update)
        
        # Update user prompt template if provided
        if request.user_prompt_template is not None:
            template_update = SettingUpdate(
                SettingValue=request.user_prompt_template,
                Description="Template for AI analysis prompts with placeholders: {filename}, {file_type}, {content}"
            )
            DatabaseService.update_setting(db, "ai_user_prompt_template", template_update)
        
        # Return updated prompts
        return await get_prompts(db)
        
    except Exception as e:
        logger.error(f"Failed to update prompts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/prompts/reset", response_model=PromptResponse)
async def reset_prompts(db: Session = Depends(get_db)):
    """Reset prompts to defaults"""
    try:
        # Reset system prompt
        system_update = SettingUpdate(
            SettingValue="You are a file organization assistant. Analyze the provided file content and suggest an appropriate filename and folder structure.",
            Description="System prompt for AI file analysis"
        )
        DatabaseService.update_setting(db, "ai_system_prompt", system_update)
        
        # Reset user prompt template
        template_update = SettingUpdate(
            SettingValue="""Analyze this {file_type} file and provide organization suggestions.

Original filename: {filename}
File type: {file_type}
Content preview:
{content}

Please provide your response in this exact JSON format:
{{
    "suggested_name": "descriptive_filename_with_extension",
    "suggested_path": "category/subcategory",
    "tags": "tag1, tag2, tag3",
    "summary": "Brief description of file content"
}}

Guidelines:
- Use descriptive, professional filenames
- Create logical folder hierarchies (max 3 levels deep)
- Suggest relevant tags for searchability
- Keep summary concise (1-2 sentences)
- Use lowercase with underscores for filenames
- Common categories: documents, reports, invoices, contracts, personal, work, etc.""",
            Description="Template for AI analysis prompts with placeholders: {filename}, {file_type}, {content}"
        )
        DatabaseService.update_setting(db, "ai_user_prompt_template", template_update)
        
        # Return reset prompts
        return await get_prompts(db)
        
    except Exception as e:
        logger.error(f"Failed to reset prompts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/files/{file_id}/reprocess")
async def reprocess_file(file_id: int, db: Session = Depends(get_db)):
    """Reprocess a specific file with AI analysis"""
    try:
        # Get the file from database
        file = DatabaseService.get_file(db, file_id)
        if not file:
            raise HTTPException(status_code=404, detail="File not found")
        
        # Check if file exists on disk
        if not os.path.exists(file.InputPath):
            raise HTTPException(status_code=404, detail="File not found on disk")
        
        # Update file status to processing
        from schemas import FileUpdate, FileStatus
        DatabaseService.update_file(db, file_id, FileUpdate(Status=FileStatus.PROCESSING))
        
        # Add to Redis queue for background processing
        import redis
        import json
        from config import settings
        
        r = redis.Redis.from_url(settings.redis_url, decode_responses=True)
        
        job_data = {
            "file_id": file_id,
            "file_path": file.InputPath,
            "action": "reprocess"
        }
        
        r.lpush("file_processing_queue", json.dumps(job_data))
        
        logger.info(f"File {file_id} queued for reprocessing")
        
        return {"message": f"File {file.CurrentName} queued for reprocessing", "file_id": file_id}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to reprocess file {file_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/files/{file_id}/suggestions")
async def get_file_suggestions_only(file_id: int, db: Session = Depends(get_db)):
    """Get AI suggestions for a specific file"""
    try:
        file = DatabaseService.get_file(db, file_id)
        if not file:
            raise HTTPException(status_code=404, detail="File not found")
        
        suggestions = DatabaseService.get_file_suggestions(db, file_id)
        
        return [
            {
                "SuggestionID": suggestion.SuggestionID,
                "SuggestedName": suggestion.SuggestedName,
                "SuggestedPath": suggestion.SuggestedPath,
                "Tags": suggestion.Tags,
                "Summary": suggestion.Summary,
                "RawResponse": suggestion.RawResponse,
                "IsApplied": suggestion.IsApplied,
                "CreatedAt": suggestion.CreatedAt.isoformat() if suggestion.CreatedAt else None
            }
            for suggestion in suggestions
        ]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get suggestions for file {file_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/files/{file_id}/versions")
async def get_file_versions_only(file_id: int, db: Session = Depends(get_db)):
    """Get version history for a specific file"""
    try:
        file = DatabaseService.get_file(db, file_id)
        if not file:
            raise HTTPException(status_code=404, detail="File not found")
        
        versions = DatabaseService.get_file_versions(db, file_id)
        
        return [
            {
                "VersionID": version.VersionID,
                "PreviousName": version.PreviousName,
                "PreviousPath": version.PreviousPath,
                "NewName": version.NewName,
                "NewPath": version.NewPath,
                "ChangeType": version.ChangeType,
                "CreatedAt": version.CreatedAt.isoformat() if version.CreatedAt else None
            }
            for version in versions
        ]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get versions for file {file_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
