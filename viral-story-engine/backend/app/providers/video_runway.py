"""Runway Bild-zu-Video (offizielle API). Bewegt Figuren und Umgebung, kostet pro Sekunde."""
import base64
import io
import math
import time

import httpx
from PIL import Image

from ..config import get_settings
from ..errors import NotConfigured, ProviderError
from .base import ClipRequest, ClipResult, VideoProvider
from .http import request

BASE, VERSION, CREDIT_USD = "https://api.dev.runwayml.com/v1", "2024-11-06", 0.01
MOVE_TEXT = {"zoom_rein": "slow push in", "zoom_raus": "slow pull back", "schwenk_links": "slow pan left", "schwenk_rechts": "slow pan right", "fahrt_hoch": "slow crane up", "fahrt_runter": "slow crane down", "handkamera": "subtle handheld camera", "ruhig": "locked-off camera"}
EFFECT_TEXT = {"regen": "rain falling", "schnee": "snow falling", "nebel": "drifting fog", "feuer": "flickering fire light", "staub": "floating dust", "lichtflackern": "flickering lamp", "blitz": "distant lightning"}


class RunwayVideo(VideoProvider):
    name = "runway"

    def __init__(self) -> None:
        s = get_settings()
        if not s.runway_api_key:
            raise NotConfigured("Die KI-Animation ist noch nicht verbunden.", "Trage RUNWAY_API_KEY in die Datei .env ein oder nutze die kostenlose Animation „Lokal“.")
        self.model = s.runway_model
        self.head = {"Authorization": f"Bearer {s.runway_api_key}", "X-Runway-Version": VERSION}

    def billed_seconds(self, seconds: float) -> float:
        return float(min(10, max(5 if self.model == "gen4_turbo" else 2, math.ceil(seconds))))

    def animate(self, r: ClipRequest) -> ClipResult:
        buf = io.BytesIO()
        Image.open(r.image).convert("RGB").resize((720, 1280), Image.LANCZOS).save(buf, "JPEG", quality=90)
        fx = ", ".join(EFFECT_TEXT[e] for e in r.effects if e in EFFECT_TEXT)
        text = f"{MOVE_TEXT.get(r.move, 'locked-off camera')}. {r.instruction}. {fx}. Keep face, clothing and proportions unchanged."[:1000]
        dur = int(self.billed_seconds(r.seconds))
        body = {"model": self.model, "promptImage": "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(), "promptText": text, "ratio": "720:1280", "duration": dur}
        # Nur ein Versuch: Ein wiederholter Auftrag würde doppelt abgerechnet
        task = request("Runway", "POST", f"{BASE}/image_to_video", headers=self.head, json=body, attempts=1).json()["id"]
        start = time.time()
        while True:
            time.sleep(5)
            if r.on_progress:
                r.on_progress(min(0.95, (time.time() - start) / 120))  # wirft JobCancelled, wenn der Nutzer abbricht
            d = request("Runway", "GET", f"{BASE}/tasks/{task}", headers=self.head).json()
            if d["status"] == "SUCCEEDED":
                break
            if d["status"] in ("FAILED", "CANCELLED"):
                raise ProviderError("Runway konnte diese Szene nicht animieren.", str(d.get("failure") or "Anderes Bild oder andere Bewegung versuchen.")[:300])
            if time.time() - start > 900:
                raise ProviderError("Runway braucht zu lange für diese Szene.", f"Auftrag {task}. Bitte später erneut versuchen.")
        with httpx.stream("GET", d["output"][0], timeout=180, follow_redirects=True) as s:
            s.raise_for_status()
            with open(r.target, "wb") as f:
                for part in s.iter_bytes():
                    f.write(part)
        credits = (d.get("cost") or {}).get("credits")
        return ClipResult(billed_seconds=dur, cost=credits * CREDIT_USD if credits is not None else None, meta={"task": task, "model": self.model})
