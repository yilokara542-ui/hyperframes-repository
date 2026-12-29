"""Hundert. (Start, Rolle, Aufnahme, von, bis, [(Untertitel, Beginn)])  Rollen: junge, mann, mia, du"""
import json
from pathlib import Path
O = Path(__file__).resolve().parent
P = [
 (0.10, 'junge', 'junge', .03, 2.24, [('Such dir ein', .08), ('anderes Versteck.', 1.02)]),
 (3.55, 'mia', 'mia', .02, 1.72, [('Zehn! Ich komme!', .06)]),
 (6.60, 'junge', 'junge', 3.45, 5.04, [('Er sucht mich auch.', 3.50)]),
 (9.50, 'mann', 'mann', .06, 1.92, [('Siebenundneunzig.', .10)]),
 (13.60, 'junge', 'junge', 6.21, 11.02, [('Bei hundert', 6.26), ('dreht er sich um.', 7.02), ('Und wen er findet,', 8.70), ('der muss zählen.', 10.02)]),
 (18.90, 'mia', 'mia', 3.12, 5.12, [('Wo bist du denn?', 3.17)]),
 (22.40, 'mann', 'mann', 3.10, 4.74, [('Achtundneunzig.', 3.14)]),
 (26.20, 'du', 'du', .03, 1.76, [('Mia! Hierher!', .06)]),
 (30.40, 'mann', 'mann', 5.78, 7.63, [('Neunundneunzig.', 5.82)]),
 (32.70, 'junge', 'junge', 12.25, 13.92, [('Hier ist nur Platz für einen.', 12.29)]),
 (38.40, 'mann', 'mann', 8.62, 10.32, [('Hundert.', 8.70)]),
 (49.90, 'mann', 'mann', 11.38, 12.41, [('Gefunden.', 11.42)]),
 (54.20, 'mann', 'mann', 13.40, 14.65, [('Jetzt zählst du.', 13.44)]),
 (57.80, 'junge', 'junge', 16.65, 17.56, [('Komm, Papa.', 16.70)]),
 (63.60, 'mia', 'mia', 6.45, 8.14, [('Ist das Spiel vorbei?', 6.50)]),
 (67.10, 'du', 'du', 5.08, 5.81, [('Eins.', 5.12)]),
 (68.40, 'du', 'du', 6.94, 7.66, [('Zwei.', 6.98)]),
]
ENDE, KARTE = 73.5, 69.2
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in {p[2] for p in P}:
        w = wave.open(str(O / f'ton/{k}.wav')); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in ('mia', 'du', 'mann', 'junge')}
    for t, r, k, a, b, _ in P:
        x = np.pad(A[k][int(a * 48000):int(b * 48000)], (0, 3200)); m = np.array([np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2)) for i in range(int((b - a) * 30))]); m = np.clip(m / np.percentile(m, 82), 0, 1.15); mund[r][int(t * 30):int(t * 30) + len(m)] = m
    for k in mund: mund[k] = np.round(np.convolve(mund[k], [.25, .5, .25], 'same'), 3).tolist()
    json.dump(dict(ende=ENDE, karte=KARTE, mund=mund), open(O / 'zeit.json', 'w'))
