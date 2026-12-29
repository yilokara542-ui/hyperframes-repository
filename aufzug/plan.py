"""Zeitplan: welche Äußerung wann beginnt. Quelle: Ausschnitt (Anfang, Ende) aus der jeweiligen Aufnahme."""
import json
# (Start im Video, Sprecher, von, bis, [(Untertitel, Beginn in der Aufnahme)])
P = [  # Sprecher mit 2 = zweite, gefühlvollere Aufnahme
 (0.30, 'ls', 0.05, 3.25, [('Bleiben Sie ganz ruhig.', .09), ('Wer steht neben Ihnen?', 2.01)]),
 (3.65, 'du', 0.10, 2.45, [('Äh … meine Nachbarin.', .16)]),
 (6.15, 'ls', 4.60, 6.40, [('Auf der Kamera', 4.71), ('sind Sie allein.', 5.37)]),
 (10.6, 'frau', 0.03, 2.60, [('Der Notruf', .085), ('ist seit Jahren kaputt.', .805)]),
 (15.0, 'du2', 0.04, 1.85, [('Und wer redet dann da?', .08)]),
 (17.4, 'ls', 7.20, 9.40, [('Fragen Sie sie,', 7.277), ('in welchem Stock sie wohnt.', 8.01)]),
 (20.3, 'du', 6.70, 8.10, [('Wo wohnen Sie denn?', 6.8)]),
 (22.4, 'frau', 3.68, 4.98, [('Im dreizehnten.', 3.752)]),
 (26.4, 'du2', 2.92, 4.85, [('Hier gibt es', 2.96), ('keinen dreizehnten.', 3.68)]),
 (30.0, 'ls', 10.18, 13.2, [('Treten Sie von ihr weg.', 10.25), ('Sie steht links von Ihnen.', 11.69)]),
 (34.4, 'frau', 5.88, 7.25, [('Er sieht mich nicht?', 5.925)]),
 (36.5, 'frau', 8.18, 10.2, [('Woher weiß er dann,', 8.245), ('wo ich stehe?', 9.205)]),
 (39.9, 'ls2', 0.28, 2.25, [('Sehen Sie in den Spiegel.', .32)]),
 (43.3, 'du2', 5.55, 8.85, [('Der Spiegel …', 6.462), ('da bin nur ich!', 7.6)]),
 (49.6, 'frau', 11.3, 13.2, [('Ich bin hier mal', 11.365), ('ausgestiegen.', 12.165)]),
 (52.75, 'du2', 10.12, 11.0, [('Was war das?!', 10.2)]),
 (55.4, 'du2', 11.79, 12.85, [('Dreizehn …', 11.84)]),
 (58.2, 'ls2', 3.64, 6.45, [('Steigen Sie aus!', 3.684), ('Das Seil hält nicht mehr lange!', 4.884)]),
 (63.45, 'du2', 13.63, 14.95, [('Lassen Sie mich los!', 13.68)]),
 (65.1, 'frau2', 0.05, 2.05, [('Das hat er zu mir', .08), ('auch gesagt!', 1.04)]),
 (69.4, 'du2', 15.60, 18.48, [('Wer … wer sind die alle?', 16.907)]),
 (73.1, 'frau2', 3.47, 5.45, [('Die sind alle', 3.523), ('ausgestiegen.', 4.323)]),
 (75.9, 'ls2', 7.22, 11.0, [('Sie lügt!', 7.26), ('Die sind alle', 9.412), ('bei ihr geblieben!', 10.004)]),
 (80.5, 'ls2', 11.74, 12.4, [('Fünf!', 11.764)]), (82.0, 'ls2', 13.0, 13.6, [('Vier!', 13.044)]),
 (82.9, 'frau2', 6.38, 8.72, [('Bitte …', 6.943), ('bleib bei mir.', 7.683)]),
 (85.7, 'ls2', 14.04, 14.88, [('Drei!', 14.084)]),
]
ENDE, KARTE = 92.0, 87.1
if __name__ == '__main__':
    import wave, numpy as np
    A = {}
    for k in ('ls', 'frau', 'du', 'ls2', 'frau2', 'du2'):
        w = wave.open(f'ton/{k}.wav'); A[k] = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    mund = {k: np.zeros(int(ENDE * 30) + 2) for k in ('ls', 'frau', 'du')}                                      # Lautstärke je Bild für Lippen und Lautsprecherlicht
    for t, k, a, b, _ in P:
        x = A[k][int(a * 48000):int(b * 48000)]; x = np.pad(x, (0, max(0, int((b - a) * 48000) + 1600 - len(x))))
        for i in range(int((b - a) * 30)): mund[k.rstrip('2')][int(t * 30) + i] = np.sqrt(np.mean(x[i * 1600:(i + 1) * 1600] ** 2))
    for k in mund: m = mund[k] / (np.percentile(mund[k][mund[k] > .004], 92)); mund[k] = np.round(np.clip(np.convolve(m, [.25, .5, .25], 'same'), 0, 1.2), 3).tolist()
    json.dump(dict(ende=ENDE, karte=KARTE, mund=mund), open('zeit.json', 'w'))
    for (t, k, a, b, _), n in zip(P, P[1:]): print(f'{t:5.1f}-{t + b - a:5.1f} {k:5s} Pause {n[0] - t - b + a:4.1f}')
