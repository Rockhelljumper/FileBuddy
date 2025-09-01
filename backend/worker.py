import asyncio
import logging
import os
from pathlib import Path
from datetime import datetime
from sqlalchemy.orm import Session

from database import SessionLocal, test_connection
from models import File, AISuggestion
from db_service import DatabaseService
from queue_service import queue_service
from ai_service import ai_service
from file_processor import FileProcessor
from schemas import FileUpdate, AISuggestionCreate, VersionCreate, ChangeType, FileStatus
from config import settings
from typing import Dict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FileWorker:
    """Worker class for processing files asynchronously"""
    
    def __init__(self):
        self.running = False
    
    async def start(self):
        """Start the worker"""
        logger.info("Starting file processing worker...")
        self.running = True
        
        # Wait for services to be ready
        await self._wait_for_services()
        
        # Start processing loop
        await self._process_loop()
    
    async def stop(self):
        """Stop the worker"""
        logger.info("Stopping file processing worker...")
        self.running = False
    
    async def _wait_for_services(self):
        """Wait for database and Redis to be ready"""
        max_retries = 30
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                # Test database connection
                if await test_connection():
                    logger.info("Database connection established")
                    break
                else:
                    logger.warning(f"Database not ready, retrying... ({retry_count + 1}/{max_retries})")
                    
            except Exception as e:
                logger.warning(f"Service check failed: {e}, retrying... ({retry_count + 1}/{max_retries})")
            
            retry_count += 1
            await asyncio.sleep(2)
        
        if retry_count >= max_retries:
            raise Exception("Services not ready after maximum retries")
        
        # Connect to queue service
        await queue_service.connect()
        logger.info("Queue service connected")
    
    async def _process_loop(self):
        """Main processing loop"""
        import redis
        import json
        
        logger.info("Worker processing loop started")
        r = redis.Redis.from_url(settings.redis_url, decode_responses=True)
        
        while self.running:
            try:
                # Check Redis queue first for reprocessing jobs (higher priority)
                job_data = r.brpop("file_processing_queue", timeout=1)
                
                if job_data:
                    job_json = job_data[1]  # brpop returns (queue_name, data)
                    job = json.loads(job_json)
                    
                    file_id = job["file_id"]
                    action = job.get("action", "process")
                    
                    logger.info(f"Processing file {file_id} with action: {action} (from Redis queue)")
                    
                    if action == "reprocess":
                        await self._reprocess_file(file_id)
                    else:
                        await self._process_file(file_id)
                else:
                    # Then check old queue service for regular processing
                    job = await queue_service.get_next_job()
                    
                    if job:
                        logger.info(f"Processing file {job.file_id} (from old queue)")
                        await self._process_file(job.file_id)
                    else:
                        # No jobs available, wait a bit
                        await asyncio.sleep(1)
                    
            except Exception as e:
                logger.error(f"Error in processing loop: {e}")
                await asyncio.sleep(5)  # Wait before retrying
    
    async def _process_file(self, file_id: int):
        """Process a single file"""
        db = SessionLocal()
        
        try:
            # Get file record
            file_record = DatabaseService.get_file(db, file_id)
            if not file_record:
                logger.error(f"File {file_id} not found in database")
                await queue_service.mark_job_failed(file_id, retry=False)
                return
            
            # Update status to processing
            DatabaseService.update_file(db, file_id, FileUpdate(Status=FileStatus.PROCESSING))
            
            # Check if file exists
            if not os.path.exists(file_record.InputPath):
                logger.error(f"File not found at path: {file_record.InputPath}")
                DatabaseService.update_file(db, file_id, FileUpdate(Status=FileStatus.FAILED))
                await queue_service.mark_job_failed(file_id, retry=False)
                return
            
            # Extract file content
            content, file_type = await FileProcessor.extract_content(file_record.InputPath)
            
            if not content or content.startswith("Error"):
                logger.error(f"Failed to extract content from {file_record.InputPath}")
                DatabaseService.update_file(db, file_id, FileUpdate(Status=FileStatus.FAILED))
                await queue_service.mark_job_failed(file_id, retry=False)
                return
            
            # Get AI analysis
            ai_analysis = await ai_service.analyze_file(content, file_record.OriginalName, file_type)
            
            # Store AI suggestion
            suggestion_data = AISuggestionCreate(
                FileID=file_id,
                SuggestedName=ai_analysis.get("suggested_name"),
                SuggestedPath=ai_analysis.get("suggested_path"),
                Tags=ai_analysis.get("tags"),
                Summary=ai_analysis.get("summary"),
                RawResponse=ai_analysis.get("raw_response")
            )
            
            ai_suggestion = DatabaseService.create_ai_suggestion(db, suggestion_data)
            
            # Check if auto-apply is enabled
            auto_apply_setting = DatabaseService.get_setting(db, "auto_apply_suggestions")
            auto_apply = auto_apply_setting and auto_apply_setting.SettingValue.lower() == "true"
            
            if auto_apply and ai_analysis.get("suggested_name") and ai_analysis.get("suggested_path"):
                await self._apply_suggestions(db, file_record, ai_suggestion, ai_analysis)
            
            # Update file status to completed
            DatabaseService.update_file(db, file_id, FileUpdate(
                Status=FileStatus.COMPLETED,
                TimestampProcessed=datetime.utcnow()
            ))
            
            await queue_service.mark_job_completed(file_id)
            logger.info(f"Successfully processed file {file_id}")
            
        except Exception as e:
            logger.error(f"Failed to process file {file_id}: {e}")
            DatabaseService.update_file(db, file_id, FileUpdate(Status=FileStatus.FAILED))
            await queue_service.mark_job_failed(file_id, retry=True)
            
        finally:
            db.close()
    
    async def _apply_suggestions(self, db: Session, file_record: File, ai_suggestion: AISuggestion, ai_analysis: Dict):
        """Apply AI suggestions to file"""
        try:
            suggested_name = FileProcessor.sanitize_filename(ai_analysis["suggested_name"])
            suggested_path = FileProcessor.sanitize_path(ai_analysis["suggested_path"])
            
            # Create new file path
            output_dir = Path(settings.output_folder) / suggested_path
            new_file_path = output_dir / suggested_name
            
            # Move file to new location
            success = await FileProcessor.move_file(file_record.InputPath, str(new_file_path))
            
            if success:
                # Create version record
                version_data = VersionCreate(
                    FileID=file_record.FileID,
                    PreviousName=file_record.CurrentName,
                    PreviousPath=file_record.InputPath,
                    NewName=suggested_name,
                    NewPath=str(new_file_path),
                    ChangeType=ChangeType.BOTH
                )
                DatabaseService.create_version(db, version_data)
                
                # Update file record
                DatabaseService.update_file(db, file_record.FileID, FileUpdate(
                    CurrentName=suggested_name,
                    OutputPath=str(new_file_path)
                ))
                
                # Mark suggestion as applied
                DatabaseService.apply_suggestion(db, ai_suggestion.SuggestionID)
                
                logger.info(f"Applied suggestions for file {file_record.FileID}")
            else:
                logger.error(f"Failed to move file {file_record.FileID}")
                
        except Exception as e:
            logger.error(f"Failed to apply suggestions for file {file_record.FileID}: {e}")
    
    async def _reprocess_file(self, file_id: int):
        """Reprocess a file with new AI analysis"""
        db = SessionLocal()
        
        try:
            # Get file record
            file_record = DatabaseService.get_file(db, file_id)
            if not file_record:
                logger.error(f"File {file_id} not found in database")
                return
            
            # Update status to processing
            DatabaseService.update_file(db, file_id, FileUpdate(Status=FileStatus.PROCESSING))
            
            # Check if file exists
            if not os.path.exists(file_record.InputPath):
                logger.error(f"File not found at path: {file_record.InputPath}")
                DatabaseService.update_file(db, file_id, FileUpdate(Status=FileStatus.FAILED))
                return
            
            # Extract file content
            content, file_type = await FileProcessor.extract_content(file_record.InputPath)
            
            if not content or content.startswith("Error"):
                logger.error(f"Failed to extract content from {file_record.InputPath}")
                DatabaseService.update_file(db, file_id, FileUpdate(Status=FileStatus.FAILED))
                return
            
            # Get NEW AI analysis (this will use updated prompts)
            ai_analysis = await ai_service.analyze_file(content, file_record.OriginalName, file_type)
            
            # Store NEW AI suggestion
            suggestion_data = AISuggestionCreate(
                FileID=file_id,
                SuggestedName=ai_analysis.get("suggested_name"),
                SuggestedPath=ai_analysis.get("suggested_path"),
                Tags=ai_analysis.get("tags"),
                Summary=ai_analysis.get("summary"),
                RawResponse=ai_analysis.get("raw_response")
            )
            
            ai_suggestion = DatabaseService.create_ai_suggestion(db, suggestion_data)
            
            # Check if auto-apply is enabled
            auto_apply_setting = DatabaseService.get_setting(db, "auto_apply_suggestions")
            auto_apply = auto_apply_setting and auto_apply_setting.SettingValue.lower() == "true"
            
            if auto_apply and ai_analysis.get("suggested_name") and ai_analysis.get("suggested_path"):
                await self._apply_suggestions(db, file_record, ai_suggestion, ai_analysis)
            
            # Update file status to completed
            DatabaseService.update_file(db, file_id, FileUpdate(
                Status=FileStatus.COMPLETED,
                TimestampProcessed=datetime.utcnow()
            ))
            
            logger.info(f"Successfully reprocessed file {file_id}")
            
        except Exception as e:
            logger.error(f"Failed to reprocess file {file_id}: {e}")
            DatabaseService.update_file(db, file_id, FileUpdate(Status=FileStatus.FAILED))
            
        finally:
            db.close()

async def main():
    """Main worker function"""
    worker = FileWorker()
    
    try:
        await worker.start()
    except KeyboardInterrupt:
        logger.info("Worker interrupted by user")
    except Exception as e:
        logger.error(f"Worker failed: {e}")
    finally:
        await worker.stop()

if __name__ == "__main__":
    asyncio.run(main())
