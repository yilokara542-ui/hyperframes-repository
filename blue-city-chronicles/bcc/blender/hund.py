"""Der Markenhund: immer dieselbe Figur in jedem Video. Weiche Kapseln (SDF) werden per Marching Cubes zu einem Netz."""
import os
import numpy as np
from .figuren import _kapsel, _smin

VERSION = 3
SCHRITT = .0125
# creme, karamell, dunkel (Nase, Augen), Halsband, Marke, Schnauze innen
FARBEN = [(.86, .79, .68), (.62, .27, .085), (.018, .014, .012), (.72, .035, .025), (.85, .52, .10), (.75, .22, .20)]
POSEN = {'stehen': 1, 'gehen': 16, 'sitzen': 8, 'liegen': 1, 'schlafen': 1, 'schwimmen': 12, 'springen': 1, 'frieren': 4, 'pfote': 8}
RUNDE = {'gehen': .62, 'schwimmen': .7, 'sitzen': .5, 'frieren': .16, 'pfote': .5}     # Sekunden je Bewegungsrunde
A = lambda *v: np.array(v, float)


def _haltung(pose, ph):
    """Liefert Rumpf (hinten, vorn), Kopfmitte, Kopfneigung, Beine [(Ansatz, Knie, Pfote)], Schwanzspitze."""
    t = 2 * np.pi * ph; s = np.sin
    if pose in ('stehen', 'gehen', 'frieren'):
        g = pose == 'gehen'; z = .60 + (.018 * s(2 * t) if g else 0); zit = .012 * s(t) if pose == 'frieren' else 0
        h, v = A(zit, .30, z), A(-zit, -.24, z + .03); B = []
        for x, y, off in ((.115, -.24, 0), (-.115, -.24, .5), (.115, .30, .5), (-.115, .30, 0)):
            w = .42 * s(t + 2 * np.pi * off) if g else 0; heb = max(0, np.cos(t + 2 * np.pi * off)) * .10 if g else 0; hin = y > 0
            fuss = A(x, y - .42 * s(w), .035 + heb); an = A(x, y, z - .06); kn = (an + fuss) / 2 + A(0, .05 if hin else .025, .02)
            B.append((an, kn, fuss))
        return h, v, A(zit, -.44, z + .40 - (.10 if pose == 'frieren' else 0)), 0., B, A(.16 * s(t * (1 if g else 0) + .5), .56, z + (.30 if pose != 'frieren' else -.18))
    if pose in ('sitzen', 'pfote'):
        h, v = A(0, .22, .23), A(0, -.10, .56)
        B = [(A(x, -.13, .50), A(x, -.17, .27), A(x, -.19, .035)) for x in (.10, -.10)] + [(A(x * .8, .20, .20), A(x * 1.45, -.02, .20), A(x * 1.35, -.14, .035)) for x in (.13, -.13)]
        if pose == 'pfote':                                                         # rechte Vorderpfote nach vorn gehoben
            B[1] = (A(-.10, -.13, .50), A(-.11, -.30, .47), A(-.10, -.47, .58 + .05 * s(t)))
        return h, v, A(0, -.24, .98), 0., B, A(.24 * s(t), .52, .14 + .05 * abs(s(t)))
    if pose in ('liegen', 'schlafen'):
        h, v = A(0, .34, .20), A(0, -.20, .23)
        B = [(A(x, -.20, .18), A(x, -.36, .10), A(x * .9, -.62, .045)) for x in (.12, -.12)] + [(A(x * .8, .32, .18), A(x * 1.6, .16, .13), A(x * 1.5, .02, .04)) for x in (.13, -.13)]
        return h, v, (A(0, -.42, .58) if pose == 'liegen' else A(.02, -.50, .235)), 0., B, A(.22, .62, .10)
    if pose == 'schwimmen':
        h, v = A(0, .32, .30), A(0, -.22, .44); B = []
        for x, y, off in ((.12, -.24, 0), (-.12, -.24, .5), (.12, .30, .25), (-.12, .30, .75)):
            w = t + 2 * np.pi * off; an = A(x, y, .34); B.append((an, an + A(0, -.10, -.14), an + A(0, -.20 + .14 * np.cos(w), -.24 + .12 * s(w))))
        return h, v, A(0, -.42, .82), 0., B, A(.12 * s(t), .60, .42)
    h, v = A(0, .30, .62), A(0, -.24, .72)                                       # springen: alle Beine von sich gestreckt
    B = [(A(x, -.24, .66), A(x * 1.3, -.42, .60), A(x * 1.5, -.60, .62)) for x in (.115, -.115)] + [(A(x, .30, .56), A(x * 1.3, .46, .44), A(x * 1.5, .64, .36)) for x in (.115, -.115)]
    return h, v, A(0, -.44, 1.12), 0., B, A(0, .54, .98)


def baue_netz(pose, ph):
    from skimage.measure import marching_cubes
    h, v, k, _, B, sw = _haltung(pose, ph); lo, hi = A(-.42, -1.0, -.08), A(.42, .80, 1.50); n = np.ceil((hi - lo) / SCHRITT).astype(int)
    P = np.stack(np.meshgrid(*[lo[i] + SCHRITT * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).astype(np.float32); G = {i: [] for i in range(6)}
    c = lambda t, a, b, ra, rb, kl=.03, st=(1, 1, 1): G[t].append((_kapsel(P, a, b, ra, rb, st), kl))
    r = v - h; r = r / np.linalg.norm(r); hoch = np.cross(A(1, 0, 0), r); hoch = hoch if hoch[2] > 0 else -hoch
    c(0, h, v, .172, .200, .06); c(0, v - .02 * r - .03 * hoch, v + .03 * r - .05 * hoch, .19, .16, .07)
    c(1, h + .050 * hoch - .02 * r, h + .36 * r + .055 * hoch, .162, .150, .02)                                   # Sattelfleck
    hals = v + .06 * r + .06 * hoch; c(0, hals, k + A(0, .04, -.08), .130, .112, .07)
    q = hals + (k + A(0, .04, -.08) - hals) * .50; d = k - hals; d = d / np.linalg.norm(d)
    if pose != 'schlafen':
        e = np.linalg.norm(np.cross(P - q, d), axis=-1); f = np.abs((P - q) @ d); G[3].append((np.hypot(np.maximum(np.abs(e - .128) - .014, 0), np.maximum(f - .020, 0)) - .010, .004))
        c(4, q + A(0, -.155, -.045), q + A(0, -.160, -.05), .030, .030, .004)
    # Kopf: großer runder Schädel, kurze Schnauze, Schlappohren
    c(0, k + A(0, .02, .02), k + A(0, -.03, -.01), .178, .160, .04); c(0, k + A(0, -.10, -.055), k + A(0, -.235, -.075), .098, .078, .05); c(0, k + A(0, -.10, -.10), k + A(0, -.205, -.125), .070, .050, .03)
    c(1, k + A(.075, -.045, .075), k + A(.085, .02, .06), .118, .125, .012)                                       # Fleck über einem Auge
    c(2, k + A(-.014, -.300, -.045), k + A(.014, -.300, -.045), .034, .034, .006)
    for s in (1, -1):
        if pose == 'schlafen':
            c(2, k + A(s * .055, -.172, .035), k + A(s * .105, -.150, .030), .009, .009, .003)
        else:
            c(2, k + A(s * .074, -.158, .052), k + A(s * .074, -.160, .044), .029, .029, .003)
        c(1, k + A(s * .150, .01, .115), k + A(s * .215, -.005, -.075), .045, .068, .02, (1.35, .85, 1))
    for i, (a, b, f) in enumerate(B):
        c(0, a, b, .082 if i > 1 else .070, .056, .05); c(0, b, f + A(0, .01, .02), .056, .046, .03); c(0, f + A(0, .01, .0), f + A(0, -.055, -.004), .050, .046, .02)
    an = h - .12 * r + .06 * hoch; m = (an + sw) / 2 + A(0, .07, .0); c(1, an, m, .042, .046, .03); c(1, m, sw * .75 + m * .25, .046, .042, .02); c(0, sw * .8 + m * .2, sw, .042, .030, .015)
    D = []
    for t in range(6):
        x = np.full(P.shape[:3], 9., np.float32)
        for feld, kl in G[t]:
            x = _smin(x, feld, kl)
        D.append(x)
    D = np.stack(D, -1); ges = D[..., 0]
    for t, kl in ((1, .012), (3, .004), (4, .004), (2, .004)):
        ges = _smin(ges, D[..., t], kl)
    V, F, _, _ = marching_cubes(ges, 0, spacing=(SCHRITT,) * 3); i = np.clip(np.round(V / SCHRITT).astype(int), 0, n - 1); T = D[i[:, 0], i[:, 1], i[:, 2]].argmin(1); V = V + lo
    if pose not in ('schwimmen', 'springen', 'gehen'):
        V[:, 2] -= V[:, 2].min()
    return V.astype(np.float32), F[:, ::-1].astype(np.int32), T.astype(np.int8)


def _job(a):
    V, F, T = baue_netz(a[0], a[1] / POSEN[a[0]]); np.savez_compressed(a[2], V=V, F=F, T=T)


def backe(ordner):
    os.makedirs(ordner, exist_ok=True); J = [(p, i, f'{ordner}/hund_{p}_{i:02d}_v{VERSION}.npz') for p, n in POSEN.items() for i in range(n)]; J = [j for j in J if not os.path.exists(j[2])]
    if J:
        from multiprocessing import Pool
        with Pool(4) as pool:
            pool.map(_job, J, chunksize=1)


class Hund:
    def __init__(self, ordner, material):
        self.ordner, self.mat, self.netze = ordner, material, {}

    def netz(self, pose, i):
        import bpy
        if (pose, i) not in self.netze:
            d = np.load(f'{self.ordner}/hund_{pose}_{i:02d}_v{VERSION}.npz'); V, F, T = d['V'], d['F'], d['T']; me = bpy.data.meshes.new(f'Hund_{pose}_{i:02d}'); me.from_pydata(V, [], F.tolist())
            c = np.ones((len(V), 4), np.float32); c[:, :3] = np.array(FARBEN, np.float32)[T]; me.color_attributes.new('farbe', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', c.ravel())
            me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.materials.append(self.mat); self.netze[pose, i] = me
        return self.netze[pose, i]

    def phase(self, pose, t):
        n = POSEN[pose]; return self.netz(pose, int(t / RUNDE.get(pose, 1.) * n) % n)
