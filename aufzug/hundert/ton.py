"""Ton „Hundert“: 1. Stimme, 2. Handlungsgeräusche, 3. Musik, 4. Raumton. Alle Geräusche laufen über ../klang.py"""
import sys, json, numpy as np
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path[:0] = [str(O), str(O.parent), str(O.parents[1] / 'viral-story-engine/backend')]
from klang import Klang, lade, blende, SR; from plan import P, ENDE, KARTE; from app.media.dsp import write_wav
N = int(ENDE * SR); u = np.arange(N) / SR; h = lambda a, b: np.clip((u - a) / (b - a), 0, 1); q = lambda x: np.sqrt((x ** 2).mean() + 1e-14); db = lambda x: 10 ** (x / 20)
def band(y, lo, hi): f = np.fft.rfftfreq(len(y), 1 / SR); m = np.clip((f - lo * .8) / (lo * .4), 0, 1) * np.clip((hi * 1.2 - f) / (hi * .4), 0, 1); return np.fft.irfft(np.fft.rfft(y) * m, len(y))
laut = lambda x: np.sqrt(np.mean(x[np.abs(x) > .25 * np.abs(x).max()] ** 2)); r = np.random.default_rng(3)
def hall(sek, ab): t = np.arange(int(sek * SR)) / SR; k = band(r.normal(size=len(t)) * np.exp(-t * ab), 200, 5000); return k / np.sqrt((k ** 2).sum())
eng, flur = hall(.15, 38), hall(.75, 8.5); A = {k: lade(O / f'ton/{k}.wav') for k in {p[2] for p in P}}; st = np.zeros(N)
def leg(b, t, x): i = int(t * SR); n = min(len(x), N - i); b[i:i + n] += x[:n]
LAUT = {6.6: 1.05, 9.5: 1.1, 22.4: 1.15, 30.4: 1.2, 38.4: 1.3, 49.9: 1.1, 67.1: 1.0, 68.4: 1.0}
for t, rolle, k, a, b, _ in P:
    x = blende(A[k][int(a * SR):int(b * SR)], .012 if t < .2 else .02, .05); x *= .115 * LAUT.get(t, 1.1) / laut(x); leg(st, t, x); im = rolle == 'junge' and t < 20; k2 = eng if im or rolle == 'du' else flur; n = len(x) + len(k2); leg(st, t, np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k2, n), n) * (.10 if im else .22 if rolle == 'mann' and t < 40 else .13))
# ---------------- Handlungsgeräusche, jeder Fußaufsatz aus der Bewegungssimulation
K = Klang(ENDE); F = json.load(open(O / 'auftritte.json')); schwer = [.18, .88, 1.58, 2.28, 2.98, 3.68]
K.setze(2.7, 'kleider_schrank', 'Wir drehen uns im Schrank, die Kleider schwingen', -33)
K.setze(4.72, 'kind_laeuft_weg', 'Mia rennt ins Wohnzimmer', -31)
mia = [t for t, *_ in F['mia'] if 19.5 < t < 21.3]; leise = [.32, .58, .80, 1.12, 1.48, 1.72]
for t, a in zip(mia, leise): K.setze(t - .02, 'kind_laeuft_weg', 'Mia kommt barfuß zurück', -39, a, a + .16, .93)
K.setze(24.55, 'schiebetuer_auf', 'Wir schieben die Schranktür auf', -30, .0, 1.5)
K.setze(35.55, 'kleider_schrank', 'Mia klettert zwischen die Kleider', -36, .3, 1.3, .9)
K.setze(36.55, 'schiebetuer_zu', 'Wir schieben die Tür zu', -28)
gang = [t for t, *_ in F['mann'] if 44 < t < 48.6]
for t, a in zip(gang, schwer): K.setze(t - .02, 'schwere_schritte', 'Der Vater kommt auf uns zu', -27, a, a + .55)
K.setze(48.35, 'mantel_knien', 'Der Vater kniet sich hin', -31, .35, 1.6)
K.setze(55.65, 'schiebetuer_auf', 'Der Junge öffnet die Tür von innen', -34, .0, 1.4, 1.12, wieder='dieselbe Tür, 31 s später, von innen und schneller')
weg = [t for t, *_ in F['mann'] if 60.0 < t < 61.6][::2]
for i, (t, a) in enumerate(zip(weg, (4.38, .88, 2.28))): K.setze(t - .02, 'schwere_schritte', 'Vater und Sohn gehen zur Haustür', -34 - 2 * i, a, a + .30, .95, wieder='gleiche Schuhe, Abgang wird leiser' if a in schwer else None)
K.setze(60.35, 'haustuer_auf_nacht', 'Die Haustür geht auf, Nachtluft kommt herein', -32, 0, 4.0)
ok = K.pruefe()
# ---------------- Raumton und Musik
raum = np.tile(blende(lade(O.parent / 'geraeusche/haus_nachts.mp3'), .0, .0), 9)[:N]; raum *= db(-50) / q(raum)
m = lade(O / 'ton/musik.mp3'); m = np.interp(np.linspace(0, len(m) - 1, N), np.arange(len(m)), m); m = blende(m, .02, .2); rede = np.zeros(N, bool)
for t, _, _, a, b, _ in P: rede[int(t * SR):int((t + b - a) * SR)] = True
k = 5 * SR; c = np.cumsum(np.r_[np.zeros(k // 2), m ** 2, np.zeros(k // 2 + 1)]); e = np.sqrt((c[k:k + N] - c[:N]) / k) + 1e-6; m *= (q(m) / np.maximum(e, .4 * q(m))) ** .5; m -= .35 * band(m, 1000, 3400); m *= q(st[rede]) / q(m[rede]) * db(-9)
bs, bm = band(st, 300, 3400), band(m, 300, 3400); g = np.full(N, 2.15)
for t, _, _, a, b, _ in P: i, j = int(t * SR), int((t + b - a) * SR); z = min(1.0, q(bs[i:j]) / q(bm[i:j]) * db(-10.5), q(st[i:j]) / q(m[i:j]) * db(-8.5)); s = h(t - .35, t) * (1 - h(t + b - a, t + b - a + .6)); g = np.minimum(g, 2.15 - (2.15 - z) * s)
for a, b, v in ((8.1, 9.4, .45), (37.7, 43.6, .16), (66.0, ENDE, .35)): g *= 1 - (1 - v) * h(a, a + .9) * (1 - h(b, b + 1.6))                                   # Musik tritt zurück, wenn der Zähler bei hundert ist
g *= 1 - h(ENDE - 1.2, ENDE); duck = np.clip(np.convolve(np.abs(st[::480]), np.ones(12) / 12, 'same') / .05, 0, 1); fx = K.spur * (1 - .30 * np.interp(u, np.arange(len(duck)) / 100, duck)); mu = m * g
for name, x in (('mix', st + fx + raum + mu), ('mix_ohne', st + fx + raum)): x = np.tanh(x * 1.5) / 1.5; write_wav(O / f'ton/{name}.wav', blende(x * min(1, .9 / np.abs(x).max()), .002, .1))
print('Stimme zu Musik / zu Geräusch (dB, Sprachbereich):', [(t, round(20 * np.log10(q(bs[int(t * SR):int((t + b - a) * SR)]) / q(band(mu[int(t * SR):int((t + b - a) * SR)], 300, 3400)))), round(20 * np.log10(q(st[int(t * SR):int((t + b - a) * SR)]) / q(fx[int(t * SR):int((t + b - a) * SR)] + 1e-7)))) for t, _, _, a, b, _ in P])
print('Musikpegel je 5 s', [round(20 * np.log10(q(mu[i:i + 5 * SR]))) for i in range(0, N - 4 * SR, 5 * SR)]); sys.exit(0 if ok else 1)
