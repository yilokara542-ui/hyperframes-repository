"""Vorschaubild mit kurzem Titeltext in der Safe Zone."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ..config import ROOT


def make(image: Path, text: str, target: Path, layout: str = "unten") -> None:
    img = Image.open(image).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    a = np.asarray(img, np.float32)
    y = np.linspace(0, 1, 1920)[:, None, None]
    shade = 1 - 0.72 * np.clip((y - 0.42) / 0.3, 0, 1) if layout == "unten" else 1 - 0.72 * np.clip((0.5 - y) / 0.3, 0, 1)
    img = Image.fromarray(np.clip(a * shade, 0, 255).astype(np.uint8))
    d, size = ImageDraw.Draw(img), 128
    while True:
        font = ImageFont.truetype(str(ROOT / "assets/fonts/Montserrat-ExtraBold.ttf"), size)
        lines, cur = [], ""
        for w in text.split():
            if cur and d.textlength(f"{cur} {w}", font=font) > 820:
                lines.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}".strip()
        lines.append(cur)
        if (len(lines) <= 4 and max(d.textlength(x, font=font) for x in lines) <= 850) or size <= 56:
            break
        size -= 8
    top = 1920 * 0.66 - len(lines) * size * 1.08 if layout == "unten" else 1920 * 0.16
    d.rectangle([90, top - 44, 90 + 120, top - 32], fill=(246, 178, 74))
    for i, x in enumerate(lines):
        d.text((90, top + i * size * 1.08), x, font=font, fill=(247, 246, 242))
    img.save(target, "JPEG", quality=92)
