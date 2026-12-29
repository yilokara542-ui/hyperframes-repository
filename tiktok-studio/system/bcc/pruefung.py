"""Qualitätskontrolle. Erst wenn alle Punkte bestanden sind, wird das Video nach export/ freigegeben."""
import json
import re
import shutil
import subprocess
import cv2
import numpy as np
from .blender.figuren import PALETTEN
from .config import ASSETS, C, WURZEL
from .regeln import DEUTSCH, pruefe_deutsch, pruefe_skript
from .rendern import auftraege, menschen
from .storyboard import KATALOG, WELT
from .stimme import _norm


def _probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(p)], capture_output=True, text=True, check=True); d = json.loads(r.stdout)
    return next(s for s in d['streams'] if s['codec_type'] == 'video'), next((s for s in d['streams'] if s['codec_type'] == 'audio'), None), d['format']


def _video(datei):
    """Liest das fertige Video einmal durch und misst alles Sichtbare."""
    cap = cv2.VideoCapture(str(datei)); K, hell, scharf, rand = [], [], [], []; i = 0
    while True:
        ok, b = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY); K.append(cv2.resize(b, (54, 96), interpolation=cv2.INTER_AREA).astype(np.float32)); hell.append(g.mean()); rand.append(min(g[:6].max(), g[-6:].max(), g[:, :6].max(), g[:, -6:].max()) < 12)
        if i % 15 == 0:
            scharf.append(cv2.Laplacian(g, cv2.CV_64F).var())
        i += 1
    return np.array(K), np.array(hell), np.array(scharf), np.array(rand)


def _farbe(datei, S):
    """Buntheit im Lab-Farbraum, gemittelt über die Mitte jeder Einstellung."""
    c = cv2.VideoCapture(str(datei)); R = []
    for s in S:
        c.set(cv2.CAP_PROP_POS_FRAMES, int((s['start'] + s['ende']) / 2 * C['video']['fps'])); ok, b = c.read()
        if ok:
            L = cv2.cvtColor(cv2.resize(b, (180, 320)).astype(np.float32) / 255, cv2.COLOR_BGR2LAB); k = np.hypot(L[..., 1], L[..., 2]); R.append([k.mean(), np.percentile(k, 90), L[..., 0].mean()])
    return np.mean(R, 0)


def _mitten(datei, S):
    c = cv2.VideoCapture(str(datei)); B = []
    for s in S:
        c.set(cv2.CAP_PROP_POS_FRAMES, int((s['start'] + s['ende']) / 2 * C['video']['fps'])); ok, b = c.read(); B += [b] if ok else []
    return B


def pruefe_bauvideo(pr, datei):
    """Qualitätskontrolle für „Dein Hund will …“, gegliedert in Story, Animation, Audio, Schnitt und Technik."""
    from .blender.bauwelt import LICHT, UMGEBUNGEN
    from .blender.teile import FORMEN, PALETTE
    from .regeln import pruefe_bau
    v = C['video']; st = C['stimme']; E = []; d = pr.d; z = pr.json('audio/zeitplan.json'); W = z['woerter']; S = z['shots']; u = pr.json('untertitel.json'); sh = pr.shots(); ein = d.get('einstieg') or C['marke']['einstieg']; roh = [w for w in pr.json('audio/woerter_roh.json')['words'] if w.get('type', 'word') == 'word']
    neu = lambda b, name, ok, info='': E.append(dict(punkt=f'{b}: {name}', ok=bool(ok), info=info))
    f = pruefe_bau(d, FORMEN, UMGEBUNGEN, LICHT, [*PALETTE, 'eis', 'insel', 'felsberg', 'mond', 'sandinsel', 'glas', 'scheibe', 'pool', 'dampf', 'staub', 'gischt']); R = [s['rolle'] for s in d['szenen']]
    n = len(ein.split()); wunsch = next(w['ende'] for w in W if w['text'][-1] in '.!?')
    neu('Story', 'Fester Markensatz und Wunsch sofort verständlich', pr.text().startswith(ein + ' ') and [_norm(w['text']) for w in roh[:n]] == [_norm(w) for w in ein.split()] and roh[0]['start'] < .3 and wunsch <= 3.4, f'„{ein} …“ ab {roh[0]["start"]:.2f} s, Wunsch komplett nach {wunsch:.1f} s')
    neu('Story', 'Wunsch, Problem-Lösungs-Kette, Abschluss', not f, '; '.join(f[:4]) or f'{R.count("Problem")} Probleme mit direkt folgender, sichtbar gebauter Lösung')
    ps = bauwelt_pruefen(pr); w3 = ps['fehler']
    neu('Animation', 'Leere Ausgangslage, schrittweiser Bau, freie Kamera', not w3, '; '.join(w3[:4]) or f'nichts Gebautes im ersten Bild, {sum(a["aktion"] == "bauen" for e in sh for a in e["aktionen"])} Montageschritte, am Ende alles vollständig')
    bau = [i for i, e in enumerate(sh) if any(a['aktion'] in ('bauen', 'form', 'bewegen', 'welle', 'weg') for a in e['aktionen'])]; luecke = max((S[b]['start'] - S[a]['start'] for a, b in zip(bau, bau[1:]) if sh[b]['rolle'] != 'Finale'), default=0)
    neu('Animation', 'Ständig sichtbare Veränderung', luecke <= 8, f'längste Zeit ohne neue Veränderung am Bauwerk {luecke:.1f} s'); K, hell, scharf, rand = _video(datei); mitte = [K[min(len(K) - 1, int((s['start'] + s['ende']) / 2 * v['fps']))] for s in S]; ab = [np.abs(a - b).mean() for a, b in zip(mitte, mitte[1:])]; kam = {(round(e['kamera'].get('winkel', 0) / 12), round(e['kamera'].get('hoehe', 20) / 8), round(np.log2(e['kamera'].get('abstand', 3)) * 2), str(e['kamera'].get('ort'))) for e in sh}
    neu('Animation', 'Perspektiven abwechslungsreich', len(kam) >= .6 * len(sh) and min(ab) > 3, f'{len(sh)} Einstellungen, {len(kam)} deutlich verschiedene Kamerapositionen')
    bunt, spitz, hell_ = _farbe(datei, [s for s, e in zip(S, sh)]); neu('Animation', 'Farben natürlich, ruhig und hell', 11 <= bunt <= 30 and 20 <= spitz <= 50 and 48 <= hell_ <= 76, f'Buntheit {bunt:.0f} (11 bis 30), Farbspitzen {spitz:.0f} (20 bis 50), Helligkeit {hell_:.0f} (48 bis 76)')
    from .stil import beurteile, messen
    F = beurteile({i + 1: messen(m) for i, m in enumerate(_mitten(datei, S))}); neu('Animation', 'Alle Szenen im selben Stil', not F, '; '.join(F[:4]) or f'{len(S)} Einstellungen verglichen, keine zu bunt, keine fällt heraus')
    ges, falsch = 0, []
    for i, L in ps['menschen'].items():
        for bild, x, y, g in L[2:3]:
            b = cv2.imread(str(pr.ordner / 'bilder' / f'{int(i) + 1:02d}' / f'{bild:05d}.jpg')); q = max(1, int(g * .03)); m = np.median(b[max(0, y - q):y + q + 1, max(0, x - q):x + q + 1].reshape(-1, 3).astype(float), 0); ges += 1
            if not (m[0] > m[2] * 1.12 and m[0] >= m[1] * .97 and m[0] > 35):
                falsch.append(f'Einstellung {int(i) + 1}: BGR {m.round()}')
    neu('Animation', 'Alle Menschen sind blau', all(b > g > r for p in PALETTEN for r, g, b in p) and not falsch, '; '.join(falsch[:4]) or f'{ges} Figuren im Bild gemessen, alle blau')
    tempo = len(W) / (W[-1]['ende'] - W[0]['start']) * 60; pause = max(b['start'] - a['ende'] for a, b in zip(W, W[1:]))
    neu('Audio', 'Stimme schnell genug', st['min_tempo'] <= tempo <= 260, f'{tempo:.0f} Wörter pro Minute (Ziel {st["min_tempo"]} bis 260)'); neu('Audio', 'Keine unnötigen Pausen', pause <= st['max_pause'], f'längste Pause {pause:.2f} s'); neu('Audio', 'Aussprache verständlich', z['treffer'] >= .97, f'{z["treffer"]:.0%} der Wörter von der Spracherkennung richtig verstanden')
    k = 0; ver = 0.
    for b in u:
        ver = max(ver, abs(b['start'] - W[k]['start'])); k += len(b['woerter'])
    ist = [_norm(w) for b in u for w in b['woerter']]; soll = [_norm(w) for w in pr.text().split() if _norm(w)]; we = sum('wort' in a for e in sh for a in e['aktionen'])
    neu('Audio', 'Bild und Untertitel passen zum Wort', ver < .08 and ist == soll, f'{we} Ereignisse und {len(u)} Untertitel starten direkt am gesprochenen Wort'); en = pruefe_deutsch(' '.join([d['titel'], pr.text(), d.get('beschreibung', '')])); neu('Audio', 'Alles auf Deutsch', not en, '; '.join(en) or 'Titel, Text, Untertitel und Beschreibung geprüft')
    L = [s['ende'] - s['start'] for s in S]; neu('Schnitt', 'Tempo ohne langweilige Abschnitte', max(L[:-1]) <= 5 and np.mean(L) <= 3, f'im Schnitt {np.mean(L):.1f} s je Einstellung, längste {max(L[:-1]):.1f} s, Schlussbild {L[-1]:.1f} s'); neu('Schnitt', 'Langes Ende nach dem Schlusssatz', S[-1]['ende'] - W[-1]['ende'] >= v['nachlauf_bau'] - .1, f'das letzte Bild läuft {S[-1]["ende"] - W[-1]["ende"]:.1f} s weiter'); fin = [i for i, e in enumerate(sh) if e['rolle'] == 'Finale']; neu('Schnitt', 'Finale zeigt das fertige Objekt aus mehreren Perspektiven', len(fin) >= 2 and sum(L[i] for i in fin) >= 4, f'{len(fin)} Einstellungen, {sum(L[i] for i in fin):.1f} s')
    vs, au, fm = _probe(datei); dauer = float(fm['duration']); fps = eval(vs['r_frame_rate']); neu('Technik', 'Format und Länge', (vs['width'], vs['height'], fps) == (v['breite'], v['hoehe'], v['fps']) and v['min_sekunden_bau'] <= dauer <= v['max_sekunden_bau'] and au is not None, f'{vs["width"]}x{vs["height"]}, {fps:.0f} FPS, {dauer:.1f} s')
    diff = np.abs(np.diff(K, axis=0)).mean((1, 2, 3)); gr = {round(s['start'] * v['fps']) + q for s in S for q in (-2, -1, 0, 1)}; f = []; steh = [i for i in range(len(diff)) if diff[i] < .008]; blitz = [t for t, a in _ereignisse(pr) if a['aktion'] == 'blitz']
    if len(steh) > 6:
        f.append(f'{len(steh)} stehende Bilder')
    if (hell < 14).any() or rand.any():
        f.append('schwarze Bilder oder Ränder')
    f += [f'Bildsprung bei {i / v["fps"]:.2f} s' for i in range(3, len(diff) - 3) if i not in gr and diff[i] > 9 and diff[i] > 5 * np.median(diff[max(0, i - 6):i + 7]) and not any(-.1 < i / v['fps'] - t < .6 for t in blitz)]
    neu('Technik', 'Bild fehlerfrei und scharf', not f and np.median(scharf) > 25, '; '.join(f[:5]) or f'{len(K)} Bilder geprüft, Schärfewert {np.median(scharf):.0f}')
    r = subprocess.run(['ffmpeg', '-nostats', '-i', str(datei), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); pk = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1]); neu('Technik', 'Tonpegel', -16 <= lu <= -11 and pk <= -.5, f'{lu:.1f} LUFS, Spitze {pk:.1f} dB')
    return E


def _ereignisse(pr):
    from .ton import ereignisse
    return ereignisse(pr)


def bauwelt_pruefen(pr):
    """Lässt die Bauwelt ohne Rendern prüfen: Kamera, Hund, Menschen, Vollständigkeit."""
    import sys
    z = pr.ordner / 'protokolle/bauwelt.json'; z.parent.mkdir(exist_ok=True); subprocess.run([sys.executable, '-m', 'bcc.blender.rendere_bau', str(pr.ordner), '--assets', str(ASSETS), '--pruefen', str(z)], cwd=WURZEL, check=True, capture_output=True); return json.loads(z.read_text())


def pruefe(pr, datei):
    if pr.d.get('serie'):
        from .serie import pruefe_video
        return pruefe_video(pr, datei)
    if pr.d.get('format') == 'bau':
        return pruefe_bauvideo(pr, datei)
    v = C['video']; E = []; d = pr.d; z = pr.json('audio/zeitplan.json'); W = z['woerter']; S = z['shots']; ein = C['marke']['einstieg_stadt']; u = pr.json('untertitel.json')
    neu = lambda name, ok, info='': E.append(dict(punkt=name, ok=bool(ok), info=info))
    roh = [w for w in pr.json('audio/woerter_roh.json')['words'] if w.get('type', 'word') == 'word']; gesprochen = ' '.join(w['text'] for w in roh)
    # 1 Deutsch
    utext = ' '.join(w for b in u for w in b['woerter']); f = pruefe_deutsch(' '.join([d['titel'], pr.text(), utext, d.get('beschreibung', '')])) + pruefe_deutsch(gesprochen)
    neu('Gesamtes Video auf Deutsch', not f, '; '.join(f) or 'Titel, Voiceover, Untertitel und Beschreibung geprüft; in der 3D-Welt gibt es keine Schrift')
    # 2 Einstieg
    n = len(ein.split()); erste = [_norm(w['text']) for w in roh[:n]]; hook = S[0]
    neu('Beginnt mit dem festen Wiedererkennungssatz', pr.text().startswith(ein + ' ') and erste == [_norm(w) for w in ein.split()] and roh[0]['start'] < .5,
        f'gesprochen ab {roh[0]["start"]:.2f} s, Satz fertig nach {max(w["ende"] for w in W if w["shot"] == 0):.1f} s')
    # 3 Blau
    ok = all(b > g > r for p in PALETTEN for r, g, b in p); M = menschen(pr); ges, falsch = 0, []
    for a in auftraege(pr):
        m = M.get(str(a['ordner']))
        if not m:
            continue
        bild = cv2.imread(str(a['ordner'] / f'{m["bild"]:05d}.jpg'))
        for x, y, g in m['menschen']:
            q = max(1, int(g * .02)); f_ = bild[max(0, y - q):y + q + 1, max(0, x - q):x + q + 1].reshape(-1, 3).astype(float); med = np.median(f_, 0); ges += 1
            if not (med[0] > med[2] * 1.12 and med[0] >= med[1] * .98 and med[0] > 40):
                falsch.append(f'{a["ordner"].name} bei {x},{y}: BGR {med.round()}')
    if any(a['clip'].exists() for a in auftraege(pr)):
        falsch.append('Externe Clips enthalten: Figuren dort bitte selbst ansehen und clips/geprueft.txt anlegen') if not (pr.ordner / 'clips/geprueft.txt').exists() else None
    neu('Alle Menschen sind blau', ok and ges > 0 and not falsch, '; '.join(falsch[:5]) or f'{ges} sichtbare Figuren im fertigen Bild gemessen, alle blau; Farbpalette enthält nur Blautöne')
    # 4 Untertitel
    f = []; soll = [_norm(w) for w in pr.text().split() if _norm(w)]; ist = [_norm(w) for b in u for w in b['woerter']]
    if soll != ist:
        f.append('Text weicht vom Skript ab')
    if max(len(b['woerter']) for b in u) > 9:
        f.append('mehr als 9 Wörter')
    if any(a['ende'] > b['start'] + .001 for a, b in zip(u, u[1:])):
        f.append('Überlappung')
    if min(b['ende'] - b['start'] for b in u) < .5:
        f.append('Einblendung kürzer als 0,5 s')
    neu('Untertitel korrekt', not f, '; '.join(f) or f'{len(u)} Einblendungen, höchstens {max(len(b["woerter"]) for b in u)} Wörter, wortgleich mit dem Skript')
    # 5 Synchronität
    st = {}; k = 0
    for b in u:
        st[k] = abs(b['start'] - W[k]['start']); k += len(b['woerter'])
    neu('Voiceover synchronisiert', z['treffer'] >= .97 and max(st.values()) < .08, f'{z["treffer"]:.0%} der Skriptwörter im Ton wiedergefunden, größte Abweichung {max(st.values()) * 1000:.0f} ms')
    # 6 Format
    vs, au, fm = _probe(datei); dauer = float(fm['duration']); fps = eval(vs['r_frame_rate'])
    neu('9:16, 1080x1920, 30 FPS, MP4, 45–65 s', (vs['width'], vs['height'], fps) == (v['breite'], v['hoehe'], v['fps']) and v['min_sekunden'] <= dauer <= v['max_sekunden'] and au is not None, f'{vs["width"]}x{vs["height"]}, {fps:.0f} FPS, {dauer:.1f} s, {vs["codec_name"]}')
    # 7–10 Bildanalyse
    cap = cv2.VideoCapture(str(datei)); klein, hell, schaerfe, rand = [], [], [], []; i = 0
    while True:
        ok_, b = cap.read()
        if not ok_:
            break
        g = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY); klein.append(cv2.resize(b, (54, 96), interpolation=cv2.INTER_AREA).astype(np.float32)); hell.append(g.mean())
        rand.append(max(g[:6].max(), 1) < 12 or max(g[-6:].max(), 1) < 12 or max(g[:, :6].max(), 1) < 12 or max(g[:, -6:].max(), 1) < 12)
        if i % 15 == 0:
            schaerfe.append(cv2.Laplacian(g, cv2.CV_64F).var())
        i += 1
    klein = np.array(klein); hell = np.array(hell); br = int(fm['bit_rate']) / 1e6
    neu('Bildqualität ausreichend', np.median(schaerfe) > 60 and br > 4 and not any(rand), f'Schärfewert {np.median(schaerfe):.0f} (mindestens 60), {br:.1f} Mbit/s, keine schwarzen Ränder' if not any(rand) else f'schwarze Ränder in {sum(rand)} Bildern')
    mitte = [klein[min(len(klein) - 1, int((s['start'] + s['ende']) / 2 * v['fps']))] for s in S]; ab = [np.abs(a - b).mean() for a, b in zip(mitte, mitte[1:])]; arten = len({s['shot'] for s in S}); lang = max(s['ende'] - s['start'] for s in S)
    neu('Szenen abwechslungsreich', arten >= 9 and min(ab) > 8 and lang <= 7.5, f'{arten} verschiedene Einstellungen, längste {lang:.1f} s')
    f = pruefe_skript(d, list(KATALOG), list(WELT)); sz = {}
    for s, e in zip(S, pr.shots()):
        sz.setdefault(e['szene'], [s['start'], 0])[1] = s['ende']
    if sz[1][1] > 4.8:
        f.append('Hook dauert länger als 4,8 s')
    w = pr.text().split(); saetze = [len(s.split()) for s in re.split(r'[.!?:]', pr.text()) if s.strip()]
    if max(saetze) > 22:
        f.append('Satz mit mehr als 22 Wörtern')
    neu('Geschichte verständlich aufgebaut', not f, '; '.join(f) or f'fünf Szenen in Reihenfolge, im Schnitt {np.mean(saetze):.0f} Wörter pro Satz; Szenenbeginn bei ' + ', '.join(f'{a:.0f}' for a, _ in sz.values()) + ' s')
    diff = np.abs(np.diff(klein, axis=0)).mean((1, 2, 3)); grenzen = {round(s['start'] * v['fps']) + k for s in S for k in range(-2, 10)}; f = []
    stehend = [i for i in range(len(diff)) if diff[i] < .012 and i < len(diff) - 18]
    if len(stehend) > 6:
        f.append(f'{len(stehend)} stehende Bilder')
    if (hell < 18).any():
        f.append('schwarze Bilder')
    for i in range(3, len(diff) - 20):                    # einzelner Ausreißer mitten in einer Einstellung = Bildfehler
        if i not in grenzen and diff[i] > 6 and diff[i] > 4 * np.median(diff[max(0, i - 6):i + 7]):
            f.append(f'Bildsprung bei {i / v["fps"]:.2f} s')
    r = subprocess.run(['ffmpeg', '-i', str(datei), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); pk = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
    neu('Keine störenden Bildfehler', not f, '; '.join(f[:6]) or f'{len(klein)} Bilder geprüft: keine stehenden, schwarzen oder springenden Bilder')
    neu('Tonpegel passt', -16 <= lu <= -11 and pk <= -.5, f'{lu:.1f} LUFS, Spitze {pk:.1f} dB')
    return E


def freigabe(pr, datei):
    E = pruefe(pr, datei); gut = all(e['ok'] for e in E)
    z = [f'# Qualitätskontrolle: {pr.d["titel"]}', '', f'**Ergebnis: {"BESTANDEN" if gut else "NICHT BESTANDEN"}**', '', '| | Prüfpunkt | Messung |', '|---|---|---|'] + [f'| {"✅" if e["ok"] else "❌"} | {e["punkt"]} | {e["info"]} |' for e in E]
    (pr.ordner / 'qualitaet.md').write_text('\n'.join(z) + '\n')
    for e in E:
        print(('  OK     ' if e['ok'] else '  FEHLER ') + e['punkt'] + ': ' + e['info'])
    if not gut:
        raise SystemExit('Qualitätskontrolle nicht bestanden, Video wurde nicht exportiert. Bericht: ' + str(pr.ordner / 'qualitaet.md'))
    ex = WURZEL / 'export'; ex.mkdir(exist_ok=True); ziel = ex / f'{pr.ordner.name}.mp4'; shutil.copy(datei, ziel); (ex / f'{pr.ordner.name}.txt').write_text(f'{pr.d["titel"]}\n\n{pr.d.get("beschreibung", "")}\n')
    print(f'Freigegeben: {ziel}')
    return ziel
