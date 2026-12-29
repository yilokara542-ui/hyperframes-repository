"""Wählt Anbieter aus: erst die Einstellung der Geschichte, dann die der Anwendung, dann „auto"."""
import shutil

from ..config import get_settings
from ..errors import AppError
from .image_mock import MockImage
from .image_openai import OpenAIImage
from .llm_anthropic import AnthropicLLM
from .llm_mock import MockLLM
from .tts import ElevenLabsTTS, EspeakTTS, MockTTS
from .video_local import LocalVideo
from .video_runway import RunwayVideo

PROVIDERS = {
    "llm": {"anthropic": AnthropicLLM, "mock": MockLLM},
    "image": {"openai": OpenAIImage, "mock": MockImage},
    "video": {"local": LocalVideo, "runway": RunwayVideo},
    "tts": {"elevenlabs": ElevenLabsTTS, "espeak": EspeakTTS, "mock": MockTTS},
}
LABEL = {
    ("llm", "anthropic"): "Claude", ("llm", "mock"): "Demo-Autor (ohne KI)", ("image", "openai"): "OpenAI Bilder", ("image", "mock"): "Platzhalterbilder",
    ("video", "local"): "Lokale Kamerafahrten", ("video", "runway"): "Runway", ("tts", "elevenlabs"): "ElevenLabs", ("tts", "espeak"): "Teststimme (Computer)", ("tts", "mock"): "Testton",
}


def resolve(kind: str, choice: str | None) -> str:
    s = get_settings()
    name = choice or getattr(s, f"{kind}_provider")
    if name == "auto":
        name = {
            "llm": "anthropic" if s.anthropic_api_key else "mock", "image": "openai" if s.openai_api_key else "mock", "video": "local",
            "tts": "elevenlabs" if s.elevenlabs_api_key else "espeak" if shutil.which("espeak-ng") else "mock",
        }[kind]
    if name not in PROVIDERS[kind]:
        raise AppError(f"Unbekannter Anbieter „{name}“.", "Erlaubt: " + ", ".join(PROVIDERS[kind]))
    return name


def get(kind: str, choice: str | None = None):
    return PROVIDERS[kind][resolve(kind, choice)]()


def status() -> dict:
    """Für die Oberfläche: was ist verbunden, was fehlt. Schlüssel selbst werden nie ausgegeben."""
    s = get_settings()
    ready = {("llm", "anthropic"): bool(s.anthropic_api_key), ("image", "openai"): bool(s.openai_api_key), ("video", "runway"): bool(s.runway_api_key), ("tts", "elevenlabs"): bool(s.elevenlabs_api_key), ("tts", "espeak"): bool(shutil.which("espeak-ng"))}
    env = {("llm", "anthropic"): "ANTHROPIC_API_KEY", ("image", "openai"): "OPENAI_API_KEY", ("video", "runway"): "RUNWAY_API_KEY", ("tts", "elevenlabs"): "ELEVENLABS_API_KEY"}
    out = {k: [{"id": n, "label": LABEL[k, n], "paid": c.paid, "ready": ready.get((k, n), True), "env": env.get((k, n), "")} for n, c in v.items() if n != "mock" or k != "tts"] for k, v in PROVIDERS.items()}
    out["tiktok"] = [{"id": "tiktok", "label": "TikTok-Statistik", "paid": False, "ready": bool(s.tiktok_access_token), "env": "TIKTOK_ACCESS_TOKEN"}]
    return out
