"""Endschnitt: Szenenclips, Übergänge, Untertitel und Ton zu einem MP4 (H.264, AAC)."""
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from ..config import ROOT
from ..errors import AppError
from .ffmpeg import VideoPipe

FONTS = ROOT / "assets" / "fonts"
OVERLAP = {"schnitt": 0.0, "blende": 0.40, "schwarz": 0.50, "weiss": 0.30}


@dataclass
class ClipIn:
    path: Path
    seconds: float
    transition: str = "schnitt"  # Übergang VOR dieser Szene


def _fit(f: np.ndarray, w: int, h: int) -> np.ndarray:
    if f.shape[1] == w and f.shape[0] == h:
        return f
    s = max(w / f.shape[1], h / f.shape[0])
    f = cv2.resize(f, (round(f.shape[1] * s), round(f.shape[0] * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    y, x = (f.shape[0] - h) // 2, (f.shape[1] - w) // 2
    return np.ascontiguousarray(f[y : y + h, x : x + w])


def frames(path: Path, count: int, fps: int, w: int, h: int):
    """Genau count Bilder. Ist der Clip kürzer als die Szene, läuft er bis zu 1,5-mal langsamer und bleibt dann stehen."""
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise AppError("Ein Szenenclip konnte nicht gelesen werden.", "Bitte die Animation dieser Szene neu erzeugen.")
    src_fps, src_n = cap.get(cv2.CAP_PROP_FPS) or fps, int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    rate = src_fps / fps
    need = count * rate
    if src_n and src_n < need:
        rate = max(rate / 1.5, (src_n - 1) / max(1, count))
    last, read = None, -1
    try:
        for i in range(count):
            goal = int(i * rate)
            while read < goal:
                ok, f = cap.read()
                if not ok:
                    break
                read += 1
                last = f
                if read == goal:
                    break
            if last is None:
                raise AppError("Ein Szenenclip ist leer.", "Bitte die Animation dieser Szene neu erzeugen.")
            yield _fit(last, w, h)
    finally:
        cap.release()


def _esc(p: Path) -> str:
    return str(p).replace("\\", "/").replace(":", r"\:").replace("'", r"\'").replace(",", r"\,")


def compose(clips: list[ClipIn], audio: Path, ass: Path | None, target: Path, w: int, h: int, fps: int, preview: bool, on_progress: Callable[[float], None] | None = None) -> None:
    ends, t = [], 0.0
    for c in clips:
        t += c.seconds
        ends.append(round(t * fps))
    total = ends[-1]
    vf = f"ass='{_esc(ass)}':fontsdir='{_esc(FONTS)}'" if ass else "null"
    extra_in = ["-i", str(audio)]
    extra_out = ["-map", "0:v", "-map", "1:a", "-vf", vf, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total / fps:.3f}"]
    tail, done = None, 0
    with VideoPipe(target, w, h, fps, extra_in, extra_out, crf=26 if preview else 18, preset="veryfast" if preview else "medium") as out:
        for i, c in enumerate(clips):
            count = ends[i] - done
            mixn = min(count // 2, round(OVERLAP.get(c.transition, 0) * fps)) if i else 0
            f = None
            for k, f in enumerate(frames(c.path, count, fps, w, h)):
                g = f
                if k < mixn and tail is not None:
                    u = (k + 1) / (mixn + 1)
                    if c.transition == "blende":
                        g = cv2.addWeighted(tail, 1 - u, f, u, 0)
                    else:  # über Schwarz oder Weiß
                        flat = 255 if c.transition == "weiss" else 0
                        a, v = (tail, 1 - 2 * u) if u < 0.5 else (f, 2 * u - 1)
                        g = cv2.convertScaleAbs(a, alpha=v, beta=flat * (1 - v))
                out.write(g)
                done += 1
                if on_progress and done % 15 == 0:
                    on_progress(done / total)
            tail = f
