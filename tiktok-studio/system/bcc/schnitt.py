"""Videoexport: Bilder beruhigen, hochrechnen, überblenden, Untertitel und Ton hinzufügen."""
import multiprocessing
import subprocess
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from .config import ASSETS, C
from .rendern import auftraege, ist_bau


def _warp(q, fl):
    h, w = fl.shape[:2]; x, y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(q, x + fl[..., 0], y + fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def beruhige(a):
    """Bewegungskompensierter Zeitfilter gegen Restflimmern: mittelt Nachbarbilder nur dort, wo sie wirklich dasselbe zeigen."""
    q, z = a; cv2.setNumThreads(1); F = sorted(q.glob('[0-9]*[0-9].jpg')); z.mkdir(parents=True, exist_ok=True)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); B = {}
    def lies(i):
        if i not in B:
            b = cv2.imread(str(F[i])); B[i] = (b, cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)); [B.pop(k) for k in list(B) if k < i - 3]
        return B[i]
    for i in range(len(F)):
        ziel = z / f'{i:05d}.jpg'
        if ziel.exists() and ziel.stat().st_mtime >= max(f.stat().st_mtime for f in F[max(0, i - 1):i + 2]):      # veraltete Bilder nach neuem Rendern ersetzen
            continue
        b, g = lies(i); s = b.astype(np.float32); w = np.ones(g.shape, np.float32)
        for j in (i - 1, i + 1):
            if 0 <= j < len(F):
                b2, g2 = lies(j); m = _warp(b2, dis.calc(g, g2, None)); d = cv2.blur(np.abs(m.astype(np.float32) - b).max(2), (5, 5))
                k = np.clip(1.25 - d / 22., 0, 1); s += m.astype(np.float32) * k[..., None]; w += k
        cv2.imwrite(str(ziel), np.clip(s / w[..., None], 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97])
    return len(F)


def baue(pr):
    v = C['video']; fps = v['fps']; A = auftraege(pr); S = pr.json('audio/zeitplan.json')['shots']; bl = round(v['blende'] * fps) / fps; ein, fl = [], []
    for a in A:
        if a['clip'].exists():
            ein += ['-i', str(a['clip'])]; continue
        n = len(list(a['ordner'].glob('[0-9]*[0-9].jpg')))
        if n < a['n']:
            raise SystemExit(f'Einstellung {a["nr"]} ({a["shot"]}): erst {n} von {a["n"]} Bildern gerendert')
        ein += ['-framerate', str(fps), '-i', str(pr.ordner / 'ruhig' / a['ordner'].name / '%05d.jpg')]
    with ProcessPoolExecutor(4, mp_context=multiprocessing.get_context('spawn')) as ex:      # kein fork: OpenCV-Threads der Stilkontrolle würden die Helfer blockieren
        list(ex.map(beruhige, [(a['ordner'], pr.ordner / 'ruhig' / a['ordner'].name) for a in A if not a['clip'].exists()]))
    for i, a in enumerate(A):
        fl.append(f'[{i}:v]scale={v["breite"]}:{v["hoehe"]}:force_original_aspect_ratio=increase:flags=lanczos,crop={v["breite"]}:{v["hoehe"]},setsar=1,fps={fps},trim=end_frame={a["n"]},setpts=PTS-STARTPTS,settb=1/{fps},format=yuv444p[v{i}]')
    if ist_bau(pr):                                      # harte Schnitte
        fl.append(''.join(f'[v{i}]' for i in range(len(A))) + f'concat=n={len(A)}:v=1:a=0[x{len(A) - 1}]')
    l = 'v0' if not ist_bau(pr) else f'x{len(A) - 1}'
    for i in range(1, len(A) if not ist_bau(pr) else 1):
        fl.append(f'[{l}][v{i}]xfade=transition=fade:duration={bl:.4f}:offset={S[i]["start"]:.4f}[x{i}]'); l = f'x{i}'
    blende = '' if ist_bau(pr) else f"fade=t=out:st={S[-1]['ende'] - .5:.3f}:d=0.5:color=white,"
    ass = str(pr.ordner / 'untertitel.ass').replace(':', r'\:')
    farbe = ''
    if ist_bau(pr):                                      # Farbkorrektur passend zur Farbwelt
        from .blender.farbwelten import farbwelt
        a_, k_, g_ = farbwelt(pr.d)['bild']; farbe = f'eq=saturation={a_}:contrast={k_}:gamma={g_},'
    fl.append(f"[{l}]{farbe}cas=0.35,ass='{ass}':fontsdir='{ASSETS}/fonts',{blende}format=yuv420p[aus]")
    ziel = pr.ordner / 'pruefling.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ein, '-i', str(pr.ordner / 'audio/mischung.wav'), '-filter_complex', ';'.join(fl), '-map', '[aus]', '-map', f'{len(A)}:a', '-c:v', 'libx264', '-preset', 'slow',
                    '-crf', '17', '-maxrate', '16M', '-bufsize', '32M', '-profile:v', 'high', '-r', str(fps), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k',
                    '-t', f'{S[-1]["ende"]:.4f}', '-movflags', '+faststart', str(ziel)], check=True)
    return ziel
