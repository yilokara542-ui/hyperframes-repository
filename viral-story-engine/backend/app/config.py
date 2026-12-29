"""Zentrale Konfiguration. Zugangsdaten kommen ausschließlich aus Umgebungsvariablen oder .env."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(ROOT.parent / ".env", ROOT / ".env"), extra="ignore", env_ignore_empty=True)

    database_url: str = "postgresql+psycopg://vse:vse@localhost:5432/vse"
    redis_url: str = "redis://localhost:6379/0"
    job_backend: str = "celery"  # celery | thread (ohne Redis, für Entwicklung und Tests)
    media_dir: Path = ROOT.parent / "data" / "media"
    app_api_token: str = ""  # gesetzt: jede Anfrage braucht "Authorization: Bearer <token>"
    log_level: str = "INFO"

    # Vorauswahl der Anbieter; "auto" nimmt den echten Anbieter, sobald sein Schlüssel gesetzt ist
    llm_provider: str = "auto"  # auto | anthropic | mock
    image_provider: str = "auto"  # auto | openai | mock
    video_provider: str = "local"  # local | runway  (runway kostet pro Sekunde, daher nie automatisch)
    tts_provider: str = "auto"  # auto | elevenlabs | espeak | mock

    anthropic_api_key: str = ""
    claude_model: str = "claude-opus-5-6"
    openai_api_key: str = ""
    openai_image_model: str = "gpt-image-2.6-sunburst"
    openai_image_quality: str = "medium"
    runway_api_key: str = ""
    runway_model: str = "gen4_turbo"
    elevenlabs_api_key: str = ""
    elevenlabs_model: str = "eleven_multilingual_v2"
    tiktok_access_token: str = ""

    # Preise in US-Dollar für die Kostenschätzung. Preise ändern sich: bitte mit dem eigenen Tarif abgleichen.
    price_llm_input_per_mtok: float = 4.0
    price_llm_output_per_mtok: float = 20.0
    price_image: float = 0.06
    price_video_second: float = 0.05
    price_tts_per_1k_chars: float = 0.17


@lru_cache
def get_settings() -> Settings:
    return Settings()
