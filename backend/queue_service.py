import redis.asyncio as redis
import json
import logging
from typing import Dict, Any, Optional, List
from config import settings
from schemas import FileProcessJob

logger = logging.getLogger(__name__)

class QueueService:
    """Redis-based queue service for async file processing"""
    
    def __init__(self):
        self.redis_client = None
        self.queue_name = "file_processing_queue"
        self.priority_queue_name = "priority_file_processing_queue"
        self.processing_set = "processing_files"
    
    async def connect(self):
        """Connect to Redis"""
        try:
            self.redis_client = redis.from_url(settings.redis_url, decode_responses=True)
            await self.redis_client.ping()
            logger.info("Connected to Redis successfully")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from Redis"""
        if self.redis_client:
            await self.redis_client.close()
    
    async def add_file_to_queue(self, file_id: int, priority: int = 0) -> bool:
        """Add a file to the processing queue"""
        try:
            job = FileProcessJob(file_id=file_id, priority=priority)
            job_data = job.model_dump_json()
            
            if priority > 0:
                # Add to priority queue with score (higher priority = lower score for Redis)
                await self.redis_client.zadd(self.priority_queue_name, {job_data: -priority})
            else:
                # Add to regular FIFO queue
                await self.redis_client.lpush(self.queue_name, job_data)
            
            logger.info(f"Added file {file_id} to queue with priority {priority}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add file {file_id} to queue: {e}")
            return False
    
    async def get_next_job(self) -> Optional[FileProcessJob]:
        """Get the next job from the queue (priority first, then FIFO)"""
        try:
            # First check priority queue
            priority_job = await self.redis_client.zpopmax(self.priority_queue_name)
            if priority_job:
                job_data = priority_job[0][0]  # Redis returns [(value, score)]
                job = FileProcessJob.model_validate_json(job_data)
                await self._mark_processing(job.file_id)
                return job
            
            # Then check regular queue
            job_data = await self.redis_client.brpop(self.queue_name, timeout=1)
            if job_data:
                job = FileProcessJob.model_validate_json(job_data[1])  # brpop returns (queue_name, value)
                await self._mark_processing(job.file_id)
                return job
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get next job from queue: {e}")
            return None
    
    async def _mark_processing(self, file_id: int):
        """Mark a file as currently being processed"""
        await self.redis_client.sadd(self.processing_set, str(file_id))
    
    async def mark_job_completed(self, file_id: int):
        """Mark a job as completed and remove from processing set"""
        await self.redis_client.srem(self.processing_set, str(file_id))
        logger.info(f"Marked file {file_id} as completed")
    
    async def mark_job_failed(self, file_id: int, retry: bool = True):
        """Mark a job as failed and optionally retry"""
        await self.redis_client.srem(self.processing_set, str(file_id))
        
        if retry:
            # Re-queue with lower priority for retry
            await self.add_file_to_queue(file_id, priority=-1)
            logger.info(f"Re-queued failed file {file_id} for retry")
        else:
            logger.error(f"File {file_id} processing failed permanently")
    
    async def get_queue_status(self) -> Dict[str, int]:
        """Get current queue status"""
        try:
            regular_queue_size = await self.redis_client.llen(self.queue_name)
            priority_queue_size = await self.redis_client.zcard(self.priority_queue_name)
            processing_count = await self.redis_client.scard(self.processing_set)
            
            return {
                "regular_queue": regular_queue_size,
                "priority_queue": priority_queue_size,
                "processing": processing_count,
                "total_pending": regular_queue_size + priority_queue_size
            }
        except Exception as e:
            logger.error(f"Failed to get queue status: {e}")
            return {"error": str(e)}
    
    async def clear_queue(self):
        """Clear all queues (for debugging/maintenance)"""
        try:
            await self.redis_client.delete(self.queue_name)
            await self.redis_client.delete(self.priority_queue_name)
            await self.redis_client.delete(self.processing_set)
            logger.info("All queues cleared")
        except Exception as e:
            logger.error(f"Failed to clear queues: {e}")
    
    async def get_processing_files(self) -> List[int]:
        """Get list of files currently being processed"""
        try:
            processing_files = await self.redis_client.smembers(self.processing_set)
            return [int(file_id) for file_id in processing_files]
        except Exception as e:
            logger.error(f"Failed to get processing files: {e}")
            return []

# Global queue service instance
queue_service = QueueService()
