"""Ton „Zwei Mamas, Teil 2: Rausrennen, offenes Ende“: Stimme, Handlungsgeräusche, Regen. Keine Musik (Wunsch des Nutzers bei Teil 1). Alle Geräusche laufen über ../klang.py"""
import sys, json, numpy as np
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path[:0] = [str(O), str(O.parent), str(O.parents[1] / 'viral-story-engine/backend')]
from klang import Klang, lade, blende, SR; from plan import P, ENDE, neu, alt; from app.media.dsp import write_wav
N = int(ENDE * SR); u = np.arange(N) / SR; h = lambda a, b: np.clip((u - neu(a)) / (neu(b) - neu(a)), 0, 1); q = lambda x: np.sqrt((x ** 2).mean() + 1e-14); db = lambda x: 10 ** (x / 20)
def band(y, lo, hi): f = np.fft.rfftfreq(len(y), 1 / SR); m = np.clip((f - lo * .8) / (lo * .4), 0, 1) * np.clip((hi * 1.2 - f) / (hi * .4), 0, 1); return np.fft.irfft(np.fft.rfft(y) * m, len(y))
laut = lambda x: np.sqrt(np.mean(x[np.abs(x) > .25 * np.abs(x).max()] ** 2)); r = np.random.default_rng(5)
def hall(sek, ab): t = np.arange(int(sek * SR)) / SR; k = band(r.normal(size=len(t)) * np.exp(-t * ab), 200, 5000); return k / np.sqrt((k ** 2).sum())
eng, flur, kell = hall(.18, 30), hall(.65, 10), hall(1.1, 6); A = {k: lade(O / f'ton/{k}.wav') for k in {p[2] for p in P}}; st = np.zeros(N)
def leg(b, t, x): i = int(t * SR); n = min(len(x), N - i); b[i:i + n] += x[:n]
LAUT = {8.8: 1.5, .12: 1.75, 2.62: 1.6, 5.40: 1.6, 12.8: 1.05, 23.2: 1.1, 37.7: 1.1, 40.8: 1.25, 43.3: 1.3, 50.2: .75, 56.2: 1.6, 59.7: 1.7, 46.5: 1.4, 63.0: 1.5, 74.9: 1.6, 78.5: 1.8}
for t, rolle, k, a, b, _ in P:
    x = blende(A[k][int(a * SR):int(b * SR)], .008 if t < 3 else .03, .06); x *= .115 * LAUT.get(alt(t) if t != 8.8 else 8.8, 1.15) / laut(x)
    if alt(t) == 50.2: x = band(x, 120, 1700)                                              # Schluchzen, gedämpft von unten
    leg(st, t, x); k2 = eng if t < 2.5 or 30 < alt(t) < 48 else kell if alt(t) > 49 else flur; n = len(x) + len(k2); leg(st, t, np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k2, n), n) * (.09 if k2 is eng else   .24 if alt(t) == 50.2 else .15))
K = Klang(ENDE); setze0 = K.setze; K.setze = lambda t, *a, **k: setze0(neu(t), *a, **k); F = json.load(open(O / 'auftritte.json')); 
def T_(k, a, b):
    L = []
    for t in [alt(x[0]) for x in F[k] if x[0] < 8.05 or x[0] > 13.65]:
        if a < t < b and (not L or t - L[-1] > .21): L.append(t)
    return L
K.setze(.0, 'hand_durch_holz', 'Zwei Hände brechen durch die Schranktür', -15, .06, 1.1)
K.setze(1.58, 'auswahl_klick', 'Antwort 2 leuchtet auf', -28)
K.setze(2.40, 'schrank_aufgestossen', 'Wir treten die Schranktür auf', -21, 0, .66)
K.setze(3.14, 'schrank_aufgestossen', 'Beide knallen gegen die Wand', -23, 1.85, 2.4)
kr = [.73, 1.05, 1.32, 1.58, 1.85, 2.12, 2.5]
def rennen(a, b, grund, db, tempo, wieder=None):
    for i, t in enumerate(T_('mia', a, b)): z = kr[i % 7]; K.setze(t - .05, 'kinder_rennen', grund, db, z, z + .2, tempo, wieder=wieder or (i > 6 and 'gleiche Schuhe') or None)
rennen(2.95, 4.6, 'Mia rennt zur Haustür', -30, 1.0)
K.setze(4.98, 'blitz', 'Blitz: im Garten stehen vier weitere Mamas', -24, 0, 1.0)
K.setze(6.98, 'blitz', 'Zweiter Blitz: sie sind viel näher', -18, 0, 2.2, .92, wieder='zweiter Einschlag, näher und lauter')
K.setze(7.40, 'haustuer_zu', 'Wir schlagen die Haustür zu', -17, 0, .8)
rennen(9.7, 11.8, 'Mia rennt an den bewusstlosen Mamas vorbei in die Küche', -31, 1.06, 'dieselben Schuhe, anderer Weg')
K.setze(12.35, 'mantel_knien', 'Beide stehen vom Boden auf', -29, .0, 1.1)
rennen(14.8, 16.5, 'Mia rennt ins Wohnzimmer', -31, .96, 'dieselben Schuhe, anderer Weg')
zr = [.93, 1.31, 1.73, 1.98, 2.27, 1.13]
for i, t in enumerate(T_('A', 15.4, 18.0)): z = zr[i % 6]; K.setze(t - .03, 'zwei_rennen', 'Die Mamas rennen uns hinterher', -23, z, z + .2, wieder='jeder Schritt der Verfolgung' if i > 5 else None)
K.setze(17.43, 'zimmertuer_riegel', 'Wir schlagen die Zimmertür zu und schieben den Riegel vor', -16, 0, 1.2)
K.setze(18.15, 'faeuste_an_tuer', 'Beide hämmern gegen die Tür', -19, .07, 2.3)
K.setze(20.42, 'fernseher_rauschen', 'Der Fernseher läuft', -38, 0, 3.2)
for i, t in enumerate([x for x in T_('D', 21.0, 23.0)][:5]): z = [.43, 1.08, 1.66, 2.62, 3.10][i]; K.setze(t, 'gleichschritt', 'Auf dem Fernseher gehen sie ins Haus', -33, z, z + .15)
rennen(23.8, 25.5, 'Mia rennt ins Kinderzimmer', -32, 1.1, 'dieselben Schuhe, anderer Weg')
K.setze(25.90, 'schiebetuer_zu', 'Wir schieben die Glastür zu', -27)
K.setze(28.38, 'hand_durch_holz', 'Nebenan bricht die verriegelte Tür auf, wir zucken zusammen', -21, .06, 1.2, .82, wieder='zweiter Durchbruch, dumpfer durch die Wand')
K.setze(29.55, 'viele_schritte', 'Viele Füße laufen hinter der Glastür vorbei und bleiben gleichzeitig stehen', -22, .0, 4.45)
K.setze(35.1, 'nuesse_kauen', 'Mia kaut neben uns', -24, .2, 3.0)
K.setze(40.58, 'blitz', 'Blitz vor dem Fenster beleuchtet Mia', -31, .3, 1.8)
for i, t in enumerate(T_('mia', 42.7, 44.8)): z = [.13, .63, 1.18, 1.68, 2.78][i % 5]; K.setze(t - .03, 'kind_rueckwaerts', 'Mia geht zur Glastür', -31, z, z + .26, 1.05, wieder='weitere Schritte' if i > 4 else None)
K.setze(45.22, 'schiebetuer_auf', 'Mia lässt sie herein', -24, .0, 1.4, 1.5)
K.setze(46.75, 'regal_schieben', 'Wir schieben das Bücherregal zur Seite', -22, .0, 1.2)
for i, t in enumerate(T_('A', 48.05, 49.5)): z = zr[i % 6]; K.setze(t - .03, 'zwei_rennen', 'Sie rennen auf uns zu', -23, z, z + .2, wieder='zweite Verfolgung')
K.setze(48.65, 'regal_schieben', 'Das Regal schließt sich im letzten Moment', -20, .55, 1.6)
K.setze(49.75, 'kellertreppe', 'Wir laufen die Kellertreppe hinunter', -25, .7, 3.6)
for i, t in enumerate(T_('junge', 60.9, 63.4)): z = [.13, .63, 1.18, 1.68, 2.78][i % 5]; K.setze(t - .03, 'kind_rueckwaerts', 'Der Junge tritt ins Licht', -28, z, z + .3, .9, wieder='andere Figur, tieferer Klang')
K.setze(65.1, 'herzschlag', 'Wir schauen auf unsere eigenen Hände', -20, .55, 2.9, .96)
K.setze(67.45, 'regal_schieben', 'Oben schiebt jemand das Bücherregal auf', -18, .0, 1.5, .85, wieder='dasselbe Regal, jetzt öffnen es die anderen')
ts = [2.18, 2.83, 3.43, 4.08, 4.72, 5.33, 5.97, 6.68]
for i, t in enumerate(T_('A', 69.0, 74.6)): z = ts[i % 8]; K.setze(t - .03, 'treppe_schwer', 'Die falsche Mama kommt Stufe für Stufe herunter', -27 + min(9, i * .8), z, z + .2, wieder='jede Stufe, immer näher' if i > 7 else None)
K.setze(70.0, 'herzschlag', 'Wir weichen vor der Treppe zurück', -27, .55, 4.4, 1.0, wieder='schneller, weil sie näher kommen')
K.setze(74.72, 'tiefer_schlag', 'Eine Hand legt sich auf unsere Schulter', -18, 0, 1.6, .9)
K.setze(77.8, 'viele_schritte', 'Alle gehen an uns vorbei auf die Familie zu', -23, 4.4, 5.9)
K.setze(78.95, 'birne_flackert', 'Die Glühbirne flackert', -26, .12, 1.1)
K.setze(80.12, 'birne_flackert', 'Die Glühbirne platzt, es ist dunkel', -14, .02, .5)
K.setze(80.6, 'herzschlag', 'Schwarzes Bild, nur unser Herz', -19, .55, 3.4, .85, wieder='Schlussbild, langsamer')
setze0(8.24, 'schluessel_nehmen', 'Die Schlüssel am Brett klimpern noch vom Türknall', -27, 0, .3, .9)
setze0(10.72, 'schluessel_nehmen', 'Wir berühren Mamas Schlüssel', -23, 0, .5, 1.0, wieder='jetzt mit der Hand, vorher nur vom Türknall')
setze0(12.35, 'tiefer_schlag', 'Er begreift es', -24, 0, 1.4, .8, wieder='leiser, tiefer')
ok = K.pruefe()
def schleife(x): n = SR; y = np.zeros(N + len(x)); f = np.sin(np.linspace(0, np.pi / 2, n)); x = x.copy(); x[:n] *= f; x[-n:] *= f[::-1]; [y.__setitem__(slice(i, i + len(x)), y[i:i + len(x)] + x) for i in range(0, N, len(x) - n)]; return y[:N]
def bett(name, db_, huelle, ab=0., bis=None): x = schleife(lade(O.parent / f'geraeusche/{name}.mp3')[int(ab * SR):int(bis * SR) if bis else None]); return x * db(db_) / q(x) * huelle
zw = lambda a, b, r1=.6, r2=.6: h(a, a + r1) * (1 - h(b, b + r2)); AUS = 1 - h(80.12, 80.16)
def atem(name, a, b, db_, ab=0.): x = np.zeros(N); y = schleife(lade(O.parent / f'geraeusche/{name}.mp3')[int(.3 * SR):]); i, j = int(neu(a) * SR), int(neu(b) * SR); x[i:j] = blende(y[int(ab * SR):int(ab * SR) + j - i], .25, .35); return x * db(db_) / pegel(y)
from klang import pegel
regen = bett('regen_nachts', -46, (.6 + .4 * h(2.5, 3) + .9 * h(3.8, 4.6) * (1 - h(7.5, 7.75)) - .35 * h(7.6, 7.8) - .2 * h(14, 17) - .32 * h(48, 51)).clip(.05) * AUS); raum = bett('haus_nachts', -52, (1 - h(49, 51)) * AUS) + bett('keller_raumton', -36, h(50, 52) * AUS + .6 * h(80.4, 81.4), 1.5)
ton = bett('dunkler_grundton', -38, AUS, 3, 19) + bett('spannung_jagd', -31, (zw(2.4, 8.2, .1, 1.2) + .75 * zw(9.4, 13.2) + 1.25 * zw(14.6, 20.1, .5, .8) + .7 * zw(23.4, 26.4) + 1.35 * zw(45.6, 49.5, .8, 1.5) + .8 * zw(77.2, 79.9, .8, .2)) * AUS) + bett('spannung_schleichen', -34, (.7 * zw(8, 14.6) + zw(20, 45.8, 1.0, .8) * (.7 + .5 * h(24, 40)) + zw(49.4, 77.4, 1.2, 1.5) * (.75 + .5 * h(55, 66) + .5 * h(68, 74))) * AUS, .3)
hp = lade(O.parent / 'geraeusche/spannung_hoehepunkt.mp3'); hp = hp[:int(3.8 * SR)] * db(-20) / pegel(hp); leg(ton, neu(80.14) - 3.75, blende(hp, .1, .01))
luft = atem('atem_rennen', 2.9, 4.9, -31) + atem('atem_rennen', 8.0, 12.6, -31, 2) + atem('atem_rennen', 15.6, 21.0, -28, 1) + atem('atem_rennen', 23.6, 27.2, -31, 3) + atem('atem_versteckt', 28.9, 37.4, -30) + atem('atem_rennen', 46.8, 53.9, -28, 1) + atem('atem_versteckt', 55.9, 62.6, -33, 1) + atem('atem_versteckt', 65.2, 69.2, -28) + atem('atem_rennen', 69.4, 74.7, -31, 2) + atem('atem_versteckt', 80.7, 83.4, -30, 1)
fuell = regen + raum + ton + luft; leise = lambda: fuell * (1 - .6 * np.interp(u, np.arange(len(duck)) / 100, duck))
duck = np.clip(np.convolve(np.abs(st[::480]), np.ones(12) / 12, 'same') / .05, 0, 1); fx = K.spur * (1 - .62 * np.interp(u, np.arange(len(duck)) / 100, duck)); x = st + fx + leise(); x = np.tanh(x * 1.5) / 1.5
write_wav(O / 'ton/mix.wav', blende(x * min(1, .9 / np.abs(x).max()), .002, .5)); L5 = [20 * np.log10(q(x[i:i + SR // 2])) + 9 for i in range(0, N - SR // 2, SR // 2)]; still = [(i / 2, round(v)) for i, v in enumerate(L5) if v < -38]; print('Stille Stellen (unter -38 dB):', still); ok = ok and not still; print('Stimme zu Geräusch (dB)', [(t, round(20 * np.log10(q(st[int(t * SR):int((t + b - a) * SR)]) / q((fx + leise())[int(t * SR):int((t + b - a) * SR)])))) for t, _, _, a, b, _ in P]); sys.exit(0 if ok else 1)
