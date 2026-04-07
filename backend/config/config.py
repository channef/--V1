from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "公文格式智能校验系统"
    APP_VERSION: str = "1.0.0"
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///./document_validation.db"
    
    # JWT配置
    SECRET_KEY: str = "your-secret-key-here"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # AI服务配置
    AI_API_URL: str = "http://localhost:8001/api/ai"
    AI_API_KEY: str = "your-ai-api-key-here"
    
    # 文件存储配置
    UPLOAD_DIR: str = "./uploads"
    TEMPLATE_DIR: str = "./templates"
    
    # 规则库文件路径
    RULES_MASTER_PATH: str = "./data/rules_master.json"
    TEMPLATE_FINGERPRINTS_PATH: str = "./data/template_fingerprints.json"
    
    class Config:
        env_file = ".env"

settings = Settings()
