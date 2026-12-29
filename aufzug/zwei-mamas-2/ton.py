"""Ton „Zwei Mamas, Teil 2“: Stimme, Handlungsgeräusche, Regen. Keine Musik (Wunsch des Nutzers bei Teil 1). Alle Geräusche laufen über ../klang.py"""
import sys, json, numpy as np
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path[:0] = [str(O), str(O.parent), str(O.parents[1] / 'viral-story-engine/backend')]
from klang import Klang, lade, blende, SR; from plan import P, ENDE; from app.media.dsp import write_wav
N = int(ENDE * SR); u = np.arange(N) / SR; h = lambda a, b: np.clip((u - a) / (b - a), 0, 1); q = lambda x: np.sqrt((x ** 2).mean() + 1e-14); db = lambda x: 10 ** (x / 20)
def band(y, lo, hi): f = np.fft.rfftfreq(len(y), 1 / SR); m = np.clip((f - lo * .8) / (lo * .4), 0, 1) * np.clip((hi * 1.2 - f) / (hi * .4), 0, 1); return np.fft.irfft(np.fft.rfft(y) * m, len(y))
laut = lambda x: np.sqrt(np.mean(x[np.abs(x) > .25 * np.abs(x).max()] ** 2)); r = np.random.default_rng(5)
def hall(sek, ab): t = np.arange(int(sek * SR)) / SR; k = band(r.normal(size=len(t)) * np.exp(-t * ab), 200, 5000); return k / np.sqrt((k ** 2).sum())
eng, flur = hall(.18, 30), hall(.65, 10); A = {k: lade(O / f'ton/{k}.wav') for k in {p[2] for p in P}}; st = np.zeros(N)
def leg(b, t, x): i = int(t * SR); n = min(len(x), N - i); b[i:i + n] += x[:n]
LAUT = {0.0: 1.3, 3.7: 1.2, 27.4: 1.2, 40.2: 1.25, 42.9: 1.3, 45.0: 1.15}
for t, rolle, k, a, b, _ in P:
    x = blende(A[k][int(a * SR):int(b * SR)], .008 if t < .1 else .02, .05); x *= .115 * LAUT.get(t, 1.1) / laut(x); leg(st, t, x); k2 = eng if t < 16 else flur; n = len(x) + len(k2); leg(st, t, np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k2, n), n) * (.09 if t < 16 else .13))
K = Klang(ENDE); F = json.load(open(O / 'auftritte.json')); T_ = lambda k, a, b: [t for t, *_ in F[k] if a < t < b]
K.setze(.05, 'lamellen_ruetteln', 'Beide Mamas drücken gegen die Schranktür', -34, .38, .98)
K.setze(3.42, 'lamellen_ruetteln', 'Sie rütteln an der Tür', -28, .36, 1.85)
K.setze(5.12, 'lamellen_ruetteln', 'Sie reißen die Tür auf', -27, 1.9, 2.75)
gs = [.43, 1.08, 1.66, 2.62, 3.10, 3.62]
for i, t in enumerate(T_('kM', 12.8, 14.5)[:3]): K.setze(t - .04, 'gleichschritt', 'Beide gehen gleichzeitig rückwärts', -33, gs[i], gs[i] + .38)
K.setze(20.90, 'klopfen_von_unten', 'Unter dem Teppich klopft es, der Teppich hebt sich', -25, .45, 1.4)
K.setze(23.40, 'klopfen_von_unten', 'Es klopft wieder, jetzt sehen wir die Stelle', -23, .45, 1.4, .97, wieder='zweites Klopfen, wir schauen jetzt hin')
K.setze(29.68, 'schluessel_nehmen', 'Wir nehmen den Kellerschlüssel vom Haken', -30)
K.setze(35.15, 'mantel_knien', 'Wir schlagen den Teppich zurück', -30, .0, 1.1)
K.setze(36.30, 'luke_auf', 'Der Schlüssel dreht sich im Schloss', -29, .2, 1.3)
K.setze(37.98, 'luke_auf', 'Die Luke wird von unten aufgedrückt', -27, 1.4, 2.9)
kr = [.73, 1.05, 1.32, 1.58, 2.12]
for t, a in zip(T_('mia', 43.1, 45.6), kr): K.setze(t - .05, 'kinder_rennen', 'Mia rennt zu Mama', -31, a, a + .22)
for i, t in enumerate(T_('kM', 47.6, 49.6)[:3]): K.setze(t - .04, 'gleichschritt', 'Beide kommen im Gleichschritt näher', -30, gs[i + 3], gs[i + 3] + .42)
K.setze(52.93, 'zwei_fallen', 'Die erste falsche Mama fällt in den Keller', -23, 0, .55)
K.setze(53.27, 'zwei_fallen', 'Die zweite fällt hinterher', -25, .55, 1.1)
K.setze(54.88, 'luke_zu', 'Mama wirft die Luke zu', -21, 0, 1.4)
K.setze(56.78, 'luke_zu', 'Wir schließen die Luke ab', -26, 2.12, 2.75)
K.setze(69.25, 'mantel_knien', 'Mama kniet sich hin und umarmt Mia', -34, 1.1, 1.95)
ok = K.pruefe()
def schleife(x): n = SR; y = np.zeros(N + len(x)); f = np.sin(np.linspace(0, np.pi / 2, n)); x = x.copy(); x[:n] *= f; x[-n:] *= f[::-1]; [y.__setitem__(slice(i, i + len(x)), y[i:i + len(x)] + x) for i in range(0, N, len(x) - n)]; return y[:N]
regen = schleife(lade(O.parent / 'geraeusche/regen_nachts.mp3')); regen *= db(-47) / q(regen) * (.55 + .45 * h(5.2, 6.4)); raum = schleife(lade(O.parent / 'geraeusche/haus_nachts.mp3')); raum *= db(-54) / q(raum)
ton = sum(np.sin(2 * np.pi * f * u + p + .6 * np.sin(u * .23 + p)) for f, p in ((55, 0), (58.27, 1), (82.4, 2), (110.4, 3))) / 4; ton *= .011 * (1 - .9 * h(19.6, 20.6) * (1 - h(24, 25.5))) * (1 - .9 * h(39.6, 40.2) * (1 - h(44, 45))) * (1 - h(52.4, 53.2))          # leiser tiefer Ton wie in Teil 1, hört mit der Gefahr auf
duck = np.clip(np.convolve(np.abs(st[::480]), np.ones(12) / 12, 'same') / .05, 0, 1); fx = K.spur * (1 - .35 * np.interp(u, np.arange(len(duck)) / 100, duck)); x = st + fx + regen + raum + ton; x = np.tanh(x * 1.5) / 1.5
write_wav(O / 'ton/mix.wav', blende(x * min(1, .9 / np.abs(x).max()), .002, .5)); print('Stimme zu Geräusch (dB)', [(t, round(20 * np.log10(q(st[int(t * SR):int((t + b - a) * SR)]) / q((fx + regen)[int(t * SR):int((t + b - a) * SR)])))) for t, _, _, a, b, _ in P]); sys.exit(0 if ok else 1)
