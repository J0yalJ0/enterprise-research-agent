from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings

ROOT_DIR = Path(__file__).resolve().parents[1].parent
ENV_FILE = ROOT_DIR / ".env"


class Settings(BaseSettings):
    fmp_api_key: Optional[str] = Field(None, env="FMP_API_KEY")
    fmp_timeout_seconds: float = 10.0
    fmp_max_retries: int = 3
    fmp_retry_backoff_seconds: float = 1.5

    class Config:
        env_file = str(ENV_FILE)
        env_file_encoding = "utf-8"


settings = Settings()
