#!/usr/bin/env python3
"""
Startup script for FileBuddy worker services
Runs both file processing worker and folder monitoring
"""

import asyncio
import logging
import signal
import sys
from worker import FileWorker
from folder_monitor import MonitoringWorker

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class WorkerManager:
    """Manages both file processing and monitoring workers"""
    
    def __init__(self):
        self.file_worker = FileWorker()
        self.monitor_worker = MonitoringWorker()
        self.running = False
    
    async def start(self):
        """Start both workers"""
        logger.info("Starting FileBuddy workers...")
        self.running = True
        
        try:
            # Start both workers concurrently
            await asyncio.gather(
                self.file_worker.start(),
                self.monitor_worker.start(),
                return_exceptions=True
            )
        except Exception as e:
            logger.error(f"Worker startup failed: {e}")
            raise
    
    async def stop(self):
        """Stop both workers"""
        logger.info("Stopping FileBuddy workers...")
        self.running = False
        
        try:
            await asyncio.gather(
                self.file_worker.stop(),
                self.monitor_worker.stop(),
                return_exceptions=True
            )
        except Exception as e:
            logger.error(f"Worker shutdown failed: {e}")

async def main():
    """Main function"""
    manager = WorkerManager()
    
    # Setup signal handlers for graceful shutdown
    def signal_handler(signum, frame):
        logger.info(f"Received signal {signum}, shutting down...")
        asyncio.create_task(manager.stop())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        await manager.start()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Worker manager failed: {e}")
        sys.exit(1)
    finally:
        await manager.stop()

if __name__ == "__main__":
    asyncio.run(main())
