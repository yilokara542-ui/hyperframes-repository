"""Zwei Mamas, Teil 2 (vierte Fassung). Rollen: w falsche Mamas, echt, mia, du, junge (der echte Bruder, dieselbe Stimme wie du)"""
import json
from pathlib import Path
O = Path(__file__).resolve().parent
EIN, CUT = 5.6, 8.05                                                              # Einschub am Schlüsselbrett
neu = lambda t: t if t < CUT else round(t + EIN, 3)
alt = lambda t: t if t < CUT else max(CUT, round(t - EIN, 3))
P = [
 (0.12, 'mia', 'mia', .05, 2.30, [('HILFE!', .08), ('SIE HAT MICH!', 1.15)]),
 (2.62, 'w', 'falsch', .05, 1.02, [('', .05)]),
 (5.40, 'mia', 'mia', 4.86, 6.55, [('Da draußen sind noch mehr!', 4.90)]),
 (8.20, 'du', 'du', .0, 1.12, [('Ich kenne ein Versteck!', .05)]),
 (12.8, 'du', 'du', 2.38, 3.28, [('Mia, komm!', 2.44)]),
 (14.2, 'w', 'falsch', 4.76, 6.12, [('Lauft doch nicht weg.', 4.82)]),
 (23.2, 'du', 'du', 4.38, 5.58, [('Sie sind im Haus.', 4.44)]),
 (37.7, 'du', 'du', 6.48, 9.02, [('Mia?', 6.52), ('Du darfst doch keine Nüsse.', 7.56)]),
 (40.8, 'mia', 'mia', 9.34, 10.36, [('Ich weiß.', 9.40)]),
 (43.3, 'mia', 'mia2', .05, 2.35, [('Mama!', .10), ('Hier sind wir!', 1.22)]),
 (46.5, 'w', 'mama', 2.86, 4.28, [('Kommt, Kinder.', 2.90)]),
 (50.2, 'echt', 'echt', .05, 3.55, [('', .05)]),
 (54.0, 'du', 'du', 9.92, 11.68, [("Mama! Ich bin's!", 9.97)]),
 (56.2, 'echt', 'echt', 4.62, 7.68, [('NEIN!', 5.38), ('BLEIB WEG VON UNS!', 6.36)]),
 (59.7, 'echt', 'echt3', .0, 2.06, [('DU BIST NICHT', .10), ('MEIN SOHN!', 1.06)]),
 (63.0, 'junge', 'du', 12.62, 14.72, [('Mama?', 12.68), ('Wer ist das?', 13.76)]),
 (74.9, 'w', 'falsch', 7.45, 9.55, [('Gut gemacht,', 7.50), ('mein Schatz.', 8.60)]),
 (78.5, 'echt', 'echt', 8.86, 10.12, [('NEIN!', 8.92)]),
]
P = sorted([(neu(t), *r) for t, *r in P] + [(8.8, 'du', 'schl', .12, 4.54, [('Mamas Schlüssel sind hier.', .22), ('Sie hat das Haus', 2.54), ('nie verlassen!', 3.42)])])
ENDE, KARTE = 89.2, 86.5
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in {p[2] for p in P}:
        w = wave.open(str(O / f'ton/{k}.wav')); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in ('mia', 'du', 'w', 'echt', 'junge')}
    for t, r, k, a, b, _ in P:
        x = np.pad(A[k][int(a * 48000):int(b * 48000)], (0, 3200)); m = np.array([np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2)) for i in range(int((b - a) * 30))]); m = np.clip(m / np.percentile(m, 82), 0, 1.15); mund[r][int(t * 30):int(t * 30) + len(m)] = m
    for k in mund: mund[k] = np.round(np.convolve(mund[k], [.25, .5, .25], 'same'), 3).tolist()
    json.dump(dict(ende=ENDE, karte=KARTE, mund=mund), open(O / 'zeit.json', 'w'))
