from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "E-commerce Product Insight Agent"
    api_prefix: str = "/api"
    debug: bool = False
    database_url: str = Field(
        default=f"sqlite:///{(ROOT_DIR / 'backend' / 'insight_agent.db').as_posix()}",
    )
    allowed_origins: list[str] = ["http://localhost:3000"]
    llm_provider: str = "deepseek"
    deepseek_api_key: str | None = None
    deepseek_model: str = "deepseek-chat"
    deepseek_base_url: str = "https://api.deepseek.com"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    enable_sentence_transformers: bool = False
    sentence_transformer_model: str = "all-MiniLM-L6-v2"
    min_reviews_for_analysis: int = 8
    demo_data_glob: str = "data/*.csv"

    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
