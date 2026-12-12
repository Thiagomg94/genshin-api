"""Configurações da aplicação."""
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal


BASE_DIR = Path(__file__).resolve().parents[1]

class Settings(BaseSettings):
    """Configurações da aplicação."""
    
    app_name: str = "Genshin Impact API"
    app_version: str = "0.1.0"
    app_description: str = "API que retorna dados de personagens de Genshin Impact."
    app_version_api: str = "/api/v1"
    characters_data_path: Path = BASE_DIR / "data" / "characters.json"
    max_text_length: int = 50
    rate_limit: str = "60/minute"
    rate_limit_enabled: bool = True
    database_url: str = f"sqlite:///{(BASE_DIR / 'data' / 'characters.db').as_posix()}"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    # Limite do balde da interface(a UI chama a API pelo servidor, com um IP só)
    rate_limit_internal: str = "600/minute"
    # Segredo compartilhado com a interface. Se None, o balde interno fica desativado.
    internal_api_key: str | None = None
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()