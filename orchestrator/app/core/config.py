from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    PROJECT_NAME: str = "Spotify BotFarm"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/botfarm"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7
    
    MAX_WORKERS: int = 10
    TASK_TIMEOUT: int = 300 
    RETRY_COUNT: int = 3
    
    # Spotify
    SPOTIFY_API_BASE: str = "https://api.spotify.com/v1"
    
    PROXY_CHECK_URL: str = "http://httpbin.org/ip"
    PROXY_TIMEOUT: int = 10
    
    class Config:
        env_file = ".env"

settings = Settings()