import os

from dotenv import load_dotenv
from pydantic_settings import SettingsConfigDict, BaseSettings

load_dotenv()

class Settings(BaseSettings):
    database_uri: str = os.getenv("DATABASE_URI")

    riot_api_key: str = os.getenv("RIOT_API_KEY")
    riot_platform: str = os.getenv("RIOT_PLATFORM")
    riot_region: str = os.getenv("RIOT_REGION")
    default_match_depth: int = os.getenv("DEFAULT_MATCH_DEPTH")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

settings = Settings()