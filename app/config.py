"""
配置管理模块
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    
    # Bytedesk 配置
    bytedesk_api_url: str = "http://localhost:8080"
    bytedesk_api_key: str = ""
    bytedesk_webhook_secret: str = ""
    
    # LLM 配置
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    qwen_api_key: Optional[str] = None
    llm_model: str = "qwen-2.5-72b"
    llm_base_url: Optional[str] = None
    
    # Neo4j 配置
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = ""
    
    # Milvus 配置
    milvus_host: str = "localhost"
    milvus_port: int = 19530
    milvus_collection_name: str = "legal_knowledge"
    
    # Redis 配置
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    
    # Mem0/Zep 配置
    mem0_api_key: Optional[str] = None
    zep_api_url: str = "http://localhost:8000"
    zep_api_key: Optional[str] = None
    
    # 应用配置
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"
    debug: bool = False
    
    # 安全配置
    pii_filter_enabled: bool = True
    content_safety_enabled: bool = True
    critic_score_threshold: float = 0.6
    
    # 性能配置
    max_concurrent_requests: int = 50
    ttft_target_ms: int = 1500
    max_response_time_ms: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
