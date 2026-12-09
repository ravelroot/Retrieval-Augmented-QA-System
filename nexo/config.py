import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

KEEP_ALIVE = re.compile(r"-1|\d+|(\d+(\.\d+)?(h|m|s))+")
DOCUMENTS = "{FDD39AD0-238F-46AF-ADB4-6C85480369C7}"


def documents_folder() -> Path:
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes

            class Guid(ctypes.Structure):
                _fields_ = [("data1", wintypes.DWORD), ("data2", wintypes.WORD), ("data3", wintypes.WORD),
                            ("data4", ctypes.c_ubyte * 8)]

            guid = Guid()
            ctypes.oledll.ole32.CLSIDFromString(DOCUMENTS, ctypes.byref(guid))
            path = ctypes.c_wchar_p()
            ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(path))
            try:
                if path.value:
                    return Path(path.value)
            finally:
                ctypes.windll.ole32.CoTaskMemFree(path)
        except (AttributeError, OSError, ValueError):
            pass
    home = Path.home()
    for name in ("Documentos", "Documents"):
        if (home / name).is_dir():
            return home / name
    return home / "Documents"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="NEXO_", env_file=".env", env_file_encoding="utf-8", extra="ignore",
                                      validate_assignment=True)

    host: str = "127.0.0.1"
    port: int = 8000
    data_dir: Path = Path("data")
    database_url: str | None = None
    secret: str | None = None
    token_hours: int = Field(8, ge=1, le=168)
    allow_registration: bool = True
    max_upload_mb: int = Field(100, ge=1, le=2048)
    webhook_timeout: float = Field(5.0, gt=0, le=120)
    public_url: str | None = None
    whatsapp_history: int = Field(6, ge=0, le=30)
    whatsapp_timeout: float = Field(15.0, gt=0, le=120)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    log_format: Literal["texto", "json"] = "texto"
    cors_origins: str | None = None
    rate_limit: int = Field(60, ge=0, le=10000)
    retention_days: int = Field(0, ge=0, le=3650)
    allow_private_urls: bool = False
    link_timeout: float = Field(20.0, gt=0, le=120)
    require_password_change: bool = True
    backup_hours: int = Field(0, ge=0, le=720)
    backup_keep: int = Field(7, ge=1, le=90)
    widget_rate_limit: int = Field(10, ge=1, le=600)
    watch_dir: str | None = "auto"
    ready_bases: bool = True

    llm_provider: Literal["auto", "ollama", "openai", "compativel", "extrativo"] = "auto"
    llm_model: str = "auto"
    llm_temperature: float = Field(0.1, ge=0.0, le=1.0)
    llm_timeout: float = Field(90.0, gt=0, le=600)
    local_ai_auto: bool = True
    local_ai_profile: Literal["auto", "leve", "completo"] = "auto"
    local_ai_reasoning: bool = True
    local_ai_target: float = Field(35.0, ge=5, le=600)
    ollama_url: str = "http://localhost:11434"
    ollama_context: int | None = Field(None, ge=2048, le=131072)
    ollama_keep_alive: str = "30m"
    openai_base_url: str | None = None
    openai_api_key: str | None = Field(None, validation_alias=AliasChoices("NEXO_OPENAI_API_KEY", "OPENAI_API_KEY"))
    cohere_api_key: str | None = Field(None, validation_alias=AliasChoices("NEXO_COHERE_API_KEY", "COHERE_API_KEY"))

    embed_provider: Literal["huggingface", "openai", "ollama", "hash"] = "huggingface"
    embed_model: str = "intfloat/multilingual-e5-small"
    embed_query_prefix: str = "query: "
    embed_text_prefix: str = "passage: "

    vector_store: Literal["chroma", "qdrant"] = "chroma"
    collection: str = "nexo_trechos"
    chroma_host: str | None = None
    chroma_port: int = 8001
    qdrant_url: str | None = None
    qdrant_api_key: str | None = None

    reranker: Literal["huggingface", "cohere", "none"] = "huggingface"
    rerank_model: str = "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"
    cohere_model: str = "rerank-v3.5"

    chunk_size: int = Field(300, ge=128, le=4096)
    chunk_overlap: int = Field(40, ge=0, le=1024)
    top_k: int = Field(12, ge=1, le=100)
    top_n: int = Field(4, ge=1, le=20)
    min_similarity: float = Field(0.15, ge=-1.0, le=1.0)
    min_rerank_score: float = Field(0.1, ge=0.0, le=1.0)
    history_turns: int = Field(2, ge=0, le=10)
    verify_answers: bool = False

    @field_validator("database_url", "secret", "public_url", "openai_base_url", "openai_api_key", "cohere_api_key", "chroma_host",
                     "qdrant_url", "qdrant_api_key", "cors_origins", "ollama_context", mode="before")
    @classmethod
    def _blank_is_none(cls, value):
        return None if isinstance(value, str) and not value.strip() else value

    @field_validator("ollama_url", "openai_base_url", "public_url")
    @classmethod
    def _http_url(cls, value):
        if value is None:
            return value
        value = value.strip().rstrip("/")
        if not value.lower().startswith(("http://", "https://")) or len(value) < 10:
            raise ValueError("Use um endereço começando com http:// ou https://.")
        return value

    @field_validator("ollama_keep_alive", mode="before")
    @classmethod
    def _keep_alive(cls, value):
        text = str(value if value is not None else "").strip().lower().replace(" ", "")
        if not KEEP_ALIVE.fullmatch(text):
            raise ValueError("Use um tempo como 30m, 2h ou 90s; -1 mantém sempre carregado e 0 libera na hora.")
        return text

    @field_validator("llm_model", "watch_dir", mode="before")
    @classmethod
    def _strip(cls, value):
        return value.strip() if isinstance(value, str) else value

    @field_validator("log_level", mode="before")
    @classmethod
    def _upper_level(cls, value):
        return value.strip().upper() if isinstance(value, str) else value

    @property
    def cors_list(self) -> list[str]:
        if not self.cors_origins:
            return []
        return [o.strip().rstrip("/") for o in self.cors_origins.split(",") if o.strip()]

    @property
    def uses_local_ai(self) -> bool:
        return self.llm_provider == "auto" or (self.llm_provider == "ollama" and self.llm_model.lower() in ("", "auto"))

    @property
    def watch_path(self) -> Path | None:
        value = (self.watch_dir or "").strip()
        if value.lower() in ("", "nao", "não", "off", "desligado", "desligada", "false", "0"):
            return None
        if value.lower() == "auto":
            if os.environ.get("NEXO_JANELA") != "1":
                return None
            return documents_folder() / "Nexo"
        return Path(value).expanduser()

    @property
    def overrides_file(self) -> Path:
        return self.data_dir / "ajustes.json"

    @property
    def secrets_file(self) -> Path:
        return self.data_dir / "segredos.json"

    @property
    def setup_file(self) -> Path:
        return self.data_dir / "instalacao.json"

    @property
    def vectors_file(self) -> Path:
        return self.data_dir / "vetores.json"

    @property
    def backups_dir(self) -> Path:
        return self.data_dir / "backups"

    @property
    def uploads_dir(self) -> Path:
        return self.data_dir / "uploads"

    @property
    def users_file(self) -> Path:
        return self.data_dir / "usuarios.json"

    @property
    def sqlalchemy_url(self) -> str:
        return self.database_url or f"sqlite:///{(self.data_dir / 'nexo.db').as_posix()}"

    @property
    def chroma_path(self) -> Path:
        return self.data_dir / "chroma"

    @property
    def qdrant_path(self) -> Path:
        return self.data_dir / "qdrant"


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    s.data_dir.mkdir(parents=True, exist_ok=True)
    s.uploads_dir.mkdir(parents=True, exist_ok=True)
    from nexo import runtime
    runtime.apply(s)
    return s
