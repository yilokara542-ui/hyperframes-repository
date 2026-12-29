"""Tonmischung „Zwei Mamas“. Alle Geräusche selbst erzeugt. Kein Seil-Ächzen (Nutzer-Feedback)."""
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
A = {k: read_wav(O / f'ton/{k}.wav') for k in ('mama', 'anruf', 'du', 'mia')}
def hall(sek, ab): q = r.normal(size=int(sek * SR)) * np.exp(-t_(sek)[:int(sek * SR)] * ab); q = band(q, 200, 5000); return q / np.sqrt((q ** 2).sum())
klein, flur = hall(.22, 26), hall(.7, 9)
LAUT = {0.0: 1.35, 2.9: 1.5, 4.3: 1.15, 6.5: 1.3, 8.5: 1.3, 10.6: 1.3, 13.5: 2.0, 16.4: 1.3, 19.8: 2.3, 24.1: 2.0, 30.9: 1.25, 33.7: 1.35, 37.4: 1.4, 41.6: 1.35, 49.9: 1.35, 51.5: 1.3, 53.7: 1.5, 55.0: 2.2}
for t, rolle, k, a, b, _ in P:
    x = fade(A[k][int(a * SR):int(b * SR)].copy(), .02, .05); x *= .10 * LAUT[t] / pegel(x)
    tel = rolle == 'a' or (rolle == 'd' and t < 10)
    if tel: y = pegel(x); x = np.tanh(band(x, 330, 3700) * 4) / 3; x *= y * 1.05 / pegel(x)
    if rolle == 'd' and t > 10: y = pegel(x); x = band(x, 90, 1500); x *= y * 1.1 / pegel(x)                                   # durch die geschlossene Tür
    leg(st, t, x); leg(st, t, falt(x, klein if t < 14 or 39 < t < 53 else flur), .05 if tel else .11 if t < 39 else .07 if t < 53 else .16)
drin = h(40.0, 40.5); innen = h(14.6, 16.5) * (1 - drin); offen = h(45.6, 46.2)
regen = noise(ENDE, 700, 7500, r)[:N]; fx += regen * (.010 + .006 * innen - .004 * drin + .020 * offen) + band(regen, 700, 1600) * .012 * innen
fx += noise(ENDE, 70, 380, r)[:N] * .014 + np.sin(2 * np.pi * 50 * u) * .006 * (1 - h(14, 16))
dr = sum(np.sin(2 * np.pi * f * u + p + .6 * np.sin(u * .23 + p)) for f, p in ((55, 0), (58.27, 1), (82.4, 2), (110.4, 3))) / 4; stille = np.ones(N)
for a, b in ((12.75, 13.1), (20.9, 21.3), (28.3, 28.7), (35.0, 35.3), (47.6, 49.6), (52.1, 52.6)): stille *= 1 - .95 * h(a, a + .2) * (1 - h(b, b + .2))
fx += dr * (.024 + .012 * h(13, 20) + .016 * h(33, 36) + .012 * h(44, 53)) * stille
def rumms(t, g): d = 1.8; leg(fx, t, noise(d, 28, 420, r) * E(5, d) + np.sin(2 * np.pi * (44 * t_(d) + 3 * (1 - np.exp(-t_(d) * 20)))) * E(4, d) * .8, g)
def tuer(t, g): leg(fx, t - .2, fade(noise(.24, 120, 1800, r), .14, .02), g * .45); leg(fx, t, noise(.5, 45, 1100, r) * E(12, .5) + S(92, .5) * E(14, .5) * .6, g)
def auf(t, g=.13): leg(fx, t, fade(noise(.42, 140, 1900, r), .06, .18), g)
def stich(t, g, tief=1.): d = 2.4; v = t_(d); leg(fx, t, fade(sum(np.sin(2 * np.pi * f * tief * v * (1 + .004 * np.sin(9 * v)) + p) for f, p in ((49, 0), (73.4, 1), (311, 2), (329.6, 0), (466, 1))) / 5 * np.exp(-v * 1.9), .006, .4), g)
def wisch(t, g=.06): leg(fx, t, fade(noise(.40, 500, 3800, r), .10, .22), g)
hau = lambda t, g: leg(fx, t, noise(.3, 60, 900, r) * E(18, .3) + S(120, .3) * E(20, .3) * .6, g)
stich(0, .20); leg(fx, 0, noise(.12, 200, 3000, r) * E(30, .12), .16)
for t in np.arange(.15, 2.6, .46): hau(t, .10)
for t in np.arange(4.1, 6.1, .46): hau(t, .09)
for t in np.arange(.14, 1.5, .2855): leg(fx, t, noise(.05, 500, 4200, r) * E(70, .05), .10)                                          # Messer auf dem Brett
leg(fx, 2.25, noise(.08, 900, 5000, r) * E(50, .08), .10); stich(2.75, .10, 1.1); stich(6.35, .12, 1.2)
for i in range(9): leg(fx, 9.52 + i * .095, noise(.03, 700, 4200, r) * E(120, .03) + S(420, .03) * E(110, .03) * .5, .10)
for t in (8.1, 8.35, 8.6, 9.05, 9.4, 9.7, 10.3): leg(fx, t, noise(.12, 1500, 7000, r) * E(24, .12), .05)                                                     # Nusstüte raschelt
stich(13.05, .15); leg(fx, 13.05, S(61, .9) * E(4, .9), .22)
for t in np.arange(14.7, 19.4, .52): hau(t, .16 + .08 * min(1, (t - 14.7) / 2))
for t in np.arange(15.4, 17.2, .34): leg(fx, t, noise(.09, 150, 1900, r) * E(46, .09), .15)
for t in (19.65, 19.9, 20.3): leg(fx, t, S(3100, .18) * E(20, .18) + .6 * S(4270, .18) * E(24, .18), .035)                              # Schlüssel klimpern
stich(21.9, .20, .9); leg(fx, 22.2, fade(noise(1.0, 2200, 6500, r) * (.5 + .5 * np.sin(2 * np.pi * 7 * t_(1.0)[:SR])), .3, .4), .035); stich(23.72, .13)
for i, t in enumerate(np.arange(25.2, 28.4, .5)): leg(fx, t, S(1500 if i % 2 else 1150, .05) * E(70, .05), .12)                         # Uhr tickt bei der Frage
for t in (28.72, 29.72): [leg(fx, t + d, (S(f, .16) + .4 * S(2 * f, .16)) * E(9, .16), .085) for d, f in ((0, 988), (.17, 1318), (.34, 1568), (.51, 1318))]; [leg(fx, t + d, np.sign(S(158, .3)) * fade(np.ones(len(t_(.3))), .02, .05), .035) for d in (0, .42)]
leg(fx, 30.45, noise(.03, 900, 5000, r) * E(120, .03), .14); stich(35.32, .34); leg(fx, 35.35, S(52, 1.2) * E(3, 1.2), .30)
for t in (36.75, 37.65): leg(fx, t, noise(.16, 700, 4200, r) * E(26, .16), .12); leg(fx, t + .12, S(410, .1) * E(40, .1), .06)            # Türklinke
for t in np.arange(38.45, 39.8, .22): leg(fx, t, noise(.09, 150, 1900, r) * E(46, .09), .17)
leg(fx, 38.1, noise(.05, 600, 4000, r) * E(90, .05), .14); leg(fx, 38.15, fade(noise(.5, 300, 2200, r), .2, .2), .08); hau(40.38, .26); puls(40.8, 47.4, .95, .80, .20) if False else None
for t in np.r_[np.arange(42.5, 44.7, .413), 45.55, 45.95, 46.35, 46.75]: leg(fx, t, noise(.10, 90, 1100, r) * E(40, .10), .15)
for t in np.arange(30.9, 34.9, .75): leg(fx, t, noise(.10, 90, 900, r) * E(40, .10), .10)
leg(fx, 45.15, noise(.2, 500, 3800, r) * E(24, .2), .16); leg(fx, 45.42, fade(noise(.6, 120, 1500, r), .25, .25), .09)
for t in np.arange(46.35, 47.4, .40): leg(fx, t, noise(.10, 90, 1300, r) * E(40, .10), .15)
stich(48.1, .18, 1.15); leg(fx, 49.45, np.sign(S(158, .28)) * fade(np.ones(len(t_(.28))), .02, .05), .045); stich(52.65, .34)
for t in (54.85, 55.26, 55.68, 56.09, 56.5): leg(fx, t, noise(.12, 60, 900, r) * E(30, .12), .20)
hau(56.72, .40); hau(56.95, .30); leg(fx, 57.36, S(46, 1.6) * E(3, 1.6) + noise(1.6, 28, 420, r)[:len(t_(1.6))] * E(5, 1.6), .5)
for t in (6.2, 8.1, 10.3, 12.9, 14.6, 19.3, 21.4, 23.4, 28.85, 36.5, 40.1, 41.4, 43.1): wisch(t, .045)
def puls(a, b, s0, s1, g):
    t = a
    while t < b: q = (t - a) / (b - a); [leg(fx, t + d, np.sin(2 * np.pi * (48 * t_(.2) + 2 * (1 - np.exp(-t_(.2) * 30)))) * E(15, .2), g * k * (.5 + .5 * q)) for d, k in ((0, 1), (.2, .6))]; t += s0 + (s1 - s0) * q
puls(14.6, 20.8, .8, .6, .20); puls(40.8, 47.4, .95, .85, .18); puls(52.7, 57.2, .7, .42, .26); leg(fx, 33.9, sound('spannung', 1.4, 3)[0], .10)
fx[int(57.5 * SR):] *= np.clip(1 - (u[int(57.5 * SR):] - 57.5) / 4, .3, 1)
for a in (58.1, 58.35): leg(fx, a, S(990, .12) * E(40, .12), .10)
c = np.cumsum(np.r_[np.zeros(1200), np.abs(st), np.zeros(1201)]); e = (c[2400:2400 + N] - c[:N]) / 2400; fx *= 1 - .40 * np.clip(e / .05, 0, 1); m = np.tanh((st + fx) * 1.6) / 1.6
write_wav(O / 'ton/mix.wav', fade(m * .9 / max(.9, np.abs(m).max()), .002, .08)); print('Spitze', np.abs(m).max().round(2))
