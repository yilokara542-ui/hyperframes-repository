"""Liest die Zuschauerkurve aus einem TikTok-Screenshot (Beibehaltungsrate) und zeigt den Verlust je Szene.
python kurve.py bild.png dauer drehbuch.json [y100 y0]   (y in Punkten bei 924 px Breite; Standard 1521 1661)"""
import sys, json, cv2, numpy as np
f, T, p = sys.argv[1], float(sys.argv[2]), sys.argv[3]; y1, y0 = map(float, sys.argv[4:6]) if len(sys.argv) > 5 else (1521, 1661)
a = cv2.imread(f).astype(int); k = a.shape[1] / 924; m = (a[:, :, 0] > 190) & (a[:, :, 0] - a[:, :, 2] > 90); t, v = [], []
for x in range(int(81 * k), int(772 * k)):
    y = np.where(m[int((y1 - 8) * k):int((y0 + 2) * k), x])[0]
    if 0 < len(y) < 12 * k: t.append((x / k - 80) / 692 * T); v.append((y0 - (np.median(y) / k + y1 - 8)) / (y0 - y1) * 100)
v = np.minimum.accumulate(np.array(v)); r = lambda s: float(np.interp(s, t, v)) if s > .3 else 100.0
S = json.load(open(p))['szenen']; E = [s['t'] for s in S[1:]] + [T - .6]
for s, e in zip(S, E):
    a, b = r(s['t']), r(e); j = 100 * (1 - (b / a) ** (1 / max(.5, e - s['t']))); print(f'{s["t"]:5.1f}-{e:4.1f} s  {a:3.0f}% -> {b:3.0f}%  Verlust je Sekunde {j:4.1f}% {"#" * round(j * 1.5):18s} {s["bild"][:62]}')
