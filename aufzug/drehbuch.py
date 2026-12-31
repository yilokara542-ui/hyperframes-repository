"""Prüft ein Drehbuch VOR dem Rendern:  python drehbuch.py <ordner>/drehbuch.json [...]
Je Szene: t, bild, text, wer, art, neu (was erfährt man), weil (Nummer der auslösenden Szene), frage/antwort (öffnet/schließt eine Frage), figur, karte.
ort: wo sind wir; dauer: wie lange steht die Information. [M] = Grenze aus eigenen Messwerten, [V] = Vorgabe des Nutzers, [E] = Einschätzung."""
from pathlib import Path
import json, re, sys
W = lambda s: len(s.replace('…', ' ').split())
def pruefe(d):
    S, E, F, L = d['szenen'], d['ende'], [], []; duell = d.get('format') == 'duell'
    def test(ok, art, satz): (L if ok else F).append(f'[{art}] {satz}')
    a = S[0]
    test(not a.get('karte'), 'M', 'Erstes Bild ist Handlung, keine Karte (Teil 2 mit Karte: 10,3 s im Schnitt)')
    test(a.get('figur'), 'M', 'Figur im ersten Bild'); test(a['t'] <= .1 and 0 < W(re.split(r'[.!?]', a['text'])[0]) <= 7, 'M', f'Erster Satz sofort und höchstens 7 Wörter ({W(re.split(r"[.!?]", a["text"])[0])})')
    test(S[1]['t'] <= 4, 'M', f'Zweites Ereignis bis 4 s ({S[1]["t"]} s)'); test(not d.get('vorwissen'), 'M', 'Ohne Vorwissen verständlich')
    test(d.get('raetsel_im_hook', 0) <= 1, 'E', f'Hook stellt genau eine Frage ({d.get("raetsel_im_hook", 0)})')
    k = d.get('klar', {}); test(all(k.get(x, 99) <= 6 for x in ('gefahr', 'betroffen', 'schuetzen')), 'E', f'Bis 6 s klar: Gefahr, wer betroffen ist, wen man beschützt ({k})')
    for i, s in enumerate(S):
        if s.get('karte') and i and s['t'] < E * .88: test(False, 'M', f'Karte mitten im Video bei {s["t"]} s (V2: dort sprang fast ein Drittel ab)')
        if i and not s.get('karte'): test(s.get('weil') is not None and s['weil'] < i, 'V', f'Szene {i} ({s["t"]} s) folgt aus einer früheren') if s.get('weil') is None else None
        if not s.get('neu') and not s.get('karte'): test(False, 'V', f'Szene {i} ({s["t"]} s) bringt nichts Neues')
        lang = max([W(q) for q in re.split(r'[.!?]', s.get('text', ''))]); lang > 8 and test(False, 'E', f'Szene {i}: Satz zu lang ({lang} Wörter)')
        if not duell and s.get('wer') == 'du' and s.get('figur') == 'gross': test(False, 'V', f'Szene {i}: Held spricht, während eine Figur groß im Bild ist')
        if i and s['art'] == S[i - 1]['art']: test(False, 'E', f'Szene {i}: zweimal hintereinander „{s["art"]}“')
    G = [(round(b['t'] - a['t'], 1), a['t']) for a, b in zip(S, S[1:])]; g = max(G); test(g[0] <= 8, 'E', f'Längster Abstand zwischen Ereignissen {g[0]} s (ab {g[1]} s), höchstens 8')
    echt = [s for s in S if not s.get('karte')]; je = E / len(echt); test(je >= (2.6 if duell else 3.6), 'V', f'Nicht hektisch: im Schnitt {je:.1f} s je Ereignis, mindestens {2.6 if duell else 3.6}'); eng = [a for a, b in zip(G, G[1:]) if a[0] < 2 and b[0] < 2]; test(not eng, 'V', f'Keine zwei Ereignisse hintereinander unter 2 s ({[e[1] for e in eng]})')
    spr = [s['t'] for a, s in zip(S, S[1:]) if s.get('ort') != a.get('ort') and not s.get('weg') and not s.get('karte')]; test(all(s.get('ort') for s in S), 'V', 'Jede Szene nennt ihren Ort'); test(duell or not spr, 'V', f'Jeder Ortswechsel hat einen sichtbaren Weg (fehlt bei {spr})'); figuren = d.get('figuren', 99); test(figuren <= 5, 'E', f'Höchstens 5 Figuren ({figuren})')
    offen, leer, zu = set(), [], {}
    for s in S:
        for q in s.get('antwort', []): offen.discard(q); zu[q] = s['t']
        for q in s.get('frage', []): offen.add(q)
        if not offen and not (d.get('abschluss') and s['t'] >= E * .88): leer.append(s['t'])
    test(not leer, 'V', f'Immer mindestens eine Frage offen (leer bei {leer})'); h = d['hauptfrage']; test(h not in zu or zu[h] >= E * .8, 'E', f'Hauptfrage bleibt bis zum Schluss offen ({zu.get(h, "offen")})')
    test(any(20 <= s['t'] <= 42 and s['art'] in ('wendung', 'schreck') for s in S), 'M', 'Starker Moment der Mitte zwischen 20 und 42 s')
    test(sum(s['art'] == 'wendung' for s in S) >= 2, 'V', 'Mindestens zwei Wendungen'); test(len({s['art'] for s in S}) >= 4, 'V', 'Mindestens vier Arten von Ereignissen'); test(60 <= E <= 100, 'V', f'Länge {E} s')
    if duell:                                                                              # Erzähler-Duell, siehe erzaehler-duell.md
        an = [s for s in S if s.get('an') == 'erzaehler']; sch = sum(s.get('schnitte', 1) for s in S if not s.get('karte')); tak = E / max(1, sch)
        test(d.get('erzaehler') == 'nur_stimme', 'V', 'Der Erzähler ist nur eine Stimme, nie im Bild, nie Teil der Handlung ("erzaehler": "nur_stimme")')
        test(an and an[0]['t'] <= 15, 'V', f'Theo antwortet dem Erzähler bis 15 s ({an[0]["t"] if an else "nie"})'); test(2 <= len(an) <= 4, 'V', f'Zwei bis vier Wortwechsel ({len(an)})')
        test(len({s['ort'] for s in S}) >= 2, 'V', 'Mindestens zwei Schauplätze'); test(all(d.get(k) for k in ('hauptort', 'spielidee')), 'V', 'Hauptort und Spielidee genannt'); vl = Path(__file__).resolve().parents[1] / 'tiktok-studio/skills/themen-finder/references/verlauf.json'
        for v in json.load(open(vl))['videos'] if vl.exists() else []:
            if v['titel'] != d['titel']: test(d.get('hauptort') != v['ort'] and d.get('spielidee') != v['spielidee'], 'V', f'Ort und Spielidee anders als in „{v["titel"]}“')
        test(2 <= tak <= 3.5, 'M', f'Schnitt alle 2 bis 3,5 s ({tak:.1f} s, {sch} Schnitte)'); test(sum(bool(s.get('uebertreibung')) for s in S) >= 3, 'E', 'Mindestens drei Übertreibungen')
        test(any(s.get('ernst') and .3 * E <= s['t'] <= .65 * E for s in S), 'E', 'Eine ernste Stelle in der Mitte'); test(bool(d.get('schleife')), 'M', 'Letztes Bild führt in Bild 1 zurück'); test(sum(s.get('figur') == 'gross' for s in S) >= len(S) / 2, 'M', 'Gesicht in mindestens der Hälfte der Szenen groß')
    return F, L
if __name__ == '__main__':
    schlecht = 0
    for p in sys.argv[1:]:
        d = json.load(open(p)); F, L = pruefe(d); schlecht += bool(F); print(f'\n{d["titel"]}: {len(L)} bestanden, {len(F)} Fehler, {sum(W(s.get("text", "")) for s in d["szenen"])} Wörter'); [print('  FEHLER', f) for f in F]
    sys.exit(schlecht > 0)
