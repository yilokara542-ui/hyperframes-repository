"""Meine Beerdigung. Rollen: host (Moderator), ich, pol (Paketbotin/Polizistin), nele (Schwester)"""
import json
from pathlib import Path
O = Path(__file__).resolve().parent
P = [
 (0.25, 'host', 'host', .00, 4.62, [('NICHT AUFMACHEN!', .02), ('Bis Mitternacht!', 1.33), ('Dann gehört Ihnen die Million!', 2.72)]),
 (9.9, 'pol', 'pol', .04, 2.40, [('Paket für Sie!', .06), ('Bitte machen Sie auf!', 1.29)]),
 (12.5, 'ich', 'ich', .08, 2.60, [('Eine Paketbotin?', .10), ('Um Mitternacht?', 1.70)]),
 (17.7, 'nele', 'nele', .08, 2.75, [('MACH DIE TÜR AUF!', .11), ('BITTE!', 1.68)]),
 (20.7, 'ich', 'ich', 3.82, 6.10, [('Nele?', 3.85), ('Gehörst du auch zur Show?', 4.85)]),
 (23.3, 'nele', 'nele', 3.65, 5.55, [('DU BIST NICHT ALLEIN IM HAUS!', 3.69)]),
 (26.4, 'ich', 'ich', 7.32, 8.22, [('Wer war das?', 7.36)]),
 (28.9, 'host', 'host', 5.75, 8.48, [('Sehr gut!', 5.78), ('Nur noch vierzig Sekunden!', 6.72)]),
 (34.5, 'ich', 'ich', 9.30, 10.48, [('Die Kamera ist leer!', 9.34)]),
 (37.1, 'pol', 'pol', 3.80, 6.30, [('POLIZEI!', 3.82), ('MACHEN SIE SOFORT AUF!', 4.76)]),
 (41.0, 'ich', 'ich', 11.56, 13.12, [('Das ist doch die Paketbotin!', 11.60)]),
 (42.9, 'pol', 'pol', 7.48, 8.80, [('ES GIBT KEINE SHOW!', 7.51)]),
 (44.9, 'host', 'host', 8.90, 11.10, [('Die ist doch nur Schauspielerin!', 8.95)]),
 (47.6, 'ich', 'ich', 14.12, 15.35, [('Woher weiß er das?', 14.16)]),
 (53.8, 'ich', 'ich', 16.52, 19.26, [('Das Kabel geht …', 16.55), ('ins Nebenzimmer.', 18.13)]),
 (57.9, 'ich', 'ich', 20.38, 21.80, [('ER IST IN MEINEM HAUS!', 20.42)]),
 (60.4, 'host', 'host', 11.98, 14.50, [('Danke, dass Sie alles', 12.02), ('abgeschlossen haben.', 13.36)]),
 (72.6, 'host', 'host', 15.70, 17.00, [('Suchen Sie den Schlüssel?', 15.78)]),
 (75.0, 'host', 'host', 18.06, 20.95, [('Sie sind Kandidat', 18.10), ('Nummer acht.', 20.00)]),
]
ENDE, KARTE = 82.5, 79.6
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in {p[2] for p in P}:
        w = wave.open(str(O / f'ton/{k}.wav')); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in ('host', 'ich', 'pol', 'nele')}
    for t, r, k, a, b, _ in P:
        x = np.pad(A[k][int(a * 48000):int(b * 48000)], (0, 3200)); m = np.array([np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2)) for i in range(int((b - a) * 30))]); m = np.clip(m / np.percentile(m, 82), 0, 1.15); mund[r][int(t * 30):int(t * 30) + len(m)] = m
    for k in mund: mund[k] = np.round(np.convolve(mund[k], [.25, .5, .25], 'same'), 3).tolist()
    json.dump(dict(ende=ENDE, karte=KARTE, mund=mund), open(O / 'zeit.json', 'w'))
