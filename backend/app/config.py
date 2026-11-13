from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional

class Settings(BaseSettings):
    DATABASE_URL: str = Field("sqlite:///./sql_app.db", env="DATABASE_URL")
    VIRUSTOTAL_API_KEY: Optional[str] = Field(None, env="VIRUSTOTAL_API_KEY")
    PHISHTANK_API_KEY: Optional[str] = Field(None, env="PHISHTANK_API_KEY")
    URLSCAN_API_KEY: Optional[str] = Field(None, env="URLSCAN_API_KEY")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
