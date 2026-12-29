"""Eigene Geräusche und Musik, vollständig berechnet. Dadurch keine fremden Rechte und keine Lizenzkosten."""
import wave
from pathlib import Path

import numpy as np

SR = 48000
LICENSE = "Selbst erzeugt von Viral Story Engine, frei verwendbar"


def t_(sec: float) -> np.ndarray:
    return np.arange(int(sec * SR)) / SR


def band(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    f = np.fft.rfft(x)
    q = np.fft.rfftfreq(len(x), 1 / SR)
    f[(q < lo) | (q > hi)] = 0
    y = np.fft.irfft(f, len(x))
    return y / (np.abs(y).max() + 1e-9)


def noise(sec: float, lo: float, hi: float, r) -> np.ndarray:
    return band(r.normal(size=int(sec * SR)), lo, hi)


def fade(x: np.ndarray, a: float = 0.05, b: float = 0.2) -> np.ndarray:
    x = x.copy()
    n, m = min(len(x) // 2, int(a * SR)), min(len(x) // 2, int(b * SR))
    if n:
        x[:n] *= np.linspace(0, 1, n)
    if m:
        x[-m:] *= np.linspace(1, 0, m)
    return x


def place(parts: list[tuple[float, np.ndarray]], sec: float) -> np.ndarray:
    out = np.zeros(int(sec * SR))
    for at, x in parts:
        i = int(at * SR)
        n = min(len(x), len(out) - i)
        if n > 0:
            out[i : i + n] += x[:n]
    return out


def sound(kind: str, sec: float, seed: int = 1) -> tuple[np.ndarray, float]:
    """Liefert Mono-Signal und empfohlene Lautstärke. Einmalige Geräusche liegen am Anfang der Szene."""
    r = np.random.default_rng(seed)
    sec = max(0.6, sec)
    if kind == "schritte":
        step = lambda: noise(0.16, 90, 1500, r) * np.exp(-t_(0.16) * 34)  # noqa: E731
        return place([(0.15 + i * 0.58 + r.uniform(-0.02, 0.02), step()) for i in range(int(min(sec, 5) / 0.58))], sec), 0.34
    if kind == "tuer":
        u = t_(1.1)
        creak = np.sign(np.sin(2 * np.pi * np.cumsum(38 + 30 * np.sin(2 * np.pi * 0.8 * u)) / SR)) * noise(1.1, 500, 2600, r) * 0.35
        slam = noise(0.5, 45, 700, r) * np.exp(-t_(0.5) * 13)
        return place([(0.1, fade(creak, 0.2, 0.2)), (1.1, slam)], max(sec, 1.7)), 0.42
    if kind == "wind":
        n = noise(sec, 120, 900, r)
        return fade(n * (0.55 + 0.45 * np.sin(2 * np.pi * 0.17 * t_(sec)[: len(n)] + r.uniform(0, 6))), 0.6, 0.8), 0.20
    if kind == "regen":
        n = noise(sec, 900, 9000, r)
        drops = place([(q, noise(0.03, 1800, 7000, r) * np.exp(-t_(0.03) * 160)) for q in r.uniform(0, sec, int(sec * 26))], sec)
        return fade(0.55 * n + 0.5 * drops[: len(n)], 0.5, 0.7), 0.16
    if kind == "herzschlag":
        beat = lambda k: np.sin(2 * np.pi * (46 * t_(0.22) + 2.2 * (1 - np.exp(-t_(0.22) * 32)))) * np.exp(-t_(0.22) * 15) * k  # noqa: E731
        return place([(b + d, beat(k)) for b in np.arange(0.1, sec, 0.86) for d, k in ((0, 1.0), (0.24, 0.65))], sec), 0.62
    if kind == "spannung":
        d = min(sec, 4.0)
        u = t_(d)
        x = (np.sin(2 * np.pi * np.cumsum(70 + 210 * (u / d) ** 2.2) / SR) * 0.5 + noise(d, 300, 5000, r)[: len(u)] * 0.5) * (u / d) ** 2.4
        return place([(sec - d, fade(x, 0.3, 0.04))], sec), 0.30
    if kind == "schreck":
        d = 2.0
        u = t_(d)
        x = sum(np.sin(2 * np.pi * f * u + p) for f, p in ((41, 0), (58.3, 1), (87.2, 2), (311, 0), (329.6, 1))) / 5 * np.exp(-u * 2.6) + noise(d, 60, 3800, r)[: len(u)] * np.exp(-u * 11) * 0.8
        return place([(0, x)], max(sec, d)), 0.52
    if kind == "handy":
        u = t_(0.34)
        buzz = np.tanh(3 * np.sin(2 * np.pi * 158 * u)) * fade(np.ones(len(u)), 0.02, 0.04) * 0.6 + noise(0.34, 150, 1200, r)[: len(u)] * 0.2
        return place([(0.05, buzz), (0.5, buzz)], sec), 0.24
    if kind == "zug":
        clack = lambda: noise(0.09, 180, 2200, r) * np.exp(-t_(0.09) * 52)  # noqa: E731
        base = noise(sec, 40, 260, r) * 0.6
        return fade(base + place([(q + d, clack() * 0.6) for q in np.arange(0.2, sec, 1.25) for d in (0, 0.17)], sec)[: len(base)], 0.4, 0.6), 0.24
    if kind == "feuer":
        crack = place([(q, noise(0.025, 900, 8000, r) * np.exp(-t_(0.025) * 190) * r.uniform(0.3, 1)) for q in r.uniform(0, sec, int(sec * 13))], sec)
        n = noise(sec, 60, 500, r)
        return fade(0.4 * n + crack[: len(n)], 0.4, 0.5), 0.26
    if kind == "wasser":
        n = noise(sec, 200, 2400, r)
        return fade(n * (0.6 + 0.4 * np.sin(2 * np.pi * 0.33 * t_(sec)[: len(n)])), 0.5, 0.6), 0.18
    if kind == "uhr":
        tick = lambda f: np.sin(2 * np.pi * f * t_(0.03)) * np.exp(-t_(0.03) * 190) + noise(0.03, 2000, 8000, r) * np.exp(-t_(0.03) * 260) * 0.5  # noqa: E731
        return place([(q, tick(1900 if i % 2 else 1500)) for i, q in enumerate(np.arange(0.1, sec, 0.5))], sec), 0.22
    if kind == "glas":
        x = sum(np.sin(2 * np.pi * f * t_(0.9)) * np.exp(-t_(0.9) * k) for f, k in ((2100, 9), (3170, 12), (4630, 15), (6110, 20))) / 4 + noise(0.9, 2500, 12000, r) * np.exp(-t_(0.9) * 16) * 0.8
        return place([(0.05, x)], max(sec, 1)), 0.30
    if kind == "alarm":
        u = t_(min(sec, 5))
        return place([(0, fade(np.sin(2 * np.pi * np.cumsum(np.where((u * 1.6) % 1 < 0.5, 620, 830)) / SR) * 0.8, 0.05, 0.3))], sec), 0.13
    if kind == "wald":
        n = noise(sec, 2800, 5200, r)
        return fade(n * (np.sin(2 * np.pi * 21 * t_(sec)[: len(n)]) > 0.3) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.6 * t_(sec)[: len(n)])), 0.6, 0.8), 0.08
    if kind == "stadt":
        return fade(noise(sec, 50, 420, r), 0.6, 0.8), 0.20
    return fade(noise(sec, 40, 330, r) * 0.8, 0.8, 0.9), 0.17  # atmosphaere


MOODS = {  # Grundton, Akkorde (Halbtöne), Puls pro Minute, Helligkeit
    "dunkel": (36, ((0, 7, 12, 13), (-2, 5, 10, 13)), 0, 0.5),
    "spannung": (38, ((0, 7, 12, 15), (1, 8, 13, 16)), 92, 0.8),
    "geheimnis": (40, ((0, 7, 14, 15), (3, 10, 14, 17)), 0, 0.9),
    "gefuehl": (41, ((0, 7, 12, 16), (-3, 4, 9, 12)), 0, 1.0),
    "hoffnung": (43, ((0, 7, 12, 16), (5, 12, 16, 21)), 0, 1.25),
}


def music(sections: list[tuple[float, float, str]], total: float, seed: int = 1) -> np.ndarray:
    """Fortlaufende Musik; je Abschnitt (Start, Ende, Stimmung) weich überblendet. „stille" bleibt leer."""
    r = np.random.default_rng(seed)
    out = np.zeros(int(total * SR) + SR)
    merged: list[list] = []
    for a, b, m in sections:
        if merged and merged[-1][2] == m:
            merged[-1][1] = b
        else:
            merged.append([a, b, m])
    for a, b, m in merged:
        if m not in MOODS:
            continue
        root, chords, bpm, bright = MOODS[m]
        d = b - a + 0.9
        u = t_(d)
        x = np.zeros(len(u))
        bar = 5.2
        for k in range(int(d / bar) + 1):
            s, e = int(k * bar * SR), min(len(u), int((k * bar + bar + 1.2) * SR))
            if s >= e:
                break
            v = u[s:e]
            seg = np.zeros(len(v))
            for h in chords[k % len(chords)]:
                f = 440 * 2 ** ((root + h - 69) / 12)
                for det in (-0.12, 0.13):
                    seg += sum(np.sin(2 * np.pi * (f + det) * n * v + r.uniform(0, 6)) * (bright**n) / n**2.1 for n in (1, 2, 3, 4))
            x[s:e] += fade(seg, 1.1, 1.2)
        x /= np.abs(x).max() + 1e-9
        if bpm:
            hit = np.sin(2 * np.pi * (48 * t_(0.3) + 3 * (1 - np.exp(-t_(0.3) * 26)))) * np.exp(-t_(0.3) * 12)
            x = 0.75 * x + place([(q, hit * 0.55) for q in np.arange(0, d, 60 / bpm)], d)[: len(x)]
        i = int(max(0, a - 0.45) * SR)
        n = min(len(x), len(out) - i)
        out[i : i + n] += fade(x, 0.9, 0.9)[:n]
    return out[: int(total * SR)]


def duck(voice: np.ndarray, floor: float = 0.32) -> np.ndarray:
    """Hüllkurve, die Musik und Atmosphäre leiser macht, solange gesprochen wird."""
    step = SR // 100
    n = len(voice) // step + 1
    rms = np.sqrt(np.array([np.mean(voice[i * step : (i + 1) * step] ** 2) if (i + 1) * step <= len(voice) else 0 for i in range(n)]))
    on = (rms > 0.012).astype(float)
    env, g = np.empty(n), 1.0
    for i, a in enumerate(on):
        goal = floor if a else 1.0
        g += (goal - g) * (0.22 if goal < g else 0.035)
        env[i] = g
    return np.interp(np.arange(len(voice)), np.arange(n) * step, env)


def write_wav(path: Path, x: np.ndarray) -> None:
    ch = 1 if x.ndim == 1 else x.shape[1]
    with wave.open(str(path), "wb") as f:
        f.setnchannels(ch)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def read_wav(path: Path) -> np.ndarray:
    """Liest 48-kHz-Mono-WAV."""
    with wave.open(str(path), "rb") as f:
        if f.getframerate() != SR or f.getnchannels() != 1:
            raise ValueError(f"Unerwartetes Audioformat: {path.name}")
        return np.frombuffer(f.readframes(f.getnframes()), "<i2").astype(np.float64) / 32768
