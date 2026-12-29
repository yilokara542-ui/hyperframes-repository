"""Storyboard und Bildprompts. Beschreibungen aller Einstellungen, die das 3D-System beherrscht."""
KATALOG = {
    'enthuellung': ('Kamera gleitet dicht über den Boden bzw. die Wolken und steigt auf, die Stadt enthüllt sich', 'alle'),
    'wolkenflug': ('tiefer Flug auf die Türme zu', 'alle'),
    'vogel': ('steiler Blick von oben auf Promenade, Türme und Brücken', 'alle'),
    'luftkreis': ('großer langsamer Kreisflug um die ganze Stadt', 'alle'),
    'turm_orbit': ('langsame Drehung um einen einzelnen Turm mit Brücke', 'alle'),
    'schwingen': ('ein frei stehender Turm schwankt sichtbar im Wind', 'alle'),
    'bruecke_waechst': ('Brückensegmente schieben sich zwischen zwei Türmen zusammen', 'alle'),
    'bruecke': ('Flug an einer Brücke entlang, auf der blaue Menschen gehen', 'im Freien'),
    'strasse': ('Straßenhöhe: Kamera folgt blauen Menschen über die Promenade', 'alle'),
    'nahaufnahme': ('blaue Menschen gehen frontal auf die Kamera zu', 'alle'),
    'park': ('Platz mit Bäumen, Brunnen und vielen blauen Menschen', 'alle'),
    'bahn': ('Kamera fliegt neben einer Schwebebahn mit blauen Fahrgästen', 'alle'),
    'tiefblick': ('senkrechter Blick an einer Brücke vorbei in die Tiefe', 'alle'),
    'wasser': ('Wasserbecken mit Kaskade, Menschen am Rand', 'alle'),
    'kind': ('Kind und Mutter stehen am Geländer und blicken auf die Stadt', 'im Freien'),
    'finale': ('große Gesamtansicht, Kamera zieht sich langsam zurück', 'alle'),
    'netze_fern': ('riesige Nebelnetze zwischen zwei Türmen', 'wolken'),
    'netze': ('Nahaufnahme am Nebelnetz entlang', 'wolken'),
    'tropfen': ('Makro: Wassertropfen wachsen an den Netzfäden', 'wolken'),
}
IM_FREIEN = ('wolken', 'megastadt', 'meer', 'untergrund')
WELT = {'wolken': 'über einem Wolkenmeer', 'megastadt': 'inmitten einer endlosen dichten Megastadt', 'meer': 'auf Pfeilern über dem offenen Meer', 'unterwasser': 'auf dem Meeresgrund unter Wasser',
        'mars': 'in der roten Marswüste', 'untergrund': 'in einer gigantischen unterirdischen Höhle'}
LICHT = {'morgen': 'warmes Morgenlicht', 'mittag': 'klares Tageslicht', 'abend': 'goldener Sonnenuntergang mit beleuchteten Fenstern', 'nacht': 'Nacht mit tausenden erleuchteten Fenstern'}


def d_bau(pr):
    return pr.d.get('format') == 'bau'


def passt(shot, umgebung):
    wo = KATALOG[shot][1]
    return wo == 'alle' or wo == umgebung or (wo == 'im Freien' and umgebung in IM_FREIEN)


def prompt(p, e):
    """Bildprompt für externe KI-Videodienste (Alternative zum eigenen 3D-Render)."""
    return (f'Vertikales Video 9:16, fotorealistische Architekturvisualisierung, Dokumentarfilm-Look. Futuristische Stadt {WELT[p["umgebung"]]}. '
            f'{KATALOG[e["shot"]][0]}. {LICHT[e["zeit"]]}, realistische Schatten, langsame flüssige Kamerafahrt. '
            'Alle Menschen sind hochwertige 3D-Figuren mit komplett blauem Körper in verschiedenen Blautönen und menschlichen Proportionen. '
            'Keine schwarzen Silhouetten, keine Schrift, keine Logos, kein Cartoon.')


def schreibe_bau(pr, zeiten=None):
    d = pr.d; E = pr.shots(); z = [f'# {d["titel"]}', '', f'**Idee:** {d.get("idee", "")}', '', f'**Umgebung:** {d.get("umgebungsplan", {}).get("warum", d["umgebung"])}', '', *[f'- {k}: {", ".join(v)}' for k, v in d.get('umgebungsplan', {}).get('orte', {}).items()], '', f'**Beschreibung für TikTok:** {d.get("beschreibung", "")}', '', '**Fakten und Annahmen:**', *[f'- {f}' for f in d.get('fakten', [])], '']; P = []; letzte = None
    for i, e in enumerate(E):
        if e['szene'] != letzte:
            letzte = e['szene']; z += ['', f'## {letzte}. {e["rolle"]}', '', *([f'Ort: {d["umgebungsplan"]["szenen"].get(str(letzte))}', ''] if d.get('umgebungsplan') else []), '| Nr. | Zeit | Bild | Text |', '|---|---|---|---|']
        z.append(f'| {i + 1} | ' + (f'{zeiten[i]["start"]:.1f}–{zeiten[i]["ende"]:.1f} s' if zeiten else '–') + f' | {e.get("bild", "")} | {e["text"]} |'); P.append(dict(nr=i + 1, prompt=f'Vertikales Video 9:16, klare moderne 3D-Architekturanimation, weiches Tageslicht, natürliche, ruhige Farben, matte Materialien. {e.get("bild", "")}. Wiederkehrender Hund: weiß mit karamellbraunen Ohren und rotem Halsband. Menschen sind komplett blau. Keine Schrift, keine Logos.'))
    (pr.ordner / 'storyboard.md').write_text('\n'.join(z) + '\n'); pr.json('prompts.json', P)


def schreibe(pr, zeiten=None):
    if d_bau(pr):
        return schreibe_bau(pr, zeiten)
    d = pr.d; z = [f'# {d["titel"]}', '', f'**Idee:** {d.get("idee", "")}', '', f'**Welt:** {WELT[d["umgebung"]]}', '']
    if d.get('beschreibung'):
        z += [f'**Beschreibung für TikTok:** {d["beschreibung"]}', '']
    if d.get('fakten'):
        z += ['**Fakten und Annahmen:**', *[f'- {f}' for f in d['fakten']], '']
    letzte = None; P = []
    for i, e in enumerate(pr.shots()):
        if e['szene'] != letzte:
            letzte = e['szene']; z += [f'## Szene {letzte}: {e["rolle"]}', '', '| Nr. | Zeit | Einstellung | Text |', '|---|---|---|---|']
        t = f'{zeiten[i]["start"]:.1f}–{zeiten[i]["ende"]:.1f} s' if zeiten else '–'
        z.append(f'| {i + 1} | {t} | **{e["shot"]}**: {KATALOG[e["shot"]][0]} | {e["text"]} |')
        P.append(dict(nr=i + 1, shot=e['shot'], prompt=prompt(d, e)))
        if i + 1 == len(pr.shots()) or pr.shots()[i + 1]['szene'] != letzte:
            z.append('')
    (pr.ordner / 'storyboard.md').write_text('\n'.join(z)); pr.json('prompts.json', P)
