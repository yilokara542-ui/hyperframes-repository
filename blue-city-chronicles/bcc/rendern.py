"""Startet mehrere Blender-Prozesse parallel. Abgebrochene Läufe setzen genau dort wieder an, wo sie aufgehört haben."""
import json
import os
import shutil
import subprocess
import sys
import time
from .config import ASSETS, C, WURZEL


def ist_bau(pr):
    return pr.d.get('format') == 'bau'


def auftraege(pr):
    if ist_bau(pr):                                      # harte Schnitte auf einer durchgehenden Zeitachse
        fps = C['video']['fps']; S = pr.json('audio/zeitplan.json')['shots']
        return [dict(nr=i + 1, shot=f'{i + 1:02d}', var=0, n=round(s['ende'] * fps) - round(s['start'] * fps), zeit='-', ordner=pr.ordner / 'bilder' / f'{i + 1:02d}', clip=pr.ordner / 'clips' / f'{i + 1:02d}.mp4') for i, s in enumerate(S)]
    fps = C['video']['fps']; ue = round(C['video']['blende'] * fps); S = pr.json('audio/zeitplan.json')['shots']; A = []; zahl = {}
    for i, (e, s) in enumerate(zip(pr.shots(), S)):
        n = round((s['ende'] - s['start']) * fps) + (ue if i + 1 < len(S) else 0)      # Überhang für die Überblendung
        A.append(dict(nr=i + 1, shot=e['shot'], var=e.get('variante', 0), n=n, zeit=e['zeit'], ordner=pr.ordner / 'bilder' / f'{i + 1:02d}_{e["shot"]}',
                      clip=pr.ordner / 'clips' / f'{i + 1:02d}.mp4'))
    return A


def _spez(a):
    return f'{a["shot"]}:{a["var"]}:{a["n"] / 30:.5f}:{a["ordner"]}'


def _befehl(pr, zeit, shots, *extra):
    r = C['render']
    return [sys.executable, '-m', 'bcc.blender.rendere', '--assets', str(ASSETS), '--umgebung', pr.d['umgebung'], '--zeit', zeit, '--seed', str(pr.d.get('seed', 1)),
            '--breite', str(r['breite']), '--hoehe', str(r['hoehe']), '--proben', str(r['proben']), '--shots', ','.join(_spez(a) for a in shots), *extra]


def kamera_vorpruefen(pr):
    """Fährt alle Kamerawege vor dem Rendern ab. Bei einer Kollision wird eine andere Anordnung der Stadt gewählt."""
    A = [a for a in auftraege(pr) if not a['clip'].exists()]; ok = pr.ordner / 'protokolle' / 'kamera_ok.json'
    szene = [str((WURZEL / 'bcc/blender' / f).stat().st_mtime_ns) for f in ('szene.py', 'stadt.py', 'umgebung.py')]
    stand = lambda: json.dumps([pr.d.get('seed', 1), pr.d['umgebung'], szene, [[a['shot'], a['var'], a['n'], a['zeit']] for a in A]])
    if ok.exists() and ok.read_text() == stand():
        return
    for versuch in range(6):
        F = {}
        for zeit in dict.fromkeys(a['zeit'] for a in A):
            z = pr.ordner / 'protokolle' / f'kamera_{zeit}.json'
            subprocess.run(_befehl(pr, zeit, [a for a in A if a['zeit'] == zeit], '--kamera-pruefen', str(z)), cwd=WURZEL, check=True, capture_output=True)
            F.update({k: v for k, v in json.loads(z.read_text()).items() if v})
        if not F:
            ok.write_text(stand()); print('  Kamerawege frei', flush=True); return
        for k, v in F.items():
            print(f'  Kamera {k}: ab Bild {v[0][0]} {v[0][1]}', flush=True)
        if any(any(a['ordner'].glob('[0-9]*[0-9].jpg')) for a in A):
            raise SystemExit('Kamera stößt an, es gibt aber schon fertige Bilder. Kameraweg in bcc/blender/szene.py ändern und die Bilder dieser Einstellung löschen.')
        pr.d['seed'] = pr.d.get('seed', 1) + 1; (pr.ordner / 'projekt.json').write_text(json.dumps(pr.d, ensure_ascii=False, indent=2) + '\n'); print('  andere Stadtanordnung wird probiert', flush=True)
    raise SystemExit('Kein freier Kameraweg gefunden, siehe protokolle/kamera_*.json')


def rendere_bau(pr, vorschau=False):
    """Rendert das Bau-Format mit mehreren Prozessen; fertige Bilder bleiben, Abbrüche setzen fort."""
    r = C['render']; n = r['prozesse_bau']; kern = max(1, -(-(os.cpu_count() or 4) // n)); (pr.ordner / 'protokolle').mkdir(exist_ok=True); A = auftraege(pr); umg = dict(os.environ); umg.update({'BCC_GPU': r['gpu']} if r['gpu'] else {})
    ziel = sum(a['n'] for a in A) if not vorschau else 3 * len(A); da = lambda: len(list((pr.ordner / ('vorschau' if vorschau else 'bilder')).glob('**/*[0-9].jpg'))); P = []
    if not vorschau and not da():
        from .pruefung import bauwelt_pruefen
        f = bauwelt_pruefen(pr)['fehler']
        if f:
            raise SystemExit('Bauplan vor dem Rendern korrigieren:\n- ' + '\n- '.join(f))
        from .stil import vorab
        vorab(pr)                                        # feste Regel: alle Szenen vor dem Rendern auf einheitlichen, natürlichen Stil prüfen
    if vorschau:
        shutil.rmtree(pr.ordner / 'vorschau', ignore_errors=True)
    b, h, p = (360, 640, 3) if vorschau else (r['breite'], r['hoehe'], r['proben_bau']); start = da(); t0 = time.time(); print(f'{ziel - start} Bilder zu rendern', flush=True)
    for k in range(n):
        f = open(pr.ordner / 'protokolle' / f'bau_{k}.log', 'a'); c = [sys.executable, '-m', 'bcc.blender.rendere_bau', str(pr.ordner), '--assets', str(ASSETS), '--breite', str(b), '--hoehe', str(h), '--proben', str(p), '--threads', str(kern), '--teil', f'{k}/{n}'] + (['--stills', str(pr.ordner / 'vorschau')] if vorschau else [])
        go = lambda c=c, f=f: subprocess.Popen(c, cwd=WURZEL, stdout=f, stderr=subprocess.STDOUT, env=umg); P.append([go(), go])
    neu, letzte = 0, time.time()
    while any(q[0].poll() is None for q in P):
        time.sleep(3)
        for q in P:
            if q[0].poll() not in (None, 0) and neu < 6 and not vorschau:
                neu += 1; print(f'  Prozess abgebrochen (Code {q[0].returncode}), Neustart {neu}', flush=True); time.sleep(8); q[0] = q[1]()
        if time.time() - letzte > 120:
            letzte = time.time(); x = da(); print(f'  {x}/{ziel} Bilder, noch ca. {(time.time() - t0) / max(1, x - start) * (ziel - x) / 60:.0f} min', flush=True)
    if any(q[0].returncode for q in P):
        raise SystemExit(f'Rendern fehlgeschlagen, siehe {pr.ordner}/protokolle/bau_*.log')
    print(f'Rendern fertig in {(time.time() - t0) / 60:.0f} min', flush=True)


def rendere(pr, vorschau=False):
    if ist_bau(pr):
        return rendere_bau(pr, vorschau)
    (pr.ordner / 'protokolle').mkdir(exist_ok=True); kamera_vorpruefen(pr)
    A = [a for a in auftraege(pr) if not a['clip'].exists()]; r = C['render']; np_ = r['prozesse']; umg = dict(os.environ)
    if r['gpu']:
        umg['BCC_GPU'] = r['gpu']
    fehlt = lambda: sum(max(0, (1 if vorschau else a['n']) - len(list(a['ordner'].glob('[0-9]*[0-9].jpg')))) for a in A)
    (pr.ordner / 'protokolle').mkdir(exist_ok=True); t0 = time.time(); start = fehlt(); print(f'{start} Bilder zu rendern', flush=True)
    for zeit in dict.fromkeys(a['zeit'] for a in A):
        G = [a for a in A if a['zeit'] == zeit]; P = []; neustarts = 0
        for k in range(np_):
            f = open(pr.ordner / 'protokolle' / f'render_{zeit}_{k}.log', 'a')
            teil = ['--bilder', 'mitte'] if vorschau else ['--bilder', f'{k}/{np_}']
            shots = G[k::np_] if vorschau else G
            if shots:
                start_ = lambda b=_befehl(pr, zeit, shots, *teil, '--threads', str(max(1, (os.cpu_count() or 4) // np_))), f=f: subprocess.Popen(b, cwd=WURZEL, stdout=f, stderr=subprocess.STDOUT, env=umg)
                P.append([start_(), start_])
        letzte = 0
        while any(p.poll() is None for p, _ in P):
            time.sleep(5)
            for q in P:                                  # abgestürzte Prozesse (z. B. Speichermangel) neu starten
                if q[0].poll() not in (None, 0) and neustarts < 12:
                    neustarts += 1; print(f'  Prozess abgebrochen (Code {q[0].returncode}), Neustart {neustarts}', flush=True); time.sleep(10); q[0] = q[1]()
            if time.time() - letzte > 120:
                letzte = time.time(); rest = fehlt(); fertig = start - rest
                print(f'  {fertig}/{start} Bilder, noch ca. {(time.time() - t0) / max(1, fertig) * rest / 60:.0f} min', flush=True)
        if any(p.returncode for p, _ in P):
            raise SystemExit(f'Rendern fehlgeschlagen, siehe {pr.ordner}/protokolle. Ein neuer Aufruf setzt fort.')
    print(f'Rendern fertig in {(time.time() - t0) / 60:.0f} min', flush=True)


def menschen(pr):
    """Ermittelt, wo in jeder Einstellung Menschen zu sehen sind (für die Blau-Prüfung)."""
    A = [a for a in auftraege(pr) if not a['clip'].exists()]; E = {}
    for zeit in dict.fromkeys(a['zeit'] for a in A):
        z = pr.ordner / 'protokolle' / f'menschen_{zeit}.json'
        subprocess.run(_befehl(pr, zeit, [a for a in A if a['zeit'] == zeit], '--nur-menschen', str(z)), cwd=WURZEL, check=True, capture_output=True)
        E.update(json.loads(z.read_text()))
    return E
