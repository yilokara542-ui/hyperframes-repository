"""Visuelle Qualitätskontrolle VOR dem Rendern: ein kleines Bild je Einstellung, alle miteinander vergleichen, Verstöße gegen den ruhigen, natürlichen Stil melden."""
import shutil
import subprocess
import sys
import cv2
import numpy as np
from .config import ASSETS, C, WURZEL

# Grenzwerte im Lab-Farbraum (Buntheit = Abstand von Grau)
GRENZE = dict(bunt=(11, 30), spitze=(20, 52), hell=(44, 78), knall=.16, abweichung=13)


def messen(b):
    """Buntheit, Spitzen (90 %), Helligkeit, Anteil knalliger Flächen eines Bildes."""
    L = cv2.cvtColor(cv2.resize(b, (180, 320), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, cv2.COLOR_BGR2LAB); k = np.hypot(L[..., 1], L[..., 2]); return np.array([k.mean(), np.percentile(k, 90), L[..., 0].mean(), (k > 56).mean()])


def beurteile(M):
    """M: {Einstellung: Messwerte}. Liefert Verstöße als Text."""
    F = []; g = GRENZE; mitte = np.median([m[0] for m in M.values()]); hell = np.median([m[2] for m in M.values()])
    for i, m in M.items():
        if m[0] > g['bunt'][1] or m[1] > g['spitze'][1]:
            F.append(f'Einstellung {i}: zu bunt (Buntheit {m[0]:.0f}, Spitzen {m[1]:.0f})')
        if m[3] > g['knall']:
            F.append(f'Einstellung {i}: {m[3]:.0%} knallige Fläche, erlaubt sind {g["knall"]:.0%}')
        if not g['hell'][0] <= m[2] <= g['hell'][1]:
            F.append(f'Einstellung {i}: Helligkeit {m[2]:.0f} außerhalb {g["hell"][0]} bis {g["hell"][1]}')
        if abs(m[0] - mitte) > g['abweichung'] or abs(m[2] - hell) > 20:
            F.append(f'Einstellung {i}: fällt aus dem gemeinsamen Stil (Buntheit {m[0]:.0f} statt rund {mitte:.0f}, Helligkeit {m[2]:.0f} statt rund {hell:.0f})')
    return F


def vorab(pr):
    """Rendert die Mitte jeder Einstellung klein, legt protokolle/stil.jpg an und bricht bei Verstößen ab."""
    o = pr.ordner; z = o / 'stilbilder'; shutil.rmtree(z, ignore_errors=True); n = C['render']['prozesse_bau']
    P = [subprocess.Popen([sys.executable, '-m', 'bcc.blender.rendere_bau', str(o), '--assets', str(ASSETS), '--stills', str(z), '--breite', '360', '--hoehe', '640', '--proben', '3', '--threads', '2', '--teil', f'{k}/{n}', '--anteile', '.5'], cwd=WURZEL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for k in range(n)]
    if any([p.wait() for p in P]):
        raise SystemExit('Stilbilder konnten nicht gerendert werden')
    B = {int(f.name[:2]): cv2.imread(str(f)) for f in sorted(z.glob('*.jpg'))}; M = {i: messen(b) for i, b in B.items()}; F = beurteile(M) if not pr.d.get('serie') else [f'Einstellung {i}: Farben oder Helligkeit außerhalb des Serienstils ({m.round(1)})' for i, m in M.items() if m[0] > 34 or m[1] > 62 or m[3] > .22 or not 14 <= m[2] <= 80]; K = [cv2.putText(cv2.resize(b, (216, 384)), str(i), (6, 26), 0, .8, (0, 0, 255), 2) for i, b in B.items()]
    K += [np.full_like(K[0], 255)] * (-len(K) % 9); (o / 'protokolle').mkdir(exist_ok=True); cv2.imwrite(str(o / 'protokolle/stil.jpg'), np.vstack([np.hstack(K[i:i + 9]) for i in range(0, len(K), 9)])); shutil.rmtree(z)
    m = np.mean(list(M.values()), 0); print(f'  Stilprüfung: {len(M)} Einstellungen verglichen, Buntheit {m[0]:.0f}, Spitzen {m[1]:.0f}, Helligkeit {m[2]:.0f}, knallige Fläche {m[3]:.1%}', flush=True)
    if F:
        raise SystemExit('Vor dem Rendern an die natürliche Farbpalette anpassen (siehe protokolle/stil.jpg):\n- ' + '\n- '.join(F))
