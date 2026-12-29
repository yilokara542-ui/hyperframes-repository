"""Sprachausgabe: ElevenLabs (Produktion), eSpeak NG (kostenlose Teststimme) und Mock (nur für Tests)."""
import base64
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np

from ..config import get_settings
from ..errors import AppError, NotConfigured
from ..media import dsp
from ..media.ffmpeg import run
from .base import TTSProvider, VoiceResult
from .http import request

# Sprechweise je Stimmtyp und Szenenton: (Stabilität, Stil). Weniger Stabilität = lebendiger.
PRESET = {"mann": (0.45, 0.30), "frau": (0.45, 0.30), "ruhig": (0.65, 0.10), "dramatisch": (0.32, 0.55), "emotional": (0.35, 0.45), "geheimnisvoll": (0.50, 0.35)}
TONE = {"ruhig": (0.08, -0.05), "angespannt": (-0.03, 0.05), "panisch": (-0.12, 0.15), "traurig": (0.03, 0.05), "warm": (0.05, 0.0)}


def even_words(text: str, start: float, end: float) -> list[dict]:
    """Geschätzte Wortzeiten nach Silbenlänge, wenn der Anbieter keine liefert."""
    words = text.split()
    weight = [len(re.sub(r"\W", "", w)) + 1.6 + (2.8 if w[-1] in ".!?…" else 1.2 if w[-1] in ",;:" else 0) for w in words]
    t, k, out = start, (end - start) / max(1e-6, sum(weight)), []
    for w, g in zip(words, weight):
        out.append({"text": w, "start": round(t, 3), "end": round(t + g * k * 0.92, 3)})
        t += g * k
    return out


def trim(path: Path) -> tuple[float, float]:
    """Schneidet Stille ab. Liefert (abgeschnittener Anfang, neue Länge)."""
    x = dsp.read_wav(path)
    loud = np.flatnonzero(np.abs(x) > 0.008)
    if not len(loud):
        raise AppError("Die Stimme ist stumm.", "Bitte die Stimme neu erzeugen.")
    a, b = max(0, loud[0] - int(0.03 * dsp.SR)), min(len(x), loud[-1] + int(0.10 * dsp.SR))
    dsp.write_wav(path, x[a:b])
    return a / dsp.SR, (b - a) / dsp.SR


class ElevenLabsTTS(TTSProvider):
    name = "elevenlabs"
    BASE = "https://api.elevenlabs.io"

    def __init__(self) -> None:
        s = get_settings()
        if not s.elevenlabs_api_key:
            raise NotConfigured("ElevenLabs ist noch nicht verbunden.", "Trage ELEVENLABS_API_KEY in die Datei .env ein und starte die Anwendung neu.")
        self.head, self.model = {"xi-api-key": s.elevenlabs_api_key}, s.elevenlabs_model

    def voices(self) -> list[dict]:
        d = request("ElevenLabs", "GET", f"{self.BASE}/v2/voices", headers=self.head, params={"page_size": 100}).json()
        return [{"id": v["voice_id"], "name": v["name"], "labels": v.get("labels") or {}, "preview": v.get("preview_url")} for v in d.get("voices", [])]

    def speak(self, text, target, language, preset, voice_id, speed, tone, before, after) -> VoiceResult:
        if not voice_id:
            raise NotConfigured("Für diesen Stimmtyp ist noch keine Stimme ausgewählt.", "Wähle unter „Voice-over“ eine ElevenLabs-Stimme aus.")
        st, style = PRESET.get(preset, PRESET["mann"])
        ds, dy = TONE.get(tone, (0, 0))
        body = {"text": text, "model_id": self.model, "previous_text": before[-300:] or None, "next_text": after[:300] or None,
                "voice_settings": {"stability": round(min(1, max(0, st + ds)), 2), "similarity_boost": 0.8, "style": round(min(1, max(0, style + dy)), 2), "speed": round(min(1.2, max(0.7, speed)), 2), "use_speaker_boost": True}}
        r = request("ElevenLabs", "POST", f"{self.BASE}/v1/text-to-speech/{voice_id}/with-timestamps", headers=self.head, params={"output_format": "mp3_44100_128"}, json={k: v for k, v in body.items() if v is not None}).json()
        mp3 = target.with_suffix(".mp3")
        mp3.write_bytes(base64.b64decode(r["audio_base64"]))
        run(["-i", str(mp3), "-ar", str(dsp.SR), "-ac", "1", "-c:a", "pcm_s16le", str(target)], "Die Umwandlung der Stimme")
        mp3.unlink()
        cut, sec = trim(target)
        return VoiceResult(sec, self._words(r.get("alignment"), cut) or even_words(text, 0, sec), len(text))

    @staticmethod
    def _words(a: dict | None, cut: float) -> list[dict]:
        if not a:
            return []
        out, cur = [], None
        for c, s, e in zip(a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]):
            if c.isspace():
                cur = None
            elif cur is None:
                cur = {"text": c, "start": round(max(0, s - cut), 3), "end": round(max(0, e - cut), 3)}
                out.append(cur)
            else:
                cur["text"] += c
                cur["end"] = round(max(0, e - cut), 3)
        return out


class EspeakTTS(TTSProvider):
    """Computerstimme zum Testen von Ablauf und Tempo. Nicht für Veröffentlichungen gedacht."""

    name = "espeak"
    paid = False
    VOICE = {"mann": ("m3", 38), "frau": ("f3", 55), "ruhig": ("m7", 32), "dramatisch": ("m2", 44), "emotional": ("f2", 58), "geheimnisvoll": ("m5", 26)}

    def __init__(self) -> None:
        self.exe = shutil.which("espeak-ng")
        if not self.exe:
            raise NotConfigured("Die kostenlose Teststimme ist nicht installiert.", "Installiere „espeak-ng“ oder verbinde ElevenLabs.")

    def speak(self, text, target, language, preset, voice_id, speed, tone, before, after) -> VoiceResult:
        v, pitch = self.VOICE.get(preset, self.VOICE["mann"])
        raw = target.with_suffix(".raw.wav")
        r = subprocess.run([self.exe, "-v", f"{'de' if language == 'de' else 'en-us'}+{v}", "-s", str(round(168 * speed)), "-p", str(pitch), "-g", "2", "-w", str(raw), "--stdin"], input=text, capture_output=True, text=True)
        if r.returncode:
            raise AppError("Die Teststimme konnte nicht erzeugt werden.", r.stderr[-200:])
        run(["-i", str(raw), "-ar", str(dsp.SR), "-ac", "1", "-c:a", "pcm_s16le", str(target)], "Die Umwandlung der Stimme")
        raw.unlink()
        _, sec = trim(target)
        return VoiceResult(sec, even_words(text, 0, sec))


class MockTTS(TTSProvider):
    """Leiser Ton in realistischer Länge, nur für automatische Tests."""

    name = "mock"
    paid = False

    def speak(self, text, target, language, preset, voice_id, speed, tone, before, after) -> VoiceResult:
        sec = max(0.6, len(text.split()) * 0.38 / speed)
        u = dsp.t_(sec)
        dsp.write_wav(target, 0.12 * np.sin(2 * np.pi * 180 * u) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * u)))
        return VoiceResult(sec, even_words(text, 0, sec))
