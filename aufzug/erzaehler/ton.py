"""Ton „Mach nicht auf“: Stimme, Handlungsgeräusche, Countdown. Keine Musik (Wunsch des Nutzers). Alle Geräusche laufen über ../klang.py"""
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
LAUT = {.15: 1.9, 3.45: 1.5, 15.6: 2.2, 21.3: 1.8, 28.6: 1.5, 33.0: 1.5, 37.4: 1.45, 42.0: 1.6, 43.9: 1.6, 45.4: 1.5, 47.9: 1.3, 50.5: 1.4, 52.9: 1.55, 60.3: 1.7, 63.2: 2.1, 65.4: 1.75, 72.2: 1.6, 76.4: 2.4, 81.6: 1.8, 12.8: 2.0, 55.0: 2.0, 51.85: 1.7, 49.45: 2.2}
for t, rolle, k, a, b, _ in P:
    x = blende(A[k][int(a * SR):int(b * SR)], .004 if t < 1 else .03, .012 if t == 15.6 else .06)
    if t in (47.9, 50.5, 52.9): x = band(x, 110, {47.9: 1500, 50.5: 2300, 52.9: 3600}[t])      # die Stimme kommt hörbar aus dem Schrank
    x *= .115 * LAUT.get(t, 1.4) / laut(x); leg(st, t, x); k2 = eng; n = len(x) + len(k2); leg(st, t, np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k2, n), n) * (.22 if t in (47.9, 50.5, 52.9) else .14 if t > 56 else .05 if rolle == 'erz' else .09))
K = Klang(ENDE); F = json.load(open(O / 'auftritte.json'))
K.setze(.0, 'schrank_knarrt', 'Die Schranktür geht hinter Theo auf', -24, .3, 2.6)
K.setze(5.7, 'pizza_kauen', 'Theo beißt in seine Pizza', -23, .0, 1.2)
K.setze(10.35, 'pizza_kauen', 'Theo kaut weiter', -24, 1.3, 2.0, wieder='er isst einfach weiter')
K.setze(13.1, 'riesen_schritte', 'Etwas Riesiges kommt näher, der Boden bebt', -17, .6, 3.0)
K.setze(15.3, 'riesen_schritte', 'Die Schritte sind direkt vor der Tür', -13, .6, 2.0, .94, wieder='lauter, direkt vor der Tür')
K.setze(16.97, 'tuer_birst', 'Das Monster bricht durch die Tür', -9, .16, 1.7)
K.setze(19.1, 'monster_bruellen', 'Das Monster brüllt Theo an', -11, .05, 2.45)
K.setze(27.33, 'tiefer_schlag', 'Das Monster plumpst auf den Boden', -14, 0, 1.0)
K.setze(26.95, 'monster_schluchzt', 'Es weint', -23, .5, 1.7)
K.setze(29.95, 'papier', 'Wir sehen den Zettel', -22, .3, .9)
K.setze(31.5, 'monster_schluchzt', 'Es schluchzt weiter', -25, 1.0, 2.2)
K.setze(35.1, 'papier', 'Der zweite Zettel', -21, .3, .9, .92, wieder='zweiter Zettel')
K.setze(41.45, 'papier', 'Blick in den Pizzakarton', -24, .3, .8, .8, wieder='der Karton')
K.setze(46.2, 'schrank_knarrt', 'Der Schrank zittert', -27, .8, 1.9)
sl = [.70, 1.63, 2.05, 2.5, 3.0]
for i, t in enumerate([x[0] for x in F['theo'] if 50.5 < x[0] < 54.7]): i % 2 == 0 and K.setze(t, 'kinder_rennen', 'Theo geht zum Schrank', -31, [.73, 1.05, 1.32, 1.58, 1.85, 2.12, 2.5][i % 7], [.73, 1.05, 1.32, 1.58, 1.85, 2.12, 2.5][i % 7] + .2, .8, wieder='jeder sichtbare Schritt')
K.setze(56.1, 'schrank_aufgestossen', 'Theo reißt den Schrank auf', -15, 0, .75)
K.setze(56.75, 'tiefer_schlag', 'Der Erzähler sitzt im Schrank', -17, 0, 1.6, .85, wieder='der Schreck der Enthüllung')
K.setze(61.95, 'zwei_fallen', 'Sieben leere Pizzakartons', -24, 0, .5, .9)
K.setze(66.3, 'mantel_knien', 'Seine langen Arme kommen auf Theo zu', -24, 0, 1.6, .85)
K.setze(68.75, 'stift_kritzelt', 'Theo schreibt einen neuen Text', -20, .1, 1.75)
K.setze(70.75, 'papier', 'Er hält dem Monster den Zettel hin', -23, .3, .9, 1.08, wieder='neuer Text')
K.setze(76.3, 'mantel_knien', 'Der Erzähler weicht zurück', -25, .3, 1.1, 1.2)
for i, t in enumerate([x[0] for x in F['mon'] if 77.2 < x[0] < 79.4]): K.setze(t - .03, 'schwere_schritte', 'Das Monster trägt den Erzähler hinaus', -15, [.18, .93, 1.63, 2.33, 2.98][i % 5], [.18, .93, 1.63, 2.33, 2.98][i % 5] + .3, .7, wieder='jeder sichtbare Schritt')
K.setze(80.35, 'schrank_knarrt', 'Theo schließt den Schrank', -21, .4, 1.4, 1.25, wieder='jetzt von innen')
K.setze(83.9, 'schrank_knarrt', 'Bei Paul geht der Schrank auf', -23, .3, 2.6, 1.0, wieder='wie am Anfang')
ok = K.pruefe()
def schleife(x): n = SR; y = np.zeros(N + len(x)); f = np.sin(np.linspace(0, np.pi / 2, n)); x = x.copy(); x[:n] *= f; x[-n:] *= f[::-1]; [y.__setitem__(slice(i, i + len(x)), y[i:i + len(x)] + x) for i in range(0, N, len(x) - n)]; return y[:N]
def bett(name, db_, huelle, ab=0., bis=None): x = schleife(lade(O.parent / f'geraeusche/{name}.mp3')[int(ab * SR):int(bis * SR) if bis else None]); return x * db(db_) / q(x) * huelle
zw = lambda a, b, r1=.6, r2=.6: h(a, a + r1) * (1 - h(b, b + r2)); from klang import pegel
def atem(name, a, b, db_, ab=0.): x = np.zeros(N); y = schleife(lade(O.parent / f'geraeusche/{name}.mp3')[int(.3 * SR):]); i, j = int(a * SR), int(b * SR); x[i:j] = blende(y[int(ab * SR):int(ab * SR) + j - i], .25, .35); return x * db(db_) / pegel(y)
regen = bett('regen_nachts', -52, np.ones(N)); raum = bett('haus_nachts', -45, np.ones(N))
ton = bett('dunkler_grundton', -38, .8 + .2 * h(32, 36), 3, 19) + bett('spannung_schleichen', -34, .6 * zw(0, 3.0, .05, .5) + zw(12.4, 17, .8, .2) * 1.0 + zw(32.4, 57, 1.5, .5) * (.7 + .35 * h(42, 45) + .35 * h(50, 56)) + zw(59.6, 68.4, .8, .4) * 1.25 + zw(79.3, 86, .6, .3) * 1.1, .3) + bett('spannung_jagd', -32, zw(15.5, 22.4, .5, .5) + .8 * zw(73.9, 79.3, .4, .5))
hp = lade(O.parent / 'geraeusche/spannung_hoehepunkt.mp3'); h2 = hp[int(1 * SR):int(3.8 * SR)]; leg(ton, 56.1 - 2.75, blende(h2 * db(-22) / pegel(h2), .3, .12)); leg(ton, 68.55 - 2.0, blende(h2[:int(2.0 * SR)] * db(-25) / pegel(h2), .3, .10))
herz = lade(O.parent / 'geraeusche/herzschlag.mp3'); leg(ton, 42.8, blende(herz[int(.55 * SR):int(3.4 * SR)] * db(-25) / pegel(herz), .1, .3))
luft = atem('atem_versteckt', 45.3, 47.8, -29) + atem('atem_versteckt', 53.0, 56.0, -29, 2)
fuell = regen + raum + ton + luft; leise = lambda: fuell * (1 - .6 * np.interp(u, np.arange(len(duck)) / 100, duck))
duck = np.clip(np.convolve(np.abs(st[::480]), np.ones(12) / 12, 'same') / .05, 0, 1); fx = K.spur * (1 - .62 * np.interp(u, np.arange(len(duck)) / 100, duck)); x = st + fx + leise(); x = np.tanh(x * 1.5) / 1.5
write_wav(O / 'ton/mix.wav', blende(x * min(1, .9 / np.abs(x).max()), .002, .5)); L5 = [20 * np.log10(q(x[i:i + SR // 2])) + 9 for i in range(0, N - SR // 2, SR // 2)]; still = [(i / 2, round(v)) for i, v in enumerate(L5) if v < -38]; print('Stille Stellen (unter -38 dB):', still); ok = ok and not still; print('Stimme zu Geräusch (dB)', [(t, round(20 * np.log10(q(st[int(t * SR):int((t + b - a) * SR)]) / q((fx + leise())[int(t * SR):int((t + b - a) * SR)])))) for t, _, _, a, b, _ in P]); sys.exit(0 if ok else 1)
