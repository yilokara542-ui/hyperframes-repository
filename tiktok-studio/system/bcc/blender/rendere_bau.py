"""Eigener Prozess: rendert Bilder der Bauwelt oder prüft sie. Vorhandene Bilder werden übersprungen."""
import argparse
import json
import os
import time
from pathlib import Path
import bpy
from .bauwelt import Bauwelt, einstellungen


def main():
    a = argparse.ArgumentParser(); a.add_argument('projekt'); a.add_argument('--assets', default='assets'); a.add_argument('--breite', type=int, default=720); a.add_argument('--hoehe', type=int, default=1280); a.add_argument('--proben', type=int, default=4)
    a.add_argument('--teil', default='0/1', help='k/n: jedes n-te Bild'); a.add_argument('--threads', type=int, default=0); a.add_argument('--stills', help='Ordner: je Einstellung Bilder bei 10, 50 und 95 Prozent'); a.add_argument('--shots', default='', help='nur diese Einstellungen, z. B. 3,4'); a.add_argument('--anteile', default='.08,.5,.95'); a.add_argument('--pruefen', help='schreibt Kamera- und Sichtbarkeitsprüfung als JSON'); a = a.parse_args()
    o = Path(a.projekt); d = json.loads((o / 'projekt.json').read_text()); z = json.loads((o / 'audio/zeitplan.json').read_text()); t0 = time.time(); fps = z.get('fps', 30)
    if d.get('serie'):
        from .cartoonwelt import Cartoonwelt as Welt
    else:
        Welt = Bauwelt
    w = Welt(a.assets, d, z); w.fps = fps; einstellungen(w.s, a.breite, a.hoehe, a.proben, a.threads); print(f'WELT fertig {time.time() - t0:.1f}s', flush=True)
    nur = [int(x) - 1 for x in a.shots.split(',')] if a.shots else range(len(w.S))
    if a.pruefen:
        from .pruefe_bau import pruefe
        Path(a.pruefen).write_text(json.dumps(pruefe(w, nur, a.breite, a.hoehe), ensure_ascii=False)); return
    J = []
    for i in nur:
        s = w.S[i]; n0, n1 = round(s['start'] * fps), round(s['ende'] * fps); J += [(i, n0 + int((n1 - n0 - 1) * float(q)), f'{a.stills}/{i + 1:02d}_{k}.jpg') for k, q in enumerate(a.anteile.split(','))] if a.stills else [(i, n, f'{o}/bilder/{i + 1:02d}/{n - n0:05d}.jpg') for n in range(n0, n1)]
    k, n = map(int, a.teil.split('/')); J = J[k::n]
    for i, f, ziel in J:
        if os.path.exists(ziel):
            continue
        os.makedirs(os.path.dirname(ziel), exist_ok=True); t = time.time(); w.bild(f / fps, i); w.s.render.filepath = ziel + '.teil.jpg'; bpy.ops.render.render(write_still=True); os.replace(ziel + '.teil.jpg', ziel); print(f'BILD {i + 1} {f} {time.time() - t:.1f}s', flush=True)


if __name__ == '__main__':
    main()
