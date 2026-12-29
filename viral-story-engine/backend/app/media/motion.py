"""Lokale Animation: weiche Kamerafahrten mit Subpixel-Genauigkeit und Umgebungseffekte."""
import cv2
import numpy as np

AMOUNT = {"leicht": 0.06, "mittel": 0.11, "stark": 0.18}


def _ease(t: float) -> float:
    return 0.7 * t + 0.3 * t * t * (3 - 2 * t)


def camera(move: str, intensity: str, t: float, seconds: float, seed: int) -> tuple[float, float, float, float]:
    """Zoom, Verschiebung (Anteil des Spielraums, -1..1) und Drehung in Grad zur Zeit t in 0..1."""
    a, e = AMOUNT[intensity], _ease(t)
    zoom, x, y, rot = 1 + a * 0.6, 0.0, 0.0, 0.0
    if move == "zoom_rein":
        zoom = 1.0 + a * 1.4 * e
    elif move == "zoom_raus":
        zoom = 1.0 + a * 1.4 * (1 - e)
    elif move in ("schwenk_links", "schwenk_rechts"):
        zoom, x = 1 + a * 1.3, (1 - 2 * e) * (1 if move == "schwenk_links" else -1)
    elif move in ("fahrt_hoch", "fahrt_runter"):
        zoom, y = 1 + a * 1.1, (1 - 2 * e) * (1 if move == "fahrt_hoch" else -1)
    elif move == "handkamera":
        s = t * seconds
        x = 0.45 * np.sin(1.7 * s + seed) + 0.25 * np.sin(4.1 * s + 2 * seed)
        y = 0.40 * np.sin(2.1 * s + seed * 3) + 0.25 * np.sin(3.7 * s)
        rot = 0.35 * np.sin(1.3 * s + seed)
        zoom = 1 + a
    else:  # ruhig: kaum merkliches Atmen
        zoom = 1.02 + 0.012 * e
    return zoom, float(np.clip(x, -1, 1)), float(np.clip(y, -1, 1)), rot


class Effects:
    """Partikel und Licht, deterministisch je Szene (gleicher Startwert, gleiches Ergebnis)."""

    def __init__(self, names: list[str], w: int, h: int, seed: int):
        self.names, self.w, self.h = set(names), w, h
        r = np.random.default_rng(seed)
        self.k = h / 1920
        self.rain = r.uniform(0, 1, (260, 3)) if "regen" in self.names else None
        self.snow = r.uniform(0, 1, (190, 4)) if "schnee" in self.names else None
        self.dust = r.uniform(0, 1, (46, 4)) if "staub" in self.names else None
        self.fire = r.uniform(0, 1, (70, 4)) if "feuer" in self.names else None
        if "nebel" in self.names:
            n = np.zeros((h // 4, w // 2), np.float32)
            for o in (6, 13, 27):
                n += cv2.resize(r.random((o * 5, o)).astype(np.float32), (w // 2, h // 4), interpolation=cv2.INTER_CUBIC) / o
            n = cv2.GaussianBlur(n, (0, 0), sigmaX=9, sigmaY=4)
            n = (n - n.min()) / max(1e-6, float(np.ptp(n)))
            self.fog = np.hstack([n, n[:, ::-1]])
            self.fade = np.linspace(0.12, 1, h, dtype=np.float32)[:, None] ** 1.4
        self.flick = r.uniform(0, 1, 400)
        self.bolt = r.uniform(0.35, 0.6)

    def apply(self, f: np.ndarray, s: float, t: float) -> np.ndarray:
        w, h, k = self.w, self.h, self.k
        if self.rain is not None:
            lay = np.zeros_like(f)
            for x, y, z in self.rain:
                v, ln = 1.5 + z, (46 + 60 * z) * k
                py, px = ((y + s * v) % 1.1 - 0.05) * h, ((x + s * 0.05) % 1) * w
                cv2.line(lay, (int(px), int(py)), (int(px - ln * 0.07), int(py - ln)), (150, 150, 138), max(1, round((1 + z) * k)), cv2.LINE_AA)
            f = cv2.addWeighted(f, 0.95, lay, 0.42, 0)
        if self.snow is not None:
            lay = np.zeros_like(f)
            for x, y, z, p in self.snow:
                py, px = ((y + s * (0.09 + 0.14 * z)) % 1.04 - 0.02) * h, ((x + 0.025 * np.sin(s * 0.9 + p * 9) + s * 0.02) % 1) * w
                cv2.circle(lay, (int(px), int(py)), max(1, round((2 + 5 * z * z) * k)), (235, 232, 226), -1, cv2.LINE_AA)
            f = cv2.add(f, cv2.convertScaleAbs(cv2.GaussianBlur(lay, (0, 0), 1.4 * k + 0.3), alpha=0.75))
        if self.dust is not None or self.fire is not None:
            lay = np.zeros_like(f)
            for x, y, z, p in self.dust if self.dust is not None else ():
                cv2.circle(lay, (int(((x + 0.03 * np.sin(s * 0.4 + p * 6)) % 1) * w), int(((y - s * 0.012 * (1 + z)) % 1) * h)), max(1, round((1.5 + 3 * z) * k)), (96, 170, 220), -1, cv2.LINE_AA)
            for x, y, z, p in self.fire if self.fire is not None else ():
                u = (y + s * (0.14 + 0.2 * z)) % 1
                c = 1 - u
                cv2.circle(lay, (int((x + 0.04 * np.sin(s * 2 + p * 9)) * w), int((1 - 0.8 * u) * h)), max(1, round((2 + 4 * z) * k)), (int(40 * c), int(140 * c), int(255 * c)), -1, cv2.LINE_AA)
            f = cv2.add(f, cv2.GaussianBlur(lay, (0, 0), 1.6 * k + 0.3))
        if "nebel" in self.names:
            off = int(s * 14 * k) % w
            m = np.roll(self.fog, -off // 1, axis=1)[:, : w]
            m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR) * self.fade * 0.42
            f = (f * (1 - m[..., None]) + np.array([176, 172, 150], np.float32) * m[..., None]).astype(np.uint8)
        if "lichtflackern" in self.names:
            i = int(s * 11) % 399
            g = 1.0 if self.flick[i] > 0.24 else 0.52 + self.flick[i + 1] * 0.3
            f = cv2.convertScaleAbs(f, alpha=g)
        if "feuer" in self.names:
            f = cv2.convertScaleAbs(f, alpha=0.96 + 0.08 * np.sin(s * 9) * np.sin(s * 5.3))
        if "blitz" in self.names:
            d = t - self.bolt
            if 0 <= d < 0.09:
                f = cv2.convertScaleAbs(f, alpha=1 + 1.3 * (1 - d / 0.09), beta=36 * (1 - d / 0.09))
        return f


def render_frame(img: np.ndarray, w: int, h: int, cam: tuple[float, float, float, float]) -> np.ndarray:
    ih, iw = img.shape[:2]
    zoom, x, y, rot = cam
    s = max(w / iw, h / ih) * zoom
    mx, my = max(0.0, (iw * s - w) / 2 - abs(rot) * 0.012 * h), max(0.0, (ih * s - h) / 2 - abs(rot) * 0.012 * w)
    m = cv2.getRotationMatrix2D((iw / 2, ih / 2), rot, s)
    m[0, 2] += w / 2 - iw / 2 + x * mx
    m[1, 2] += h / 2 - ih / 2 + y * my
    return cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
