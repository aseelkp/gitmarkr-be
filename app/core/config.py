fromt typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Github Bookmark API"
    
    DATABASE_URL : str = "postgresql://postgres:postgres@localhost:5432/github_bookmark"
    FRONTEND_URL : str = "http://localhost:5173"

    # Authentication
    JWT_SECRET_KEY: str = ""
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    ENVIRONMENT: str = "dev"

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
