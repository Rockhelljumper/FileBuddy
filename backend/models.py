from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, BigInteger, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
from datetime import datetime
from typing import Optional

class File(Base):
    __tablename__ = "Files"
    
    FileID = Column(Integer, primary_key=True, index=True, autoincrement=True)
    OriginalName = Column(String(255), nullable=False)
    CurrentName = Column(String(255), nullable=False)
    Status = Column(String(50), nullable=False, default="pending")
    Priority = Column(Integer, nullable=False, default=0)
    FileType = Column(String(50), nullable=False)
    InputPath = Column(String(500), nullable=False)
    OutputPath = Column(String(500), nullable=True)
    TimestampAdded = Column(DateTime, nullable=False, default=func.now())
    TimestampProcessed = Column(DateTime, nullable=True)
    FileSize = Column(BigInteger, nullable=True)
    ContentHash = Column(String(64), nullable=True)
    CreatedAt = Column(DateTime, nullable=False, default=func.now())
    UpdatedAt = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())
    
    # Relationships
    ai_suggestions = relationship("AISuggestion", back_populates="file", cascade="all, delete-orphan")
    versions = relationship("Version", back_populates="file", cascade="all, delete-orphan")

class AISuggestion(Base):
    __tablename__ = "AISuggestions"
    
    SuggestionID = Column(Integer, primary_key=True, index=True, autoincrement=True)
    FileID = Column(Integer, ForeignKey("Files.FileID", ondelete="CASCADE"), nullable=False)
    SuggestedName = Column(String(255), nullable=True)
    SuggestedPath = Column(String(500), nullable=True)
    Tags = Column(String(1000), nullable=True)
    Summary = Column(Text, nullable=True)
    RawResponse = Column(Text, nullable=True)
    Timestamp = Column(DateTime, nullable=False, default=func.now())
    Applied = Column(Boolean, nullable=False, default=False)
    AppliedAt = Column(DateTime, nullable=True)
    
    # Relationships
    file = relationship("File", back_populates="ai_suggestions")

class Version(Base):
    __tablename__ = "Versions"
    
    VersionID = Column(Integer, primary_key=True, index=True, autoincrement=True)
    FileID = Column(Integer, ForeignKey("Files.FileID", ondelete="CASCADE"), nullable=False)
    PreviousName = Column(String(255), nullable=True)
    PreviousPath = Column(String(500), nullable=True)
    NewName = Column(String(255), nullable=True)
    NewPath = Column(String(500), nullable=True)
    ChangeType = Column(String(50), nullable=False)  # 'rename', 'move', 'both'
    Timestamp = Column(DateTime, nullable=False, default=func.now())
    
    # Relationships
    file = relationship("File", back_populates="versions")

class Setting(Base):
    __tablename__ = "Settings"
    
    SettingID = Column(Integer, primary_key=True, index=True, autoincrement=True)
    SettingKey = Column(String(100), nullable=False, unique=True)
    SettingValue = Column(Text, nullable=False)
    Description = Column(String(500), nullable=True)
    UpdatedAt = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())
