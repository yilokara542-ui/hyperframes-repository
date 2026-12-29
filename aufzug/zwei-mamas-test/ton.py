"""Tonmischung „Zwei Mamas“, Testversion mit Musik. Alle Geräusche selbst erzeugt. Kein Seil-Ächzen (Nutzer-Feedback)."""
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
A = {k: read_wav(O / f'ton/{k}.wav') for k in {p[2] for p in P}}
def hall(sek, ab): q = r.normal(size=int(sek * SR)) * np.exp(-t_(sek)[:int(sek * SR)] * ab); q = band(q, 200, 5000); return q / np.sqrt((q ** 2).sum())
klein, flur = hall(.22, 26), hall(.7, 9)
LAUT = {13.0: 1.3, 17.9: 1.7, 19.0: 1.35, 25.0: 1.3, 33.1: 1.7, 34.3: 1.9, 35.95: 2.6, 37.6: 1.6, 39.9: 1.9, 43.0: 1.8, 57.6: 1.5}
for t, rolle, k, a, b, _ in P:
    x = fade(A[k][int(a * SR):int(b * SR)].copy(), .02, .05); x *= .10 * LAUT.get(t, 1.4) / pegel(x)
    if rolle == 'a': y = pegel(x); x = np.tanh(band(x, 330, 3700) * 4) / 3; x *= y * 1.05 / pegel(x)
    leg(st, t, x); leg(st, t, falt(x, flur if 37 < t < 45 else klein), .05 if rolle == 'a' or t > 45 else .10)
def rumms(t, g): d = 1.8; leg(fx, t, noise(d, 28, 420, r) * E(5, d) + np.sin(2 * np.pi * (44 * t_(d) + 3 * (1 - np.exp(-t_(d) * 20)))) * E(4, d) * .8, g)
def tuer(t, g): leg(fx, t - .2, fade(noise(.24, 120, 1800, r), .14, .02), g * .45); leg(fx, t, noise(.5, 45, 1100, r) * E(12, .5) + S(92, .5) * E(14, .5) * .6, g)
def auf(t, g=.13): leg(fx, t, fade(noise(.42, 140, 1900, r), .06, .18), g)
def stich(t, g, tief=1.): d = 2.4; v = t_(d); leg(fx, t, fade(sum(np.sin(2 * np.pi * f * tief * v * (1 + .004 * np.sin(9 * v)) + p) for f, p in ((49, 0), (73.4, 1), (311, 2), (329.6, 0), (466, 1))) / 5 * np.exp(-v * 1.9), .006, .4), g)
def wisch(t, g=.06): leg(fx, t, fade(noise(.40, 500, 3800, r), .10, .22), g)
hau = lambda t, g: leg(fx, t, noise(.3, 60, 900, r) * E(18, .3) + S(120, .3) * E(20, .3) * .6, g)

# ---------------- Musik: selbst erzeugt. Zupfen und Bass (neugierig), Jagd, warmes Wiedersehen, Kippen ins Unheimliche
mu = np.zeros(N); ton = lambda n: 440 * 2 ** ((n - 69) / 12)
def zupf(t, n, g, k=9, d=.6): v = t_(d); f = ton(n); leg(mu, t, sum(np.sin(2 * np.pi * f * h * v) * np.exp(-v * k * (1 + .5 * h)) / h for h in (1, 2, 3, 4)), g)
def bass(t, n, g, d=.35): v = t_(d); f = ton(n); leg(mu, t, fade(np.sin(2 * np.pi * f * v) + .35 * np.sin(4 * np.pi * f * v), .005, .06) * np.exp(-v * 6), g)
def besen(t, g): leg(mu, t, noise(.07, 4000, 11000, r) * E(55, .07), g)
def pauke(t, g): leg(mu, t, np.sin(2 * np.pi * (52 * t_(.3) + 3 * (1 - np.exp(-t_(.3) * 28)))) * E(11, .3), g)
def flaeche(a, b, noten, g):
    d = b - a; v = np.arange(int(d * SR)) / SR; leg(mu, a, fade(sum(np.sin(2 * np.pi * ton(n) * v * (1 + e) + n) for n in noten for e in (-.0015, .0015)) / len(noten), min(.6, d / 3), min(.6, d / 3)), g)
def schleich(a, b, g, schritt=.25, dreh=0):
    M = [57, None, 60, 64, None, 63, 60, None, 56, None, 59, 62, None, 64, 62, None]; B = [45, 45, 40, 40]; i = 0; t = a
    while t < b - .05:
        n = M[i % 16]; q = min(1, .55 + i / 40)
        if n: zupf(t, n + dreh, g * q)
        if i % 4 == 0: bass(t, B[(i // 4) % 4] + dreh, g * 1.5)
        if i % 4 == 2: besen(t, g * .55)
        i += 1; t += schritt
def jagd(a, b, g):
    i = 0; t = a; M = [57, 57, 60, 57, 63, 62, 60, 57]
    while t < b - .05: zupf(t, M[i % 8] + (12 if (i // 8) % 2 else 0), g * .9, 14, .3); (pauke(t, g * 2.0) if i % 4 == 0 else None); (besen(t, g * .8) if i % 2 else None); (bass(t, 33 + (3 if (i // 16) % 2 else 0) + 12, g * 1.4, .22) if i % 2 == 0 else None); i += 1; t += .145
schleich(1.95, 15.55, .050); schleich(19.0, 22.2, .050, .25, 2); jagd(22.45, 24.15, .042); schleich(25.9, 26.8, .045)
flaeche(28.2, 34.1, (45, 51, 57, 58), .050); jagd(34.4, 41.2, .046); flaeche(41.25, 42.9, (40, 46, 52, 53), .075); jagd(42.95, 47.05, .050)
flaeche(48.8, 56.2, (57, 61, 64, 69), .034)
for i, n in enumerate((69, 73, 76, 81, 76, 73, 74, 78, 81, 86, 81, 78, 69, 73, 76, 81, 85, 81, 76, 73, 74, 78)): zupf(49.0 + i * .30, n, .040, 6, .8)
flaeche(56.0, 65.4, (45, 46, 51, 57), .060)
for i in range(7): zupf(57.4 + i * .62, (69, 68, 64, 63, 62, 58, 57)[i], .040, 4, 1.2)
# ---------------- Umgebung und Geräusche
raus = h(45.1, 45.5); fx += noise(ENDE, 90, 500, r)[:N] * .006 + noise(ENDE, 300, 2500, r)[:N] * .006 * raus
for t in (49.3, 50.9, 53.2, 55.1): [leg(fx, t + d, fade(np.sin(2 * np.pi * (3300 + 700 * np.sin(2 * np.pi * 14 * t_(.09))) * t_(.09)), .02, .04), .016) for d in (0, .14, .3)]        # Vögel
schritt = lambda t, g: leg(fx, t, noise(.09, 120, 1700, r) * E(46, .09), g); klack = lambda t, g, f=900: leg(fx, t, noise(.05, f * .6, 5000, r) * E(80, .05) + S(f, .05) * E(90, .05) * .5, g)
stich(0, .20); wisch(1.86, .07); hau(0.02, .20)
for t in (3.95, 5.25, 5.75): klack(t, .06, 700)
wisch(8.36, .10); klack(9.13, .07, 1500)
for t in (9.62, 9.82): leg(fx, t, fade(noise(.16, 1200, 6500, r), .03, .06), .09)                                                           # Stift macht das Kreuz
leg(fx, 10.0, np.sign(S(150, .32)) * fade(np.ones(len(t_(.32))), .02, .06), .045); wisch(11.45, .06); klack(12.27, .16, 520); stich(13.05, .10, 1.2)
wisch(15.72, .12); leg(fx, 15.95, noise(.18, 200, 4200, r) * E(26, .18), .32); v = t_(1.05); leg(fx, 15.98, fade(np.sin(2 * np.pi * (900 * v - 260 * v * v)), .03, .1), .045)        # Kuchen fliegt
leg(fx, 17.05, noise(.35, 70, 1500, r) * E(13, .35) + S(85, .35) * E(14, .35), .42); [leg(fx, 17.2 + d, noise(.06, 200, 1400, r) * E(50, .06), .10) for d in (.1, .24, .45)]
leg(fx, 17.75, S(61, 1.0) * E(3.5, 1.0), .20); klack(20.0, .10, 1800); leg(fx, 20.02, fade(noise(.2, 1500, 7000, r), .02, .1), .07); leg(fx, 21.42, noise(.12, 300, 4500, r) * E(34, .12), .34)
wisch(22.35, .14)
for i in range(11): t = 22.62 + i * .125; leg(fx, t, noise(.14, 200, 3800, r) * E(24, .14), .15); (leg(fx, t, (S(1240 + 170 * i, .3) + .5 * S(2130 + 190 * i, .3)) * E(13, .3), .05) if i % 2 == 0 else None)
wisch(24.1, .13); [leg(fx, 24.40 + d, (S(f, .5) + .3 * S(2 * f, .5)) * E(7, .5), .055) for d, f in ((0, 1318), (.10, 1760))]                      # Pling: beide wieder da
for t in (26.9, 27.45): [leg(fx, t + d, (S(f, .16) + .4 * S(2 * f, .16)) * E(9, .16), .085) for d, f in ((0, 988), (.14, 1318), (.28, 1568))]; leg(fx, t, np.sign(S(158, .3)) * fade(np.ones(len(t_(.3))), .02, .05), .030)
klack(28.02, .12); stich(31.15, .20, 1.1); stich(33.0, .16); leg(fx, 33.35, noise(.2, 60, 700, r) * E(18, .2), .20)
for i in range(16): leg(fx, 34.5 + i * .05, noise(.05, 1500, 7000, r) * E(50, .05), .06)
for i in range(46): klack(35.25 + 1.0 * r.random() ** 1.3, .05 + .04 * r.random(), 500 + 500 * r.random())
for i in range(5): schritt(35.35 + i * .16, .16)
for t in (35.88, 36.20): v = t_(.4); leg(fx, t, fade(np.sin(2 * np.pi * (500 * v + 900 * v * v)), .02, .08), .06)                               # Ausrutscher
rumms(36.36, .42); rumms(36.68, .42); klack(36.68, .2, 420); klack(37.0, .2, 380)
for t in np.arange(37.55, 39.3, .165): schritt(t, .17)
for t in np.arange(39.62, 41.1, .224): leg(fx, t, noise(.10, 500, 4200, r) * E(34, .10) + S(330, .10) * E(40, .10) * .4, .15)
stich(41.3, .26); leg(fx, 41.55, fade(noise(.6, 60, 500, r), .3, .2), .16)
for t in (42.3, 42.62, 42.95, 43.3, 43.65, 44.0, 44.35, 44.7): hau(t, .12 + .02 * (t - 42))
for t in (43.45, 43.6, 43.8, 44.05, 44.2): leg(fx, t, S(3100, .18) * E(20, .18) + .6 * S(4270, .18) * E(24, .18), .045)
klack(44.62, .26, 640); auf(45.05, .12); wisch(45.1, .10)
for t in np.arange(45.2, 46.2, .165): schritt(t, .13)
for t in np.arange(46.1, 47.1, .15): schritt(t, .15)
tuer(46.98, .42); leg(fx, 47.22, noise(.3, 50, 900, r) * E(16, .3) + S(120, .3) * E(15, .3), .42); leg(fx, 47.45, fade(S(1900, .5) * (.5 + .5 * S(19, .5)), .05, .3), .014)      # Schlag gegen die Scheibe, Gesichter quietschen
v = t_(1.2); leg(fx, 48.62, fade(np.tanh(3 * np.sin(2 * np.pi * (70 * v - 14 * v * v))) * .5 + noise(1.2, 80, 900, r)[:len(v)], .3, .3), .055); leg(fx, 49.6, fade(noise(.22, 1800, 4200, r), .03, .12), .05); klack(50.05, .16, 300)      # Auto hält, Autotür
for t in np.arange(51.8, 52.6, .165): schritt(t, .11)
leg(fx, 52.62, noise(.2, 80, 900, r) * E(18, .2), .18); leg(fx, 54.45, fade(noise(.25, 2500, 8000, r), .04, .1), .05); stich(55.74, .30); leg(fx, 55.74, S(55, 1.2) * E(3, 1.2), .25); leg(fx, 57.05, S(48, .8) * E(4, .8), .20)
stich(59.9, .14, 1.15); leg(fx, 60.36, fade(noise(.4, 200, 2600, r), .15, .15), .12); stich(60.72, .36); leg(fx, 60.74, S(46, 1.6) * E(3, 1.6), .32)
for a in (62.1, 62.35): leg(fx, a, S(990, .12) * E(40, .12), .10)
def huelle(x): c = np.cumsum(np.r_[np.zeros(2400), np.abs(x), np.zeros(2401)]); return (c[4800:4800 + N] - c[:N]) / 4800
ruhe = np.ones(N)
for a, b in ((17.05, 18.9), (21.3, 22.3), (24.2, 25.7), (47.05, 48.7), (55.7, 56.6)): ruhe *= 1 - .9 * h(a, a + .08) * (1 - h(b, b + .15))      # Stille betont den Gag
e = np.clip(huelle(st) / .05, 0, 1); musik = mu * ruhe * 1.75 * (1 - .60 * e); fx *= 1 - .35 * e; m = np.tanh((st + fx + musik) * 1.6) / 1.6
np.save('/tmp/claude-0/s/196636739748/scratchpad/teile3.npy', np.stack([st, fx, musik])) if Path('/tmp/claude-0/s/196636739748/scratchpad').exists() else None
write_wav(O / 'ton/mix.wav', fade(m * .9 / max(.9, np.abs(m).max()), .002, .08)); print('Spitze', np.abs(m).max().round(2))
