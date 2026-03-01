from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # JWT Configuration
    JWT_SECRET_KEY: str = "dev-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 1440
    
    # Environment
    ENVIRONMENT: str = "development"
    
    # AWS Configuration (Phase 2)
    AWS_REGION: str = "us-east-1"
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    
    # Cognito Configuration (Phase 2)
    COGNITO_USER_POOL_ID: Optional[str] = None
    COGNITO_CLIENT_ID: Optional[str] = None
    
    # DynamoDB Configuration (Phase 2)
    DYNAMODB_USERS_TABLE: str = "devsprint-users-dev"
    DYNAMODB_PROJECTS_TABLE: str = "devsprint-projects-dev"
    DYNAMODB_DIAGRAMS_TABLE: str = "devsprint-diagrams-dev"
    DYNAMODB_DEBUG_SESSIONS_TABLE: str = "devsprint-debug-sessions-dev"
    DYNAMODB_RATE_LIMITS_TABLE: str = "devsprint-rate-limits-dev"
    
    # S3 Configuration (Phase 2)
    S3_STORAGE_BUCKET: str = "devsprint-storage-dev"
    
    # Bedrock Configuration (Phase 3)
    BEDROCK_MODEL_ID: str = "anthropic.claude-3-sonnet-20240229-v1:0"
    
    # WebSocket Configuration
    WS_HEARTBEAT_INTERVAL: int = 30
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": True
    }


settings = Settings()
