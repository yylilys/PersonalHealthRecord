from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # 阿里云配置
    ALIBABA_CLOUD_ACCESS_KEY_ID: Optional[str] = None
    ALIBABA_CLOUD_ACCESS_KEY_SECRET: Optional[str] = None
    ALIBABA_CLOUD_OSS_BUCKET: Optional[str] = None
    ALIBABA_CLOUD_OSS_ENDPOINT: Optional[str] = None
    
    # 百炼大模型配置
    BAI_LIAN_API_KEY: Optional[str] = None
    
    # 应用配置
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    
    # 向量存储配置（临时）
    VECTOR_STORE_PATH: str = "./vector_store"
    
    # 文档处理配置
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: set = {"txt", "json"}
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8"
    }

# 创建全局配置实例
settings = Settings()
