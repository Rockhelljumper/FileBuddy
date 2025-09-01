from sqlalchemy.orm import Session
from sqlalchemy import desc, asc
from typing import List, Optional, Dict, Any
from models import File, AISuggestion, Version, Setting
from schemas import FileCreate, FileUpdate, AISuggestionCreate, VersionCreate, SettingCreate, SettingUpdate
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class DatabaseService:
    """Service layer for database operations"""
    
    @staticmethod
    def create_file(db: Session, file_data: FileCreate) -> File:
        """Create a new file record"""
        try:
            db_file = File(**file_data.model_dump())
            db.add(db_file)
            db.commit()
            db.refresh(db_file)
            logger.info(f"Created file record: {db_file.FileID}")
            return db_file
        except Exception as e:
            logger.error(f"Failed to create file record: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def get_file(db: Session, file_id: int) -> Optional[File]:
        """Get a file by ID"""
        return db.query(File).filter(File.FileID == file_id).first()
    
    @staticmethod
    def get_files(db: Session, skip: int = 0, limit: int = 100, status: Optional[str] = None) -> List[File]:
        """Get files with optional filtering"""
        query = db.query(File)
        
        if status:
            query = query.filter(File.Status == status)
        
        return query.order_by(desc(File.Priority), desc(File.TimestampAdded)).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_file(db: Session, file_id: int, file_update: FileUpdate) -> Optional[File]:
        """Update a file record"""
        try:
            db_file = db.query(File).filter(File.FileID == file_id).first()
            if not db_file:
                return None
            
            update_data = file_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_file, field, value)
            
            db_file.UpdatedAt = datetime.utcnow()
            db.commit()
            db.refresh(db_file)
            logger.info(f"Updated file record: {file_id}")
            return db_file
        except Exception as e:
            logger.error(f"Failed to update file {file_id}: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def delete_file(db: Session, file_id: int) -> bool:
        """Delete a file record"""
        try:
            db_file = db.query(File).filter(File.FileID == file_id).first()
            if not db_file:
                return False
            
            db.delete(db_file)
            db.commit()
            logger.info(f"Deleted file record: {file_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete file {file_id}: {e}")
            db.rollback()
            raise
    
    # AI Suggestions
    @staticmethod
    def create_ai_suggestion(db: Session, suggestion_data: AISuggestionCreate) -> AISuggestion:
        """Create a new AI suggestion"""
        try:
            db_suggestion = AISuggestion(**suggestion_data.model_dump())
            db.add(db_suggestion)
            db.commit()
            db.refresh(db_suggestion)
            logger.info(f"Created AI suggestion: {db_suggestion.SuggestionID}")
            return db_suggestion
        except Exception as e:
            logger.error(f"Failed to create AI suggestion: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def get_file_suggestions(db: Session, file_id: int) -> List[AISuggestion]:
        """Get all AI suggestions for a file"""
        return db.query(AISuggestion).filter(AISuggestion.FileID == file_id).order_by(desc(AISuggestion.Timestamp)).all()
    
    @staticmethod
    def apply_suggestion(db: Session, suggestion_id: int) -> Optional[AISuggestion]:
        """Mark an AI suggestion as applied"""
        try:
            suggestion = db.query(AISuggestion).filter(AISuggestion.SuggestionID == suggestion_id).first()
            if not suggestion:
                return None
            
            suggestion.Applied = True
            suggestion.AppliedAt = datetime.utcnow()
            db.commit()
            db.refresh(suggestion)
            logger.info(f"Applied AI suggestion: {suggestion_id}")
            return suggestion
        except Exception as e:
            logger.error(f"Failed to apply suggestion {suggestion_id}: {e}")
            db.rollback()
            raise
    
    # Versions
    @staticmethod
    def create_version(db: Session, version_data: VersionCreate) -> Version:
        """Create a new version record"""
        try:
            db_version = Version(**version_data.model_dump())
            db.add(db_version)
            db.commit()
            db.refresh(db_version)
            logger.info(f"Created version record: {db_version.VersionID}")
            return db_version
        except Exception as e:
            logger.error(f"Failed to create version record: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def get_file_versions(db: Session, file_id: int) -> List[Version]:
        """Get all versions for a file"""
        return db.query(Version).filter(Version.FileID == file_id).order_by(desc(Version.Timestamp)).all()
    
    # Settings
    @staticmethod
    def get_setting(db: Session, setting_key: str) -> Optional[Setting]:
        """Get a setting by key"""
        return db.query(Setting).filter(Setting.SettingKey == setting_key).first()
    
    @staticmethod
    def update_setting(db: Session, setting_key: str, setting_update: SettingUpdate) -> Optional[Setting]:
        """Update a setting"""
        try:
            setting = db.query(Setting).filter(Setting.SettingKey == setting_key).first()
            if not setting:
                # Create new setting if it doesn't exist
                setting_data = SettingCreate(
                    SettingKey=setting_key,
                    SettingValue=setting_update.SettingValue,
                    Description=setting_update.Description
                )
                setting = Setting(**setting_data.model_dump())
                db.add(setting)
            else:
                setting.SettingValue = setting_update.SettingValue
                if setting_update.Description:
                    setting.Description = setting_update.Description
                setting.UpdatedAt = datetime.utcnow()
            
            db.commit()
            db.refresh(setting)
            logger.info(f"Updated setting: {setting_key}")
            return setting
        except Exception as e:
            logger.error(f"Failed to update setting {setting_key}: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def get_all_settings(db: Session) -> List[Setting]:
        """Get all settings"""
        return db.query(Setting).all()
    
    # Statistics and reporting
    @staticmethod
    def get_file_stats(db: Session) -> Dict[str, Any]:
        """Get file processing statistics"""
        try:
            total_files = db.query(File).count()
            pending_files = db.query(File).filter(File.Status == "pending").count()
            processing_files = db.query(File).filter(File.Status == "processing").count()
            completed_files = db.query(File).filter(File.Status == "completed").count()
            failed_files = db.query(File).filter(File.Status == "failed").count()
            
            return {
                "total_files": total_files,
                "pending": pending_files,
                "processing": processing_files,
                "completed": completed_files,
                "failed": failed_files
            }
        except Exception as e:
            logger.error(f"Failed to get file stats: {e}")
            return {"error": str(e)}
    
    @staticmethod
    def search_files(db: Session, query: str, limit: int = 50) -> List[File]:
        """Search files by name or content"""
        try:
            search_pattern = f"%{query}%"
            return db.query(File).filter(
                File.OriginalName.like(search_pattern) | 
                File.CurrentName.like(search_pattern)
            ).order_by(desc(File.TimestampAdded)).limit(limit).all()
        except Exception as e:
            logger.error(f"Failed to search files: {e}")
            return []
