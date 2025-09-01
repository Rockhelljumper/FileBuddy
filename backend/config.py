import os
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # File paths
    input_folder: str = os.getenv("INPUT_FOLDER", "./input")
    output_folder: str = os.getenv("OUTPUT_FOLDER", "./output")
    temp_folder: str = os.getenv("TEMP_FOLDER", "./temp")
    
    # Database configuration
    mssql_server: str = os.getenv("MSSQL_SERVER", "localhost")
    mssql_user: str = os.getenv("MSSQL_USER", "sa")
    mssql_password: str = os.getenv("MSSQL_PASSWORD", "FileBuddy123!")
    mssql_db: str = os.getenv("MSSQL_DB", "Filebuddy")
    mssql_port: int = int(os.getenv("MSSQL_PORT", "1433"))
    
    # Redis configuration
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # AI configuration
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    
    # Application settings
    auto_apply_suggestions: bool = os.getenv("AUTO_APPLY_SUGGESTIONS", "false").lower() == "true"
    continuous_monitoring: bool = os.getenv("CONTINUOUS_MONITORING", "true").lower() == "true"
    default_priority: int = int(os.getenv("DEFAULT_PRIORITY", "0"))
    
    # Queue settings
    max_workers: int = int(os.getenv("MAX_WORKERS", "4"))
    queue_timeout: int = int(os.getenv("QUEUE_TIMEOUT", "300"))
    
    @property
    def database_url(self) -> str:
        return f"mssql+pyodbc://{self.mssql_user}:{self.mssql_password}@{self.mssql_server}:{self.mssql_port}/{self.mssql_db}?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes"
    
    class Config:
        env_file = ".env"

settings = Settings()
