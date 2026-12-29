"""Zwei Mamas, Testversion nach dem Master-Prompt. (Start, Rolle, Aufnahme, von, bis, [(Untertitel, Beginn)])
Rollen: k linke Mama, d rechte Mama, w beide zugleich, c Mama am Auto, a Mama am Telefon, mia, du"""
import json
from pathlib import Path
O = Path(__file__).resolve().parent
P = [
 (0.00, 'w', 'mama2', .06, 1.83, [('Das ist NICHT eure Mama!', .10)]),
 (1.98, 'mia', 'mia', .00, 1.47, [('Zwei Mamas?', .05)]),
 (3.55, 'du', 'du2', .00, 2.87, [('Eine Mama ist falsch.', .05), ('Also machen wir einen Test.', 1.62)]),
 (6.60, 'mia', 'mia2', .18, 1.84, [('Wann hab ich Geburtstag?', .22)]),
 (8.38, 'w', 'mama2', 3.12, 4.09, [('Am dritten Mai!', 3.17)]),
 (9.55, 'du', 'du2', 4.37, 6.19, [('Beide richtig.', 4.42), ('Na toll.', 5.50)]),
 (11.5, 'k', 'mama2', 4.96, 6.36, [('Kuchen für alle!', 5.01)]),
 (13.0, 'mia', 'mia2', 4.02, 5.73, [('Da sind Nüsse drin!', 4.07)]),
 (14.8, 'd', 'mama2', 7.37, 8.95, [('Sie darf keine Nüsse!', 7.42)]),
 (17.9, 'k', 'mama', 11.90, 12.77, [('Ach ja.', 11.95)]),
 (19.0, 'du', 'du2', 7.17, 9.23, [('Erwischt!', 7.22), ('Die echte kriegt einen Zettel.', 8.00)]),
 (25.0, 'mia', 'mia2', 6.28, 8.06, [('Och nö.', 6.70)]),
 (28.4, 'a', 'anruf', .04, 2.52, [('Schatz, ich bin noch', .09), ('auf der Arbeit.', 1.50)]),
 (31.1, 'a', 'anruf', 3.94, 5.51, [('Wer ist denn bei euch?', 3.99)]),
 (33.1, 'w', 'mama2', 9.90, 10.85, [('LEG AUF.', 9.95)]),
 (34.3, 'mia', 'mia2', 8.77, 9.77, [('Nehmt das!', 8.82)]),
 (35.95, 'w', 'mama2', 11.61, 12.44, [('Huaaah!', 11.65)]),
 (37.6, 'du', 'du2', 9.72, 10.47, [('LAUF!', 9.76)]),
 (39.9, 'du', 'du2', 11.11, 12.43, [('Abgeschlossen!', 11.60)]),
 (43.0, 'du', 'du2', 13.02, 14.00, [('Mamas Schlüssel!', 13.07)]),
 (48.95, 'du', 'du2', 14.68, 15.34, [('Geschafft.', 14.72)]),
 (50.4, 'c', 'mama2', 13.34, 14.57, [('Da seid ihr ja!', 13.38)]),
 (51.8, 'mia', 'mia2', 11.50, 12.38, [('Mama!', 11.54)]),
 (54.4, 'c', 'mama2', 15.29, 16.55, [('Hier, Schokolade!', 15.33)]),
 (57.6, 'a', 'mama2', 17.45, 19.65, [('Kinder?', 17.49), ('Ich bin noch im Büro.', 18.42)]),
]
ENDE, KARTE = 65.6, 61.5
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in {p[2] for p in P}:
        w = wave.open(str(O / f'ton/{k}.wav')); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in ('k', 'd', 'a', 'w', 'c', 'mia', 'du')}
    for t, r, k, a, b, _ in P:
        x = np.pad(A[k][int(a * 48000):int(b * 48000)], (0, 3200)); m = np.array([np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2)) for i in range(int((b - a) * 30))]); m = np.clip(m / np.percentile(m, 82), 0, 1.15); mund[r][int(t * 30):int(t * 30) + len(m)] = m
    for k in mund: mund[k] = np.round(np.convolve(mund[k], [.25, .5, .25], 'same'), 3).tolist()
    json.dump(dict(ende=ENDE, karte=KARTE, mund=mund), open(O / 'zeit.json', 'w'))
