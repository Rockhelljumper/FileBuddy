from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class FileStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class ChangeType(str, Enum):
    RENAME = "rename"
    MOVE = "move"
    BOTH = "both"

class AIProvider(str, Enum):
    OPENAI = "openai"

# Base schemas
class FileBase(BaseModel):
    OriginalName: str
    CurrentName: str
    Status: FileStatus = FileStatus.PENDING
    Priority: int = 0
    FileType: str
    InputPath: str
    OutputPath: Optional[str] = None

class FileCreate(FileBase):
    FileSize: Optional[int] = None
    ContentHash: Optional[str] = None

class FileUpdate(BaseModel):
    CurrentName: Optional[str] = None
    Status: Optional[FileStatus] = None
    Priority: Optional[int] = None
    OutputPath: Optional[str] = None
    TimestampProcessed: Optional[datetime] = None

class FileResponse(FileBase):
    FileID: int
    TimestampAdded: datetime
    TimestampProcessed: Optional[datetime] = None
    FileSize: Optional[int] = None
    ContentHash: Optional[str] = None
    CreatedAt: datetime
    UpdatedAt: datetime
    
    class Config:
        from_attributes = True

# AI Suggestion schemas
class AISuggestionBase(BaseModel):
    SuggestedName: Optional[str] = None
    SuggestedPath: Optional[str] = None
    Tags: Optional[str] = None
    Summary: Optional[str] = None
    RawResponse: Optional[str] = None

class AISuggestionCreate(AISuggestionBase):
    FileID: int

class AISuggestionResponse(AISuggestionBase):
    SuggestionID: int
    FileID: int
    Timestamp: datetime
    Applied: bool = False
    AppliedAt: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Version schemas
class VersionBase(BaseModel):
    PreviousName: Optional[str] = None
    PreviousPath: Optional[str] = None
    NewName: Optional[str] = None
    NewPath: Optional[str] = None
    ChangeType: ChangeType

class VersionCreate(VersionBase):
    FileID: int

class VersionResponse(VersionBase):
    VersionID: int
    FileID: int
    Timestamp: datetime
    
    class Config:
        from_attributes = True

# Setting schemas
class SettingBase(BaseModel):
    SettingKey: str
    SettingValue: str
    Description: Optional[str] = None

class SettingCreate(SettingBase):
    pass

class SettingUpdate(BaseModel):
    SettingValue: str
    Description: Optional[str] = None

class SettingResponse(SettingBase):
    SettingID: int
    UpdatedAt: datetime
    
    class Config:
        from_attributes = True

# AI Prompt schemas
class PromptUpdate(BaseModel):
    system_prompt: Optional[str] = None
    user_prompt_template: Optional[str] = None

class PromptResponse(BaseModel):
    system_prompt: str
    user_prompt_template: str

# Combined response schemas
class FileWithSuggestions(FileResponse):
    ai_suggestions: List[AISuggestionResponse] = []
    versions: List[VersionResponse] = []

# Request schemas
class UploadResponse(BaseModel):
    message: str
    files_processed: int
    files_queued: List[str]

class ProcessRequest(BaseModel):
    file_ids: Optional[List[int]] = None
    priority: Optional[int] = None

class ToggleRequest(BaseModel):
    enabled: bool

class AIProviderRequest(BaseModel):
    provider: AIProvider

# Queue job schemas
class FileProcessJob(BaseModel):
    file_id: int
    priority: int = 0
    retry_count: int = 0
