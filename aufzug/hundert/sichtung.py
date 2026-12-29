"""Sichtungsbögen mit Zeitstempel und gesprochenem Text: python sichtung.py <von> <bis> <Bilder/s> <Datei> [Spalten]"""
import sys, cv2, numpy as np
from plan import P
from PIL import Image, ImageDraw, ImageFont
a, b, r, datei = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; sp = int(sys.argv[5]) if len(sys.argv) > 5 else 9
f = ImageFont.truetype('../Montserrat-ExtraBold.ttf', 17); T = np.arange(a, b, 1 / r); W = 300; H = 533; z = -(-len(T) // sp); im = Image.new('RGB', (W * sp, (H + 26) * z)); d = ImageDraw.Draw(im)
for i, t in enumerate(T):
    x, y = i % sp * W, i // sp * (H + 26); q = cv2.resize(cv2.imread(f'bilder/{min(1877, round(t * 30)):05d}.jpg'), (W, H), interpolation=cv2.INTER_AREA); im.paste(Image.fromarray(q[:, :, ::-1]), (x, y + 26)); s = next((f'{n[1]}: {n[5][0][0]}' for n in P if n[0] <= t <= n[0] + n[4] - n[3]), ''); d.text((x + 4, y + 3), f'{t:.2f} {s}'[:31], font=f, fill='#ffd060' if s else '#888')
im.save(datei)
