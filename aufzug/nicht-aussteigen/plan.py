"""Zeitplan „Nicht aussteigen!“. (Start, Sprecher, von, bis in der Aufnahme, [(Untertitel, Beginn in der Aufnahme)])"""
import json
from pathlib import Path
O = Path(__file__).resolve().parent
P = [
 (0.25, 'du', .10, 1.42, [('NICHT AUSSTEIGEN!', .154)]),
 (2.20, 'du', 2.92, 4.62, [('Das … das war ich!', 2.96)]),
 (4.50, 'frau', .20, .80, [('Wer?', .24)]),
 (6.00, 'du', 5.88, 8.42, [('Überladen?', 5.92), ('Wir sind zu zweit!', 7.28)]),
 (10.2, 'du', 9.80, 11.1, [('Was zur Hölle?', 9.84)]),
 (12.4, 'ls', .13, 1.42, [('Einer muss raus.', .153)]),
 (14.6, 'frau', 2.19, 5.02, [('Das bin nicht ich!', 2.216), ('Reiß ihr den Schal ab!', 3.68)]),
 (18.4, 'frau', 5.87, 7.40, [('Nicht hinhören.', 5.893)]),
 (21.0, 'du', 12.5, 14.25, [('Das ist nicht', 12.533), ('meine Nachbarin.', 13.2)]),
 (24.2, 'du', 15.22, 16.2, []),
 (27.2, 'frau', 8.22, 9.66, [('Stimmt etwas nicht?', 8.24)]),
 (29.2, 'du', 16.6, 17.65, [('Runter damit!', 16.64)]),
 (30.3, 'frau', 10.38, 11.15, [('NEIN!', 10.4)]),
 (34.1, 'frau', 11.9, 14.62, [('Danke …', 11.92), ('Sie haben mich gerettet.', 13.28)]),
 (37.4, 'du', 18.83, 20.2, [('Raus hier!', 18.853)]),
 (39.3, 'frau', 15.4, 16.75, [('Schnell! Raus!', 15.431)]),
 (40.95, 'du', .10, 1.42, [('„Nicht aussteigen!“', .154)]),
 (42.4, 'ls', 2.69, 3.35, [('Drei.', 2.713)]), (43.5, 'ls', 4.46, 5.25, [('Zwei.', 4.48)]), (44.6, 'ls', 6.38, 7.12, [('Eins.', 6.4)]),
 (47.6, 'frau', 17.58, 19.7, [('Einer muss raus.', 17.6)]),
 (50.1, 'du', 20.75, 22.5, [('Nein! Nein!', 20.8)]),
 (52.8, 'du', 23.48, 24.52, [('Der Schal …', 23.52)]),
 (54.75, 'du', .10, 1.42, [('NICHT AUSSTEIGEN!', .154)]),
 (57.6, 'du', 25.62, 27.2, [('Er hört nie auf uns.', 25.68)]),
]
ECHO, ENDE = 40.95, 63.0
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in ('ls', 'frau', 'du'):
        w = wave.open(str(O / f'ton/{k}.wav')); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in A}
    for t, k, a, b, _ in P:
        if t == ECHO: continue
        x = A[k][int(a * 48000):int(b * 48000)]; x = np.pad(x, (0, 3200))
        for i in range(int((b - a) * 30)): mund[k][int(t * 30) + i] = np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2))
    for k in mund: m = mund[k] / np.percentile(mund[k][mund[k] > .004], 88); mund[k] = np.round(np.clip(np.convolve(m, [.25, .5, .25], 'same'), 0, 1.2), 3).tolist()
    json.dump(dict(ende=ENDE, mund=mund), open(O / 'zeit.json', 'w'))
