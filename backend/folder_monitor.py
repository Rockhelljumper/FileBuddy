import asyncio
import logging
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from typing import Set
import os

from database import SessionLocal
from models import File
from db_service import DatabaseService
from queue_service import queue_service
from file_processor import FileProcessor
from schemas import FileCreate
from config import settings

logger = logging.getLogger(__name__)

class FileHandler(FileSystemEventHandler):
    """Handle file system events for new files"""
    
    def __init__(self, monitor_service):
        self.monitor_service = monitor_service
        self.processed_files: Set[str] = set()
    
    def on_created(self, event):
        """Handle file creation events"""
        if not event.is_directory:
            file_path = Path(event.src_path)
            
            # Check if file type is supported
            if file_path.suffix.lower() in ['.txt', '.pdf', '.docx', '.doc']:
                # Add to processing queue (run in background)
                asyncio.create_task(self.monitor_service.process_new_file(str(file_path)))
    
    def on_moved(self, event):
        """Handle file move events (treat as new file)"""
        if not event.is_directory:
            file_path = Path(event.dest_path)
            
            # Check if file type is supported
            if file_path.suffix.lower() in ['.txt', '.pdf', '.docx', '.doc']:
                asyncio.create_task(self.monitor_service.process_new_file(str(file_path)))

class FolderMonitorService:
    """Service for monitoring folder changes"""
    
    def __init__(self):
        self.observer = None
        self.running = False
        self.event_handler = FileHandler(self)
    
    async def start_monitoring(self):
        """Start monitoring the input folder"""
        try:
            if self.running:
                logger.warning("Folder monitoring is already running")
                return
            
            # Ensure input folder exists
            os.makedirs(settings.input_folder, exist_ok=True)
            
            # Set up file system observer
            self.observer = Observer()
            self.observer.schedule(
                self.event_handler,
                settings.input_folder,
                recursive=True
            )
            
            self.observer.start()
            self.running = True
            
            logger.info(f"Started monitoring folder: {settings.input_folder}")
            
            # Process existing files in the folder
            await self._process_existing_files()
            
        except Exception as e:
            logger.error(f"Failed to start folder monitoring: {e}")
            raise
    
    async def stop_monitoring(self):
        """Stop monitoring the input folder"""
        try:
            if self.observer:
                self.observer.stop()
                self.observer.join()
                self.observer = None
            
            self.running = False
            logger.info("Stopped folder monitoring")
            
        except Exception as e:
            logger.error(f"Failed to stop folder monitoring: {e}")
    
    async def _process_existing_files(self):
        """Process files that already exist in the input folder"""
        try:
            input_path = Path(settings.input_folder)
            
            for file_path in input_path.rglob('*'):
                if file_path.is_file() and file_path.suffix.lower() in ['.txt', '.pdf', '.docx', '.doc']:
                    await self.process_new_file(str(file_path))
                    
        except Exception as e:
            logger.error(f"Failed to process existing files: {e}")
    
    async def process_new_file(self, file_path: str):
        """Process a newly detected file"""
        try:
            file_path_obj = Path(file_path)
            
            # Skip if file is being written to (check if size is stable)
            await asyncio.sleep(1)  # Wait a bit for file to be fully written
            
            if not file_path_obj.exists():
                logger.warning(f"File no longer exists: {file_path}")
                return
            
            # Check if file already exists in database
            db = SessionLocal()
            try:
                existing_files = db.query(File).filter(File.InputPath == file_path).all()
                if existing_files:
                    logger.info(f"File already exists in database: {file_path}")
                    return
                
                # Calculate file metadata
                file_size = await FileProcessor.get_file_size(file_path)
                file_hash = await FileProcessor.calculate_file_hash(file_path)
                
                # Create database record
                file_data = FileCreate(
                    OriginalName=file_path_obj.name,
                    CurrentName=file_path_obj.name,
                    FileType=file_path_obj.suffix[1:].lower(),  # Remove the dot
                    InputPath=file_path,
                    Priority=settings.default_priority,
                    FileSize=file_size,
                    ContentHash=file_hash
                )
                
                db_file = DatabaseService.create_file(db, file_data)
                
                # Add to processing queue
                await queue_service.add_file_to_queue(db_file.FileID, settings.default_priority)
                
                logger.info(f"Added new file to queue: {file_path_obj.name}")
                
            finally:
                db.close()
                
        except Exception as e:
            logger.error(f"Failed to process new file {file_path}: {e}")

class MonitoringWorker:
    """Main monitoring worker that manages folder monitoring"""
    
    def __init__(self):
        self.monitor_service = FolderMonitorService()
        self.running = False
    
    async def start(self):
        """Start the monitoring worker"""
        logger.info("Starting monitoring worker...")
        self.running = True
        
        try:
            # Connect to queue service
            await queue_service.connect()
            
            # Check if monitoring is enabled
            while self.running:
                db = SessionLocal()
                try:
                    monitoring_setting = DatabaseService.get_setting(db, "continuous_monitoring")
                    monitoring_enabled = monitoring_setting and monitoring_setting.SettingValue.lower() == "true"
                    
                    if monitoring_enabled and not self.monitor_service.running:
                        await self.monitor_service.start_monitoring()
                    elif not monitoring_enabled and self.monitor_service.running:
                        await self.monitor_service.stop_monitoring()
                    
                finally:
                    db.close()
                
                # Check every 10 seconds
                await asyncio.sleep(10)
                
        except Exception as e:
            logger.error(f"Monitoring worker failed: {e}")
        finally:
            await self.monitor_service.stop_monitoring()
    
    async def stop(self):
        """Stop the monitoring worker"""
        self.running = False
        await self.monitor_service.stop_monitoring()

async def run_worker():
    """Run the file processing worker"""
    from worker import FileWorker
    
    worker = FileWorker()
    
    try:
        await worker.start()
    except KeyboardInterrupt:
        logger.info("Worker interrupted by user")
    except Exception as e:
        logger.error(f"Worker failed: {e}")
    finally:
        await worker.stop()

async def run_monitor():
    """Run the folder monitoring worker"""
    monitor = MonitoringWorker()
    
    try:
        await monitor.start()
    except KeyboardInterrupt:
        logger.info("Monitor interrupted by user")
    except Exception as e:
        logger.error(f"Monitor failed: {e}")
    finally:
        await monitor.stop()

async def main():
    """Main function to run both workers"""
    # Run both workers concurrently
    await asyncio.gather(
        run_worker(),
        run_monitor()
    )

if __name__ == "__main__":
    asyncio.run(main())
