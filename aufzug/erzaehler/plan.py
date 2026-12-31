"""Der Erzähler. Rollen: erz (Erzähler), theo, mon (Monster), paul"""
import json
from pathlib import Path
O = Path(__file__).resolve().parent
P = [
 (0.15, 'erz', 'erz2', .10, 2.86, [('Heute Nacht', .16), ('verschwindet Theo.', 1.36)]),
 (3.45, 'theo', 'theo', .04, 2.75, [('Heute ist Dienstag.', .08), ("Da gibt's Pizza.", 1.60)]),
 (7.0, 'erz', 'erz2', 5.06, 6.68, [('Sein Herz raste.', 5.12)]),
 (8.8, 'theo', 'theo', 4.04, 4.74, [('Nö.', 4.08)]),
 (9.7, 'erz', 'erz', 7.70, 8.85, [('Ein bisschen?', 7.76)]),
 (11.1, 'theo', 'theo', 6.02, 7.32, [('Ich esse, du Lauch!', 6.06)]),
 (12.8, 'erz', 'erz', 9.95, 12.28, [('Doch plötzlich', 10.0), ('bebte der Boden.', 11.10)]),
 (15.6, 'erz', 'erz', 12.90, 14.34, [('Da kam das Mons …', 12.93)]),
 (17.9, 'theo', 'theo', 8.50, 9.80, [('Steht schon hier, Digga.', 8.55)]),
 (21.3, 'theo', 'theo', 10.84, 13.08, [('Alter!', 10.88), ('Nicht auf die Pizza!', 11.72)]),
 (23.6, 'mon', 'mon', .10, 2.35, [('Hast du …', .13), ('keine Angst?', 1.09)]),
 (26.0, 'theo', 'theo', 14.02, 14.92, [('Wovor?', 14.07)]),
 (28.6, 'mon', 'mon', 5.18, 7.75, [('Ich muss das machen.', 5.22), ('Steht hier.', 6.89)]),
 (33.0, 'mon', 'mon', 8.78, 10.88, [('Die anderen Kinder', 8.82), ('sind alle weg.', 9.85)]),
 (37.4, 'theo', 'theo', 16.00, 17.20, [('Erzähler?', 16.05)]),
 (39.0, 'erz', 'erz', 15.50, 16.02, [('Ja?', 15.54)]),
 (39.9, 'theo', 'theo', 17.63, 19.40, [('Wie viele Stücke', 17.68), ('hab ich noch?', 18.56)]),
 (42.0, 'erz', 'erz', 16.86, 17.34, [('Drei.', 16.91)]),
 (43.9, 'theo', 'theo', 20.44, 21.84, [('Du siehst mich.', 20.48)]),
 (45.4, 'erz', 'erz', 18.05, 19.98, [('Ich … bin der Erzähler.', 18.11)]),
 (47.9, 'erz', 'erz2', 8.75, 10.20, [('Er ging zum Fenster.', 8.80)]),
 (49.45, 'theo', 'theo', 22.28, 23.27, [('Kalt.', 22.32)]),
 (50.5, 'erz', 'erz', 22.94, 24.10, [('Was machst du da?', 22.99)]),
 (51.85, 'theo', 'theo', 23.56, 24.50, [('Warm.', 23.60)]),
 (52.9, 'erz', 'erz2', 11.78, 13.40, [('Theo … hör auf.', 11.84)]),
 (55.0, 'theo', 'theo', 24.81, 25.47, [('Heiß!', 24.86)]),
 (58.3, 'theo', 'theo', 26.27, 27.80, [('Wie lange sitzt du', 26.31), ('schon hier?', 27.12)]),
 (60.3, 'erz', 'erz', 27.13, 28.55, [('Seit Montag.', 27.18)]),
 (63.2, 'theo', 'theo', 28.52, 30.44, [('DAS WAR', 28.57), ('MEINE PIZZA!', 29.20)]),
 (65.4, 'erz', 'erz2', 14.76, 17.86, [('Und jetzt …', 14.80), ('verschwindet Theo.', 16.24)]),
 (70.9, 'theo', 'theo', 31.38, 32.66, [('Neuer Text, Digga.', 31.43)]),
 (72.2, 'mon', 'mon', 12.36, 16.55, [('Da kam das Monster …', 12.40), ('und nahm den Erzähler mit!', 14.50)]),
 (76.4, 'erz', 'erz', 32.90, 34.98, [('NEIN! NEIN! NEIN!', 32.94)]),
 (81.6, 'theo', 'theo', 33.72, 36.50, [('Heute Nacht', 33.77), ('verschwindet Paul.', 34.97)]),
 (84.7, 'paul', 'paul', .20, 1.55, [('Wer redet da?', .25)]),
]
ENDE = 86.4
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in {p[2] for p in P}:
        w = wave.open(str(O / f'ton/{k}.wav')); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in ('erz', 'theo', 'mon', 'paul')}
    for t, r, k, a, b, _ in P:
        x = np.pad(A[k][int(a * 48000):int(b * 48000)], (0, 3200)); m = np.array([np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2)) for i in range(int((b - a) * 30))]); m = np.clip(m / np.percentile(m, 82), 0, 1.15); mund[r][int(t * 30):int(t * 30) + len(m)] = m
    for k in mund: mund[k] = np.round(np.convolve(mund[k], [.25, .5, .25], 'same'), 3).tolist()
    json.dump(dict(ende=ENDE, mund=mund), open(O / 'zeit.json', 'w'))
