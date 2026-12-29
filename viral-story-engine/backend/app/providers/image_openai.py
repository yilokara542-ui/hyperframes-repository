"""OpenAI Images API. Mit Referenzbildern über /images/edits (Figuren bleiben gleich), sonst /images/generations."""
import base64
import io
from pathlib import Path

from PIL import Image

from ..config import get_settings
from ..errors import NotConfigured, ProviderError
from .base import ImageProvider
from .http import request

BASE = "https://api.openai.com/v1"


def fit_vertical(img: Image.Image, w: int = 1080, h: int = 1920) -> Image.Image:
    """Schneidet mittig auf 9:16 zu und skaliert auf volle Auflösung."""
    img = img.convert("RGB")
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


class OpenAIImage(ImageProvider):
    name = "openai"

    def __init__(self) -> None:
        s = get_settings()
        if not s.openai_api_key:
            raise NotConfigured("Die Bildgenerierung ist noch nicht verbunden.", "Trage OPENAI_API_KEY in die Datei .env ein und starte die Anwendung neu.")
        self.key, self.model, self.quality = s.openai_api_key, s.openai_image_model, s.openai_image_quality

    def generate(self, prompt: str, target: Path, references: list[Path], context: dict) -> None:
        head = {"Authorization": f"Bearer {self.key}"}
        body = {"model": self.model, "prompt": prompt, "size": "1024x1536", "quality": self.quality, "n": 1}
        if references:
            files = [("image[]", (p.name, p.read_bytes(), "image/png")) for p in references[:8]]
            note = "\nThe reference images show the characters. Keep face, hair, clothing and proportions identical."
            r = request("OpenAI", "POST", f"{BASE}/images/edits", headers=head, data={**body, "prompt": prompt + note, "n": "1"}, files=files, timeout=300)
        else:
            r = request("OpenAI", "POST", f"{BASE}/images/generations", headers=head, json=body, timeout=300)
        data = (r.json().get("data") or [{}])[0].get("b64_json")
        if not data:
            raise ProviderError("OpenAI hat kein Bild geliefert.", "Formuliere die Bildbeschreibung anders und versuche es erneut.")
        fit_vertical(Image.open(io.BytesIO(base64.b64decode(data)))).save(target, "PNG")
