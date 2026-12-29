"""Zwei Mamas, Teil 2, Antwort 2 „Rausrennen“. (Start, Rolle, Aufnahme, von, bis, [(Untertitel, Beginn)])  Rollen: w beide falschen Mamas, echt, mia, du"""
import json
from pathlib import Path
O = Path(__file__).resolve().parent
P = [
 (0.05, 'w', 'anruf', 12.77, 13.97, [('WIR KOMMEN JETZT REIN.', 12.82)]),
 (1.35, 'mia', 'mia2', .04, 1.90, [('Die Zwei!', .08), ('Wir rennen!', .95)]),
 (6.30, 'w', 'mama', 2.86, 4.28, [('Kommt, Kinder.', 2.90)]),
 (10.6, 'mia', 'mia', 4.22, 6.08, [('Sie machen mich nach.', 4.27)]),
 (13.55, 'du', 'du2', 3.52, 4.78, [('Da klopft jemand.', 3.58)]),
 (16.0, 'du', 'du', .06, 1.66, [('Ihr Schlüssel hängt noch hier.', .11)]),
 (17.7, 'du', 'du', 1.71, 3.26, [('Mama war nie weg!', 1.75)]),
 (20.9, 'du', 'du2', .05, 1.92, [('Mia, halt dir die Augen zu!', .08)]),
 (33.2, 'echt', 'echt2', .04, 1.80, [('Hat Mia Nüsse gegessen?', .09)]),
 (35.7, 'mia', 'mia', 7.03, 8.26, [('MAMA!', 7.08)]),
 (39.0, 'du', 'du3', 2.40, 4.03, [('Mia! Geh rückwärts!', 2.44)]),
 (51.3, 'mia', 'mia', 9.26, 10.31, [('Sind sie weg?', 9.31)]),
 (52.8, 'echt', 'mama', 8.55, 10.40, [('Ja. Sie sind weg.', 8.60)]),
 (57.1, 'echt', 'mama', 11.34, 13.16, [('Was machst du da?', 11.95)]),
 (59.3, 'mia', 'mia', 11.25, 13.38, [('Nur ein Test.', 12.28)]),
]
ENDE, KARTE = 66.0, 63.4
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in {p[2] for p in P}:
        w = wave.open(str(O / f'ton/{k}.wav')); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in ('mia', 'du', 'w', 'echt')}
    for t, r, k, a, b, _ in P:
        x = np.pad(A[k][int(a * 48000):int(b * 48000)], (0, 3200)); m = np.array([np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2)) for i in range(int((b - a) * 30))]); m = np.clip(m / np.percentile(m, 82), 0, 1.15); mund[r][int(t * 30):int(t * 30) + len(m)] = m
    for k in mund: mund[k] = np.round(np.convolve(mund[k], [.25, .5, .25], 'same'), 3).tolist()
    json.dump(dict(ende=ENDE, karte=KARTE, mund=mund), open(O / 'zeit.json', 'w'))
