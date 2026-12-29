"""Stimmen setzen, Lautsprecher- und Raumklang, selbst erzeugte Geräusche, Mischung auf 48 kHz."""
import sys, numpy as np; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'viral-story-engine/backend'))
from app.media.dsp import SR, noise, sound, fade, t_, band, write_wav, read_wav
from plan import P, ENDE
from pathlib import Path
N = int(ENDE * SR); r = np.random.default_rng(7); st = np.zeros(N); fx = np.zeros(N)
def leg(b, t, x, g=1.): i = int(t * SR); n = min(len(x), N - i); b[i:i + n] += x[:n] * g
A = {k: read_wav(Path(f'ton/{k}.wav')) for k in ('ls', 'frau', 'du', 'ls2', 'frau2', 'du2')}
ziel = dict(ls=.115, frau=.10, du=.095)
ir = r.normal(size=int(.22 * SR)) * np.exp(-t_(.22) * 26); ir = band(ir, 200, 5000); ir /= np.sqrt((ir ** 2).sum())
LAUT = {0.30: 1.4, 6.15: 1.1, 43.3: 1.1, 52.75: 1.35, 55.4: 1.2, 58.2: 1.2, 63.45: 1.5, 65.1: 1.05, 69.4: 1.05, 75.9: 1.45, 80.5: 1.2, 82.0: 1.25, 82.9: .95, 85.7: 1.5}                # Flüstern bleibt leise, Rufe laut
for t, q0, a, b, _ in P:
    k = q0.rstrip('2')
    x = fade(A[q0][int(a * SR):int(b * SR)].copy(), .012, .05); x *= ziel[k] * LAUT.get(t, 1) / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2))
    if k == 'ls': x = np.tanh(band(x, 320, 3600) * 5) / 3.6; x = x + noise(len(x) / SR, 900, 4000, r)[:len(x)] * .006
    y = np.convolve(x, ir)[:len(x) + len(ir)]; leg(st, t, x); leg(st, t, y, .13 if k != 'ls' else .20)
    if k == 'ls': kl = noise(.05, 700, 4500, r) * np.exp(-t_(.05) * 90); leg(fx, t - .12, kl, .12); leg(fx, t + b - a + .05, kl, .09)
# Atmosphäre: Netzbrummen, Lüftung; im 13. Stock kälter und tiefer
u = np.arange(N) / SR; h = lambda a, b: np.clip((u - a) / (b - a), 0, 1)
fx += (np.sin(2 * np.pi * 50 * u) * .010 + np.sin(2 * np.pi * 100 * u) * .006 + np.sin(2 * np.pi * 150 * u) * .003) * (1 - .7 * h(53, 55)); fx += noise(ENDE, 80, 420, r)[:N] * .016
fx += noise(ENDE, 60, 240, r)[:N] * .035 * h(55, 60) * (.7 + .3 * np.sin(u * .9))
# leiser Grundton, wächst mit der Geschichte, verstummt vor den Schrecken
dr = sum(np.sin(2 * np.pi * f * u + p + .6 * np.sin(u * .23 + p)) for f, p in ((55, 0), (58.27, 1), (82.4, 2), (110.4, 3))) / 4
hu = .010 + .018 * h(20, 30) + .02 * h(41, 47) + .022 * h(56, 72); st_ = np.ones(N)
for a, b in ((8.2, 10.2), (47.0, 49.4), (51.6, 52.2), (67.2, 68.7), (75.0, 75.4), (84.9, 85.6)): st_ *= 1 - .9 * h(a, a + .5) * (1 - h(b, b + .3))
fx += dr * hu * st_
def fl(t, d, g=.05): q = noise(d, 2200, 7000, r) * (r.random(int(d * SR) + 1).cumsum()[:int(d * SR)] % 1 < .5); leg(fx, t, fade(q * (np.sin(2 * np.pi * 15 * t_(d))[:len(q)] > 0), .01, .03), g)
for a, b in ((1.5, 1.66), (8.35, 8.5), (28.5, 29.3), (41.5, 41.62), (52.2, 53.0), (61.3, 61.9), (68.7, 69.5), (75.4, 75.6)): fl(a, b - a)
def rumms(t, g): d = 1.8; q = noise(d, 28, 420, r) * np.exp(-t_(d) * 5) + np.sin(2 * np.pi * (44 * t_(d) + 3 * (1 - np.exp(-t_(d) * 20)))) * np.exp(-t_(d) * 4) * .8; leg(fx, t, q, g); m = sum(np.sin(2 * np.pi * f * t_(1.4)) * np.exp(-t_(1.4) * k) for f, k in ((183, 5), (291, 6), (447, 8), (702, 10))) / 4; leg(fx, t + .02, m, g * .35)
rumms(52.2, .42); rumms(61.3, .55); rumms(75.4, .30)
def gong(t, g=.10): [leg(fx, t + d, np.sin(2 * np.pi * f * t_(1.6)) * np.exp(-t_(1.6) * 3.4) + .3 * np.sin(2 * np.pi * 2.76 * f * t_(1.6)) * np.exp(-t_(1.6) * 7), g) for d, f in ((0, 659), (.42, 523))]
gong(53.95); v = noise(2.0, 90, 1300, r); leg(fx, 54.9, fade(v, .25, .5), .10); leg(fx, 56.85, noise(.3, 60, 900, r) * np.exp(-t_(.3) * 16), .20); leg(fx, 76.4, fade(noise(8.6, 90, 900, r), .4, .5), .05)
def stoff(t, g=.05): leg(fx, t, fade(noise(.45, 500, 3800, r), .12, .25), g)
[stoff(t) for t in (3.7, 9.2, 13.6, 20.0, 24.2, 32.2, 39, 42, 48.2, 62.0, 65, 72.6, 75.8, 78.8, 80.9, 82.9, 85.45)]; leg(fx, 63.3, noise(.18, 90, 2200, r) * np.exp(-t_(.18) * 26), .30); leg(fx, 14.3, noise(.04, 900, 5000, r) * np.exp(-t_(.04) * 110), .10); leg(fx, 44.6, noise(.08, 200, 1800, r) * np.exp(-t_(.08) * 60), .13)
def schreck(t, g): d = 2.6; v = t_(d); q = sum(np.sin(2 * np.pi * f * v * (1 + .004 * np.sin(9 * v)) + p) for f, p in ((49, 0), (73.4, 1), (311, 2), (329.6, 0), (466, 1))) / 5 * np.exp(-v * 1.7); leg(fx, t, fade(q, .008, .4), g)
schreck(63.3, .22); schreck(68.75, .30); schreck(85.8, .34)
def puls(a, b, s0, s1, g):
    t = a
    while t < b: q = (t - a) / (b - a); [leg(fx, t + d, np.sin(2 * np.pi * (48 * t_(.2) + 2 * (1 - np.exp(-t_(.2) * 30)))) * np.exp(-t_(.2) * 15), g * k * (.5 + .5 * q)) for d, k in ((0, 1), (.2, .6))]; t += s0 + (s1 - s0) * q
puls(43, 48, 1.0, .85, .16); puls(63.8, 84.9, .95, .52, .24)
leg(fx, 82.4, sound('spannung', 2.6, 3)[0], .13); rumms(87.12, .5)                                                       # harter Schnitt zur Frage
i = int(87.2 * SR); fx[i + int(1.6 * SR):] *= np.linspace(1, .25, N - i - int(1.6 * SR))
for a, g in ((88.2, .10), (88.45, .10)): leg(fx, a, np.sin(2 * np.pi * 990 * t_(.12)) * np.exp(-t_(.12) * 40), g)
e = np.convolve(np.abs(st), np.ones(2400) / 2400, 'same'); fx *= 1 - .45 * np.clip(e / .05, 0, 1)
m = st + fx; m = np.tanh(m * 1.6) / 1.6; write_wav(Path('ton/mix.wav'), fade(m * .9 / max(.9, np.abs(m).max()), .02, .35)); print('Spitze', np.abs(m).max())
