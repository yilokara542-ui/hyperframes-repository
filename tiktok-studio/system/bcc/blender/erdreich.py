"""Erde zum Aufschneiden: ein Schnitt durch den Boden wie bei einem Puppenhaus, in dem Hohlräume live entstehen.

projekt.json: "schnitt": {"y": -6.5, "tiefe": 60}, "hohlraeume": [{"id", "art", Maße}]. Die Aktion "erde" setzt den Wert
eines Hohlraums (0 = zu, 1 = ganz ausgehoben). Arten:
schacht (x, y, r, tief) wächst nach unten; gang (a, b, r) wächst von a nach b; raum (x0, x1, y1, z0, z1) wächst von x0 nach x1;
mulde (x, y, z, r, tief) wird tiefer; loch (x, y, r, z0, z1) wird weiter.
"""
import math
import bpy
import numpy as np

N = 240; GR = 520.; ZELLE = GR / N; XR = 6 * ZELLE; YV = -3 * ZELLE; YH = 4 * ZELLE; H = ZELLE / 10; TIEF = 58 * H   # Kernbereich, passend zum Geländeraster


def _box(P, lo, hi, e):
    m = (np.array(lo) + hi) / 2; b = (np.array(hi) - lo) / 2 - e; q = np.abs(P - m) - b
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - e


class Erdreich:
    def __init__(self, welt, d):
        self.w = welt; self.L = d.get('hohlraeume', []); self.alt = None
        x, y, z = np.arange(121) * H - XR, np.arange(71) * H + YV, np.arange(59) * H - TIEF
        self.P = np.stack(np.meshgrid(x, y, z, indexing='ij'), -1).astype(np.float32); p = self.P
        self.rausch = (.16 * np.sin(p[..., 0] * 1.9 + 2 * np.sin(p[..., 1] * .8)) + .13 * np.sin(p[..., 1] * 2.3 + p[..., 2] * 1.4) + .11 * np.sin(p[..., 2] * 3.1 + p[..., 0] * 1.2)).astype(np.float32)
        self.spur = {q['id']: welt.spur(q.get('start', 0.)) for q in self.L}
        me = bpy.data.meshes.new('Erdreich'); me.materials.append(welt.M.erdreich); self.o = welt.obj('Erdreich', me)

    def feld(self, q, u):
        P = self.P; a = q['art']
        if a == 'schacht':
            r = np.hypot(P[..., 0] - q['x'], P[..., 1] - q['y']) - q['r']; return np.maximum(r + self.rausch * .5, -q['tief'] * u - P[..., 2]), None
        if a == 'gang':
            A, B = np.array(q['a'], np.float32), np.array(q['b'], np.float32); B = A + (B - A) * u; v = B - A; t = np.clip(((P - A) @ v) / max(1e-6, float(v @ v)), 0, 1); return np.linalg.norm(P - A - t[..., None] * v, axis=-1) - q['r'] * min(1, u * 5) + self.rausch * .4, None
        if a == 'raum':
            x1 = q['x0'] + .4 + (q['x1'] - q['x0'] - .4) * u; hoch = q['z0'] + (q['z1'] - q['z0']) * min(1, .5 + u * 1.6); f = _box(P, (q['x0'], -30, q['z0'] - 3), (x1, q['y1'], hoch), 1.3 * min(1, (x1 - q['x0']) / 3)) + self.rausch * .45
            return np.maximum(f, q['z0'] - P[..., 2]), q['z0']
        if a == 'mulde':
            t = q['tief'] * u; r = np.hypot(P[..., 0] - q['x'], P[..., 1] - q['y']) / q['r']; b = q['z'] - t * np.clip(1.25 - r ** 3 * 1.25, 0, 1) ** .7; return np.maximum(np.maximum(b - P[..., 2], P[..., 2] - q['z'] - 1.), (r - 1) * q['r']), None
        if a == 'loch':
            z = P[..., 2]; r = np.hypot(P[..., 0] - q['x'], P[..., 1] - q['y']) - q['r'] * u + self.rausch * .6 * np.clip(-z / .6, 0, 1); return np.maximum(r, q['z0'] - z), None
        raise ValueError(f'Unbekannter Hohlraum {a}')

    def setze(self, t):
        U = tuple(round(float(self.spur[q['id']](t)), 3) for q in self.L)
        if U == self.alt:
            return
        self.alt = U; from skimage.measure import marching_cubes
        F = np.full(self.P.shape[:3], .6, np.float32)
        for q, u in zip(self.L, U):
            if u > .004:
                F = np.minimum(F, self.feld(q, u)[0])
        F = np.clip(F, -.6, .6); G = np.full((121, 72, 60), -1e4, np.float32); G[:, 1:, :-1] = F       # vorn und oben Luft
        V, T, _, _ = marching_cubes(G, 0.); V = V * H + np.array([-XR, YV - H, -TIEF], np.float32); T = T[:, ::-1]
        a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; n = np.cross(b - a, c - a); l = np.linalg.norm(n, axis=1); T, n = T[l > 1e-9], n[l > 1e-9] / l[l > 1e-9][:, None]; m = V[T].mean(1)
        eben = ((np.abs(n[:, 2]) > .97) & (m[:, 2] > -.03)) | ((np.abs(n[:, 1]) > .97) & (m[:, 1] < YV + .03))
        me = bpy.data.meshes.new('Erdreich'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index', T.ravel().astype(np.int32)); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', ~eben); me.update(); me.materials.append(self.w.M.erdreich)
        alt = self.o.data; self.o.data = me; bpy.data.meshes.remove(alt)


def gelaende(w, HF, mat):
    """Oberfläche hinter dem Schnitt ohne den Kernbereich, dazu die Schnittwand links, rechts und darunter."""
    from .stadt import Bau
    n = N; g = np.arange(n + 1) * GR / n - GR / 2; X, Y = np.meshgrid(g, g, indexing='ij'); HF = np.pad(HF, (0, 1), mode='wrap'); HF = HF * np.clip((Y - 9) / 30, 0, 1)
    V = np.stack([X, Y, HF], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n), np.arange(n), indexing='ij'); mx, my = g[i] + ZELLE / 2, g[j] + ZELLE / 2; an = (my > YV) & ~((np.abs(mx) < XR) & (my < YH)); i, j = i[an], j[an]; k = i * (n + 1) + j
    q = Bau(); q.roh(V, np.stack([k, k + n + 1, k + n + 2, k + 1], 1), mat); w.obj('Gelaende', q.netz('Gelaende', w.M, glatt=(mat,)))
    q = Bau()
    for a, b, z0, z1 in ((-4000, -XR, -400, 0), (XR, 4000, -400, 0), (-XR, XR, -400, -TIEF)):
        q.tafel((a, YV, z0), (b - a, 0, 0), (0, 0, z1 - z0), 'erdreich')
    q.tafel((-4000, YV, -.02), (4000 - GR / 2, 0, 0), (0, 8000, 0), mat); q.tafel((GR / 2, YV, -.02), (4000, 0, 0), (0, 8000, 0), mat); q.tafel((-GR / 2, GR / 2, -.02), (GR, 0, 0), (0, 8000, 0), mat)
    w.obj('Schnittwand', q.netz('Schnittwand', w.M)); w.H = HF[:-1, :-1]


def material(M):
    """Rasenkante oben, darunter Erdschichten mit Steinen."""
    from .material import rgb
    from .teile import satt
    n, fertig = M.neu('erdreich'); pos = n.k('ShaderNodeNewGeometry').outputs['Position']; z = n.k('ShaderNodeSeparateXYZ', pos).outputs[2]; r = n.rausch(pos, .35, 4.); zz = n.m('ADD', z, n.m('MULTIPLY', n.m('SUBTRACT', r, .5), 1.7)); f = M.farben.get('erdschichten') or ((.115, .048, .018), (.30, .125, .042), (.50, .25, .085), (.36, .13, .055))
    c = rgb(f[0])
    for a, x in zip((-1.7, -5.2, -9.4), f[1:]):
        c = n.mix(n.stufe(n.m('MULTIPLY', zz, -1.), -a - .12, -a + .12), c, rgb(x))
    fein = n.rausch(pos, 2.2, 3.); c = n.mix(n.m('MULTIPLY', n.stufe(fein, .52, .75), .35), c, (.62, .36, .16, 1))
    v = n.k('ShaderNodeTexVoronoi', io={'Vector': pos, 'Scale': .42}).outputs['Distance']; gr = n.m('MULTIPLY', n.stufe(n.rausch(pos, .55, 1.), .46, .66), .20); c = n.mix(n.m('MULTIPLY', n.m('SUBTRACT', 1., n.stufe(n.m('SUBTRACT', v, gr), .0, .025)), .75), c, (.40, .27, .16, 1))
    a, b = M.farben.get('wiese') or (satt((.17, .36, .055)), satt((.28, .47, .09))); w = n.mix(n.stufe(n.rausch(pos, .10, 6.), .35, .65), rgb(a), rgb(b)); kante = n.stufe(n.m('ADD', z, n.m('MULTIPLY', n.rausch(pos, 1.6, 2.), .7)), -.02, .02); c = n.mix(kante, c, w)
    fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': c, 'Roughness': .95}).outputs[0])
