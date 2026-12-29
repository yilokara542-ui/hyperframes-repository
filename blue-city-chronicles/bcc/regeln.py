"""Markenregeln, die Skript und fertiges Video erfüllen müssen."""
import re
from .config import C

ROLLEN = ['Hook', 'Einleitung', 'Entwicklung', 'Überraschung', 'Finale']
# Englische Wörter, die in deutschen Texten nichts verloren haben (keine im Deutschen üblichen Wörter)
ENGLISCH = set('the and with from this that city cities building buildings people future world what when where which their they have has would could should about into follow like share more story skyline life street water clouds above below amazing incredible imagine happens suddenly'.split())
DEUTSCH = set('der die das und ist ein eine einen nicht mit von zu im in den dem auf für sich hier es aus bei wie wenn was wird werden über durch nur noch auch keine kein sind hat an als doch so oben unten jeden jeder diese dieser dieses zwischen'.split())
FLOSKELN = ['folge für', 'folgt für', 'folg mir', 'lass ein like', 'schreib es in die kommentare', 'was denkst du', 'abonnier', 'danke fürs zuschauen', 'bis zum nächsten']


def woerter(t):
    return re.findall(r"[A-Za-zÄÖÜäöüß0-9][\wÄÖÜäöüß\-]*", t)


def pruefe_deutsch(t):
    w = [x.lower() for x in woerter(t)]
    en = sorted({x for x in w if x in ENGLISCH}); anteil = sum(x in DEUTSCH for x in w) / max(1, len(w))
    return ([f'englische Wörter: {", ".join(en)}'] if en else []) + ([f'Text wirkt nicht deutsch ({anteil:.0%} typische Wörter)'] if len(w) > 20 and anteil < .18 else [])


def pruefe_skript(p, shots, umgebungen):
    """Liefert eine Liste von Verstößen; leer = in Ordnung."""
    F = []; S = p.get('szenen', [])
    if [s.get('rolle') for s in S] != ROLLEN:
        return [f'Es müssen genau fünf Szenen mit den Rollen {ROLLEN} sein']
    if p.get('umgebung') not in umgebungen:
        F.append(f'umgebung muss eine von {umgebungen} sein')
    E = [e for s in S for e in s['einstellungen']]; alles = ' '.join(e['text'] for e in E)
    hook = ' '.join(e['text'] for e in S[0]['einstellungen'])
    for wo, t in (('Der Hook', hook), ('Der Titel', p.get('titel', ''))):
        if not t.startswith(C['marke']['einstieg_stadt'] + ' ') or not t.strip().endswith('?'):
            F.append(f'{wo} muss wörtlich mit „{C["marke"]["einstieg_stadt"]}“ beginnen und eine Frage sein')
    if len(woerter(hook)) > 13:
        F.append('Der Hook ist zu lang für 4 Sekunden (höchstens 13 Wörter)')
    n = len(woerter(alles))
    if not 95 <= n <= 142:
        F.append(f'Das Skript hat {n} Wörter, erlaubt sind 95 bis 142 (45–65 Sekunden)')
    for e in E:
        if e['shot'] not in shots:
            F.append(f'Unbekannte Einstellung {e["shot"]}')
        if not e['text'].strip():
            F.append(f'Einstellung {e["shot"]} hat keinen Text')
        elif len(woerter(e['text'])) > 17:
            F.append(f'Einstellung {e["shot"]} ist zu lang ({len(woerter(e["text"]))} Wörter, höchstens 17)')
    if len({e['shot'] for e in E}) < 9:
        F.append('Zu wenig Abwechslung: mindestens 9 verschiedene Einstellungen')
    if any(a['shot'] == b['shot'] for a, b in zip(E, E[1:])):
        F.append('Zweimal dieselbe Einstellung hintereinander')
    if S[4]['einstellungen'][-1]['shot'] != 'finale':
        F.append('Die letzte Einstellung muss "finale" sein')
    for f in FLOSKELN:
        if f in alles.lower():
            F.append(f'Standardfloskel „{f}“')
    return F + pruefe_deutsch(alles + ' ' + p.get('titel', ''))


# ---------------------------------------------------------------- Bau-Format: „Dein Hund will …"
ROLLEN_BAU = ['Wunsch', 'Bau', 'Problem', 'Lösung', 'Ausbau', 'Finale']
SICHTBAR = {'bauen', 'form', 'weg', 'bewegen', 'fahrt', 'wackeln', 'welle', 'sturm', 'spritzer', 'strahl', 'blitz', 'licht', 'erde', 'tropfen'}
AKTIONEN = {'bauen': ('ids',), 'weg': ('ids',), 'bewegen': ('ids',), 'wackeln': ('ids',), 'form': ('ids', 'form'), 'licht': ('stimmung',), 'sturm': (), 'blitz': (), 'welle': (), 'hund': ('pose',), 'person': ('id', 'pose'), 'dampf': ('pos',), 'staub': ('pos',),
            'spritzer': ('pos',), 'strahl': ('pos', 'richtung'), 'fluss': ('punkte',), 'fahrt': ('ids', 'strecke'), 'schnee': (), 'erde': ('id', 'wert'), 'tropfen': ('pos',), 'ton': ('art',)}
FACHWOERTER = ('fräs', 'ausleger', 'wärmepumpe', 'auftrieb', 'verankerung', 'rückschlag', 'kompressor', 'hydraul', 'statik', 'generator', 'turbine')
# Erzählerische Füllsätze und Füllwörter: Das Voiceover informiert, es erzählt keine Kindergeschichte
FUELL = ['damit er spaß', 'spaß hat', 'spaß haben', 'der spaß', 'richtig cool', 'wunderschön', 'zum glück', 'jetzt kommt das beste', 'stell dir', 'plötzlich', 'unglaublich', 'freut sich', 'noch schöner', 'schon richtig', 'ein kleines problem', 'tolle ', 'blöd nur', 'dummerweise', 'leider', 'jetzt fehlt nur', 'und dein hund?', 'nämlich', 'eigentlich', 'natürlich', 'irgendwie', 'einfach', 'sozusagen', 'tatsächlich', 'endlich', 'sofort', 'gleich noch', 'es war einmal', 'entscheidest du dich', 'musst du feststellen', 'beginnst du damit']
NATUR = {'blume', 'blumenwiese', 'bluetenbaum', 'massiv', 'baum', 'tanne', 'palme', 'busch', 'fels', 'wolke', 'koralle', 'kiste', 'zylinder', 'stockwerke', 'urwaldbaum', 'flusswasser'}
_n = lambda w: re.sub(r'[^\wäöüß]', '', w.lower())


# Standardprobleme und Standardlösungen dürfen vorkommen, aber höchstens einmal je Video
STANDARDPROBLEM = ('regnet', 'regen ', 'sturm', 'gewitter', 'der wind', 'zu schwer', 'zu weich', 'nicht stabil', 'wackelt', 'fällt um', 'kippt', 'stürzt ein', 'bricht zusammen', 'sinkt ein')
STANDARDLOESUNG = ('verstärk', 'querstreb', 'stahlseil', 'zusätzliche stütz', 'dickere stütz', 'schräge stütz')


def _aehnlich(a, b):
    A, B = ({w.lower()[:6] for w in woerter(x) if len(w) > 4} for x in (a, b)); return len(A & B) / max(1, min(len(A), len(B)))


def pruefe_probleme(p, frueher=None):
    """Kreativität der Probleme: mindestens 8 Ideen entwickelt, 3 bis 5 gewählt, verschieden, projektspezifisch, sichtbar."""
    F = []; I = p.get('problemideen', []); W = [i for i in I if i.get('gewaehlt')]; S = p.get('szenen', []); T = lambda s: ' '.join(e['text'] for e in s['einstellungen']).lower() + ' ' if 'einstellungen' in s else s.get('text', '').lower() + ' '
    if len(I) < 8 or any(not i.get('problem') or not i.get('loesung') for i in I):
        F.append(f'Vor dem Skript mindestens 8 Probleme mit je einer Lösung entwickeln (problemideen), vorhanden: {len(I)}')
    if not 3 <= len(W) <= 5 or len(W) != sum(s.get('rolle') == 'Problem' for s in S):
        F.append('Genau die 3 bis 5 besten problemideen wählen (gewaehlt), je eine Szene „Problem“')
    if len({i.get('art') for i in W}) < len(W):
        F.append('Die gewählten Probleme sind zu ähnlich: jede Art (z. B. tier, hund, pflanze, wasser, technik, nachbar) nur einmal')
    for rolle, L, name in (('Problem', STANDARDPROBLEM, 'Standardproblem (Regen, Wind, Gewicht, wackelt)'), ('Lösung', STANDARDLOESUNG, 'Standardlösung (Verstärkung, Streben, Seile)')):
        n = sum(any(w in T(s) for w in L) for s in S if s.get('rolle') == rolle)
        if n > 1:
            F.append(f'{n}-mal {name}, höchstens einmal erlaubt. Überraschender und passend zu dieser Bauidee denken')
    if frueher is None:
        import json
        from .config import PROJEKTE
        frueher = [i['problem'] for q in PROJEKTE.glob('*/projekt.json') for d in [json.loads(q.read_text())] if d.get('titel') != p.get('titel') for i in d.get('problemideen', []) if i.get('gewaehlt')]
    F += [f'Problem „{i["problem"]}“ gab es so ähnlich schon in einem früheren Video' for i in W if any(_aehnlich(i['problem'], x) > .6 for x in frueher)]
    return F


def raeume_auf(p):
    """Entfernt Teile, die nie gebaut werden, und alle Verweise auf unbekannte Teile."""
    G = set(p.get('gruppen', {})); E = [e for s in p.get('szenen', []) for e in s['einstellungen']]; geb = {x for e in E for a in e.get('aktionen', []) if a.get('aktion') == 'bauen' for x in a.get('ids', [])}; p['teile'] = [t for t in p.get('teile', []) if t.get('von_anfang') or t['id'] in geb]; da = {t['id'] for t in p['teile']} | G
    for e in E:
        for a in e.get('aktionen', []):
            if 'ids' in a:
                a['ids'] = [x for x in a['ids'] if x in da]
        e['aktionen'] = [a for a in e.get('aktionen', []) if a.get('ids', [1])]
    return p


def pruefe_umgebung(p):
    """Umgebungsplanung: jedes Thema hat eigene, glaubwürdige Schauplätze, jede Szene spielt an einem davon."""
    U = p.get('umgebungsplan') or {}; O = U.get('orte', {}); F = []; S = p.get('szenen', [])
    if not U.get('warum') or not O:
        return ['umgebungsplan fehlt: {"warum": "warum dieser Ort zum Thema passt", "orte": {"Name": ["Detail", ...]}, "szenen": {"1": "Name", ...}}']
    F += [f'Schauplatz „{k}“ braucht mindestens 4 passende Details' for k, v in O.items() if len(v) < 4]
    F += [f'Szene {s["nr"]} hat keinen Schauplatz aus dem umgebungsplan' for s in S if any(o not in O for o in (U.get('szenen', {}).get(str(s['nr'])) or '?').split(' + '))]
    if p.get('umgebung') in ('wiese', 'garten') and sum(t['form'] in ('bodenflaeche', 'wohnhaus', 'haus', 'scheune') for t in p.get('teile', [])) < 4:
        F.append('Leere grüne Wiese als Hintergrund: Straßen, Häuser oder andere Orte bauen, die zum Thema gehören')
    from .config import PROJEKTE                          # nicht dieselbe Welt wie in einem früheren Video
    import json
    for f in PROJEKTE.glob('*/projekt.json'):
        q = json.loads(f.read_text())
        if q.get('titel') != p.get('titel') and q.get('umgebungsplan') and set(q['umgebungsplan'].get('orte', {})) == set(O):
            F.append(f'Dieselben Schauplätze wie in {f.parent.name}: eine eigene Welt für dieses Thema entwickeln')
    return F


def pruefe_bau(p, formen, umgebungen, stimmungen, materialien):
    """Prüft Geschichte und Bauplan des Bau-Formats. Liefert eine Liste von Verstößen."""
    F = []; S = p.get('szenen', []); E = [e for s in S for e in s['einstellungen']]; ein = p.get('einstieg') or C['marke']['einstieg']      # eigener Einstieg nur, wenn der Nutzer den Themensatz wörtlich vorgibt
    if not E:
        return ['Es fehlen Szenen']
    alles = ' '.join(e['text'].strip() for e in E if e['text'].strip()); satz = re.split(r'(?<=[.!?])\s+', alles); n = len(woerter(alles)); R = [s.get('rolle') for s in S]
    if not alles.startswith(ein + ' '):
        F.append(f'Der erste Satz muss wörtlich mit „{ein} …“ beginnen')
    if not p.get('titel', '').startswith(ein + ' '):
        F.append(f'Der Titel muss mit „{ein} …“ beginnen')
    if len(woerter(satz[0])) > 13:
        F.append('Der Wunsch-Satz ist zu lang (höchstens 13 Wörter)')
    s2 = satz[1] if len(satz) > 1 else ''
    if not re.match(r'Also \w+st du ', s2) or re.match(r'Also \w+ du (ihm |dir )?(ihn|sie|es|das|einen|eine|eins|eines)[.!]', s2) or len(woerter(s2)) < 6:
        F.append('Der zweite Satz beginnt mit „Also“ und nennt sofort die erste sichtbare Handlung („Also gräbst du einen tiefen Schacht in den Rasen …“). Verboten ist der leere Satz „Also baust du ihm einen.“')
    if not re.match(r'Fertig (ist|sind) (sein|seine|dein|deine) ', satz[-1]):
        F.append('Der letzte Satz muss lauten: „Fertig ist sein/seine [Wunsch].“')
    if set(R) - set(ROLLEN_BAU) or R[0] != 'Wunsch' or R[-1] != 'Finale':
        F.append(f'Rollen nur aus {ROLLEN_BAU}, erste „Wunsch“, letzte „Finale“')
    if not 3 <= R.count('Problem') <= 5 or any(r == 'Problem' and (i + 1 >= len(R) or R[i + 1] != 'Lösung') for i, r in enumerate(R)):
        F.append('Drei bis fünf Szenen „Problem“, auf jede folgt unmittelbar eine Szene „Lösung“')
    F += pruefe_probleme(p)
    if not 225 <= n <= 265:                              # 70 bis 80 Sekunden bei rund 215 Wörtern pro Minute
        F.append(f'Das Skript hat {n} Wörter, erlaubt sind 225 bis 265')
    f_ = [x.strip() for x in FUELL if re.search(r'(?<!\w)' + re.escape(x), alles.lower())]
    if f_:
        F.append('Erzählerische Füllwörter streichen und direkt informieren: ' + ', '.join(f_))
    schwer = sorted({w for w in woerter(alles) if len(w) > 16} | {w for w in woerter(alles) if w.lower().startswith(FACHWOERTER)})
    if schwer:
        F.append('Zu schwierige Wörter, bitte einfacher sagen: ' + ', '.join(schwer))
    if not 26 <= len(E) <= 46:
        F.append(f'{len(E)} Einstellungen, erlaubt sind 26 bis 46')
    T = {t['id']: t for t in p.get('teile', [])}; G = p.get('gruppen', {}); P = {x['id'] for x in p.get('personen', [])}; gebaut = set()
    if len(T) != len(p.get('teile', [])):
        F.append('Teile-ids sind nicht eindeutig')
    for t in T.values():
        if t['form'] not in formen:
            F.append(f'Teil {t["id"]}: unbekannte Form „{t["form"]}“')
        if t.get('material') and t['material'] not in materialien:
            F.append(f'Teil {t["id"]}: unbekanntes Material „{t["material"]}“')
        if t.get('gruppe', 'welt') not in {'welt', *G}:
            F.append(f'Teil {t["id"]}: unbekannte Gruppe')
        if t.get('von_anfang') and (t['form'] not in NATUR and not t.get('bestand') or t['id'] in p.get('hauptobjekt', [])):
            F.append(f'Teil {t["id"]} ist von Anfang an da. Erlaubt ist das nur für Naturgrundstück und Umgebung, nie für Gebautes. Was schon vor dem Bau da war (z. B. dein Gartenhaus), bekommt "bestand": true')
    if p.get('umgebung') not in umgebungen:
        F.append(f'umgebung muss eine von {list(umgebungen)} sein')
    F += pruefe_umgebung(p)
    for i, e in enumerate(E):
        w = [_n(x) for x in e['text'].split()]; wo = f'Einstellung {i + 1}'
        if not 1 <= len(w) <= 13:
            F.append(f'{wo}: {len(w)} Wörter, erlaubt sind 1 bis 13')
        if not isinstance(e.get('kamera'), dict) or not {'abstand', 'an'} & set(e['kamera']):
            F.append(f'{wo}: Kamera fehlt')
        for a in e.get('aktionen', []):
            k = a.get('aktion')
            if k not in AKTIONEN:
                F.append(f'{wo}: unbekannte Aktion „{k}“'); continue
            F += [f'{wo}: Aktion {k} braucht „{x}“' for x in AKTIONEN[k] if x not in a]
            if a.get('wort') and not any(x.startswith(_n(a['wort'])) for x in w):
                F.append(f'{wo}: Wort „{a["wort"]}“ steht nicht im Text dieser Einstellung')
            F += [f'{wo}: unbekanntes Teil „{x}“' for x in a.get('ids', []) if x not in T and x not in G]
            if a.get('gruppe', 'welt') not in {'welt', *G}:
                F.append(f'{wo}: unbekannte Gruppe „{a["gruppe"]}“')
            if k == 'person' and a.get('id') not in P:
                F.append(f'{wo}: unbekannte Person „{a.get("id")}“')
            if k == 'licht' and a.get('stimmung') not in stimmungen:
                F.append(f'{wo}: unbekannte Lichtstimmung')
            if k == 'licht' and (p.get('umgebung') == 'unterwasser') != str(a.get('stimmung')).startswith('tiefe'):
                F.append(f'{wo}: Unter Wasser gibt es nur die Lichtstimmungen tiefe und tiefe_nacht, sonst nie')
            if k in ('hund', 'person') and a.get('pose') != 'weg' and 'pos' not in a and 'weg' not in a:
                F.append(f'{wo}: {k} braucht pos oder weg')
            if k == 'bauen':
                gebaut |= set(a.get('ids', []))
    F += [f'Teil {t} wird nie gebaut' for t in T if t not in gebaut and not T[t].get('von_anfang')]
    F += [f'hauptobjekt: „{h}“ unbekannt' for h in p.get('hauptobjekt', []) if h not in T] or ([] if p.get('hauptobjekt') else ['hauptobjekt fehlt'])
    for i, s in enumerate(S):
        A = [a.get('aktion') for e in s['einstellungen'] for a in e.get('aktionen', [])]
        if s['rolle'] in ('Bau', 'Lösung', 'Ausbau') and 'bauen' not in A:
            F.append(f'Szene {i + 1} ({s["rolle"]}): Es wird nichts sichtbar gebaut')
        if s['rolle'] == 'Problem' and len([a for a in A if a in SICHTBAR - {'licht'}]) < 2:
            F.append(f'Szene {i + 1} (Problem): Das Problem ist ohne Ton nicht zu verstehen, mindestens zwei sichtbare Ereignisse zeigen')
    for wo, s in (('ersten', S[0]), ('letzten', S[-1])):
        if not any(a.get('aktion') == 'hund' and a.get('pose') != 'weg' for e in s['einstellungen'] for a in e.get('aktionen', [])):
            F.append(f'Der Hund fehlt in der {wo} Szene')
    H = set(p.get('hauptobjekt', [])); schritte = {i for i, e in enumerate(E) for a in e.get('aktionen', []) if a.get('aktion') == 'bauen' and H & set(a.get('ids', []))}
    if len(schritte) < 7:
        F.append(f'Das Bauwerk entsteht in nur {len(schritte)} Einstellungen, mindestens 7 einzelne Bauphasen zeigen')
    weg = sorted({x for e in E for a in e.get('aktionen', []) if a.get('aktion') == 'weg' for x in a.get('ids', [])} & H)
    if weg:
        F.append('Fertige Bauteile bleiben stehen, nicht wieder entfernen oder austauschen: ' + ', '.join(weg))
    if any((e.get('kamera') or {}).get('abstand', 0) > 45 for e in S[0]['einstellungen']):
        F.append('Einstieg ohne Landschaftstotale: Kamera in der ersten Szene höchstens 45 m entfernt')
    if len(S[-1]['einstellungen']) < 2:
        F.append('Das Finale braucht mindestens zwei Perspektiven')
    k = [e.get('kamera') or {} for e in E]
    F += [f'Einstellung {i + 2}: fast dieselbe Kamera wie davor' for i, (a, b) in enumerate(zip(k, k[1:])) if 'an' not in a and 'an' not in b and abs(a.get('winkel', 0) - b.get('winkel', 0)) < 6 and abs(a.get('hoehe', 20) - b.get('hoehe', 20)) < 5 and abs(a.get('abstand', 30) / max(1, b.get('abstand', 30)) - 1) < .15 and a.get('ziel') == b.get('ziel')]
    F += [f'Standardfloskel „{f}“' for f in FLOSKELN + ['herzlichen glückwunsch', 'nur spaß', 'verzinkt'] if f in alles.lower()]
    return F + pruefe_deutsch(alles + ' ' + p.get('titel', ''))
