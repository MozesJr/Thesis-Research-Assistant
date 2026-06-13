"""Application configuration loaded from environment variables."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    app_name: str = "Thesis Research Assistant"
    app_env: str = "development"
    debug: bool = True

    # Database
    database_url: str = "sqlite:///./data/app.db"

    # Storage
    pdf_storage_dir: str = "./storage/pdfs"
    image_storage_dir: str = "./storage/images"
    chroma_persist_dir: str = "./storage/chroma_db"

    # Embedding
    embedding_provider: str = "local"  # "local" | "openai"
    embedding_model_local: str = "all-MiniLM-L6-v2"
    embedding_model_openai: str = "text-embedding-3-small"

    # LLM
    llm_provider: str = "ollama"  # "openai" | "anthropic" | "ollama"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-6"
    ollama_base_url: str = "http://host.docker.internal:11434"
    ollama_model: str = "llama3.1"

    # Multimodal
    enable_multimodal: bool = True
    clip_model_name: str = "ViT-B-32"
    clip_pretrained: str = "openai"
    enable_vision_captioning: bool = False

    # Chunking
    chunk_size: int = 1000
    chunk_overlap: int = 200

    # CORS
    cors_origins: str = "http://localhost:9000,http://127.0.0.1:9000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()