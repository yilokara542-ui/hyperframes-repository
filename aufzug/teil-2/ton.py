"""Tonmischung Teil 2. Alle Geräusche selbst erzeugt. Kein Seil-Ächzen (Nutzer-Feedback)."""
import sys, numpy as np
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O.parents[1] / 'viral-story-engine/backend')); sys.path.insert(0, str(O))
from app.media.dsp import SR, noise, sound, fade, t_, band, write_wav, read_wav
from plan import P, ENDE, VOR
N = int(ENDE * SR); r = np.random.default_rng(11); st = np.zeros(N); fx = np.zeros(N); u = np.arange(N) / SR
h = lambda a, b: np.clip((u - a) / (b - a), 0, 1); S = lambda f, d: np.sin(2 * np.pi * f * t_(d)); E = lambda k, d: np.exp(-t_(d) * k)
def leg(b, t, x, g=1.):
    i = int(t * SR); n = min(len(x), N - i)
    if n > 0: b[i:i + n] += x[:n] * g
pegel = lambda x: np.sqrt(np.mean(x[np.abs(x) > .25 * np.abs(x).max()] ** 2))
def falt(x, k): n = len(x) + len(k); return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k, n), n)
A = {k: read_wav(O / f'ton/{k}.wav') for k in ('ls', 'frau', 'du', 'du0', 'mia')}
def hall(sek, ab): q = r.normal(size=int(sek * SR)) * np.exp(-t_(sek)[:int(sek * SR)] * ab); q = band(q, 200, 5000); return q / np.sqrt((q ** 2).sum())
klein, flur = hall(.22, 26), hall(.7, 9)
LAUT = {.10: 1.0, .88: 2.6, 2.00: 1.0, 5.75: 2.5, 7.5: .85, 11.3: 1.8, 13.7: 2.5, 18.6: 2.9, 22.9: 1.8, 25.7: 1.6, 27.6: 1.95, 32.6: 1.7, 41.6: 1.9, 45.1: .85, 50.6: 1.35, 54.3: .85, 57.5: 1.35, 59.3: 1.1}
ZIEL = dict(ls=.115, frau=.10, du=.10, du0=.10, mia=.10)
for t, k, a, b, _ in P:
    x = fade(A[k][int(a * SR):int(b * SR)].copy(), .02, .05); x *= ZIEL[k] * LAUT[t] / pegel(x)
    if k == 'ls': x = np.tanh(band(x, 320, 3600) * 5) / 3.6; leg(fx, t - .1 if t > .1 else 0, noise(.05, 700, 4500, r) * E(90, .05), .10)
    weit = 36 < t < 44; leg(st, t, x); leg(st, t, falt(x, flur if weit else klein), .14 if weit else .10)
fahrt = h(10.1, 10.8) * (1 - h(35.0, 35.3)); tief = h(17.6, 26) * fahrt; halle = h(36.0, 36.4) * (1 - h(43.7, 44.0))
fx += (np.sin(2 * np.pi * 50 * u) * .009 + np.sin(2 * np.pi * 100 * u) * .005) + noise(ENDE, 80, 420, r)[:N] * .015
fx += noise(ENDE, 45, 210, r)[:N] * .05 * fahrt * (.5 + tief) + np.sin(2 * np.pi * (62 - 14 * tief) * u) * .016 * fahrt
dr = sum(np.sin(2 * np.pi * f * u + p + .6 * np.sin(u * .23 + p)) for f, p in ((55, 0), (58.27, 1), (82.4, 2), (110.4, 3))) / 4; stille = np.ones(N)
for a, b in ((4.8, 6.9), (10.0, 15.6), (24.5, 25.3), (35.1, 39.6), (47.0, 52.6), (59.0, 60.0)): stille *= 1 - .92 * h(a, a + .3) * (1 - h(b, b + .3))
fx += dr * (.022 + .02 * h(16, 24) + .012 * h(39, 41) + .016 * h(52.8, 62)) * stille
warm = lambda a, b: h(a, a + 1.2) * (1 - h(b, b + .5)); fx += sum(np.sin(2 * np.pi * f * u) for f in (196, 246.9, 293.7)) / 3 * .015 * (warm(11, 16.6) + 1.2 * warm(36.2, 39.4) + warm(48.9, 52.2))
fx += noise(ENDE, 1800, 5200, r)[:N] * .006 * halle * (np.sin(2 * np.pi * 9 * u) > .2) * (np.sin(2 * np.pi * .7 * u) > .3)                         # Vögel und Straße
def rumms(t, g): d = 1.8; leg(fx, t, noise(d, 28, 420, r) * E(5, d) + np.sin(2 * np.pi * (44 * t_(d) + 3 * (1 - np.exp(-t_(d) * 20)))) * E(4, d) * .8, g)
def tuer(t, g): leg(fx, t - .2, fade(noise(.24, 120, 1800, r), .14, .02), g * .45); leg(fx, t, noise(.5, 45, 1100, r) * E(12, .5) + S(92, .5) * E(14, .5) * .6, g)
def auf(t, g=.13): leg(fx, t, fade(noise(.42, 140, 1900, r), .06, .18), g)
def stich(t, g, tief=1.): d = 2.4; v = t_(d); leg(fx, t, fade(sum(np.sin(2 * np.pi * f * tief * v * (1 + .004 * np.sin(9 * v)) + p) for f, p in ((49, 0), (73.4, 1), (311, 2), (329.6, 0), (466, 1))) / 5 * np.exp(-v * 1.9), .006, .4), g)
def wisch(t, g=.06): leg(fx, t, fade(noise(.40, 500, 3800, r), .10, .22), g)
stich(0, .12); tuer(1.76, .26); stich(2.05, .16); auf(36.0, .10); tuer(43.95, .50); auf(48.8, .10); tuer(52.3, .34); rumms(10.1, .34); rumms(35.2, .42); rumms(52.9, .46)
for i in range(9): leg(fx, 2.0 + i * .11, noise(.12, 90, 1500, r) * E(26, .12), .10)                                                                # Hände schlagen durch das Metall
leg(fx, 2.2, fade(noise(2.3, 400, 3000, r), .3, .5) * (.5 + .5 * np.sin(2 * np.pi * 5 * t_(2.3)[:len(noise(2.3, 400, 3000, r))])), .05); leg(fx, 4.3, fade(noise(.6, 300, 2600, r), .1, .4), .09)
tick = lambda t, f, g=.06: leg(fx, t, S(f, .07) * E(42, .07), g)
for i, t in enumerate((10.5, 11, 11.5, 12, 12.5, 13.1, 13.7, 14.4, 15.1, 15.7, 16.3, 16.95)): tick(t, 880)
for i, t in enumerate((17.6, 18.3, 19, 19.7, 20.5, 21.5, 22.5, 24)): tick(t, 620 - 45 * i, .05)
for t in (47.2, 47.6, 48.0): tick(t, 760)
gong = lambda t, g=.10: [leg(fx, t + d, S(f, 1.6) * E(3.4, 1.6) + .3 * S(2.76 * f, 1.6) * E(7, 1.6), g) for d, f in ((0, 659), (.42, 523))]
gong(35.5); gong(48.45); leg(fx, 9.75, fade(noise(.35, 900, 6000, r), .01, .3), .10)
leg(fx, 21.1, fade(np.sin(2 * np.pi * np.cumsum(300 + 500 * t_(.8)) / SR) * .4 + noise(.8, 1500, 6000, r)[:len(t_(.8))] * .4, .05, .5), .09); stich(21.2, .14, 1.2); stich(25.3, .22); stich(30.6, .10, .9)
for t in (39.9, 40.6): leg(fx, t, S(147, .7) * E(8, .7) + noise(.7, 60, 700, r)[:len(t_(.7))] * E(14, .7), .34); leg(fx, t, S(1180, .6) * E(9, .6), .05)
for t in np.arange(36.8, 39.3, .42): leg(fx, t, noise(.09, 200, 2200, r) * E(48, .09), .12)
for t in np.arange(49.1, 50.6, .30): leg(fx, t, noise(.07, 300, 2800, r) * E(55, .07), .09)
leg(fx, 53.75, noise(.04, 900, 5000, r) * E(110, .04), .22); stich(60.0, .14); leg(fx, 62.98, S(46, 1.6) * E(3, 1.6) + noise(1.6, 28, 420, r)[:len(t_(1.6))] * E(5, 1.6), .5)
for t in (1.1, 5.0, 6.9, 10.2, 13.0, 15.6, 20.2, 22.3, 24.6, 30.3, 31.9, 44.5, 46.4, 53.0, 56.9, 59.3, 61.3): wisch(t, .045)
def puls(a, b, s0, s1, g):
    t = a
    while t < b: q = (t - a) / (b - a); [leg(fx, t + d, np.sin(2 * np.pi * (48 * t_(.2) + 2 * (1 - np.exp(-t_(.2) * 30)))) * E(15, .2), g * k * (.5 + .5 * q)) for d, k in ((0, 1), (.2, .6))]; t += s0 + (s1 - s0) * q
puls(17.6, 24.6, 1.0, .62, .22); puls(26, 31, .95, .85, .16); puls(39.9, 43.5, .7, .55, .22); puls(55, 62.8, .95, .5, .24); leg(fx, 61.4, sound('spannung', 1.6, 3)[0], .12)
fx[int(63.1 * SR):] *= np.clip(1 - (u[int(63.1 * SR):] - 63.1) / 4, .25, 1)
for a in (63.7, 63.95): leg(fx, a, S(990, .12) * E(40, .12), .10)
c = np.cumsum(np.r_[np.zeros(1200), np.abs(st), np.zeros(1201)]); e = (c[2400:2400 + N] - c[:N]) / 2400; fx *= 1 - .40 * np.clip(e / .05, 0, 1); m = np.tanh((st + fx) * 1.6) / 1.6
# Vorspann: Countdown läuft weiter, Auswahl rastet ein
Nv = int(VOR * SR); vs, vf, uv = np.zeros(Nv), np.zeros(Nv), np.arange(Nv) / SR
def lv(b, t, x, g=1.): i = int(t * SR); n = min(len(x), Nv - i); b[i:i + n] += x[:n] * g
x = fade(read_wav(O / 'ton/ls0.wav')[int(4.34 * SR):int(5.14 * SR)].copy(), .02, .05); x *= .125 / pegel(x); x = np.tanh(band(x, 320, 3600) * 5) / 3.6; lv(vs, .35, x); lv(vs, .35, falt(x, klein), .10)
vf += (np.sin(2 * np.pi * 50 * uv) * .009 + np.sin(2 * np.pi * 100 * uv) * .005) + noise(VOR, 80, 420, r)[:Nv] * .015 + sum(np.sin(2 * np.pi * f * uv + p) for f, p in ((55, 0), (58.27, 1), (82.4, 2))) / 3 * .034
for t0 in (.05, .80, 1.50, 2.12, 2.68): [lv(vf, t0 + dd, np.sin(2 * np.pi * (48 * t_(.2) + 2 * (1 - np.exp(-t_(.2) * 30)))) * E(15, .2), .22 * kk) for dd, kk in ((0, 1), (.2, .6))]
lv(vf, .0, fade(noise(.4, 500, 3800, r), .05, .25), .07); lv(vf, 1.75, noise(.05, 900, 5200, r) * E(90, .05), .26); lv(vf, 1.76, S(988, .5) * E(8, .5) + .6 * S(1482, .5) * E(9, .5), .11); lv(vf, 1.76, S(70, .5) * E(9, .5), .30); lv(vf, 2.75, fade(noise(.45, 400, 3200, r), .3, .1), .08)
v = np.tanh((vs + vf) * 1.6) / 1.6; m = np.concatenate([v, m])
write_wav(O / 'ton/mix.wav', fade(m * .9 / max(.9, np.abs(m).max()), .002, .08)); print('Spitze', np.abs(m).max().round(2))
