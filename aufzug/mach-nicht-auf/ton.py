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
LAUT = {.25: 1.9, 28.9: 1.7, 44.9: 1.7, 60.4: 1.6, 72.6: 1.6, 75.0: 1.7, 34.5: 1.45, 57.9: 1.7, 17.7: 1.6, 23.3: 1.75, 37.1: 1.7, 42.9: 1.7, 26.4: 1.1}
for t, rolle, k, a, b, _ in P:
    x = blende(A[k][int(a * SR):int(b * SR)], .004 if t < 1 else .03, .06)
    if rolle == 'host' and t < 64: x = band(x, 260, 4200)                                  # aus dem Fernseher
    if rolle == 'nele': x = .35 * x + band(x, 180, 2600)                                    # durch die Scheibe
    if rolle == 'pol': x = band(x, 160, 1900 if t == 37.1 else 3000)                        # durch die Haustür
    x *= .115 * LAUT.get(t, 1.25) / laut(x); leg(st, t, x); k2 = eng if rolle == 'host' and t < 64 else flur; n = len(x) + len(k2); leg(st, t, np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k2, n), n) * (.16 if t > 70 else .10))
    if t == 60.4: y = band(x, 90, 700); leg(st, t + .012, y * .7)                           # dieselbe Stimme dumpf hinter der Tür
K = Klang(ENDE); F = json.load(open(O / 'auftritte.json'))
K.setze(.0, 'klopfen_haustuer', 'Es klopft an der Haustür', -19, 0, 1.0)
K.setze(3.75, 'klopfen_haustuer', 'Es klopft lauter, der Moderator schaut kurz zur Seite', -19, 0, .75, 1.0, wieder='zweites, lauteres Klopfen')
K.setze(4.95, 'klopfen_haustuer', 'Es klopft wieder, wir drehen uns um', -17, 0, 1.1, .94, wieder='dieselbe Person klopft noch einmal')
sch = [.18, .93, 1.63, 2.33, 2.98, 3.68, 4.43]; n = 0
def ich(a, b, takt, db):
    global n
    t = a
    while t < b: K.setze(t, 'schwere_schritte', 'Unsere eigenen Schritte', db, sch[n % 7], sch[n % 7] + .26, 1.12, wieder='jeder eigene Schritt'); t += takt; n += 1
ich(6.5, 8.7, .46, -31); ich(15.8, 18.3, .46, -31); ich(27.0, 29.0, .46, -32); ich(37.2, 39.4, .36, -29); ich(49.3, 52.2, .62, -32); ich(68.1, 70.1, .31, -26)
K.setze(15.0, 'haende_an_scheibe', 'Nele schlägt gegen das Küchenfenster', -21, .5, 2.9)
K.setze(18.0, 'haende_an_scheibe', 'Sie schlägt weiter gegen die Scheibe', -26, 1.0, 2.6, 1.05, wieder='jetzt sehen wir sie')
K.setze(24.0, 'rollladen_zu', 'Der Rollladen fährt von allein herunter', -20, .5, 2.35)
K.setze(28.6, 'applaus_tv', 'Im Fernseher klatscht ein Publikum', -31, .3, 3.2)
K.setze(33.98, 'plastik_ab', 'Die Kamera löst sich von der Wand', -20, 0, .5)
K.setze(35.85, 'haustuer_rammen', 'Jemand schlägt mit aller Kraft gegen die Haustür', -14, 2.65, 3.5)
K.setze(39.9, 'faeuste_an_tuer', 'Die Polizistin hämmert gegen die Tür', -23, .07, 1.0)
K.setze(65.95, 'klinke_tuer_auf', 'Die Klinke geht herunter, die Tür geht auf', -19, 0, 1.5)
K.setze(70.35, 'schluessel_nehmen', 'Wir rütteln an der verschlossenen Tür', -20, 0, .5)
K.setze(71.05, 'haustuer_rammen', 'Die Polizei rammt von außen', -19, 2.65, 3.4, wieder='zweiter Versuch, während wir an der Tür stehen')
hs = [.10, .75, 1.35, 2.05, 2.87, 3.70, 4.55, 5.20]
for i, t in enumerate([x[0] for x in F['host'] if 67 < x[0] < 72.4]): K.setze(t, 'lederschuhe', 'Der Moderator kommt hinter uns her', -30 + min(9, i), hs[i % 8] - .02, hs[i % 8] + .26, wieder='jeder sichtbare Schritt') if i % 2 == 0 or t > 70 else None
K.setze(72.45, 'schluessel_nehmen', 'Er lässt unseren Schlüssel klimpern', -20, .0, .6, 1.1, wieder='jetzt hält er ihn in der Hand')
for i, t in enumerate([x[0] for x in F['host'] if 75 < x[0] < 78.5]): K.setze(t, 'lederschuhe', 'Er kommt näher', -23, hs[i % 8] - .02, hs[i % 8] + .26, wieder='jeder sichtbare Schritt')
K.setze(78.65, 'haustuer_rammen', 'Schwarzes Bild: Draußen rammt die Polizei die Tür', -17, 2.65, 3.6, .92, wieder='letzter Schlag im Dunkeln')
K.setze(79.7, 'applaus_tv', 'Im Dunkeln klatscht das Publikum aus dem Fernseher', -28, 1.5, 4.2, wieder='derselbe Applaus vom Band, jetzt unheimlich')
ok = K.pruefe()
def schleife(x): n = SR; y = np.zeros(N + len(x)); f = np.sin(np.linspace(0, np.pi / 2, n)); x = x.copy(); x[:n] *= f; x[-n:] *= f[::-1]; [y.__setitem__(slice(i, i + len(x)), y[i:i + len(x)] + x) for i in range(0, N, len(x) - n)]; return y[:N]
def bett(name, db_, huelle, ab=0., bis=None): x = schleife(lade(O.parent / f'geraeusche/{name}.mp3')[int(ab * SR):int(bis * SR) if bis else None]); return x * db(db_) / q(x) * huelle
zw = lambda a, b, r1=.6, r2=.6: h(a, a + r1) * (1 - h(b, b + r2)); AUS = 1 - h(78.6, 78.66); from klang import pegel
def atem(name, a, b, db_, ab=0.): x = np.zeros(N); y = schleife(lade(O.parent / f'geraeusche/{name}.mp3')[int(.3 * SR):]); i, j = int(a * SR), int(b * SR); x[i:j] = blende(y[int(ab * SR):int(ab * SR) + j - i], .25, .35); return x * db(db_) / pegel(y)
regen = np.zeros(N)
for i in range(11):                                                                        # Countdown im Fernseher: die letzten zehn Sekunden
    t = 60.5 + i; d = .09 if i < 10 else .75; j = int(t * SR); m = int(d * SR); y = np.sin(2 * np.pi * (880 if i < 10 else 660) * np.arange(m) / SR); regen[j:j + m] += blende(y, .004, .03) * db(-31 + .5 * i + (4 if i == 10 else 0))
raum = bett('haus_nachts', -46, .5 + .5 * AUS)
ton = bett('dunkler_grundton', -37, .35 + .65 * AUS, 3, 19) + bett('spannung_schleichen', -33, (zw(5.2, 35.6, 1.5, .5) * (.55 + .25 * h(17, 24) + .3 * h(26, 34)) + zw(39.6, 65.6, 1.0, .6) * (.7 + .3 * h(46, 50) + .45 * h(53, 60)) + zw(71.8, 78.4, .6, .2) * 1.3) * AUS, .3) + bett('spannung_jagd', -31, (.7 * zw(0, 4.8, .05, 1.0) + .9 * zw(35.8, 40.2, .1, 1.0) + 1.35 * zw(66.6, 72.2, .3, .8)) * AUS)
hp = lade(O.parent / 'geraeusche/spannung_hoehepunkt.mp3'); hp = hp[:int(3.8 * SR)] * db(-21) / pegel(hp); leg(ton, 78.6 - 3.78, blende(hp, .1, .01)); h2 = lade(O.parent / 'geraeusche/spannung_hoehepunkt.mp3')[int(1 * SR):int(3.8 * SR)]; leg(ton, 66.5 - 2.75, blende(h2 * db(-23) / pegel(h2), .3, .12))
herz = lade(O.parent / 'geraeusche/herzschlag.mp3'); [leg(ton, t, blende(herz[int(.55 * SR):int(3.6 * SR)] * db(v) / pegel(herz), .1, .2)) for t, v in ((56.6, -29), (62.9, -26), (73.8, -28))]
luft = atem('atem_rennen', 36.8, 40.2, -30, 1) + atem('atem_versteckt', 46.2, 53.7, -31) + atem('atem_versteckt', 59.4, 66.2, -30, 1) + atem('atem_rennen', 67.4, 72.6, -27, 2) + atem('atem_versteckt', 73.2, 78.6, -29)
fuell = regen + raum + ton + luft; leise = lambda: fuell * (1 - .6 * np.interp(u, np.arange(len(duck)) / 100, duck))
duck = np.clip(np.convolve(np.abs(st[::480]), np.ones(12) / 12, 'same') / .05, 0, 1); fx = K.spur * (1 - .62 * np.interp(u, np.arange(len(duck)) / 100, duck)); x = st + fx + leise(); x = np.tanh(x * 1.5) / 1.5
write_wav(O / 'ton/mix.wav', blende(x * min(1, .9 / np.abs(x).max()), .002, .5)); L5 = [20 * np.log10(q(x[i:i + SR // 2])) + 9 for i in range(0, N - SR // 2, SR // 2)]; still = [(i / 2, round(v)) for i, v in enumerate(L5) if v < -38]; print('Stille Stellen (unter -38 dB):', still); ok = ok and not still; print('Stimme zu Geräusch (dB)', [(t, round(20 * np.log10(q(st[int(t * SR):int((t + b - a) * SR)]) / q((fx + leise())[int(t * SR):int((t + b - a) * SR)])))) for t, _, _, a, b, _ in P]); sys.exit(0 if ok else 1)
