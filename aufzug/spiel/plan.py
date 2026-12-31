"""Das längste Spiel der Welt. Rollen: erz (Erzähler, nur Stimme), theo, tod, opa"""
import json
from pathlib import Path
O = Path(__file__).resolve().parent
P = [
 (0.12, 'erz', 'erz', .08, 3.02, [('Der Tod kam', .10), ('pünktlich um zwölf.', 1.42)]),
 (3.35, 'tod', 'tod', 1.24, 4.20, [('Theo.', 1.28), ('Deine Zeit ist um.', 2.46)]),
 (6.5, 'theo', 'theo', .04, 2.05, [('Da sitzt mein Opa, Digga.', .08)]),
 (8.7, 'tod', 'tod', 5.53, 8.95, [('Ein Spiel.', 5.58), ('Gewinnst du, bleibst du.', 6.94)]),
 (12.3, 'theo', 'theo', 3.30, 4.95, [('Okay. Ich such aus.', 3.34)]),
 (15.0, 'erz', 'erz', 4.84, 6.80, [('Er spielte um sein Leben.', 4.88)]),
 (17.1, 'theo', 'theo', 5.97, 8.05, [('Nee.', 6.01), ('Um den Bahnhof.', 6.88)]),
 (20.4, 'tod', 'tod', 10.15, 11.65, [('Wie lange dauert das?', 10.20)]),
 (22.1, 'theo', 'theo', 8.90, 9.95, [("Kommt drauf an.", 8.95)]),
 (24.4, 'theo', 'theo', 10.87, 12.72, [('Sechs!', 10.91), ('Schon wieder.', 11.66)]),
 (26.4, 'theo', 'theo', 13.60, 15.75, [('Ab ins Gefängnis,', 13.64), ('du Lauch!', 14.86)]),
 (28.8, 'tod', 'tod', 12.78, 14.35, [('Ich bin der TOD!', 12.82)]),
 (30.6, 'theo', 'theo', 16.55, 18.20, [('Drei Runden aussetzen.', 16.60)]),
 (32.75, 'erz', 'erz', 8.46, 9.35, [('Herbst.', 8.50)]),
 (34.1, 'erz', 'erz', 10.26, 11.05, [('Winter.', 10.30)]),
 (35.5, 'erz', 'erz', 11.92, 12.78, [('Frühling.', 11.96)]),
 (36.9, 'erz', 'erz', 13.84, 16.60, [('Und niemand auf der Welt', 13.88), ('starb mehr.', 15.72)]),
 (39.9, 'theo', 'theo', 18.77, 19.70, [('Gern geschehen!', 18.80)]),
 (41.6, 'erz', 'erz', 17.78, 22.60, [('Fünfzig Jahre später.', 17.82), ('Theo war immer noch sechs.', 20.36)]),
 (46.6, 'theo', 'theo', 20.60, 22.10, [('Und immer noch dran.', 20.65)]),
 (48.9, 'opa', 'opa', .68, 3.10, [('Na, Kleiner?', .72), ('Wer gewinnt?', 1.98)]),
 (51.6, 'theo', 'theo', 22.95, 25.30, [('Opa?', 23.0), ('Wie alt bist du denn?', 23.95)]),
 (54.2, 'opa', 'opa', 4.44, 6.60, [('Hundertsiebenundvierzig.', 4.48)]),
 (56.9, 'opa', 'opa', 7.70, 11.45, [('Ich bin so müde.', 7.76), ('Und keiner holt mich ab.', 9.74)]),
 (61.2, 'theo', 'theo', 26.20, 28.50, [('Wenn ich gewinne,', 26.25), ('arbeitet er wieder.', 27.42)]),
 (64.0, 'theo', 'theo', 29.40, 30.45, [('Dann bist du weg.', 29.45)]),
 (65.6, 'opa', 'opa', 12.42, 14.62, [('Ich weiß.', 12.47), ('Würfel, Kleiner.', 13.48)]),
 (71.0, 'tod', 'tod', 15.47, 16.60, [('Du hast gewonnen.', 15.52)]),
 (74.1, 'opa', 'opa', 15.70, 16.88, [('Danke, Kleiner.', 15.75)]),
 (76.8, 'erz', 'erz', 23.40, 24.95, [('Theo hatte gewonnen.', 23.46)]),
 (78.9, 'theo', 'theo', 31.30, 32.65, [('Fühlt sich nicht so an.', 31.36)]),
 (81.1, 'erz', 'erz', 26.00, 28.75, [('Um zwölf', 26.05), ('kam er noch einmal.', 27.37)]),
 (84.2, 'tod', 'tod', 17.82, 21.04, [('Theo.', 17.86), ('Da sind nur Sechsen drauf.', 19.12)]),
 (88.3, 'theo', 'theo', 33.48, 35.50, [('Okay.', 33.53), ('Zwei von drei?', 34.46)]),
]
ENDE = 91.4
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in {p[2] for p in P}:
        w = wave.open(str(O / f'ton/{k}.wav')); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in ('erz', 'theo', 'tod', 'opa')}
    for t, r, k, a, b, _ in P:
        x = np.pad(A[k][int(a * 48000):int(b * 48000)], (0, 3200)); m = np.array([np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2)) for i in range(int((b - a) * 30))]); m = np.clip(m / np.percentile(m, 82), 0, 1.15); mund[r][int(t * 30):int(t * 30) + len(m)] = m
    for k in mund: mund[k] = np.round(np.convolve(mund[k], [.25, .5, .25], 'same'), 3).tolist()
    json.dump(dict(ende=ENDE, mund=mund), open(O / 'zeit.json', 'w'))
