"""Vorschaubilder ohne API: gezeichnete Platzhalter in den Farben der Marke, mit Ort, Licht und Figur der Szene."""
import hashlib
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from .base import ImageProvider

WIDTH, HEIGHT = 1080, 1920
INK, DEEP, TEAL, HAZE, AMBER, BONE = (9, 16, 20), (16, 34, 40), (30, 68, 76), (74, 118, 122), (246, 178, 74), (226, 218, 200)
mix = lambda a, b, t: tuple(round(x + (y - x) * t) for x, y in zip(a, b))  # noqa: E731


def _sky(top, bottom) -> Image.Image:
    w, h = WIDTH, HEIGHT
    t = np.linspace(0, 1, h)[:, None, None] ** 1.2
    return Image.fromarray(np.broadcast_to(np.array(top) * (1 - t) + np.array(bottom) * t, (h, w, 3)).astype(np.uint8).copy())


def _glow(img: Image.Image, x, y, r, color=AMBER, power=1.0) -> Image.Image:
    yy, xx = np.mgrid[0 : img.height, 0 : img.width]
    d = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * (r / 2.2) ** 2))[..., None] * power
    a = np.asarray(img, np.float32)
    return Image.fromarray(np.clip(a + d * np.array(color) * 0.85, 0, 255).astype(np.uint8))


def _corridor(d: ImageDraw.ImageDraw, r, kind: str):
    """Raum mit Fluchtpunkt: Zugwagen, Flur, Raumstation, Gewölbe."""
    vx, vy, s = WIDTH * r.uniform(0.42, 0.58), HEIGHT * 0.42, 0.2
    q = lambda x, y, t: (vx + (x - vx) * t, vy + (y - vy) * t)  # noqa: E731
    corners = [(-120, -260), (WIDTH + 120, -260), (WIDTH + 120, HEIGHT + 160), (-120, HEIGHT + 160)]
    for (a, b), c in zip(((0, 1), (1, 2), (2, 3), (3, 0)), (mix(INK, DEEP, 0.6), DEEP, mix(INK, TEAL, 0.55), mix(DEEP, TEAL, 0.35))):
        d.polygon([q(*corners[a], 1), q(*corners[b], 1), q(*corners[b], s), q(*corners[a], s)], fill=c)
    steps = [s + (1 - s) * (i / 7) ** 1.7 for i in range(8)]
    for i, t in enumerate(steps[1:], 1):
        t0, shade = steps[i - 1], mix(TEAL, INK, i / 9)
        for side in (0, 1):
            x = corners[side][0]
            top, bot = (0.30, 0.62) if kind != "vault" else (0.18, 0.72)
            y0, y1 = HEIGHT * top - 260, HEIGHT * bot
            a, b = t0 + (t - t0) * 0.16, t0 + (t - t0) * 0.84
            d.polygon([q(x, y0, a), q(x, y0, b), q(x, y1, b), q(x, y1, a)], fill=mix(HAZE, INK, 0.45 + i * 0.05) if kind in ("train", "space") else shade)
            if kind == "train":
                d.polygon([q(x + (190 if side == 0 else -190), HEIGHT * 0.70, a), q(x + (190 if side == 0 else -190), HEIGHT * 0.70, b), q(x, HEIGHT * 1.02, b), q(x, HEIGHT * 1.02, a)], fill=mix(TEAL, INK, 0.35 + i * 0.07))
        d.line([q(-120, HEIGHT + 160, t), q(WIDTH + 120, HEIGHT + 160, t)], fill=mix(TEAL, INK, 0.5), width=max(1, int(5 * t)))
        d.line([q(-120, -260, t), q(WIDTH + 120, -260, t)], fill=mix(TEAL, INK, 0.6), width=max(1, int(7 * t)))
    d.polygon([q(*c, s) for c in corners], fill=mix(TEAL, HAZE, 0.25))
    door = [q(WIDTH * 0.32, HEIGHT * 0.12, s), q(WIDTH * 0.68, HEIGHT * 0.12, s), q(WIDTH * 0.68, HEIGHT + 160, s), q(WIDTH * 0.32, HEIGHT + 160, s)]
    d.polygon(door, fill=mix(AMBER, BONE, 0.3))
    return vx, vy


def _outside(d: ImageDraw.ImageDraw, r, kind: str):
    horizon = int(HEIGHT * 0.60)
    for layer in range(4):
        c, y = mix(TEAL, INK, 0.25 + layer * 0.22), horizon - 150 + layer * 90
        if kind == "city":
            x = -60
            while x < WIDTH + 60:
                w = int(r.uniform(90, 230))
                top = y - r.uniform(160, 760 - layer * 90)
                d.rectangle([x, top, x + w, HEIGHT], fill=c)
                for wy in range(int(top) + 40, y, 62):
                    for wx in range(x + 18, x + w - 24, 44):
                        if r.random() < 0.08:
                            d.rectangle([wx, wy, wx + 16, wy + 24], fill=mix(c, HAZE, 0.5))
                x += w + int(r.uniform(-8, 26))
        elif kind == "forest":
            for x in np.arange(-40, WIDTH + 60, 120 - layer * 14):
                x, w, top = x + r.uniform(-30, 30), r.uniform(14, 30) * (1 + layer * 0.55), r.uniform(-200, 300 - layer * 60)
                d.polygon([(x - w, HEIGHT), (x + w, HEIGHT), (x + w * 0.4, top), (x - w * 0.4, top)], fill=c)
        else:
            pts = [(x, y - (260 - layer * 50) * abs(math.sin(x / r.uniform(260, 300) + layer * 1.7)) - r.uniform(0, 40)) for x in range(0, WIDTH + 90, 90)]
            d.polygon([(0, HEIGHT), *pts, (WIDTH, HEIGHT)], fill=c)
    d.rectangle([0, int(HEIGHT * 0.80), WIDTH, HEIGHT], fill=mix(INK, DEEP, 0.5))
    if kind == "snow":  # Hütte mit einem warmen Fenster
        x, y = WIDTH * 0.62, HEIGHT * 0.62
        d.polygon([(x - 230, y), (x, y - 190), (x + 230, y)], fill=mix(HAZE, BONE, 0.3))
        d.rectangle([x - 180, y, x + 180, y + 230], fill=mix(INK, DEEP, 0.8))
        d.rectangle([x - 50, y + 60, x + 50, y + 150], fill=AMBER)
        return x, y + 100
    return WIDTH * r.uniform(0.35, 0.65), HEIGHT * 0.46


def _figure(img: Image.Image, x, foot, h, coat, light_x, seed) -> Image.Image:
    """Figur von hinten im Gegenlicht: Kapuze, Regenjacke, Hose, warme Lichtkante zur Lichtquelle."""
    u, side = h / 100, -1 if light_x < x else 1
    P = lambda *pts: [(x + a * u, foot - b * u) for a, b in pts]  # noqa: E731
    body, legs = Image.new("L", img.size, 0), Image.new("L", img.size, 0)
    d = ImageDraw.Draw(legs)
    for s, lean in ((-1, 0.6), (1, -0.4)):
        d.polygon(P((s * 0.8, 44), (s * 7.2, 44), (s * 6.2 + lean, 3), (s * 6.6 + lean, 0), (s * 1.6 + lean, 0), (s * 1.9 + lean, 4)), fill=255)
    d = ImageDraw.Draw(body)
    left = [(0, 99), (-3.6, 98), (-5.6, 95), (-6.2, 91), (-5.4, 87), (-4.6, 85), (-8.6, 82.5), (-10.6, 79), (-11.6, 70), (-12.4, 58), (-12.2, 47), (-10.4, 45), (-10.0, 40)]
    d.polygon(P(*left, *[(-a, b) for a, b in reversed(left[1:])]), fill=255)
    soft = lambda m: m.filter(ImageFilter.GaussianBlur(max(1, u * 0.55))).point(lambda v: 255 if v > 120 else 0).filter(ImageFilter.GaussianBlur(1.1))  # noqa: E731
    body = soft(body)
    legs = ImageChops.subtract(soft(legs), body)
    out = img.copy()
    out.paste(mix(coat, INK, 0.86), (0, 0), legs)
    xx = np.clip(((np.arange(img.width) - x) * side / (12 * u) + 1) / 2, 0, 1) ** 1.6  # zum Licht hin heller
    yy = 1 - 0.45 * np.clip((np.arange(img.height) - (foot - 99 * u)) / (60 * u), 0, 1)
    tint = (np.array(mix(coat, INK, 0.82)) + (np.array(coat) * 0.78 - np.array(mix(coat, INK, 0.82))) * (xx[None, :, None] * yy[:, None, None])).astype(np.uint8)
    out.paste(Image.fromarray(tint), (0, 0), body)
    d = ImageDraw.Draw(out)
    dark = mix(coat, INK, 0.88)
    for s in (-1, 1):  # Ärmelnaht und Saum
        d.line(P((s * 7.4, 78), (s * 8.4, 62), (s * 8.2, 48)), fill=dark, width=max(1, int(0.5 * u)))
    d.line(P((-5.2, 86), (0, 83.4), (5.2, 86)), fill=dark, width=max(1, int(0.6 * u)))
    d.line(P((-9.6, 44), (9.6, 44)), fill=dark, width=max(1, int(0.4 * u)))
    for m, strength in ((body, 235), (legs, 120)):
        rim = ImageChops.subtract(m, ImageChops.offset(m, int(-side * max(2, u * 0.7)), int(u * 0.4))).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v, k=strength: v * k // 255)
        out.paste(mix(AMBER, BONE, 0.25), (0, 0), rim)
    return out


class MockImage(ImageProvider):
    name = "mock"
    paid = False

    def generate(self, prompt: str, target: Path, references: list[Path], context: dict) -> None:
        r = np.random.default_rng(int(hashlib.sha256((prompt + str(context.get("seed", ""))).encode()).hexdigest()[:8], 16))
        text = f"{context.get('background', '')} {context.get('description', '')}".lower()
        has = lambda *w: any(x in text for x in w)  # noqa: E731
        kind = "train" if has("train", "carriage") else "space" if has("space", "capsule") else "vault" if has("vault", "stone", "cave") else "city" if has("street", "city", "bridge", "alley") else "forest" if has("forest", "woods", "garden") else "snow" if has("snow", "mountain") else "sea" if has("sea", "ocean", "boat", "beach") else "hall"
        morning = has("morning", "sunrise") or "morning" in context.get("lighting", "").lower()
        img = _sky(mix(INK, DEEP, 0.4), mix(TEAL, AMBER, 0.45) if morning else TEAL)
        lx, ly = (_corridor if kind in ("train", "space", "vault", "hall") else _outside)(ImageDraw.Draw(img), r, kind)
        img = _glow(img.filter(ImageFilter.GaussianBlur(2.2)), lx, ly, 560 if morning else 400, power=0.95 if morning else 0.75)
        close = "close" in context.get("camera", "").lower()
        n = context.get("figures", 1)
        if context.get("portrait"):
            img = _figure(img, WIDTH / 2, HEIGHT * 1.45, HEIGHT * 1.15, (196, 146, 52), lx, 1)
        else:
            if n > 1:
                img = _figure(img, lx + (26 if lx < WIDTH / 2 else -26), HEIGHT * 0.66, HEIGHT * 0.27, (96, 106, 112), lx, 2)
            if n:
                h, foot = (HEIGHT * 1.25, HEIGHT * 1.48) if close else (HEIGHT * r.uniform(0.46, 0.60), HEIGHT * r.uniform(0.90, 0.96))
                img = _figure(img, WIDTH * (0.30 if lx > WIDTH / 2 else 0.68), foot, h, (190, 140, 48), lx, 1)
        a = np.asarray(img, np.float32)
        yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH]
        vig = 1 - 0.62 * np.clip(((xx / WIDTH - 0.5) ** 2 * 1.5 + (yy / HEIGHT - 0.45) ** 2 * 1.6), 0, 1)
        a = np.clip(a * vig[..., None] + r.normal(0, 3.2, (HEIGHT, WIDTH, 1)), 0, 255).astype(np.uint8)
        Image.fromarray(a).save(target, "PNG")
