"""Bau-Format „Dein Hund will …“: Ideen entwickeln und bewerten, Geschichte schreiben, Bauplan erzeugen und verbessern."""
import json
import re
import shutil
import subprocess
import sys
from .config import ASSETS, C, PROJEKTE, WURZEL, Projekt
from .regeln import pruefe_bau, pruefe_probleme, raeume_auf
from .skript import _frage, _json

STIL = """Du bist Autor und 3D-Regisseur des deutschen TikTok-Kanals „Dein Hund will …“. Jedes Video erzählt in etwas über einer Minute, wie ein absurder Wunsch eines Hundes gebaut wird.
Ton: schnell, direkt, sachlich und unterhaltsam wie ein Erklärvideo über Architektur, keine Kindergeschichte. Weniger erzählen, mehr informieren: was gebaut wird, welches Problem auftritt, welche Lösung kommt. Du-Form, Präsens, kurze Hauptsätze mit klaren Verben (stellst, verlängerst, montierst, spannst, verstärkst) und konkreten Angaben (Material, Ort, einzelne runde Maße, die zum Bauplan passen). Nur einfache Alltagswörter, die ein Kind versteht, keine Fachwörter („Du machst ein Loch ins Eis“, nicht „Du fräst ein Becken“; „Arme“, nicht „Ausleger“; „Maschine“, nicht „Wärmepumpe“). Natürliches Deutsch, keine Anglizismen, keine Floskeln, keine Übertreibungen.
Schlecht: „Zuerst beginnst du damit, eine große Plattform zu bauen. Danach musst du feststellen, dass sie nicht stabil ist.“
Gut: „Du baust eine riesige Plattform, doch die erste Welle reißt sie auseinander.“
Schlecht: „Zum Glück findest du eine tolle Lösung und baust eine neue Plattform.“ Gut: „Deshalb verstärkst du den Eisberg mit einem Rahmen aus Stahl.“
Verboten sind Füllwörter und Stimmungssätze: zum Glück, leider, plötzlich, einfach, endlich, sofort, natürlich, richtig cool, wunderschön, freut sich, „Jetzt kommt das Beste“, „Und dein Hund?“."""
KRITERIEN = ['interesse', 'bildstaerke', 'probleme', 'loesungen', 'finale', 'unterhaltung']


def _alte():
    return '\n'.join(f'- {json.loads(p.read_text()).get("titel")}' for p in sorted(PROJEKTE.glob('*/projekt.json')) if json.loads(p.read_text()).get('format') == 'bau') or '- keine'


def ideen(n=8):
    """Entwickelt Ideen, bewertet sie nach sechs Kriterien und sortiert sie."""
    L = _json(_frage(f"""{STIL}

Entwickle {n} sehr unterschiedliche Wünsche. Jeder kombiniert Dinge, die nicht zusammengehören, sodass man sofort fragt: „Wie soll das überhaupt funktionieren?“ Keine normalen Häuser.
Umsetzbare Orte: Meer, Polarmeer, über den Wolken, unter Wasser, Wiese, Wald, Dschungel, Wüste, Schnee, Mond, Vulkan, Stadtdach.
Bereits verfilmt, nicht wiederholen und nicht ähneln:
{_alte()}

Bewerte jede Idee ehrlich von 1 bis 10 nach: interesse, bildstaerke, probleme (wie viele verschiedene entstehen zwingend), loesungen (wie kreativ und sichtbar), finale (wie beeindruckend), unterhaltung.
Antworte nur mit JSON: [{{"titel": "Dein Hund will …", "kette": "Problem → Lösung → Problem → Lösung …, ein Satz", "interesse": 0, "bildstaerke": 0, "probleme": 0, "loesungen": 0, "finale": 0, "unterhaltung": 0}}]"""))
    for i in L:
        i['punkte'] = sum(i.get(k, 0) for k in KRITERIEN)
    return sorted([i for i in L if i['titel'].startswith(C['marke']['einstieg'])], key=lambda i: -i['punkte'])


def frueher():
    """Alle Probleme, die schon in einem Video vorkamen."""
    return [i['problem'] for p in sorted(PROJEKTE.glob('*/projekt.json')) for i in json.loads(p.read_text()).get('problemideen', []) if i.get('gewaehlt')]


def problemideen(thema, n=10):
    """Pflichtschritt vor jedem Skript: viele Probleme mit Lösungen entwickeln, bewerten, die besten 3 bis 5 wählen und steigern."""
    p = f"""{STIL}

WUNSCH: {thema}
Entwickle {n} sehr unterschiedliche Probleme, die WÄHREND des Bauens unerwartet passieren, und zu jedem eine kreative Lösung.
- Nur Ideen aus der eigenen Welt dieses Bauprojekts: Wer lebt dort? Was wächst dort? Was macht der Hund selbst falsch? Was passiert nebenan, darüber, darunter? Unter der Erde andere als im Dschungel oder unter Wasser.
- Überraschend, lustig, gern absurd, aber mit klarer Ursache. Der Witz entsteht im Bild, nicht durch Sprüche. Ohne Ton verständlich.
- Keine Standardprobleme (Regen, Sturm, weicher Boden, Wand fällt um, zu schwer, nicht stabil). Höchstens eins darunter.
- Die Lösung ist keine Verstärkung, sondern macht das Bauwerk besser: das Hindernis einbauen, das Tier zum Mitarbeiter machen, umleiten, einem Bereich eine neue Funktion geben.
- Am besten löst jede Lösung das nächste Problem aus.
Beispiel „Garten unter deinem Garten“: Ein Maulwurf schaufelt den Schacht zu → er bekommt einen Helm und gräbt die Höhle. Der Rasensprenger oben lässt es unten regnen → eine Rinne macht daraus einen Wasserfall. Der Hund zieht an einer Möhre, das Beet kracht herunter → in das Loch kommt eine Glaskuppel.
Schon verwendet, nicht wiederholen: {'; '.join(frueher()) or 'nichts'}
Bewerte ehrlich von 1 bis 10: ueberraschung, bild (ohne Ton verständlich), passt (nur in diesem Projekt möglich), loesung (macht das Ergebnis besser).
Wähle danach 3 bis 5 aus, jede mit anderer art, geordnet nach steigender Spannung; das spektakulärste zuletzt.
Antworte nur mit JSON: {{"ideen": [{{"problem": "...", "loesung": "...", "art": "tier|hund|pflanze|wasser|technik|nachbar|...", "ueberraschung": 0, "bild": 0, "passt": 0, "loesung_punkte": 0}}], "wahl": [Nummern ab 0 in Reihenfolge]}}"""
    frage = p
    for _ in range(3):
        a = _json(_frage(frage)); I = a['ideen']; W = [i for i in a.get('wahl', []) if isinstance(i, int) and 0 <= i < len(I)]; L = [dict(I[i], gewaehlt=True) for i in W] + [dict(x, gewaehlt=False) for i, x in enumerate(I) if i not in W]
        f = pruefe_probleme(dict(titel='', problemideen=L, szenen=[dict(rolle='Problem', text=I[i]['problem']) for i in W] + [dict(rolle='Lösung', text=I[i]['loesung']) for i in W]), frueher())
        if not f:
            return L
        frage = p + '\n\nBehebe diese Verstöße:\n- ' + '\n- '.join(f)
    raise SystemExit('Keine guten Problemideen erhalten: ' + '; '.join(f))


def geschichte(thema):
    """Erst nur der Text: So lässt sich die Dramaturgie prüfen, bevor etwas gebaut wird."""
    ideen_ = problemideen(thema); print('  Probleme: ' + ' | '.join(f'{i["problem"]} → {i["loesung"]}' for i in ideen_ if i['gewaehlt']), flush=True); kette = '\n'.join(f'{k + 1}. {i["problem"]} → {i["loesung"]}' for k, i in enumerate(x for x in ideen_ if x['gewaehlt']))
    p = f"""{STIL}

WUNSCH: {thema}
Schon verfilmt: {_alte()}

PROBLEME UND LÖSUNGEN, genau diese in dieser Reihenfolge:
{kette}

Schreibe daraus den Sprechertext.
REGELN
- Satz 1: „Dein Hund will [Wunsch].“ (höchstens 13 Wörter). Satz 2 beginnt mit „Also“ und nennt sofort die erste sichtbare Handlung, zum Beispiel „Also gräbst du einen tiefen Schacht in den Rasen und stellst eine Leiter hinein.“ Niemals der leere Zwischensatz „Also baust du ihm einen.“
- Satz 2 ist schon der Baubeginn. Es folgen mehrere Bauphasen (Fundament, Stützen, erste Bauteile). Ablauf ungefähr: 0–2 s Wunsch, ab 2 s erste Handlung, dann verteilt die Probleme. Jedes Problem ist ein sichtbares Ereignis in ein bis zwei Sätzen, der nächste Satz ist die Lösung, danach ein kurzer Bauschritt. Keine Lücke zwischen Problem und Lösung, kein Problem bleibt offen. Verbinde Ursache und Folge (Lösung löst nächstes Problem aus). Jede Lösung verändert das Bauwerk sichtbar und macht es besser.
- Die Lösungen sollen physikalisch einleuchten und überraschen. Keine erfundenen Messwerte.
- Vor dem Finale wird das letzte Teil eingesetzt. Im Finale: das Ergebnis in Fakten, dann benutzt der Hund das fertige Objekt, dann als allerletzter Satz „Fertig ist sein/seine [Wunsch].“ (vorher kein Satz mit „Fertig ist“).
- Insgesamt 190 bis 215 Wörter. Kein Satz über 20 Wörter. Zahlen ab zehn als Ziffern. Übergänge abwechseln: also, deshalb, aber, dafür, gleichzeitig, statt. Keine Sprüche aus anderen Kanälen (kein „Herzlichen Glückwunsch“, kein „Nur Spaß“).
Antworte nur mit JSON: {{"titel": "Dein Hund will …", "idee": "ein Satz", "beschreibung": "TikTok-Text mit 3 bis 5 deutschen Hashtags", "fakten": ["was belegt ist, was erfunden ist"], "szenen": [{{"rolle": "Wunsch|Bau|Problem|Lösung|Ausbau|Finale", "text": "..."}}]}}
Auf jede Szene „Problem“ folgt eine Szene „Lösung“."""
    return {**_json(_frage(p)), 'problemideen': ideen_}


def anleitung():
    from .blender.bauwelt import LICHT, UMGEBUNGEN
    from .blender.teile import FORMEN, PALETTE
    m = json.loads((PROJEKTE / '002-whirlpool-eisberg/projekt.json').read_text()) if (PROJEKTE / '002-whirlpool-eisberg/projekt.json').exists() else {}
    beispiel = json.dumps(dict(gruppen=m.get('gruppen'), teile=m.get('teile', [])[3:16], szenen=m.get('szenen', [])[:6]), ensure_ascii=False).replace('Also baust du ihn.', 'Also nimmst du dir den Eisberg vor.')
    return f"""SO FUNKTIONIERT DIE BAUWELT
Eine einzige durchgehende 3D-Szene. Maße in Metern, z ist oben, die Baustelle liegt um den Ursprung, Durchmesser ungefähr 10 bis 45 m. Drehungen in Grad. Vorn ist -y (dort steht die Kamera bei winkel 0).
Boden/Wasseroberfläche/Meeresgrund liegt auf z=0. Bei „unterwasser“ spielt alles unter Wasser: Der Wasserspiegel ist auf z=36 (Feld wassertiefe) schon vorhanden, die Kamera bleibt darunter, Lichtstimmungen nur tiefe und tiefe_nacht. Bojen schwimmen dort oben und sind von unten zu sehen. Bei „wolken“ gibt es keinen Boden: Das Grundstück ist dort z. B. ein schwebender Fels (form massiv, unten spitz, material insel).
umgebung: {', '.join(UMGEBUNGEN)}. Lichtstimmungen: {', '.join(LICHT)}.
FORMEN (Teil = {{"id","form","pos":[x,y,z],"dreh":[x,y,z],"gruppe","material", Maße}}): {'; '.join(f'{k}: {v[1]}' for k, v in FORMEN.items())}
Wiederholen: "reihe":{{"n":4,"schritt":[x,y,z]}} oder "kreis":{{"n":8,"r":4,"start":0}} (Teile zeigen mit -y nach außen; "ausrichten":false schaltet das ab). "von_anfang":true nur für das natürliche Grundstück.
MATERIALIEN: {', '.join(PALETTE)}. Zusätzlich für massiv: eis, insel, felsberg, mond, sandinsel. Blau gibt es nicht, es gehört den Menschen.
GRUPPEN: {{"name":{{"in":"andere Gruppe","schwimmt":1,"ufer":Radius,"pos":[..]}}}}. Alles, was gemeinsam kippt oder treibt, gehört in eine Gruppe.
AKTIONEN je Einstellung; "wort" ist ein Wort aus dem Text dieser Einstellung und bestimmt den Zeitpunkt, "versatz" verschiebt in Sekunden, "dauer" in Sekunden, "gruppe" macht Koordinaten relativ zur Gruppe:
- bauen: ids, art (fallen|wachsen|schieben|poppen), aus [x,y,z] (Startversatz), dauer. Bauteile sind vorher unsichtbar.
- weg: ids, art (sinken|fliegen|schrumpfen|sofort), richtung. - bewegen: ids (Teile oder Gruppen), pos/dreh/skala immer relativ zur Ausgangslage, kurve (weich|linear|ein|aus|ruck|feder).
- wackeln: ids, grad, tempo, achse (x|y|z). - form: ids, form (loch|loch_tief), wert 0..1 (nur massiv).
- welle: um (Gruppe), hoehe, richtung. - sturm: staerke 0..1. - blitz. - licht: stimmung. - schnee.
- Nur mit Feld "schnitt" (Schnitt durch die Erde, umgebung garten): erde: id eines Hohlraums, wert 0..1, dauer (gräbt oder schüttet zu). hohlraeume: [{{"id","art":"schacht|gang|raum|mulde|loch", Maße}}], siehe bcc/blender/erdreich.py und Muster projekte/006-garten-unter-dem-garten/bauplan.py. - tropfen: pos, b, t, z0, z1, dauer (Regen von einer Decke). Teile, die schon vor dem Bau da waren: "von_anfang":true,"bestand":true.
- spritzer: pos, menge, staerke, breite, material (gischt|schnee|erde|holz|sand|...), unter Wasser sand statt staub. - strahl: pos, richtung [vx,vy,vz], dauer. - dampf: pos, r, menge, dauer. - staub: pos, r. - fluss: punkte, material (glut|kalt|licht), dauer (zeigt Wärme, Luft, Strom).
- hund: pose (stehen|gehen|sitzen|liegen|schlafen|schwimmen|springen|frieren|weg), pos oder weg [[x,y,z],...], bogen (Sprunghöhe), salto, dauer, danach, blick (Grad, 0 = zur Kamera nach -y, 90 = nach +x), gross 1.9.
- person: id, pose (stehen|gehen|weg), pos oder weg, blick, gross 1.5. Person „du“ ist der blaue Bauherr.
KAMERA: {{"ziel":[x,y,z],"winkel":Grad,"hoehe":Grad über dem Horizont,"abstand":m,"folgt":"Gruppe"}} plus *_ende für die Fahrt, "ruetteln" bei Erschütterungen. Hochformat: Das Wichtige gehört in die Bildmitte, unten liegen Untertitel. Nahaufnahme 7–13 m, Baustelle 14–28 m, Totale 35–60 m.
Die Kamera darf nie in einem Bauteil oder unter Wasser stehen.
BEISPIEL (Ausschnitt eines guten Bauplans): {beispiel}"""


def bauplan(g, thema, seed):
    """Zweiter Schritt: Text in Einstellungen zerlegen und dafür Teile, Aktionen und Kameras entwerfen."""
    from .blender.bauwelt import LICHT, UMGEBUNGEN
    from .blender.teile import FORMEN, PALETTE
    mat = [*PALETTE, 'eis', 'insel', 'felsberg', 'mond', 'sandinsel', 'glas', 'scheibe', 'pool', 'dampf', 'staub', 'gischt']
    p = f"""{STIL}

Setze diese Geschichte als 3D-Bauplan um. Der Sprechertext bleibt wortgleich.
{json.dumps(g, ensure_ascii=False)}

{anleitung()}

ANFORDERUNGEN
- 28 bis 40 Einstellungen, je 1 bis 13 Wörter, geschnitten an Sinngrenzen. Alle Texte hintereinander ergeben exakt den Sprechertext.
- Einstellung 1 zeigt sofort den Hund auf dem leeren Grundstück, dazu sein Wunsch als kleines Modell über seinem Kopf. Nichts vom Bauwerk steht schon. Keine Landschaftstotale im Einstieg, Kamera höchstens 45 m entfernt.\n- Das Bauwerk entsteht in mindestens 7 klar getrennten Bauphasen, nie große Teile auf einmal. Fertige Teile bleiben stehen und werden nie ausgetauscht.
- Jedes Ereignis passiert genau bei seinem Wort. Jede Lösung wird sichtbar montiert, jedes Problem ist ohne Ton zu verstehen: Auslöser zeigen, Ereignis groß im Bild, Folge zeigen. Kleine lustige Momente in der Animation (Tier trägt Helm, Zwerg steht nach dem Absturz noch auf dem Beet), nie durch Sprüche.
- Teile dürfen sich nicht ungewollt durchdringen und nicht schweben. Rechne Höhen und Radien nach.
- Jede Einstellung hat eine andere Perspektive. Weiche Fahrten, keine sinnlosen Schwenks.
- Das Bauwerk wächst über das ganze Video; am Ende ist alles Gebaute gleichzeitig zu sehen, bei hellem Tageslicht. Das Finale zeigt erst die Gesamtansicht, dann erlebt der Hund das Objekt in kurzen, schnellen Einstellungen.
- Langes Ende: Die letzte Einstellung läuft nach dem Schlusssatz ohne Text mindestens 5 Sekunden weiter, damit das Video immer über einer Minute lang ist. Darin passiert nichts Neues und es folgt keine weitere Einstellung: eine lange, ruhige Kamerafahrt zurück, bis das ganze Bauwerk zu sehen ist.
- umgebungsplan (zuerst überlegen!): {{"warum": "wo die Geschichte realistisch spielt und warum", "orte": {{"Wohnsiedlung oben": ["mindestens vier passende Details"]}}, "szenen": {{"1": "Wohnsiedlung oben"}}}}. Nie automatisch eine grüne Wiese: für jedes Thema eine eigene, räumlich zusammenhängende Welt mit Gebäuden, Straßen und Dingen, die zur Handlung gehören. Mehrere Schauplätze, wenn die Handlung sie braucht. Derselbe Ort sieht immer gleich aus. Nicht leer, nicht überladen. Umgebungsteile bekommen "von_anfang": true.
- farben: nur weglassen oder natürliche, normale Töne (linear 0..1). Aufteilung: 70 % neutral, 20 % dezente Akzente, 10 % stärkere Farbe für das wichtigste Objekt. Nie neon, übersättigt, regenbogenbunt oder spielzeughaft. Die Umgebung ist schlicht und normal, nur die Handlung ist verrückt.
- Kamera ruhig: Nahaufnahme bei wichtigen Ereignissen, Weitwinkel für den Überblick. Drehung und Zoom sind automatisch gedämpft; "bewegt": true nur, wenn die Fahrt die Handlung unterstützt.
- hauptobjekt: Liste der ids, die am Ende das gewünschte Objekt ausmachen.
Antworte nur mit JSON: {{"umgebung": "...", "farben": {{"material": [r, g, b]}}, "hauptobjekt": ["..."], "personen": [{{"id": "du", "art": "mann", "palette": 1}}], "gruppen": {{}}, "teile": [...], "szenen": [{{"nr": 1, "rolle": "Wunsch", "einstellungen": [{{"text": "...", "bild": "was man sieht", "kamera": {{}}, "aktionen": []}}]}}]}}"""
    frage = p; soll = ' '.join(s['text'].strip() for s in g['szenen'])
    for versuch in range(5):
        d = None
        try:
            d = {**{k: g[k] for k in ('titel', 'idee', 'beschreibung', 'fakten', 'problemideen') if k in g}, **_json(_frage(frage)), 'format': 'bau', 'thema': thema, 'seed': seed}; d = raeume_auf(d); f = pruefe_bau(d, FORMEN, UMGEBUNGEN, LICHT, mat); ist = ' '.join(e['text'].strip() for s in d['szenen'] for e in s['einstellungen'])
            if ist.split() != soll.split():
                f.append('Die Texte der Einstellungen ergeben nicht wortgleich den Sprechertext')
            if not f:
                f = probebau(d)
        except (ValueError, KeyError, TypeError, AttributeError) as x:
            f = [f'Antwort nicht verwendbar: {type(x).__name__} {x}']
        if not f:
            return d
        print(f'  Bauplan, Versuch {versuch + 1}: ' + '; '.join(f[:6]), flush=True); frage = p + ('\n\nDein letzter Entwurf:\n' + json.dumps(d, ensure_ascii=False) if d else '') + '\n\nBehebe diese Verstöße und gib das vollständige JSON neu aus:\n- ' + '\n- '.join(f[:25])
    raise SystemExit('Kein baubarer Plan erhalten. Bitte Thema anders formulieren.')


def schaetze_zeitplan(d):
    """Zeitplan aus Wortlängen, solange es noch kein Voiceover gibt."""
    t, W, S = 0., [], []; E = [e for s in d['szenen'] for e in s['einstellungen']]
    for i, e in enumerate(E):
        a = t
        for w in e['text'].split():
            l = .10 + .042 * len(w); W.append(dict(text=w, start=round(t, 3), ende=round(t + l, 3), shot=i)); t += l + (.32 if w[-1] in '.:?!' else .12 if w[-1] == ',' else .03)
        S.append(dict(shot=f'{i + 1:02d}', start=round(a * 30) / 30, ende=round(t * 30) / 30))
    S[-1]['ende'] = max(S[-1]['ende'] + C['video']['nachlauf_bau'], C['video']['ziel_sekunden_bau']); return dict(treffer=1., woerter=W, shots=S, dauer=S[-1]['ende'])


def _probeordner(d):
    o = WURZEL / 'projekte/.probe'; shutil.rmtree(o, ignore_errors=True); (o / 'audio').mkdir(parents=True); (o / 'projekt.json').write_text(json.dumps(d, ensure_ascii=False)); (o / 'audio/zeitplan.json').write_text(json.dumps(schaetze_zeitplan(d))); return o


def probebau(d):
    """Baut die Welt ohne Rendern auf und meldet Fehler, Kollisionen und verdeckte Motive."""
    o = _probeordner(d); z = o / 'pruefung.json'; r = subprocess.run([sys.executable, '-m', 'bcc.blender.rendere_bau', str(o), '--assets', str(ASSETS), '--pruefen', str(z)], cwd=WURZEL, capture_output=True, text=True)
    if r.returncode:
        return ['Die Welt lässt sich nicht bauen: ' + r.stderr.strip().splitlines()[-1]]
    return json.loads(z.read_text())['fehler']


def sichtpruefung(d):
    """Rendert Probebilder, lässt sie von der KI ansehen und bessert Kameras, Teile und Aktionen nach."""
    if C['skript']['anbieter'] != 'claude_cli':
        return d
    from .blender.bauwelt import LICHT, UMGEBUNGEN
    from .blender.teile import FORMEN, PALETTE
    for runde in range(C['skript'].get('sichtpruefungen', 2)):
        o = _probeordner(d); L = bogen(o); print(f'  Sichtprüfung {runde + 1}: {len(L)} Bögen', flush=True)
        frage = f"""Sieh dir diese Kontaktbögen mit dem Read-Werkzeug an: {', '.join(map(str, L))}. Jede Spalte ist eine Einstellung (Nummer oben), von oben nach unten Anfang, Mitte, Ende.
Bauplan: {json.dumps(d, ensure_ascii=False)}

{anleitung()}

Prüfe streng wie ein Regisseur: Ist in jeder Einstellung zu sehen, was gesagt wird? Motiv groß genug und mittig? Hund verdeckt oder winzig? Schwebende, falsch gedrehte oder sich durchdringende Teile? Kamera in etwas drin? Wird der Baufortschritt klar? Ist das Finale beeindruckend und vollständig?
Antworte nur mit JSON: {{"maengel": ["..."], "teile": [vollständige geänderte oder neue Teile], "einstellungen": {{"5": {{"kamera": {{...}}, "aktionen": [...], "bild": "..."}}}}}}. Texte nie ändern. Ohne Mängel: leere Listen."""
        r = subprocess.run(['claude', '-p', '--output-format', 'text', '--tools', 'Read', '--allowedTools', 'Read', '--add-dir', str(o)], input=frage, capture_output=True, text=True, timeout=1200, cwd=o)
        try:
            a = _json(r.stdout)
        except ValueError:
            break
        if not a.get('maengel'):
            break
        print('   - ' + '\n   - '.join(a['maengel'][:8]), flush=True); neu = json.loads(json.dumps(d)); T = {t['id']: t for t in neu['teile']}
        for t in a.get('teile', []):
            T[t['id']] = t
        neu['teile'] = list(T.values()); E = [e for s in neu['szenen'] for e in s['einstellungen']]
        for k, v in a.get('einstellungen', {}).items():
            if k.isdigit() and 0 < int(k) <= len(E):
                E[int(k) - 1].update({x: v[x] for x in ('kamera', 'aktionen', 'bild') if x in v})
        neu = raeume_auf(neu); f = pruefe_bau(neu, FORMEN, UMGEBUNGEN, LICHT, [*PALETTE, 'eis', 'insel', 'felsberg', 'mond', 'sandinsel', 'glas', 'scheibe', 'pool', 'dampf', 'staub', 'gischt']) or probebau(neu)
        if f:
            print('   Nachbesserung verworfen: ' + '; '.join(f[:3]), flush=True); break
        d = neu
    shutil.rmtree(WURZEL / 'projekte/.probe', ignore_errors=True); return d


def bogen(o, breite=230):
    """Rendert drei kleine Bilder je Einstellung und klebt sie zu Kontaktbögen zusammen."""
    import cv2
    import numpy as np
    n = C['render']['prozesse_bau']; P = [subprocess.Popen([sys.executable, '-m', 'bcc.blender.rendere_bau', str(o), '--assets', str(ASSETS), '--stills', str(o / 'vorschau'), '--breite', '360', '--hoehe', '640', '--proben', '3', '--threads', '2', '--teil', f'{k}/{n}'], cwd=WURZEL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for k in range(n)]
    if any(p.wait() for p in P):
        raise SystemExit('Probebilder konnten nicht gerendert werden')
    S = {}
    for f in sorted((o / 'vorschau').glob('*.jpg')):
        S.setdefault(f.name[:2], []).append(cv2.resize(cv2.imread(str(f)), (breite, breite * 16 // 9)))
    K = sorted(S); L = []
    for a in range(0, len(K), 8):
        for k in K[a:a + 8]:
            cv2.putText(S[k][0], str(int(k)), (6, 30), 0, 1, (0, 0, 255), 2)
        z = o / f'bogen_{a // 8 + 1}.jpg'; cv2.imwrite(str(z), np.hstack([np.vstack(S[k]) for k in K[a:a + 8]])); L.append(z)
    return L


def schreibe(thema=None):
    """Kompletter Weg vom (optionalen) Thema zum geprüften Projekt."""
    if not thema:
        I = ideen(); print('  Ideen nach Punkten (von 60):', flush=True); [print(f'   {i["punkte"]:>3}  {i["titel"]}') for i in I]; thema = I[0]['titel'] + ' | ' + I[0]['kette']
    print(f'  Thema: {thema}', flush=True); g = geschichte(thema); seed = 1 + len(list(PROJEKTE.glob('*/projekt.json'))); print('  Geschichte steht, Bauplan wird entworfen', flush=True); d = sichtpruefung(bauplan(g, thema, seed)); pr = Projekt.neu(re.sub('^' + C['marke']['einstieg'], '', d['titel'])); pr.d = d; pr.sichern(); return pr
