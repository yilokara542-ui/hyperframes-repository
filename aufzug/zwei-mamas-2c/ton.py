"""Ton „Zwei Mamas, Teil 2: Rausrennen, offenes Ende“: Stimme, Handlungsgeräusche, Regen. Keine Musik (Wunsch des Nutzers bei Teil 1). Alle Geräusche laufen über ../klang.py"""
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
LAUT = {.12: 1.75, 2.62: 1.6, 5.35: 1.6, 14.1: 1.0, 18.4: 1.05, 32.5: 1.05, 35.6: 1.2, 42.2: .62, 48.8: 1.6, 53.7: 1.1, 60.2: 1.25, 62.7: 1.75}
for t, rolle, k, a, b, _ in P:
    x = blende(A[k][int(a * SR):int(b * SR)], .008 if t < 3 else .03, .06); x *= .115 * LAUT.get(t, 1.15) / laut(x)
    if t == 42.2: x = band(x, 120, 1700)                                              # Schluchzen, gedämpft von unten
    leg(st, t, x); k2 = eng if t < 2.5 or 24 < t < 37 else kell if t > 41 else flur; n = len(x) + len(k2); leg(st, t, np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k2, n), n) * (.09 if k2 is eng else .24 if t == 42.2 else .15))
K = Klang(ENDE); F = json.load(open(O / 'auftritte.json')); T_ = lambda k, a, b: [t for t, *_ in F[k] if a < t < b]
K.setze(.0, 'hand_durch_holz', 'Zwei Hände brechen durch die Schranktür', -15, .06, 1.1)
K.setze(1.58, 'auswahl_klick', 'Antwort 2 leuchtet auf', -28)
K.setze(2.40, 'schrank_aufgestossen', 'Wir treten die Schranktür auf', -21, 0, .66)
K.setze(3.12, 'schrank_aufgestossen', 'Beide knallen gegen die Wand', -25, 1.85, 2.4)
kr = [.73, 1.05, 1.32, 1.58, 1.85, 2.12, 2.5]
for t, a in zip(T_('mia', 3.0, 4.7), kr): K.setze(t - .05, 'kinder_rennen', 'Mia rennt zur Haustür', -32, a, a + .2)
K.setze(4.98, 'blitz', 'Blitz: im Garten stehen vier weitere Mamas', -24, 0, 1.0)
K.setze(6.98, 'blitz', 'Zweiter Blitz: sie stehen direkt vor uns', -17, 0, 2.6, .92, wieder='zweiter Einschlag, näher und lauter')
K.setze(7.40, 'haustuer_zu', 'Wir schlagen die Haustür zu', -17, 0, .8)
K.setze(9.62, 'mantel_knien', 'Beide stehen langsam vom Boden auf', -31, .0, 1.1)
for t, a in list(zip(T_('mia', 9.9, 12.9), [.70, 1.02, 1.29, 1.55, 1.82, 2.09, 2.47, 1.6, 1.05, 2.1]))[::2]: K.setze(t - .05, 'kinder_rennen', 'Mia rennt in die Küche', -34, a, a + .2, 1.06, wieder='dieselben Schuhe, anderer Weg')
for t, a in list(zip(T_('A', 11.3, 14.2), [.43, 1.08, 1.66, 2.62, 3.10, 3.62, 4.22]))[::2]: K.setze(t - .04, 'gleichschritt', 'Die Mamas gehen hinterher', -29, a, a + .38)
K.setze(16.4, 'fernseher_rauschen', 'Der Fernseher läuft', -40, 0, 4.9)
K.setze(21.95, 'schiebetuer_zu', 'Wir schieben die Glastür zu', -28)
K.setze(24.30, 'viele_schritte', 'Viele Füße laufen hinter der Glastür vorbei und bleiben gleichzeitig stehen', -23, .0, 4.45)
K.setze(24.6, 'herzschlag', 'Wir verstecken uns, unser Herz klopft', -29, .55, 4.4)
K.setze(29.9, 'nuesse_kauen', 'Mia kaut neben uns', -27, .2, 3.0)
K.setze(35.33, 'blitz', 'Blitz vor dem Fenster beleuchtet Mia', -34, .3, 1.6)
K.setze(36.15, 'klinke_tuer_auf', 'Jemand rüttelt an der Glastür', -26, .38, 1.35)
K.setze(37.55, 'schiebetuer_auf', 'Die Mamas reißen die Glastür auf', -19, .0, 1.3, 2.0)
K.setze(38.70, 'regal_schieben', 'Wir schieben das Bücherregal zur Seite', -23, .0, 1.5)
K.setze(40.95, 'regal_schieben', 'Das Regal rutscht hinter uns zu', -27, .45, 1.6, 1.0)
K.setze(40.60, 'kellertreppe', 'Wir laufen die Kellertreppe hinunter', -31, .3, 3.5)
for t, a in zip(T_('junge', 51.8, 53.8), [.13, .63, 1.18, 1.68, 2.78]): K.setze(t - .03, 'kind_rueckwaerts', 'Der Junge tritt ins Licht', -31, a, a + .3)
K.setze(55.6, 'herzschlag', 'Wir schauen auf unsere eigenen Hände', -24, .55, 3.6, .96, wieder='zweites Mal: jetzt haben wir Angst vor uns selbst')
K.setze(57.7, 'kellertreppe', 'Hinter uns kommt jemand die Treppe herunter', -27, 2.05, 3.3, .8)
K.setze(59.70, 'tiefer_schlag', 'Eine Hand legt sich auf unsere Schulter', -21, 0, 1.8, .9)
K.setze(62.03, 'birne_flackert', 'Die Glühbirne flackert', -27, .12, 1.7)
K.setze(62.1, 'viele_schritte', 'Alle gehen an uns vorbei auf die Familie zu', -24, 4.4, 5.9)
K.setze(64.12, 'birne_flackert', 'Die Glühbirne platzt, es ist dunkel', -17, .02, .5)
K.setze(64.7, 'herzschlag', 'Schwarzes Bild, nur unser Herz', -25, .55, 3.2, .85, wieder='Schlussbild, langsamer')
ok = K.pruefe()
def schleife(x): n = SR; y = np.zeros(N + len(x)); f = np.sin(np.linspace(0, np.pi / 2, n)); x = x.copy(); x[:n] *= f; x[-n:] *= f[::-1]; [y.__setitem__(slice(i, i + len(x)), y[i:i + len(x)] + x) for i in range(0, N, len(x) - n)]; return y[:N]
regen = schleife(lade(O.parent / 'geraeusche/regen_nachts.mp3')); regen *= db(-46) / q(regen) * (.5 + .5 * h(2.5, 3) + .9 * h(3.8, 4.6) * (1 - h(7.5, 7.75)) - .35 * h(7.6, 7.8) - .25 * h(14, 17) - .32 * h(40, 43)) * (1 - h(64.1, 64.2)); raum = schleife(lade(O.parent / 'geraeusche/haus_nachts.mp3')); raum *= db(-54) / q(raum) * (1 - h(64.1, 64.2))
g0 = lade(O.parent / 'geraeusche/dunkler_grundton.mp3')[int(3 * SR):int(19 * SR)]; ton = schleife(g0); ton *= db(-41) / q(ton) * (.7 + .5 * h(8, 14) + .5 * h(22, 28)) * (1 - .97 * h(28.7, 29.3) * (1 - h(35.2, 36.5))) * (1 - .8 * h(52.8, 53.6) * (1 - h(56, 59))) * (1 - h(64.1, 64.2))          # dunkler Grundton, verstummt vor den Wendungen
duck = np.clip(np.convolve(np.abs(st[::480]), np.ones(12) / 12, 'same') / .05, 0, 1); fx = K.spur * (1 - .62 * np.interp(u, np.arange(len(duck)) / 100, duck)); x = st + fx + regen + raum + ton; x = np.tanh(x * 1.5) / 1.5
write_wav(O / 'ton/mix.wav', blende(x * min(1, .9 / np.abs(x).max()), .002, .5)); print('Stimme zu Geräusch (dB)', [(t, round(20 * np.log10(q(st[int(t * SR):int((t + b - a) * SR)]) / q((fx + regen)[int(t * SR):int((t + b - a) * SR)])))) for t, _, _, a, b, _ in P]); sys.exit(0 if ok else 1)
