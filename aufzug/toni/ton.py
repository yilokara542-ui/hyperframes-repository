"""Tonmischung „Toni“. Alle Geräusche selbst erzeugt. Kein Seil-Ächzen (Nutzer-Feedback)."""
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
A = {k: read_wav(O / f'ton/{k}.wav') for k in ('mia', 'du', 'mann', 'frau', 'ben')}
def hall(sek, ab): q = r.normal(size=int(sek * SR)) * np.exp(-t_(sek)[:int(sek * SR)] * ab); q = band(q, 200, 5000); return q / np.sqrt((q ** 2).sum())
klein, flur = hall(.22, 26), hall(.7, 9)
LAUT = {0.0: 1.5, 3.95: 1.6, 10.9: 1.7, 17.9: 1.5, 29.0: 1.7, 20.3: 1.5, 35.2: 1.45, 46.4: 1.6, 56.7: 2.2, 57.8: 1.8}
for t, rolle, k, a, b, _ in P:
    x = fade(A[k][int(a * SR):int(b * SR)].copy(), .01 if t == 0 else .02, .05); x *= .10 * LAUT.get(t, 1.35) / pegel(x)
    if rolle == 'bab': y = pegel(x); x = np.tanh(band(x, 380, 3300) * 5) / 3; x *= y * 1.05 / pegel(x)
    leg(st, t, x); leg(st, t, falt(x, klein if t < 6 or 17 < t < 31 else flur), .05 if rolle == 'bab' else .08 if t < 6 or 17 < t < 31 else .15)
x = fade(A['ben'][int(.02 * SR):int(2.1 * SR)].copy(), .02, .1); leg(fx, 50.75, x * .055 / pegel(x))
def rumms(t, g): d = 1.8; leg(fx, t, noise(d, 28, 420, r) * E(5, d) + np.sin(2 * np.pi * (44 * t_(d) + 3 * (1 - np.exp(-t_(d) * 20)))) * E(4, d) * .8, g)
def tuer(t, g): leg(fx, t - .2, fade(noise(.24, 120, 1800, r), .14, .02), g * .45); leg(fx, t, noise(.5, 45, 1100, r) * E(12, .5) + S(92, .5) * E(14, .5) * .6, g)
def auf(t, g=.13): leg(fx, t, fade(noise(.42, 140, 1900, r), .06, .18), g)
def stich(t, g, tief=1.): d = 2.4; v = t_(d); leg(fx, t, fade(sum(np.sin(2 * np.pi * f * tief * v * (1 + .004 * np.sin(9 * v)) + p) for f, p in ((49, 0), (73.4, 1), (311, 2), (329.6, 0), (466, 1))) / 5 * np.exp(-v * 1.9), .006, .4), g)
def wisch(t, g=.06): leg(fx, t, fade(noise(.40, 500, 3800, r), .10, .22), g)
hau = lambda t, g: leg(fx, t, noise(.3, 60, 900, r) * E(18, .3) + S(120, .3) * E(20, .3) * .6, g)
def puls(a, b, s0, s1, g):
    t = a
    while t < b: q = (t - a) / (b - a); [leg(fx, t + d, np.sin(2 * np.pi * (48 * t_(.2) + 2 * (1 - np.exp(-t_(.2) * 30)))) * E(15, .2), g * k * (.5 + .5 * q)) for d, k in ((0, 1), (.2, .6))]; t += s0 + (s1 - s0) * q

# Grundton: leises Haus, Uhr, tiefe Spannungstöne (keine Musik)
drin = h(16.4, 17.4) * (1 - h(32.6, 33.4)); fx += noise(ENDE, 60, 340, r)[:N] * .013 + noise(ENDE, 300, 1600, r)[:N] * .003 * drin
dr = sum(np.sin(2 * np.pi * f * u + p + .6 * np.sin(u * .23 + p)) for f, p in ((49, 0), (51.9, 1), (73.4, 2), (98.3, 3))) / 4; stille = np.ones(N)
for a, b in ((2.0, 2.25), (15.0, 15.9), (25.2, 28.5), (34.35, 34.8), (45.6, 46.1), (53.2, 53.7), (55.9, 56.6)): stille *= 1 - .95 * h(a, a + .15) * (1 - h(b, b + .15))
fx += dr * (.022 + .012 * h(8, 14) + .014 * h(20, 25) + .014 * h(38, 50)) * stille
rausch = lambda t, d, g: leg(fx, t, fade(noise(d, 900, 6500, r) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 23 * t_(d)))), .02, .08), g)
schritt = lambda t, g: leg(fx, t, noise(.09, 120, 1800, r) * E(46, .09), g); klinke = lambda t, g: (leg(fx, t, noise(.12, 600, 4400, r) * E(30, .12), g), leg(fx, t + .05, S(420, .1) * E(40, .1), g * .5))
fx[:int(3.4 * SR)] += noise(3.4, 1200, 5200, r)[:int(3.4 * SR)] * .010; stich(0, .15); leg(fx, 0, noise(.14, 200, 3200, r) * E(26, .14), .16)
stich(2.15, .34); leg(fx, 2.15, S(50, 1.3) * E(3, 1.3), .30); wisch(3.35, .06)
for t in np.arange(3.6, 5.2, .5): leg(fx, t, S(2100, .03) * E(120, .03) + noise(.03, 1500, 5000, r) * E(120, .03), .022)
wisch(5.15, .05); wisch(6.3, .05)
for t in np.arange(6.55, 8.25, .175): schritt(t, .15)
for t in np.arange(8.35, 9.85, .39): klinke(t, .17)
wisch(10.0, .05); fx[int(10.1 * SR):int(12.9 * SR)] += noise(2.8, 1200, 5200, r)[:int(12.9 * SR) - int(10.1 * SR)] * .010; stich(10.35, .16, 1.1); wisch(12.7, .05)
for t in (13.38, 14.18, 14.98): hau(t, .55); leg(fx, t, noise(.35, 45, 700, r) * E(12, .35), .45)
klinke(15.55, .24); leg(fx, 15.62, noise(.05, 700, 5200, r) * E(80, .05) + S(700, .05) * E(80, .05), .26); stich(15.6, .14); auf(15.98, .10)
for t in (16.9, 17.3, 17.65): schritt(t, .09)
leg(fx, 18.35, fade(noise(.55, 500, 3200, r), .2, .3), .035); wisch(18.35, .04); rausch(20.15, .45, .10); rausch(22.35, .3, .07); fx[int(20.3 * SR):int(22.4 * SR)] += noise(2.1, 1400, 5200, r)[:int(22.4 * SR) - int(20.3 * SR)] * .012
wisch(23.05, .05)
for t in (25.6, 26.35, 27.1): leg(fx, t, (S(1180, .09) + .5 * S(1770, .09)) * E(18, .09), .055)                                                       # Bewegungsalarm piept
leg(fx, 25.6, fade(noise(2.0, 250, 1500, r) * (.4 + .6 * np.abs(np.sin(2 * np.pi * 1.3 * t_(2.0)))), .3, .4), .024)                                          # Schleifen auf dem Boden
stich(28.5, .50); rumms(28.52, .34)
for t in np.arange(28.8, 31.2, .23): leg(fx, t, noise(.10, 120, 1500, r) * E(34, .10), .15)
leg(fx, 31.32, noise(.2, 80, 1100, r) * E(20, .2), .30); leg(fx, 32.18, noise(.3, 400, 6500, r) * E(20, .3) + S(260, .3) * E(24, .3) * .5, .32); rausch(32.25, .8, .06)
for t in np.arange(31.6, 33.7, .175): schritt(t, .17)
[schritt(q, .13) for q in (33.0, 33.3, 33.62, 33.95, 34.25)]; stich(33.12, .36); leg(fx, 33.14, S(50, 1.2) * E(3, 1.2), .28)
for t in (34.75, 35.0, 36.6): leg(fx, t, S(3100, .18) * E(20, .18) + .6 * S(4270, .18) * E(24, .18), .035)
wisch(38.2, .07); stich(38.35, .22, 1.15)
for t in (38.4, 38.8, 39.2): leg(fx, t, noise(.16, 100, 1200, r) * E(22, .16), .13)
for t in (42.45, 42.95): leg(fx, t, np.sign(S(158, .28)) * fade(np.ones(len(t_(.28))), .02, .05), .05)
[leg(fx, 42.5 + d, (S(f, .2) + .3 * S(2 * f, .2)) * E(9, .2), .08) for d, f in ((0, 1318), (.12, 1760))]
for t in (45.75, 47.95, 50.45, 52.85): wisch(t, .06)
for t in (45.1, 45.5, 47.4, 47.8): schritt(t, .10)
stich(46.0, .12); stich(48.2, .15, 1.1); stich(53.65, .22, 1.2)
for t in (53.5, 53.9, 54.4): leg(fx, t, S(3100, .18) * E(20, .18) + .6 * S(4270, .18) * E(24, .18), .045)
leg(fx, 56.0, noise(.06, 500, 5000, r) * E(70, .06) + S(180, .06) * E(50, .06), .34); stich(56.02, .30); leg(fx, 56.03, S(44, 1.6) * E(3, 1.6), .32)
puls(8.4, 13.2, .80, .62, .18); puls(23.4, 28.4, .95, .60, .22); puls(35.6, 42.3, .85, .75, .14); puls(46.0, 55.8, .72, .50, .18); puls(56.7, 59.6, .46, .36, .17)
leg(fx, 59.62, S(46, 1.6) * E(3, 1.6) + noise(1.6, 28, 420, r)[:len(t_(1.6))] * E(5, 1.6), .45); fx[int(60 * SR):] *= np.clip(1 - (u[int(60 * SR):] - 60) / 4, .3, 1)
for a in (60.3, 60.55): leg(fx, a, S(990, .12) * E(40, .12), .10)
np.save('/tmp/claude-0/s/196636739748/scratchpad/teile_t.npy', np.stack([st, fx])) if Path('/tmp/claude-0/s/196636739748/scratchpad').exists() else None
c = np.cumsum(np.r_[np.zeros(1200), np.abs(st), np.zeros(1201)]); e = (c[2400:2400 + N] - c[:N]) / 2400; fx *= 1 - .40 * np.clip(e / .05, 0, 1); m = np.tanh((st + fx) * 1.6) / 1.6
write_wav(O / 'ton/mix.wav', fade(m * .9 / max(.9, np.abs(m).max()), .002, .08)); print('Spitze', np.abs(m).max().round(2))
