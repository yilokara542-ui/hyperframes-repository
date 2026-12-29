"""Zwei Mamas. (Start, Rolle, Aufnahme, von, bis, [(Untertitel, Beginn in der Aufnahme)])
Rollen: k Mama Küche, d Mama Tür (über Handy oder Tür), a Mama am Telefon, w beide zugleich, mia, du"""
import json
from pathlib import Path
O = Path(__file__).resolve().parent
P = [
 (0.00, 'd', 'mama', .03, 2.68, [('RAUS DA!', .05), ('Das ist nicht eure Mutter!', 1.08)]),
 (2.90, 'k', 'mama', 4.05, 5.20, [('Wer ist denn da dran?', 4.10)]),
 (4.30, 'd', 'mama', 6.25, 8.12, [('Ich steh vor der Tür!', 6.30)]),
 (6.50, 'mia', 'mia', .00, 1.47, [('Zwei Mamas?', .05)]),
 (8.50, 'k', 'mama', 9.14, 10.93, [('Kommt, Kuchen essen!', 9.19)]),
 (10.6, 'mia', 'mia', 3.41, 5.61, [('Aber ich darf', 3.46), ('keine Nüsse.', 4.70)]),
 (13.5, 'k', 'mama', 11.90, 12.77, [('Ach ja.', 11.95)]),
 (16.4, 'd', 'mama', 13.71, 15.57, [('Schnell! Mach auf!', 13.76)]),
 (19.8, 'du', 'du', .05, 1.57, [('Ihr Schlüssel hängt hier.', .10)]),
 (24.1, 'k', 'mama', 16.56, 17.32, [('Kommt ihr?', 16.61)]),
 (30.9, 'a', 'anruf', .04, 2.52, [('Schatz, ich bin noch', .09), ('auf der Arbeit.', 1.50)]),
 (33.7, 'a', 'anruf', 3.94, 5.51, [('Wer ist denn bei euch?', 3.99)]),
 (37.4, 'a', 'anruf', 6.55, 8.27, [('Versteckt euch!', 6.60), ('Im Schrank!', 7.58)]),
 (41.6, 'mia', 'mia', 6.91, 8.12, [('Ich hab Angst.', 6.96)]),
 (49.9, 'a', 'anruf', 9.15, 10.28, [('Seid ihr im Schrank?', 9.20)]),
 (51.5, 'du', 'du', 2.87, 3.40, [('Ja.', 2.92)]),
 (53.7, 'a', 'anruf', 11.14, 11.86, [('Gut.', 11.19)]),
 (55.0, 'w', 'anruf', 12.77, 13.97, [('WIR KOMMEN JETZT REIN.', 12.82)]),
]
ENDE, KARTE = 62.6, 57.4
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in ('mama', 'anruf', 'du', 'mia'):
        w = wave.open(str(O / f'ton/{k}.wav')); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in ('k', 'd', 'a', 'w', 'mia', 'du')}
    for t, r, k, a, b, _ in P:
        x = np.pad(A[k][int(a * 48000):int(b * 48000)], (0, 3200)); m = np.array([np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2)) for i in range(int((b - a) * 30))]); m = np.clip(m / np.percentile(m, 82), 0, 1.15); mund[r][int(t * 30):int(t * 30) + len(m)] = m
    for k in mund: mund[k] = np.round(np.convolve(mund[k], [.25, .5, .25], 'same'), 3).tolist()
    json.dump(dict(ende=ENDE, karte=KARTE, mund=mund), open(O / 'zeit.json', 'w'))
