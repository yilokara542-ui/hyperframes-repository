"""Toni. (Start, Rolle, Aufnahme, von, bis, [(Untertitel, Beginn)])  Rollen: mia, du, mann, frau, bab (Mann über das Babyfon)"""
import json
from pathlib import Path
O = Path(__file__).resolve().parent
P = [
 (0.00, 'mia', 'mia', .08, 1.94, [('Da steht jemand', .10), ('an Bens Bett!', .93)]),
 (3.95, 'du', 'du', .06, 2.52, [('Mama ist arbeiten.', .10), ('Wir sind allein.', 1.60)]),
 (8.55, 'mia', 'mia', 3.23, 4.32, [('Abgeschlossen!', 3.28)]),
 (10.9, 'mia', 'mia', 5.76, 7.03, [('Er nimmt ihn mit!', 5.80)]),
 (17.9, 'mia', 'mia', 8.21, 8.78, [('Ben?', 8.26)]),
 (20.3, 'bab', 'mann', .04, 2.02, [('Raus aus dem Zimmer.', .10), ('Sofort.', 1.38)]),
 (29.0, 'mia', 'mia', 9.90, 11.02, [('LASS LOS!', 9.95)]),
 (35.2, 'mann', 'mann', 2.80, 4.99, [('Ich hab sie eingesperrt.', 2.84), ('Kommt!', 4.46)]),
 (39.0, 'frau', 'frau', .06, 2.92, [('Nein!', .10), ('Ich hab mich vor ihm versteckt!', 1.14)]),
 (46.4, 'mann', 'mann', 6.16, 7.12, [('Ich bin Toni.', 6.21)]),
 (48.6, 'frau', 'frau', 3.99, 5.32, [('ICH bin Toni!', 4.04)]),
 (56.7, 'mann', 'mann', 8.05, 8.88, [('Kommt zu mir.', 8.10)]),
 (57.8, 'frau', 'frau', 6.39, 7.93, [('Nein!', 6.44), ('Zu mir!', 7.22)]),
]
ENDE, KARTE = 64.4, 59.6
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in {p[2] for p in P}:
        w = wave.open(str(O / f'ton/{k}.wav')); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in ('mia', 'du', 'mann', 'frau', 'bab')}
    for t, r, k, a, b, _ in P:
        x = np.pad(A[k][int(a * 48000):int(b * 48000)], (0, 3200)); m = np.array([np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2)) for i in range(int((b - a) * 30))]); m = np.clip(m / np.percentile(m, 82), 0, 1.15); mund[r][int(t * 30):int(t * 30) + len(m)] = m
    for k in mund: mund[k] = np.round(np.convolve(mund[k], [.25, .5, .25], 'same'), 3).tolist()
    json.dump(dict(ende=ENDE, karte=KARTE, mund=mund), open(O / 'zeit.json', 'w'))
