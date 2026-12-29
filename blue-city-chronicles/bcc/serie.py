"""Serienregeln für THE CRAZY NEIGHBORHOOD: eigene Einstellungen, Storyprüfung und Qualitätskontrolle. Gilt nur für Projekte mit "serie": "nachbarschaft"."""
import json
import re
from .config import ASSETS

PHASEN = ['Hook', 'Ausgangslage', 'Eskalation', 'Chaos', 'Lösung', 'Twist']


def einstellen(C):
    """Serienwerte: 24 Bilder pro Sekunde wie im Trickfilm, 80 bis 110 Sekunden, leise Musik."""
    C['video'].update(fps=24, min_sekunden_bau=80, max_sekunden_bau=110, ziel_sekunden_bau=0, nachlauf_bau=1.8); C['ton'].update(musik_bau=True, musik_bau_db=-19); C['stimme'].update(min_tempo=165, max_pause=.7); C['render'].update(proben_bau=3)


def figuren():
    return json.loads((ASSETS / 'serie/figuren.json').read_text())


def pruefe_episode(d):
    """Verstöße gegen die Serienregeln als Liste, leer = in Ordnung."""
    from .blender.cartoon import MIMIK, POSEN
    from .blender.teile import FORMEN
    from .regeln import pruefe_deutsch, woerter
    F = []; S = d['szenen']; E = [e for s in S for e in s['einstellungen']]; text = ' '.join(e['text'] for e in E); n = len(woerter(text)); lib = figuren(); T = {t['id'] for t in d['teile']}; G = set(d.get('gruppen', {})) | {f'{i}_{a}' for i in d['schauspieler'] for a in ('hr', 'hl', 'hra', 'hla', 'kopf', 'brust')} | {'welt'}
    R = [s['rolle'] for s in S]
    if [r for i, r in enumerate(R) if i == 0 or R[i - 1] != r] != PHASEN:
        F.append(f'Aufbau muss {" → ".join(PHASEN)} sein')
    if not 220 <= n <= 330:
        F.append(f'{n} Wörter, für 80 bis 110 Sekunden braucht es 220 bis 330')
    hook = re.split(r'(?<=[.!?])\s+', text)[0]
    if len(woerter(hook)) > 14:
        F.append('Der erste Satz ist zu lang (höchstens 14 Wörter)')
    if len(d.get('eskalation', [])) < 3 or len({x['art'] for x in d['eskalation']}) < 3:
        F.append('Mindestens drei verschiedene Probleme mit Lösung (eskalation)')
    F += [f'{k} fehlt' for k in ('twist', 'naechste', 'beschreibung') if not d.get(k)]
    if len(d['schauspieler']) < 4:
        F.append('Mindestens vier Nachbarn einbeziehen')
    F += [f'Unbekannte Figur „{i}“, erst in assets/serie/figuren.json anlegen' for i in d['schauspieler'] if i not in lib]
    if len({s['ort'] for s in S}) < 5:
        F.append('Mindestens fünf verschiedene Schauplätze oder Zustände der Umgebung')
    F += [f'Teil {t["id"]}: unbekannte Form {t["form"]}' for t in d['teile'] if t['form'] not in FORMEN] + [f'Teil {t["id"]}: unbekannte Gruppe {t["gruppe"]}' for t in d['teile'] if t.get('gruppe', 'welt') not in G]
    N = lambda w: re.sub(r'[^\wäöüß]', '', w.lower()); ohne = 0
    for i, e in enumerate(E, 1):
        w = [N(x) for x in e['text'].split()]; spiel = 0
        for a in e['aktionen']:
            if a.get('wort') and not any(x.startswith(N(a['wort'])) for x in w):
                F.append(f'Einstellung {i}: Wort „{a["wort"]}“ kommt nicht vor')
            F += [f'Einstellung {i}: unbekanntes Teil „{x}“' for x in a.get('ids', []) if x not in T and x not in G]
            if a['aktion'] == 'spiel' and not a.get('raus'):
                spiel += 1
                if a.get('pose', 'stehen') not in POSEN or a.get('mimik', 'neutral') not in MIMIK or a['id'] not in d['schauspieler']:
                    F.append(f'Einstellung {i}: Pose, Mimik oder Figur unbekannt ({a["id"]}, {a.get("pose")}, {a.get("mimik")})')
        if not spiel and not any(a['aktion'] in ('bauen', 'bewegen', 'strahl', 'weg') for a in e['aktionen']):
            F.append(f'Einstellung {i}: nichts passiert, jede Einstellung braucht eine Handlung')
        ohne += not spiel
    if ohne > len(E) * .3:
        F.append(f'{ohne} Einstellungen ohne spielende Figur, höchstens 30 % erlaubt')
    return F + pruefe_deutsch(text + ' ' + d['titel'])


def pruefe_video(pr, datei):
    """Endkontrolle einer Episode: Story, Figuren, Animation, Ton, Technik."""
    import subprocess
    import numpy as np
    from .config import C
    from .pruefung import _norm, _probe, _video, bauwelt_pruefen
    v = C['video']; d = pr.d; z = pr.json('audio/zeitplan.json'); W, S = z['woerter'], z['shots']; sh = pr.shots(); u = pr.json('untertitel.json'); E = []; neu = lambda b, n, ok, i='': E.append(dict(punkt=f'{b}: {n}', ok=bool(ok), info=i)); f = pruefe_episode(d)
    neu('Story', 'Hook, Eskalation, Chaos, Lösung, Twist', not f, '; '.join(f[:4]) or f'{len(d["eskalation"])} Probleme mit Lösung, Twist: {d["twist"][:70]}'); h = next(w['ende'] for w in W if w['text'][-1] in '.!?'); neu('Story', 'Hook sofort verständlich', h < 4 and W[0]['start'] < .4, f'erster Satz fertig nach {h:.1f} s')
    p = bauwelt_pruefen(pr); fig = p['figuren']; wer = {n: sum(n in x for x in fig.values()) for n in d['schauspieler']}; neu('Figuren', 'Kamera frei, Figuren im Bild', not p['fehler'], '; '.join(p['fehler'][:4]) or f'{len(fig)} von {len(sh)} Einstellungen mit Figuren'); neu('Figuren', 'Gleiches Aussehen in jeder Szene', all(wer.values()), 'je ein gespeichertes Modell aus figuren.json: ' + ', '.join(f'{figuren()[n]["name"].split()[0] if n != "elli" else "Elli"} {k}x' for n, k in wer.items()))
    mi = {a.get('mimik') for e in sh for a in e['aktionen'] if a['aktion'] == 'spiel' and a.get('mimik')}; po = {a.get('pose') for e in sh for a in e['aktionen'] if a['aktion'] == 'spiel' and a.get('pose')}; neu('Figuren', 'Mimik und Gestik abwechslungsreich', len(mi) >= 8 and len(po) >= 10, f'{len(mi)} Gesichtsausdrücke, {len(po)} Posen und Bewegungen')
    K, hell, scharf, rand = _video(datei); fps = v['fps']; diff = np.abs(np.diff(K, axis=0)).mean((1, 2, 3)); L = []; gr = {round(s['start'] * fps) + q for s in S for q in (-2, -1, 0, 1)}; steh = [i for i in range(len(diff)) if diff[i] < .02]
    if len(steh) > 12:
        L.append(f'{len(steh)} stehende Bilder')
    if (hell < 8).any() or rand.any():
        L.append('schwarze Bilder oder Ränder')
    L += [f'Bildsprung bei {i / fps:.2f} s' for i in range(3, len(diff) - 3) if i not in gr and diff[i] > 14 and diff[i] > 6 * np.median(diff[max(0, i - 6):i + 7])]; neu('Animation', 'Durchgehend bewegt, keine Bildfehler', not L, '; '.join(L[:5]) or f'{len(K)} Bilder geprüft, Schärfewert {np.median(scharf):.0f}')
    l = [s['ende'] - s['start'] for s in S]; neu('Schnitt', 'Tempo', max(l) <= 6 and np.mean(l) <= 3.4, f'{len(l)} Einstellungen, im Schnitt {np.mean(l):.1f} s, längste {max(l):.1f} s'); t = len(W) / (W[-1]['ende'] - W[0]['start']) * 60; pa = max(b['start'] - a['ende'] for a, b in zip(W, W[1:])); neu('Ton', 'Stimme verständlich und lebendig', z['treffer'] >= .97 and t >= C['stimme']['min_tempo'] and pa <= C['stimme']['max_pause'], f'{z["treffer"]:.0%} der Wörter unabhängig wiedererkannt, {t:.0f} Wörter pro Minute, längste Pause {pa:.2f} s')
    ist = [_norm(w) for b in u for w in b['woerter']]; neu('Ton', 'Untertitel wortgleich', ist == [_norm(w) for w in pr.text().split() if _norm(w)], f'{len(u)} Einblendungen, höchstens {max(len(b["woerter"]) for b in u)} Wörter')
    r = subprocess.run(['ffmpeg', '-nostats', '-i', str(datei), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); pk = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1]); neu('Ton', 'Pegel', -16 <= lu <= -11 and pk <= -.5, f'{lu:.1f} LUFS, Spitze {pk:.1f} dB')
    vs, au, fm = _probe(datei); dauer = float(fm['duration']); neu('Technik', 'Hochformat, H.264, über 60 Sekunden', (vs['width'], vs['height']) == (v['breite'], v['hoehe']) and vs['codec_name'] == 'h264' and v['min_sekunden_bau'] <= dauer <= v['max_sekunden_bau'] and au is not None, f'{vs["width"]}x{vs["height"]}, {eval(vs["r_frame_rate"]):.0f} FPS, {vs["codec_name"]}, {dauer:.1f} s'); return E
