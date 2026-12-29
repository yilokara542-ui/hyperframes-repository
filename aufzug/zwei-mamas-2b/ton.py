"""Ton „Zwei Mamas, Teil 2: Rausrennen“: Stimme, Handlungsgeräusche, Regen. Keine Musik (Wunsch des Nutzers bei Teil 1). Alle Geräusche laufen über ../klang.py"""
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
LAUT = {0.05: 1.35, 1.35: 1.35, 6.3: 1.2, 17.7: 1.2, 33.2: 1.25, 35.7: 1.3, 39.0: 1.3}
for t, rolle, k, a, b, _ in P:
    x = blende(A[k][int(a * SR):int(b * SR)], .008 if t < .1 else .02, .05); x *= .115 * LAUT.get(t, 1.1) / laut(x); leg(st, t, x); k2 = eng if t < 2.5 else flur; n = len(x) + len(k2); leg(st, t, np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k2, n), n) * (.09 if t < 2.5 else .13))
K = Klang(ENDE); F = json.load(open(O / 'auftritte.json')); T_ = lambda k, a, b: [t for t, *_ in F[k] if a < t < b]
K.setze(.0, 'lamellen_ruetteln', 'Beide Mamas rütteln an der Schranktür', -29, .36, 1.6)
K.setze(1.60, 'auswahl_klick', 'Antwort 2 leuchtet auf', -30)
K.setze(2.40, 'schrank_aufgestossen', 'Wir stoßen die Schranktür auf, sie trifft beide', -23, 0, .66)
K.setze(3.10, 'schrank_aufgestossen', 'Beide prallen zurück', -26, 1.85, 2.4)
kr = [.73, 1.05, 1.32, 1.58, 1.85, 2.12, 2.5]
for t, a in zip([t for t in T_('mia', 3.0, 4.9)], kr): K.setze(t - .05, 'kinder_rennen', 'Mia rennt zur Haustür', -31, a, a + .2)
zr = [.93, 1.31, 1.73, 1.98, 2.27]
for t, a in zip(T_('kM', 4.05, 5.3), zr): K.setze(t - .03, 'zwei_rennen', 'Beide rennen im selben Takt hinterher', -26, a, a + .22)
K.setze(4.78, 'tiefer_schlag', 'Wir drehen uns um, beide stehen direkt vor uns', -24, 0, 1.8)
K.setze(12.75, 'klopfen_von_unten', 'Es klopft im Boden, Mia und wir schauen hin', -24, .45, 1.4)
K.setze(15.05, 'klopfen_von_unten', 'Es klopft wieder, die Schlüssel am Brett wackeln', -26, .45, 1.4, .97, wieder='zweites Klopfen, jetzt wackeln die Schlüssel')
K.setze(15.15, 'schluessel_nehmen', 'Die Schlüssel klimpern vom Klopfen', -37, .04, .26)
K.setze(20.00, 'schluessel_nehmen', 'Wir nehmen den Kellerschlüssel vom Haken', -30)
K.setze(23.40, 'herzschlag', 'Wir schleichen ganz dicht an beiden vorbei, unser Herz klopft', -25, .55, 4.5)
K.setze(27.95, 'mantel_knien', 'Wir schlagen den Teppich zurück', -30, .0, 1.1)
K.setze(29.10, 'luke_auf', 'Der Schlüssel dreht sich im Schloss', -29, .2, 1.3)
K.setze(30.78, 'luke_auf', 'Die Luke wird von unten aufgedrückt', -27, 1.4, 2.9)
gs = [.43, 1.08, 1.66, 2.62, 3.10, 3.62, 4.22]; S1 = T_('kM', 37.1, 39.0)[:3]; S2 = T_('kM', 41.2, 44.4)[:4]
for t, a in zip(S1 + S2, gs): K.setze(t - .04, 'gleichschritt', 'Beide gehen auf Mia zu' if t < 40 else 'Beide gehen gleichzeitig rückwärts', -29, a, a + .38)
for t, a in zip(T_('mia', 41.2, 45.0), [.13, .63, 1.18, 1.68, 2.78]): K.setze(t - .03, 'kind_rueckwaerts', 'Mia geht rückwärts hinaus in den Regen', -34, a, a + .30)
K.setze(45.12, 'zwei_fallen', 'Die erste falsche Mama fällt in den Keller', -22, 0, .30)
K.setze(45.44, 'zwei_fallen', 'Die zweite fällt hinterher', -24, .55, 1.1)
K.setze(47.08, 'luke_zu', 'Mama wirft die Luke zu', -21, 0, 1.4)
K.setze(48.98, 'luke_zu', 'Wir schließen die Luke ab', -26, 2.12, 2.75)
for t, a in list(zip(T_('mia', 48.6, 51.0), [.70, 1.02, 1.29, 1.55, 1.82, 2.09, 2.47, 1.0, 1.6]))[::2]: K.setze(t - .05, 'kinder_rennen', 'Mia rennt zurück zu Mama', -33, a, a + .2, 1.06)
K.setze(61.55, 'mantel_knien', 'Mama kniet sich hin und umarmt Mia', -34, 1.1, 1.95)
ok = K.pruefe()
def schleife(x): n = SR; y = np.zeros(N + len(x)); f = np.sin(np.linspace(0, np.pi / 2, n)); x = x.copy(); x[:n] *= f; x[-n:] *= f[::-1]; [y.__setitem__(slice(i, i + len(x)), y[i:i + len(x)] + x) for i in range(0, N, len(x) - n)]; return y[:N]
regen = schleife(lade(O.parent / 'geraeusche/regen_nachts.mp3')); regen *= db(-47) / q(regen) * (.55 + .45 * h(2.5, 3.0) + .55 * h(4.0, 5.0) * (1 - h(13.8, 15.2)) + .4 * h(20.8, 22) * (1 - h(23.5, 26))); raum = schleife(lade(O.parent / 'geraeusche/haus_nachts.mp3')); raum *= db(-54) / q(raum)
ton = sum(np.sin(2 * np.pi * f * u + p + .6 * np.sin(u * .23 + p)) for f, p in ((55, 0), (58.27, 1), (82.4, 2), (110.4, 3))) / 4; ton *= .011 * (1 - .9 * h(12.4, 12.7) * (1 - h(16.5, 17.5))) * (1 - .9 * h(32.4, 33.0) * (1 - h(36.5, 37.5))) * (1 - h(44.9, 45.6))          # leiser tiefer Ton wie in Teil 1, hört mit der Gefahr auf
duck = np.clip(np.convolve(np.abs(st[::480]), np.ones(12) / 12, 'same') / .05, 0, 1); fx = K.spur * (1 - .35 * np.interp(u, np.arange(len(duck)) / 100, duck)); x = st + fx + regen + raum + ton; x = np.tanh(x * 1.5) / 1.5
write_wav(O / 'ton/mix.wav', blende(x * min(1, .9 / np.abs(x).max()), .002, .5)); print('Stimme zu Geräusch (dB)', [(t, round(20 * np.log10(q(st[int(t * SR):int((t + b - a) * SR)]) / q((fx + regen)[int(t * SR):int((t + b - a) * SR)])))) for t, _, _, a, b, _ in P]); sys.exit(0 if ok else 1)
