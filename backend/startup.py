#!/usr/bin/env python3
"""
Startup script for FileBuddy backend
Handles database initialization and service startup
"""

import asyncio
import logging
import time
import sys
from sqlalchemy import text
from database import engine, init_db, test_connection
from config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def wait_for_database(max_retries=30, retry_interval=2):
    """Wait for database to be ready"""
    logger.info("Waiting for database to be ready...")
    
    for attempt in range(max_retries):
        try:
            if await test_connection():
                logger.info("Database connection successful")
                return True
            else:
                logger.warning(f"Database not ready, attempt {attempt + 1}/{max_retries}")
                
        except Exception as e:
            logger.warning(f"Database connection failed: {e}, attempt {attempt + 1}/{max_retries}")
        
        if attempt < max_retries - 1:
            await asyncio.sleep(retry_interval)
    
    logger.error("Database connection failed after maximum retries")
    return False

async def initialize_database():
    """Initialize database schema and default data"""
    try:
        logger.info("Initializing database schema...")
        
        # Create tables
        init_db()
        
        # Insert default settings if they don't exist
        with engine.begin() as conn:
            # Check if settings exist
            result = conn.execute(text("SELECT COUNT(*) FROM Settings"))
            count = result.scalar()
            
            if count == 0:
                logger.info("Inserting default settings...")
                default_settings = [
                    ("auto_apply_suggestions", "false", "Automatically apply AI suggestions to files"),
                    ("continuous_monitoring", "true", "Continuously monitor input folder for new files"),
                    ("ai_provider", "openai", "Current AI provider for file processing"),
                    ("ai_system_prompt", "You are a file organization assistant. Analyze the provided file content and suggest an appropriate filename and folder structure.", "System prompt for AI file analysis"),
                    ("ai_user_prompt_template", """Analyze this {file_type} file and provide organization suggestions.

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
- Common categories: documents, reports, invoices, contracts, personal, work, etc.""", "Template for AI analysis prompts with placeholders: {filename}, {file_type}, {content}")
                ]
                
                for key, value, description in default_settings:
                    conn.execute(text(
                        "INSERT INTO Settings (SettingKey, SettingValue, Description) VALUES (:key, :value, :desc)"
                    ), {"key": key, "value": value, "desc": description})
                
                logger.info("Default settings inserted")
            else:
                logger.info("Settings already exist, skipping initialization")
        
        logger.info("Database initialization completed")
        return True
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        return False

async def main():
    """Main startup function"""
    logger.info("Starting FileBuddy backend initialization...")
    
    # Wait for database
    if not await wait_for_database():
        logger.error("Failed to connect to database")
        sys.exit(1)
    
    # Initialize database
    if not await initialize_database():
        logger.error("Failed to initialize database")
        sys.exit(1)
    
    logger.info("Backend initialization completed successfully")

if __name__ == "__main__":
    asyncio.run(main())
