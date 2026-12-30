"""Ton „Meine Beerdigung“: Stimme, Handlungsgeräusche, Standuhr, Regen. Keine Musik (Wunsch des Nutzers). Alle Geräusche laufen über ../klang.py"""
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
LAUT = {.10: 2.2, 20.1: 1.2, 27.6: 1.7, 64.4: 1.5, 36.7: 1.6, 45.0: 1.8, 51.7: 1.7, 57.8: 2.0, 39.5: 1.35, 77.2: 1.8, 80.3: 1.8}
for t, rolle, k, a, b, _ in P:
    x = blende(A[k][int(a * SR):int(b * SR)], .008 if t < 3 else .03, .06); x *= .115 * LAUT.get(t, 1.25) / laut(x)
    leg(st, t, x)
    if t < 56: k2 = flur if t < 48 else eng; n = len(x) + len(k2); leg(st, t, np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k2, n), n) * .10)
K = Klang(ENDE); F = json.load(open(O / 'auftritte.json'))
def T_(k, a, b):
    L = []
    for t in [x[0] for x in F[k]]:
        if a < t < b and (not L or t - L[-1] > .2): L.append(t)
    return L
sch = [.18, .93, 1.63, 2.33, 2.98, 3.68, 4.43]; kr = [.73, 1.05, 1.32, 1.58, 1.85, 2.12, 2.5]
def geht(k, a, b, grund, db): [K.setze(t - .03, 'schwere_schritte', grund, db, sch[i % 7], sch[i % 7] + .26, wieder='jeder sichtbare Schritt') for i, t in enumerate(T_(k, a, b))]
def rennen(a, b, grund, db): [K.setze(t - .04, 'kinder_rennen', grund, db, kr[i % 7], kr[i % 7] + .2, wieder='jeder sichtbare Schritt') for i, t in enumerate(T_('lina', a, b))]
K.setze(.0, 'doppeltuer_auf', 'Wir stoßen die Doppeltür auf', -25, .84, 1.7)
K.setze(.84, 'glas_zerbricht', 'Der Frau fällt das Weinglas aus der Hand und zerspringt', -25, 0, 1.4)
geht('ben', 6.5, 8.6, 'Ben geht an uns vorbei zur Tür', -25)
K.setze(9.03, 'haustuer_zu', 'Ben schließt die Doppeltür hinter uns', -18, 0, .8)
K.setze(9.60, 'zimmertuer_riegel', 'Ben dreht den Schlüssel um', -21, .08, .8, 1.1)
geht('best', 10.4, 11.9, 'Der Bestatter kommt auf uns zu', -27)
K.setze(26.75, 'auswahl_klick', 'Das Handy leuchtet auf', -30)
geht('frau', 28.6, 30.7, 'Die Frau geht um den Sarg herum', -30)
K.setze(34.35, 'sargdeckel', 'Wir heben den schweren Sargdeckel an', -26, .3, 2.4, 1.0)
K.setze(36.15, 'sargdeckel', 'Der Deckel schlägt hinten an', -17, 2.4, 2.8)
K.setze(37.9, 'herzschlag', 'Wir begreifen: Der Sarg ist leer', -24, .55, 3.6)
geht('frau', 41.1, 44.0, 'Alle drei kommen näher', -25)
rennen(45.8, 48.6, 'Lina rennt in ihr Zimmer, wir hinterher', -28)
K.setze(48.0, 'zimmertuer_riegel', 'Wir schlagen die Zimmertür zu und schieben den Riegel vor', -15, 0, 1.0)
K.setze(48.95, 'faeuste_an_tuer', 'Sie hämmern gegen die Tür', -20, .07, 2.3)
K.setze(52.85, 'fenster_auf', 'Lina stößt das Fenster auf', -21, 0, .75)
K.setze(53.3, 'faeuste_an_tuer', 'Sie hämmern wieder, stärker', -17, .07, 1.5, .92, wieder='zweiter Ansturm, tiefer und lauter')
K.setze(55.1, 'mantel_knien', 'Wir klettern durch das Fenster', -23, 0, 1.1)
K.setze(57.0, 'rennen_nass', 'Wir rennen durch das nasse Gras', -24, 2.2, 5.35, .86)
K.setze(61.9, 'blitz', 'Blitz: mein Name auf dem Kreuz', -17, 0, 2.3)
K.setze(66.6, 'herzschlag', 'Lina zeigt auf das alte Kreuz', -26, .55, 3.0)
K.setze(70.7, 'blitz', 'Blitz: gleiches Datum auf dem alten Kreuz', -19, 0, 1.9, .9, wieder='zweiter Einschlag, tiefer')
K.setze(71.7, 'schritte_schaufel', 'Die drei kommen mit Laterne und Schaufel', -23, .3, 5.4)
K.setze(78.0, 'herzschlag', 'Alle vier sehen uns an', -27, .55, 4.4, 1.0, wieder='unser Herz am Schluss')
K.setze(82.3, 'schritte_schaufel', 'Schwarzes Bild: Die Schaufel geht in die Erde', -17, 2.95, 3.5, .8)
ok = K.pruefe()
def schleife(x): n = SR; y = np.zeros(N + len(x)); f = np.sin(np.linspace(0, np.pi / 2, n)); x = x.copy(); x[:n] *= f; x[-n:] *= f[::-1]; [y.__setitem__(slice(i, i + len(x)), y[i:i + len(x)] + x) for i in range(0, N, len(x) - n)]; return y[:N]
def bett(name, db_, huelle, ab=0., bis=None): x = schleife(lade(O.parent / f'geraeusche/{name}.mp3')[int(ab * SR):int(bis * SR) if bis else None]); return x * db(db_) / q(x) * huelle
zw = lambda a, b, r1=.6, r2=.6: h(a, a + r1) * (1 - h(b, b + r2)); AUS = 1 - h(82.3, 82.36); HAUS = 1 - h(47.6, 48.3); from klang import pegel
def atem(name, a, b, db_, ab=0.): x = np.zeros(N); y = schleife(lade(O.parent / f'geraeusche/{name}.mp3')[int(.3 * SR):]); i, j = int(a * SR), int(b * SR); x[i:j] = blende(y[int(ab * SR):int(ab * SR) + j - i], .25, .35); return x * db(db_) / pegel(y)
regen = bett('regen_nachts', -46, (.55 + .35 * h(47.6, 48.6) + .75 * h(52.9, 53.4) + 1.0 * h(55.6, 56.4)) * (1 - .55 * h(82.3, 82.36)))
raum = bett('haus_nachts', -50, 1 - h(55.5, 56.5)) + bett('standuhr', -39, h(1.5, 4) * HAUS * (1 + .5 * zw(26.4, 31, .5, .8)))
ton = bett('dunkler_grundton', -37, AUS, 3, 19) + bett('spannung_schleichen', -34, (zw(2.4, 45.2, 1.5, .8) * (.55 + .25 * h(9, 12) + .25 * h(24, 31) + .25 * h(37, 43)) + zw(61.2, 81.9, 1.0, .3) * (.8 + .5 * h(66, 78))) * AUS, .3) + bett('spannung_jagd', -31, (.6 * zw(0, 2.2, .05, 1.2) + 1.3 * zw(44.8, 61.4, .5, 1.2)) * AUS)
hp = lade(O.parent / 'geraeusche/spannung_hoehepunkt.mp3'); hp = hp[:int(3.8 * SR)] * db(-21) / pegel(hp); leg(ton, 82.3 - 3.78, blende(hp, .1, .01)); h2 = lade(O.parent / 'geraeusche/spannung_hoehepunkt.mp3')[int(1 * SR):int(3.8 * SR)]; leg(ton, 36.6 - 2.75, blende(h2 * db(-25) / pegel(h2), .3, .12))
luft = atem('atem_rennen', 46.6, 57.4, -28, 1) + atem('atem_rennen', 58.9, 64.2, -27, 3) + atem('atem_versteckt', 34.0, 36.6, -31) + atem('atem_versteckt', 66.6, 68.4, -30, 1) + atem('atem_versteckt', 70.4, 77.1, -30) + atem('atem_versteckt', 82.6, 85.8, -29, 1)
fuell = regen + raum + ton + luft; leise = lambda: fuell * (1 - .6 * np.interp(u, np.arange(len(duck)) / 100, duck))
duck = np.clip(np.convolve(np.abs(st[::480]), np.ones(12) / 12, 'same') / .05, 0, 1); fx = K.spur * (1 - .62 * np.interp(u, np.arange(len(duck)) / 100, duck)); x = st + fx + leise(); x = np.tanh(x * 1.5) / 1.5
write_wav(O / 'ton/mix.wav', blende(x * min(1, .9 / np.abs(x).max()), .002, .5)); L5 = [20 * np.log10(q(x[i:i + SR // 2])) + 9 for i in range(0, N - SR // 2, SR // 2)]; still = [(i / 2, round(v)) for i, v in enumerate(L5) if v < -38]; print('Stille Stellen (unter -38 dB):', still); ok = ok and not still; print('Stimme zu Geräusch (dB)', [(t, round(20 * np.log10(q(st[int(t * SR):int((t + b - a) * SR)]) / q((fx + leise())[int(t * SR):int((t + b - a) * SR)])))) for t, _, _, a, b, _ in P]); sys.exit(0 if ok else 1)
