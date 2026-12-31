"""Ton „Das längste Spiel der Welt“: Stimme, Handlungsgeräusche, Park. Keine Musik (Wunsch des Nutzers). Alle Geräusche laufen über ../klang.py"""
import sys, json, numpy as np
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path[:0] = [str(O), str(O.parent), str(O.parents[1] / 'viral-story-engine/backend')]
from klang import Klang, lade, blende, SR; from plan import P, ENDE; from app.media.dsp import write_wav
N = int(ENDE * SR); u = np.arange(N) / SR; h = lambda a, b: np.clip((u - a) / (b - a), 0, 1); q = lambda x: np.sqrt((x ** 2).mean() + 1e-14); db = lambda x: 10 ** (x / 20)
def band(y, lo, hi): f = np.fft.rfftfreq(len(y), 1 / SR); m = np.clip((f - lo * .8) / (lo * .4), 0, 1) * np.clip((hi * 1.2 - f) / (hi * .4), 0, 1); return np.fft.irfft(np.fft.rfft(y) * m, len(y))
laut = lambda x: np.sqrt(np.mean(x[np.abs(x) > .25 * np.abs(x).max()] ** 2)); r = np.random.default_rng(5)
def hall(sek, ab): t = np.arange(int(sek * SR)) / SR; k = band(r.normal(size=len(t)) * np.exp(-t * ab), 200, 5000); return k / np.sqrt((k ** 2).sum())
eng, flur, kell = hall(.18, 30), hall(.65, 10), hall(1.1, 6); A = {k: lade(O / f'ton/{k}.wav') for k in {p[2] for p in P}}; st = np.zeros(N)
def leg(b, t, x): i = int(t * SR); n = min(len(x), N - i); b[i:i + n] += x[:n]
LAUT = {20.4: 1.8, 26.4: 1.6, 34.1: 1.9, 32.75: 1.6, 35.5: 1.6, 88.3: 1.7, 78.9: 1.5, 6.5: 1.5, 48.9: 1.6, 65.6: 1.6, .12: 1.8, 3.35: 1.7, 15.0: 1.7, 24.4: 1.7, 28.8: 2.2, 36.9: 1.6, 39.9: 1.6, 41.6: 1.6, 56.9: 1.6, 64.0: 1.4, 71.0: 1.6, 76.8: 1.4, 81.1: 1.6, 84.2: 1.7}
for t, rolle, k, a, b, _ in P:
    x = blende(A[k][int(a * SR):int(b * SR)], .004 if t < 1 else .03, .012 if t == 15.6 else .06)
    x *= .115 * LAUT.get(t, 1.4) / laut(x); leg(st, t, x); k2 = eng; n = len(x) + len(k2); leg(st, t, np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k2, n), n) * (.16 if rolle == 'tod' else .03))
K = Klang(ENDE); F = json.load(open(O / 'auftritte.json'))
K.setze(.0, 'taschenuhr', 'Der Tod hält seine Taschenuhr hoch', -21, .0, 4.8)
K.setze(6.35, 'taschenuhr', 'Er steckt die Uhr ein', -26, .0, .35, .9, wieder='Uhr zu')
K.setze(14.3, 'buch_knall', 'Der Spielkarton knallt auf den Tisch', -14, .0, 1.1, 1.25)
K.setze(19.5, 'buch_knall', 'Das Regelbuch schlägt auf', -10, .0, .72, .85, wieder='viel schwerer')
K.setze(23.32, 'wuerfel', 'Theo würfelt', -13, .0, 1.4)
K.setze(28.36, 'plastik_ab', 'Das Papp-Gefängnis fällt über den Tod', -18, .0, .6, .7)
K.setze(28.9, 'lamellen_ruetteln', 'Der Tod rüttelt am Gitter', -20, .2, 1.3)
K.setze(32.6, 'jahreszeiten', 'Herbst, Winter, Frühling ziehen vorbei', -25, .0, 4.6)
K.setze(36.72, 'papier', 'Die Zeitung', -20, .3, .9)
K.setze(38.5, 'alte_schlurfen', 'Uralte Leute füllen den Park', -20, .3, 2.6)
K.setze(41.5, 'alte_schlurfen', 'Es sind noch mehr geworden', -24, 2.8, 5.8, .95)
K.setze(48.5, 'alte_schlurfen', 'Opa kommt mit seinem Stock', -23, 1.0, 3.0, 1.1, wieder='nur Opa')
K.setze(68.78, 'wuerfel', 'Der letzte Wurf', -14, .0, 1.9, .72, wieder='langsamer, der entscheidende Wurf')
K.setze(72.7, 'mantel_knien', 'Der Tod reicht Opa die Hand', -25, .3, 1.6)
K.setze(75.7, 'alte_schlurfen', 'Alle gehen den Weg hinunter', -23, .2, 4.8, .9, wieder='jetzt gehen sie')
K.setze(82.5, 'taschenuhr', 'Die Uhr tickt wieder', -19, .9, 4.6, wieder='er ist zurück')
for i, t in enumerate((85.58, 86.3, 87.02)): K.setze(t + .42, 'wuerfel', 'Der Würfel dreht sich in der Knochenhand', -21, .45 + .2 * i, .62 + .2 * i, 1.1)
K.setze(88.0, 'taschenuhr', 'Die Uhr tickt weiter', -30, 1.0, 4.4, wieder='offenes Ende')
ok = K.pruefe()
def schleife(x): n = SR; y = np.zeros(N + len(x)); f = np.sin(np.linspace(0, np.pi / 2, n)); x = x.copy(); x[:n] *= f; x[-n:] *= f[::-1]; [y.__setitem__(slice(i, i + len(x)), y[i:i + len(x)] + x) for i in range(0, N, len(x) - n)]; return y[:N]
def bett(name, db_, huelle, ab=0., bis=None): x = schleife(lade(O.parent / f'geraeusche/{name}.mp3')[int(ab * SR):int(bis * SR) if bis else None]); return x * db(db_) / q(x) * huelle
zw = lambda a, b, r1=.6, r2=.6: h(a, a + r1) * (1 - h(b, b + r2)); from klang import pegel
def atem(name, a, b, db_, ab=0.): x = np.zeros(N); y = schleife(lade(O.parent / f'geraeusche/{name}.mp3')[int(.3 * SR):]); i, j = int(a * SR), int(b * SR); x[i:j] = blende(y[int(ab * SR):int(ab * SR) + j - i], .25, .35); return x * db(db_) / pegel(y)
park = bett('park_voegel', -33, .85 * (1 - h(32.5, 32.8)) + .8 * zw(36.6, 81.9, .4, .6) * (1 - .45 * zw(56.5, 80.5, 2, .5)) + .7 * h(83.9, 84.3) * (1 - .4 * h(84.3, 85)))
ton = bett('dunkler_grundton', -40, .5 * zw(0, 12, .05, 2) + 1.0 * zw(56.5, 80.6, 2, .6) + 1.3 * h(81.8, 83.8), 3, 19) + bett('spannung_schleichen', -36, .7 * zw(0, 5.5, .05, 1) + .8 * zw(60.6, 70.5, 1.5, .4) + 1.2 * h(82.0, 83.9), .3)
herz = lade(O.parent / 'geraeusche/herzschlag.mp3'); leg(ton, 66.9, blende(herz[int(.55 * SR):int(3.4 * SR)] * db(-26) / pegel(herz), .1, .3)); luft = wind = bett('haus_nachts', -46, np.ones(N))
fuell = park + ton + luft; leise = lambda: fuell * (1 - .6 * np.interp(u, np.arange(len(duck)) / 100, duck))
duck = np.clip(np.convolve(np.abs(st[::480]), np.ones(12) / 12, 'same') / .05, 0, 1); fx = K.spur * (1 - .62 * np.interp(u, np.arange(len(duck)) / 100, duck)); x = st + fx + leise(); x = np.tanh(x * 1.5) / 1.5
write_wav(O / 'ton/mix.wav', blende(x * min(1, .9 / np.abs(x).max()), .002, .5)); L5 = [20 * np.log10(q(x[i:i + SR // 2])) + 9 for i in range(0, N - SR // 2, SR // 2)]; still = [(i / 2, round(v)) for i, v in enumerate(L5) if v < -38]; print('Stille Stellen (unter -38 dB):', still); ok = ok and not still; print('Stimme zu Geräusch (dB)', [(t, round(20 * np.log10(q(st[int(t * SR):int((t + b - a) * SR)]) / q((fx + leise())[int(t * SR):int((t + b - a) * SR)])))) for t, _, _, a, b, _ in P]); sys.exit(0 if ok else 1)
