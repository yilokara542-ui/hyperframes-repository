"""Meine Beerdigung. Rollen: lina, ich, frau, best (Bestatter)"""
import json
from pathlib import Path
O = Path(__file__).resolve().parent
P = [
 (0.10, 'lina', 'lina', .02, 2.60, [('PAPA?!', .03), ('DU BIST DOCH TOT!', 1.16)]),
 (3.00, 'ich', 'ich', .15, 1.76, [('Wer liegt dann in dem Sarg?', .17)]),
 (6.40, 'frau', 'frau', .05, 1.45, [('Du bist zu früh.', .06)]),
 (12.0, 'best', 'best', .10, 4.50, [('In Ihrem Auto', .12), ('lag ein Toter.', 1.44), ('Mit Ihrem Ausweis.', 3.01)]),
 (16.9, 'ich', 'ich', 3.05, 4.76, [('Mein Auto steht doch draußen!', 3.08)]),
 (20.1, 'lina', 'lina', 3.88, 7.42, [('Papa …', 3.92), ('Onkel Ben hat den Sarg', 5.04), ('ganz allein getragen.', 6.25)]),
 (27.6, 'ich', 'ich', 5.85, 8.68, [('13. Januar …', 5.90), ('Das ist heute.', 7.75)]),
 (32.0, 'frau', 'frau', 2.68, 4.28, [('Nicht aufmachen, Schatz.', 2.73)]),
 (36.7, 'ich', 'ich', 9.78, 10.90, [('ER IST LEER!', 9.81)]),
 (39.5, 'frau', 'frau', 5.00, 5.88, [('Noch.', 5.04)]),
 (41.6, 'frau', 'frau', 6.87, 9.00, [('Einen Toten sucht doch niemand.', 6.91)]),
 (45.0, 'lina', 'lina', 8.52, 9.98, [('PAPA, LAUF!', 8.55)]),
 (51.7, 'lina', 'lina', 11.18, 12.97, [('DURCHS FENSTER!', 11.22), ('SCHNELL!', 12.40)]),
 (57.8, 'lina', 'lina', 14.00, 15.27, [('Hier lang, Papa!', 14.04)]),
 (64.4, 'ich', 'ich', 13.12, 15.96, [('Lina …', 13.16), ('Woher kennst du den Weg?', 14.56)]),
 (68.4, 'lina', 'lina', 16.38, 18.15, [('Da schläft mein erster Papa.', 16.42)]),
 (77.2, 'frau', 'frau', 10.00, 12.13, [('Danke, Lina.', 10.05), ('Geh schlafen.', 11.27)]),
 (80.3, 'lina', 'lina', 19.20, 20.34, [('Gute Nacht, Papa.', 19.25)]),
]
ENDE, KARTE = 86.0, 83.0
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in {p[2] for p in P}:
        w = wave.open(str(O / f'ton/{k}.wav')); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in ('lina', 'ich', 'frau', 'best')}
    for t, r, k, a, b, _ in P:
        x = np.pad(A[k][int(a * 48000):int(b * 48000)], (0, 3200)); m = np.array([np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2)) for i in range(int((b - a) * 30))]); m = np.clip(m / np.percentile(m, 82), 0, 1.15); mund[r][int(t * 30):int(t * 30) + len(m)] = m
    for k in mund: mund[k] = np.round(np.convolve(mund[k], [.25, .5, .25], 'same'), 3).tolist()
    json.dump(dict(ende=ENDE, karte=KARTE, mund=mund), open(O / 'zeit.json', 'w'))
