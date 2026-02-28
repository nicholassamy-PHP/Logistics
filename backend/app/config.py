from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "LogiTrack Americas"
    APP_VERSION: str = "1.0.0"
    DATABASE_URL: str = "sqlite:///./logitrack.db"
    SECRET_KEY: str = "change-me-in-production-use-env-variable"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    CORS_ORIGINS: str = ""
    AI_PROVIDER: str = "openai"
    AI_API_KEY: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
