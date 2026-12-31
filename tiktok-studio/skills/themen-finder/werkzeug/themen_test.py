"""Themen-Test.  python themen_test.py themen.json      prüft alle Ideen und sortiert sie
                python themen_test.py eichung            zeigt, wie gut die Themen-Punkte bekannte Ergebnisse trennen
Jeder Punkt braucht einen Beleg. Der Test sortiert schwache Ideen aus, er sagt keine Aufrufe voraus."""
import json, re, sys
from pathlib import Path
H = Path(__file__).resolve().parents[1] / 'references'
K = dict(satz='Widerspruch in einem Satz', gegner='Mensch oder Wesen mit Absicht', falle='kommt nicht weg', naehe='betrifft dich oder dein Kind/deine Familie', beweis='ein Gegenstand oder Bild zeigt es', klar='ohne Vorwissen verständlich', mitdenken='Zuschauer kann etwas entschlüsseln oder weiß mehr als der Gegner')
W = lambda s: len(re.findall(r'\w+', s))
def pruefe(d, vorher):
    F, H_ = [], []; p = {k: d['punkte'][k][0] for k in K}; s = sum(p.values())
    for k in K:
        if p[k] not in (0, 1, 2) or W(d['punkte'][k][1]) < 3: F.append(f'{k}: Beleg fehlt')
    if s < 11: F.append(f'Thema nur {s}/14 (mindestens 11)')
    if p['satz'] < 2: F.append('Kein klarer Widerspruch in einem Satz')
    if p['klar'] < 2: F.append('Braucht Vorwissen oder Erklärung')
    if p['gegner'] + p['falle'] < 2: F.append('Kein Gegner und keine Falle: Neugier ohne Gefahr')
    if W(d['satz']) > 16: F.append(f'Satz zu lang ({W(d["satz"])} Wörter, höchstens 16)')
    h = d['hook']
    if W(h['ton']) > 9: F.append(f'Erster Satz zu lang ({W(h["ton"])} Wörter, höchstens 9)')
    if not h.get('figur'): F.append('Keine Figur groß im ersten Bild')
    if h.get('raetsel', 9) != 1: F.append('Hook stellt nicht genau eine Frage')
    if not h.get('stumm'): F.append('Hook ohne Ton nicht verständlich')
    T = d['treppe']; g = [x[1] for x in T]
    if len(T) < 5: F.append(f'Nur {len(T)} Stufen (mindestens 5)')
    if any(b < a for a, b in zip(g, g[1:])) or (g and g[-1] <= g[0] + 2): F.append(f'Spannung steigt nicht durchgehend {g}')
    if g and max(g) != g[-1]: F.append('Höhepunkt liegt nicht am Ende')
    t = d['twist']
    if len(t['hinweise']) < 2: F.append('Weniger als zwei Hinweise vor der Wendung')
    if W(t['satz']) > 20: F.append('Wendung nicht in einem kurzen Satz erklärbar')
    if not t.get('anfang_neu'): F.append('Wendung verändert nicht, was der Anfang bedeutet')
    if t['erraten'] > 2: F.append(f'{t["erraten"]} von 5 raten die Wendung vorher (höchstens 2)')
    if d['orte'] < 2 or d['orte'] > 6: F.append(f'{d["orte"]} Orte (2 bis 6)')
    if d['figuren'] > 5: F.append(f'{d["figuren"]} Figuren (höchstens 5)')
    if d.get('format') == 'duell':
        u = d['duell']
        if W(u.get('haltung', '')) < 4: F.append('Duell: keine klare falsche Priorität der Hauptfigur')
        if not 2 <= len(u.get('wechsel', [])) <= 4: F.append('Zwei bis vier kurze Wortwechsel mit dem Erzähler, nicht mehr und nicht weniger')
        if u.get('erzaehler') != 'nur_stimme': F.append('Der Erzähler ist nur eine Stimme und gehört nie zur Handlung')
        alt = json.load(open(H / 'verlauf.json'))['videos']; alt = [v for v in alt if v['titel'] != d['titel']]
        for k in ('ort', 'spielidee', 'wendung', 'gegner'):
            if not u.get(k): F.append(f'{k} fehlt (für die Prüfung auf Wiederholung)'); continue
            war = [v['titel'] for v in (alt[-3:] if k == 'gegner' else alt) if v[k] == u[k]]
            if war: F.append(f'Wiederholung: {k} „{u[k]}“ gab es schon in „{war[-1]}“')
        if W(u.get('regel_umgedreht', '')) < 6: F.append('Der Gegner hat keine einfache Regel, die Theo gegen ihn dreht')
        if W(u.get('umsetzung', '')) < 5: F.append('Keine eigene Umsetzung beschrieben (Bildidee, Licht, Kamera, Ablauf)')
        if any(len(w) < 2 or max(W(x) for x in w) > 7 for w in u.get('wechsel', [])): F.append('Duell: Wortwechsel braucht Rede und Antwort, je höchstens 7 Wörter')
        if len(u.get('uebertreibung', [])) < 3: F.append('Duell: weniger als drei Übertreibungen')
        if not u.get('ernst'): F.append('Duell: keine ernste Stelle, die Gefahr hat kein Gewicht')
        if not u.get('schleife'): F.append('Duell: letztes Bild führt nicht zurück ins erste')
        if not u.get('rueckgriff'): F.append('Duell: kein Satz oder Gegenstand kehrt als Pointe zurück')
    if d.get('echte_person'): F.append('Echte Person oder echter Fall: nicht erlaubt')
    if d['genre'] in vorher[-2:]: H_.append(f'Genre „{d["genre"]}“ kam gerade erst, lieber abwechseln')
    if d.get('aehnlich'): H_.append(f'Ähnlich zu: {d["aehnlich"]}')
    note = s * 4 + min(len(T), 7) * 2 + (5 - t['erraten']) * 4 + min(len(t['hinweise']), 4) * 2 + (g[-1] - g[0] if g else 0) * 1.5 - 4 * len(H_)
    return round(note), s, F, H_
def rang(x): o = sorted(range(len(x)), key=lambda i: x[i]); r = [0.] * len(x); [r.__setitem__(i, sum(j for j, k in enumerate(o) if x[k] == x[i]) / sum(v == x[i] for v in x)) for i in range(len(x))]; return r
def korr(a, b): a, b = rang(a), rang(b); m, n = sum(a) / len(a), sum(b) / len(b); return sum((x - m) * (y - n) for x, y in zip(a, b)) / (sum((x - m) ** 2 for x in a) * sum((y - n) ** 2 for y in b)) ** .5
if __name__ == '__main__':
    if sys.argv[1] == 'eichung':
        E = json.load(open(H / 'eichung.json'))['fremde']
        for acc in dict.fromkeys(e['account'] for e in E):
            A = sorted((e for e in E if e['account'] == acc), key=lambda e: -e['aufrufe_tsd']); S = [sum(e['punkte'].values()) for e in A]; print(f'\n@{acc}  Rangkorrelation {korr(S, [e["aufrufe_tsd"] for e in A]):.2f} (n={len(A)})')
            for e, x in zip(A, S): print(f'  {e["aufrufe_tsd"]:5} Tsd.  {x:2}/14 {"bestanden" if x >= 11 else "         "}  {e["thema"]}')
        gut = [e['aufrufe_tsd'] for e in E if sum(e['punkte'].values()) >= 11]; rest = [e['aufrufe_tsd'] for e in E if sum(e['punkte'].values()) < 11]; med = lambda v: sorted(v)[len(v) // 2]
        print(f'\nBestanden: {len(gut)} Themen, Median {med(gut)} Tsd., davon {sum(v < 100 for v in gut)} trotzdem unter 100 Tsd.\nDurchgefallen: {len(rest)} Themen, Median {med(rest)} Tsd., davon {sum(v >= 500 for v in rest)} trotzdem über 500 Tsd.')
    else:
        D = json.load(open(sys.argv[1])); vor = D.get('zuletzt_genres', []); E = sorted(((pruefe(d, vor), d) for d in D['ideen']), key=lambda q: (len(q[0][2]) > 0, -q[0][0]))
        for (n, s, F, h), d in E:
            print(f'\n{"BESTANDEN " if not F else "ABGELEHNT "} Note {n:3}  Thema {s}/14  [{d["genre"]}] {d["titel"]}: {d["satz"]}'); [print('    FEHLT ', f) for f in F]; [print('    Hinweis', x) for x in h]
        print(f'\n{sum(not e[0][2] for e in E)} von {len(E)} bestanden')
