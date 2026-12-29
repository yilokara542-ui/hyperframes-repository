"""Tonmischung „Nicht aussteigen!“. Alle Geräusche selbst erzeugt. Kein Seil-Ächzen (Nutzer-Feedback)."""
import sys, numpy as np
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O.parents[1] / 'viral-story-engine/backend')); sys.path.insert(0, str(O))
from app.media.dsp import SR, noise, sound, fade, t_, band, write_wav, read_wav
from plan import P, ENDE
N = int(ENDE * SR); r = np.random.default_rng(11); st = np.zeros(N); fx = np.zeros(N); u = np.arange(N) / SR
h = lambda a, b: np.clip((u - a) / (b - a), 0, 1); S = lambda f, d: np.sin(2 * np.pi * f * t_(d)); E = lambda k, d: np.exp(-t_(d) * k)
def leg(b, t, x, g=1.):
    i = int(t * SR); n = min(len(x), N - i)
    if n > 0: b[i:i + n] += x[:n] * g
pegel = lambda x: np.sqrt(np.mean(x[np.abs(x) > .25 * np.abs(x).max()] ** 2))
def falt(x, k): n = len(x) + len(k); return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k, n), n)
A = {k: read_wav(O / f'ton/{k}.wav') for k in ('ls', 'frau', 'du')}
def hall(sek, ab): q = r.normal(size=int(sek * SR)) * np.exp(-t_(sek)[:int(sek * SR)] * ab); q = band(q, 200, 5000); return q / np.sqrt((q ** 2).sum())
klein, flur = hall(.22, 26), hall(.7, 9)
LAUT = {0.15: 1.7, 2.2: 2.0, 4.43: 1.4, 6.0: 1.55, 10.13: 2.1, 12.27: 0.85, 14.37: 1.75, 18.15: 1.5, 20.8: 1.6, 24.2: 1.1, 27.03: 1.45, 29.05: 1.6, 30.2: 1.25, 33.99: 1.85, 37.23: 1.6, 39.14: 1.6, 42.3: 0.75, 43.4: 0.8, 44.5: 1.0, 46.95: 1.5, 49.95: 1.7, 52.8: 1.6, 54.65: 1.7, 57.56: 1.45}
for t, k, a, b, _ in P:
    x = fade(A[k][int(a * SR):int(b * SR)].copy(), .02, .05); x *= dict(ls=.115, frau=.10, du=.10)[k] * LAUT.get(t, 1.1) / pegel(x)
    if k == 'ls': x = np.tanh(band(x, 320, 3600) * 5) / 3.6; leg(fx, t - .1, noise(.05, 700, 4500, r) * E(90, .05), .10)
    weit = t > 46 or t in (.15, 14.37); q = falt(x, flur if weit else klein); leg(st, t, x); leg(st, t, q, .14 if weit else .10)
fx += (np.sin(2 * np.pi * 50 * u) * .009 + np.sin(2 * np.pi * 100 * u) * .005) * (1 - h(45.6, 46)) + noise(ENDE, 80, 420, r)[:N] * .015
dr = sum(np.sin(2 * np.pi * f * u + p + .6 * np.sin(u * .23 + p)) for f, p in ((55, 0), (58.27, 1), (82.4, 2), (110.4, 3))) / 4
stille = np.ones(N)
for a, b in ((1.95, 2.8), (23.1, 23.95), (31.2, 36.9), (45.8, 47.4), (56.5, 57.2), (58.6, 59.55)): stille *= 1 - .92 * h(a, a + .3) * (1 - h(b, b + .3))
fx += dr * (.022 + .016 * h(5, 14) + .02 * h(18, 24) + .012 * h(38, 45) + .014 * h(50, 60)) * stille
fx += sum(np.sin(2 * np.pi * f * u) for f in (196, 246.9, 293.7)) / 3 * .016 * h(33, 34.5) * (1 - h(38.5, 38.95))                              # kurze Erleichterung
def rumms(t, g): d = 1.8; leg(fx, t, noise(d, 28, 420, r) * E(5, d) + np.sin(2 * np.pi * (44 * t_(d) + 3 * (1 - np.exp(-t_(d) * 20)))) * E(4, d) * .8, g)
def tuer(t, g): leg(fx, t - .2, fade(noise(.24, 120, 1800, r), .14, .02), g * .45); leg(fx, t, noise(.5, 45, 1100, r) * E(12, .5) + S(92, .5) * E(14, .5) * .6, g)
def auf(t, g=.13): leg(fx, t, fade(noise(.42, 140, 1900, r), .06, .18), g)
def stich(t, g, tief=1.): d = 2.4; v = t_(d); leg(fx, t, fade(sum(np.sin(2 * np.pi * f * tief * v * (1 + .004 * np.sin(9 * v)) + p) for f, p in ((49, 0), (73.4, 1), (311, 2), (329.6, 0), (466, 1))) / 5 * np.exp(-v * 1.9), .006, .4), g)
def wisch(t, g=.06): leg(fx, t, fade(noise(.40, 500, 3800, r), .10, .22), g)
stich(0, .30); auf(0, .16); tuer(1.9, .46); rumms(5.3, .46); auf(14.2); tuer(17.6, .48); rumms(22.7, .30); rumms(30.5, .50); auf(36.95, .10); rumms(38.9, .52); rumms(42.4, .36); rumms(43.5, .40); auf(54.45, .16); tuer(50.0, .48); tuer(56.4, .50)
stich(14.35, .16, 1.1); stich(23.95, .20); stich(47.0, .09, .9); stich(54.6, .22, 1.05); stich(59.5, .36)
for t in (5.35, 5.75, 6.15): leg(fx, t, S(880, .16) * E(9, .16), .07)                                                                               # Überlast-Warnton
kl = noise(.04, 900, 5000, r) * E(110, .04); leg(fx, 9.36, kl, .22); leg(fx, 11.98, kl, .22)
for i in range(13): leg(fx, 9.45 + i * .062, S(1250 - i * 45, .05) * E(60, .05), .045)                                                              # Knöpfe kippen auf 13
for i in range(24): leg(fx, 20.3 + 2.35 * (i / 24) ** .9, S(520 + 26 * i, .05) * E(55, .05), .016)                                                  # Last steigt
for i in range(20): leg(fx, 31.6 + 1.3 * (i / 20) ** 1.1, S(980 - 28 * i, .05) * E(55, .05), .05)                                                  # Last fällt
leg(fx, 33.05, S(784, 1.4) * E(3.5, 1.4) + .3 * S(1568, 1.4) * E(6, 1.4), .08)
for t in (4.0, 8.6, 11.6, 13.95, 17.9, 23.1, 26.5, 28.9, 33.3, 46.75, 52.2, 58.9): wisch(t)
leg(fx, 29.9, fade(noise(.35, 700, 6500, r), .03, .25), .20); leg(fx, 30.95, noise(.3, 50, 700, r) * E(14, .3), .30); leg(fx, 46.2, noise(.3, 50, 700, r) * E(13, .3), .34)
for t in (50.45, 51.1): leg(fx, t, noise(.35, 60, 900, r) * E(15, .35) + S(110, .35) * E(16, .35) * .5, .36)
leg(fx, 46.6, noise(.12, 200, 2600, r) * E(38, .12) + S(61, .12) * E(20, .12), .30); leg(fx, 46.62, S(96, 1.1) * E(3.5, 1.1), .10)                              # Ausgang erlischt
def puls(a, b, s0, s1, g):
    t = a
    while t < b: q = (t - a) / (b - a); [leg(fx, t + d, np.sin(2 * np.pi * (48 * t_(.2) + 2 * (1 - np.exp(-t_(.2) * 30)))) * E(15, .2), g * k * (.5 + .5 * q)) for d, k in ((0, 1), (.2, .6))]; t += s0 + (s1 - s0) * q
puls(18, 23, 1.0, .75, .18); puls(26.6, 29.9, .7, .55, .22); puls(39, 45.4, .75, .42, .26); puls(56.9, 59.4, .95, .8, .22)
leg(fx, 44.0, sound('spannung', 1.6, 3)[0], .12)
for i in range(3): leg(fx, 57.0 + i * .62, noise(.16, 90, 1200, r) * E(30, .16), .07 + .03 * i)                                                    # Schritte hinter dir
c = np.cumsum(np.r_[np.zeros(1200), np.abs(st), np.zeros(1201)]); e = (c[2400:2400 + N] - c[:N]) / 2400; fx *= 1 - .40 * np.clip(e / .05, 0, 1); m = np.tanh((st + fx) * 1.6) / 1.6
write_wav(O / 'ton/mix.wav', fade(m * .9 / max(.9, np.abs(m).max()), .002, .08)); print('Spitze', np.abs(m).max().round(2))
