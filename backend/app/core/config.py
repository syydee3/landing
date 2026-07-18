from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    AI_API_KEY: str = ""

    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""

    DATABASE_URL: str = ""

    class Config:
        env_file = ".env"

settings = Settings()