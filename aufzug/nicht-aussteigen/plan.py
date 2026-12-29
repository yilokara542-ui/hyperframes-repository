"""Zeitplan „Nicht aussteigen!“. (Start, Sprecher, von, bis in der Aufnahme, [(Untertitel, Beginn in der Aufnahme)])"""
import json
from pathlib import Path
O = Path(__file__).resolve().parent
P = [  # Grenzen aus dem Klang bestimmt (Stille vor und nach jedem Satz), nicht aus der Abschrift
 (0.15, 'du', .00, 1.46, [('NICHT AUSSTEIGEN!', .04)]),
 (2.20, 'du', 2.92, 4.62, [('Das … das war ich!', 2.96)]),
 (4.43, 'frau', 1.17, 2.0, [('Wer?', 1.21)]),
 (6.00, 'du', 5.88, 8.38, [('Überladen?', 5.92), ('Wir sind zu zweit!', 7.09)]),
 (10.13, 'du', 9.73, 11.0, [('Was zur Hölle?', 9.78)]),
 (12.27, 'ls', .00, 1.56, [('Einer muss raus.', .04)]),
 (14.37, 'frau', 3.18, 5.95, [('Das bin nicht ich!', 3.22), ('Reiß ihr den Schal ab!', 4.55)]),
 (18.15, 'frau', 6.88, 8.57, [('Nicht hinhören.', 6.92)]),
 (20.8, 'du', 12.30, 14.08, [('Das ist nicht', 12.35), ('meine Nachbarin.', 13.16)]),
 (24.2, 'du', 14.85, 15.32, []),
 (27.03, 'frau', 9.67, 11.08, [('Stimmt etwas nicht?', 9.71)]),
 (30.2, 'frau', 11.71, 12.6, [('NEIN!', 11.75)]),
 (33.99, 'frau', 13.60, 16.1, [('Danke …', 13.65), ('Sie haben mich gerettet.', 14.77)]),
 (39.14, 'frau', 16.96, 18.45, [('Schnell! Raus!', 17.0)]),
 (42.3, 'ls', 2.59, 3.33, [('Drei.', 2.64)]), (43.4, 'ls', 4.34, 5.14, [('Zwei.', 4.39)]), (44.5, 'ls', 6.25, 6.93, [('Eins.', 6.3)]),
 (46.95, 'frau', 20.35, 22.58, [('Einer muss raus!', 21.15)]),
 (49.95, 'du', 20.48, 22.40, [('Nein! Nein!', 20.53)]),
 (52.8, 'du', 23.47, 24.40, [('Der Schal …', 23.52)]),
 (54.65, 'du', .00, 1.46, [('NICHT AUSSTEIGEN!', .04)]),
 (57.56, 'du', 25.58, 27.05, [('Er hört nie auf uns.', 25.63)]),
]
ENDE = 63.0
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in ('ls', 'frau', 'du'):
        w = wave.open(str(O / f'ton/{k}.wav')); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in A}
    for t, k, a, b, _ in P:
        x = A[k][int(a * 48000):int(b * 48000)]; x = np.pad(x, (0, 3200))
        for i in range(int((b - a) * 30)): mund[k][int(t * 30) + i] = np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2))
    for k in mund: m = mund[k] / np.percentile(mund[k][mund[k] > .004], 88); mund[k] = np.round(np.clip(np.convolve(m, [.25, .5, .25], 'same'), 0, 1.2), 3).tolist()
    json.dump(dict(ende=ENDE, mund=mund), open(O / 'zeit.json', 'w'))
