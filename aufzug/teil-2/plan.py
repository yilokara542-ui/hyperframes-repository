"""Der 13. Stock, Teil 2: Drinbleiben. (Start, Sprecher, von, bis, [(Untertitel, Beginn in der Aufnahme)])"""
import json
from pathlib import Path
O = Path(__file__).resolve().parent
P = [
 (0.10, 'ls', .00, .72, [('Eins!', .03)]),
 (0.88, 'du', .00, 1.00, [('Ich bleibe!', .04)]),
 (2.00, 'ls', 1.34, 2.80, [('NEIN!', 1.40)]),
 (5.75, 'frau', .13, .98, [('Danke.', .18)]),
 (7.50, 'ls', 4.54, 6.65, [('Sie wissen nicht,', 4.59), ('was Sie getan haben.', 5.42)]),
 (11.3, 'du', 2.91, 3.70, [('Geschafft.', 2.96)]),
 (13.7, 'frau', 2.13, 3.80, [('Endlich nach Hause.', 2.18)]),
 (18.6, 'du', 4.91, 6.40, [('Hier gibt es', 4.96), ('keinen Keller.', 5.63)]),
 (22.9, 'du', 7.40, 8.85, [('Was ist mit', 7.45), ('meiner Hand?!', 8.05)]),
 (25.7, 'du0', 14.85, 15.32, []),
 (27.6, 'frau', 4.98, 7.45, [('Einer muss immer', 5.03), ('hier bleiben.', 6.60)]),
 (32.6, 'frau', 8.54, 10.83, [('Sieben Jahre', 8.59), ('war ich hier.', 9.88)]),
 (41.6, 'frau', 11.91, 13.38, [('Es tut mir leid.', 11.96)]),
 (45.1, 'ls', 8.36, 9.90, [('Ich habe Sie gewarnt.', 8.41)]),
 (50.6, 'mia', .11, 1.38, [('Da bist du ja!', .16)]),
 (54.3, 'ls', 11.17, 13.87, [('Bleib ganz ruhig.', 11.22), ('Wer steht neben dir?', 12.70)]),
 (57.5, 'mia', 5.89, 7.08, [('Mein Bruder.', 5.94)]),
 (59.3, 'ls', 15.51, 17.30, [('Auf der Kamera', 15.56), ('bist du allein.', 16.38)]),
]
ENDE, KARTE = 68.5, 63.0
VOR = 3.2                                                                       # Vorspann: beide Entscheidungen, dann Wahl „Drinbleiben“; alle Zeiten oben zählen ab dem Ende des Vorspanns
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in ('ls', 'frau', 'du', 'du0', 'mia'):
        w = wave.open(str(O / f'ton/{k}.wav')); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in ('ls', 'frau', 'du', 'mia')}
    for t, k, a, b, _ in P:
        x = np.pad(A[k][int(a * 48000):int(b * 48000)], (0, 3200))
        for i in range(int((b - a) * 30)): mund[k.rstrip('0')][int(t * 30) + i] = np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2))
    for k in mund: m = mund[k] / np.percentile(mund[k][mund[k] > .004], 88); mund[k] = np.round(np.clip(np.convolve(m, [.25, .5, .25], 'same'), 0, 1.2), 3).tolist()
    json.dump(dict(ende=ENDE, vor=VOR, mund=mund), open(O / 'zeit.json', 'w'))
