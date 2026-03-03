from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    model_provider: str = Field(default="openai", alias="MODEL_PROVIDER")
    model_name: str = Field(default="gpt-4o", alias="MODEL_NAME")
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")

    neo4j_uri: str = Field(default="bolt://localhost:7687", alias="NEO4J_URI")
    neo4j_user: str = Field(default="neo4j", alias="NEO4J_USER")
    neo4j_password: str = Field(default="neo4j", alias="NEO4J_PASSWORD")
    neo4j_database: str = Field(default="neo4j", alias="NEO4J_DATABASE")

    virustotal_api_key: str = Field(default="", alias="VIRUSTOTAL_API_KEY")
    shodan_api_key: str = Field(default="", alias="SHODAN_API_KEY")
    otx_api_key: str = Field(default="", alias="OTX_API_KEY")
    tavily_api_key: str = Field(default="", alias="TAVILY_API_KEY")

    max_iterations: int = Field(default=3, alias="MAX_ITERATIONS")
    default_chunk_size: int = Field(default=1200, alias="DEFAULT_CHUNK_SIZE")
    default_chunk_overlap: int = Field(default=200, alias="DEFAULT_CHUNK_OVERLAP")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
