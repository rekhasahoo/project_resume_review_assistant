from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_CHAT_MODEL: str = "gpt-4o-mini"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"

    # Azure OpenAI
    AZURE_OPENAI_ENDPOINT: str = ""
    AZURE_OPENAI_DEPLOYMENT: str = ""
    AZURE_OPENAI_CHAT_DEPLOYMENT: str = ""
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT: str = ""
    AZURE_OPENAI_API_VERSION: str = ""
    AZURE_OPENAI_API_KEY: str = ""

    # Auth
    JWT_SECRET_KEY: str = "change-me-in-env"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # Database
    DATABASE_URL: str = "sqlite:///./database/resume_review.db"

    # Uploads
    UPLOAD_DIR_RESUMES: str = "uploads/resumes"
    UPLOAD_DIR_JDS: str = "uploads/jds"

    # CORS
    BACKEND_CORS_ORIGINS: str = "http://localhost:3000"

    # RAG
    OCR_PROVIDER: str = "none"
    RAG_CHUNK_SIZE: int = 700
    RAG_CHUNK_OVERLAP: int = 100
    RAG_TOP_K: int = 5
    RAG_ENABLE_EVIDENCE_MATCHING: bool = True
    MIN_EXTRACTED_TEXT_LENGTH: int = 100
    VECTOR_STORE_PROVIDER: str = "chroma"
    VECTOR_STORE_PATH: str = "./database/vector_store"
    VECTOR_STORE_COLLECTION: str = "resume_review_chunks"

    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parents[2] / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.BACKEND_CORS_ORIGINS.split(",") if origin.strip()]


settings = Settings()
