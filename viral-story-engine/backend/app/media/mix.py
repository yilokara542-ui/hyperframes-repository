"""Tonmischung: Stimme, Geräusche, Musik mit automatischer Absenkung."""
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import dsp


@dataclass
class SceneAudio:
    start: float
    end: float
    voice: Path | None
    sounds: list[str] = field(default_factory=list)
    mood: str = "spannung"
    lead: float = 0.0  # Sekunden zwischen Szenenbeginn und erstem Wort


def mix(scenes: list[SceneAudio], total: float, target: Path, *, music: bool, music_volume: float, sounds: bool, own_music: Path | None = None, own_sounds: dict[str, Path] | None = None, seed: int = 1) -> None:
    n = int(total * dsp.SR)
    voice, fx = np.zeros(n), np.zeros((n, 2))
    for s in scenes:
        at = int((s.start + s.lead) * dsp.SR)
        if s.voice:
            x = dsp.read_wav(s.voice)[: max(0, n - at)]
            voice[at : at + len(x)] += x
    peak = np.abs(voice).max()
    if peak > 0:
        voice *= 0.82 / peak
    env = dsp.duck(voice)
    if sounds:
        for i, s in enumerate(scenes):
            for k, kind in enumerate(s.sounds[:3]):
                own = (own_sounds or {}).get(kind)
                x, gain = (dsp.read_wav(own), 0.4) if own else dsp.sound(kind, s.end - s.start, seed * 100 + i * 10 + k)
                at = int(s.start * dsp.SR)
                x = x[: max(0, n - at)]
                pan = 0.5 + 0.16 * ((i + k) % 3 - 1)
                g = 0.45 + 0.55 * env[at : at + len(x)]
                fx[at : at + len(x), 0] += x * gain * g * 2 * (1 - pan) * 0.7
                fx[at : at + len(x), 1] += x * gain * g * 2 * pan * 0.7
    bed = np.zeros(n)
    if music:
        if own_music:
            m = dsp.read_wav(own_music)
            bed = np.resize(m, n) if len(m) else bed
            bed = dsp.fade(bed / (np.abs(bed).max() + 1e-9), 0.4, 1.5)
        else:
            bed = dsp.music([(s.start, s.end, s.mood) for s in scenes], total, seed)[:n]
        bed = bed * env * 0.42 * music_volume
    out = np.stack([voice + bed, voice + np.roll(bed, 420)], 1) + fx
    dsp.write_wav(target, np.tanh(out * 1.05) * 0.95)
