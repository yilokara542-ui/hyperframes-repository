"""Szenengenerierung: Türme, Brücken, Promenade, Bahn, Nebelnetze, Pflanzen, Gelände, Himmel. Einheit: Meter."""
import math
import random
import bpy
import numpy as np
from .material import Netz, rgb

P = 140.0          # Höhe der Promenade
ETAGE = 4.2
# Freigehaltene Kamerakorridore (Anfang, Ende, Radius): hier entstehen weder Türme noch Brücken
FREI = [((-30, -1130), (12, -600), 118), ((-440, -980), (-300, -770), 100), ((-70, -560), (-570, -1440), 105), ((520, -1140), (620, -620), 190), ((620, -620), (620, -619), 330), ((640, -900), (300, -900), 60)]


def abstand(p, a, b):
    p, a, b = (np.array(v, float) for v in (p, a, b)); r = b - a
    return float(np.linalg.norm(p - a - r * np.clip((p - a) @ r / max(r @ r, 1e-9), 0, 1)))


def frei(p, zugabe=0.):
    return all(abstand(p, a, b) > r + zugabe for a, b, r in FREI)


class Bau:
    """Sammelt Geometrie und macht daraus ein einziges Netz."""

    def __init__(self):
        self.V, self.F, self.M, self.UV, self.mats, self.n = [], [], [], [], [], 0

    def mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def roh(self, V, F, mat, UV=None):
        V, F = np.asarray(V, float), np.asarray(F, int)
        self.V.append(V); self.F.append(F + self.n); self.n += len(V)
        self.M.append(np.full(len(F), self.mi(mat)))
        self.UV.append(np.zeros((F.size, 2)) if UV is None else np.asarray(UV, float).reshape(-1, 2))
        return self

    def kiste(self, m, g, mat, rot=0.):
        x, y, z = [a / 2 for a in g]
        V = np.array([[sx * x, sy * y, sz * z] for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        c, s = math.cos(rot), math.sin(rot)
        V = V @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + np.array(m)
        return self.roh(V, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], mat)

    def rohr(self, a, b, r, mat, n=8, r2=None):
        a, b = np.array(a, float), np.array(b, float)
        w = b - a; w /= np.linalg.norm(w)
        u = np.cross(w, [0, 0, 1.] if abs(w[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(w, u)
        k = np.arange(n) * 2 * np.pi / n
        ring = np.cos(k)[:, None] * u + np.sin(k)[:, None] * v
        V = np.vstack([a + ring * r, b + ring * (r if r2 is None else r2), a, b])
        j = (np.arange(n) + 1) % n; i = np.arange(n)
        F = np.vstack([np.stack([i, j, j + n, i + n], 1), np.stack([j, i, i * 0 + 2 * n, i * 0 + 2 * n], 1), np.stack([i + n, j + n, i * 0 + 2 * n + 1, i * 0 + 2 * n + 1], 1)])
        return self.roh(V, F, mat)

    def tafel(self, o, u, v, mat):
        """Rechteck ab Ecke o mit Kanten u, v; UV in Metern."""
        o, u, v = (np.array(x, float) for x in (o, u, v))
        a, b = np.linalg.norm(u), np.linalg.norm(v)
        return self.roh([o, o + u, o + u + v, o + v], [[0, 1, 2, 3]], mat, [[0, 0], [a, 0], [a, b], [0, b]])

    def kugel(self, m, r, mat, n=12, st=(1, 1, 1)):
        th = np.linspace(0, np.pi, n // 2 + 1); ph = np.arange(n) * 2 * np.pi / n
        V = np.array([[math.sin(t) * math.cos(p) * st[0], math.sin(t) * math.sin(p) * st[1], math.cos(t) * st[2]] for t in th for p in ph]) * r + np.array(m)
        F = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(n // 2) for j in range(n)]
        return self.roh(V, F, mat)

    def netz(self, name, M, glatt=()):
        V, F, UV = np.vstack(self.V), np.vstack(self.F), np.vstack(self.UV)
        me = bpy.data.meshes.new(name)
        faces = []
        mats = np.concatenate(self.M)
        entartet = F[:, 2] == F[:, 3]
        faces = [f[:3].tolist() if e else f.tolist() for f, e in zip(F, entartet)]
        me.from_pydata(V, [], faces)
        maske = np.ones(F.size, bool); maske[3::4] = ~entartet
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', UV[maske].ravel())
        for m in self.mats:
            me.materials.append(getattr(M, m))
        me.polygons.foreach_set('material_index', mats.astype(np.int32))
        if glatt:
            gi = [self.mats.index(g) for g in glatt if g in self.mats]
            me.polygons.foreach_set('use_smooth', np.isin(mats, gi))
        return me


# ---------------------------------------------------------------- Türme

def _umriss(art, w, h01, n=64):
    """Grundriss bei relativer Höhe h01 (0..1)."""
    a = np.arange(n) * 2 * np.pi / n
    if art == 'twist':
        e, tw, sk = 4.5, h01 * 1.9, 1 - .30 * h01 ** 1.5
    elif art == 'spindel':
        e, tw, sk = 2., 0, .74 + .34 * math.sin(math.pi * min(1, .15 + h01 * .72)) - .42 * max(0, h01 - .72) ** 1.1 * 2.2
    elif art == 'dreieck':
        r = w * (1 + .13 * np.cos(3 * a)) * (1 - .38 * h01 ** 2)
        t = a + h01 * .9
        return np.stack([r * np.cos(t), r * np.sin(t)], 1)
    elif art == 'stufen':
        e, tw, sk = 7., 0, 1 - .17 * math.floor(h01 * 4.2)
    elif art == 'nadel':
        e, tw, sk = 2., 0, .62 * (1 - .75 * h01) + .06
    elif art == 'welle':
        e, tw, sk = 3., 0, 1 - .12 * h01 + .09 * math.sin(h01 * 13)
    else:  # garten
        e, tw, sk = 5.5, 0, 1 - .06 * h01
    c, s = np.cos(a), np.sin(a)
    r = w * sk / (np.abs(c) ** e + np.abs(s) ** e) ** (1 / e)
    f = 1.25 if art in ('garten', 'stufen') else 1.
    x, y = r * c * f, r * s
    ct, st = math.cos(tw), math.sin(tw)
    return np.stack([x * ct - y * st, x * st + y * ct], 1)


def turm(M, art, hoehe, w, glas, rng, tief=120):
    """Turm mit echten Geschossdecken, Himmelsgärten, Lisenen und Dachaufbau. Reicht `tief` Meter unter z=0."""
    b = Bau()
    E = int((hoehe + tief) / ETAGE)
    n = 64
    i, j = np.arange(n), (np.arange(n) + 1) % n
    grt = {'garten': 13, 'stufen': 17, 'welle': 19, 'twist': 21}.get(art, 24)
    baeume = []
    for e in range(E):
        z = e * ETAGE - tief
        h = max(0, z / hoehe)
        R = _umriss(art, w, h)
        offen = e % grt in (0, 1) and z > 25 and h < .93
        ein = 1. - (6. if offen else .55) / w
        G = R * ein
        s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(G, -1, 0) - G, axis=1))]
        V = np.vstack([np.c_[G, np.full(n, z)], np.c_[G, np.full(n, z + ETAGE)]])
        uv = np.stack([np.stack([s[:-1], i * 0 + e * ETAGE], 1), np.stack([s[1:], i * 0 + e * ETAGE], 1),
                       np.stack([s[1:], i * 0 + (e + 1) * ETAGE], 1), np.stack([s[:-1], i * 0 + (e + 1) * ETAGE], 1)], 1)
        b.roh(V, np.stack([i, j, j + n, i + n], 1), glas, uv)
        if e % grt != 1 or h >= .93 or z <= 25:       # Geschossdecke mit sichtbarer Kante
            A, I = R * (1.012 if e % grt == 0 else 1.), R * (1 - 7. / w)
            z0, z1 = z - .42, z + .12
            V = np.vstack([np.c_[I, np.full(n, z0)], np.c_[A, np.full(n, z0)], np.c_[A, np.full(n, z1)], np.c_[I, np.full(n, z1)]])
            F = np.vstack([np.stack([i + k * n, j + k * n, j + (k + 1) * n, i + (k + 1) * n], 1)[:, ::-1] for k in range(3)])
            b.roh(V, F[:, ::-1], 'beton' if e % grt == 0 else 'kante')
        if e % grt == 0 and offen:
            for k in range(0, n, 5):
                p = R[k] * (1 - 3.2 / w)
                baeume.append((p[0], p[1], z + .12))
    # Lisenen
    if art in ('garten', 'stufen', 'dreieck', 'welle'):
        schritt = 4 if art != 'dreieck' else 8
        Rs = [(e * ETAGE - tief, _umriss(art, w, max(0, (e * ETAGE - tief) / hoehe)) * 1.006) for e in range(0, E + 1, 3)]
        for k in range(0, n, schritt):
            for (z0, r0), (z1, r1) in zip(Rs, Rs[1:]):
                a, c = r0[k], r1[k]
                q = a / np.linalg.norm(a); t = np.array([-q[1], q[0]]) * .22
                V = [[*(a - t), z0], [*(a + t), z0], [*(a + t + q * .7), z0], [*(a - t + q * .7), z0], [*(c - t), z1], [*(c + t), z1], [*(c + t + q * .7), z1], [*(c - t + q * .7), z1]]
                b.roh(V, [[1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'gold' if art == 'dreieck' else 'kante')
    # Dach
    zt = E * ETAGE - tief
    R = _umriss(art, w, zt / hoehe)
    V = np.vstack([np.c_[R, np.full(n, zt)], [[0, 0, zt]]])
    b.roh(V, np.stack([i, j, i * 0 + n, i * 0 + n], 1), 'beton')
    for k in range(n):
        a, c = R[k], R[(k + 1) % n]
        b.roh([[*a, zt], [*c, zt], [*c, zt + 2.2], [*a, zt + 2.2]], [[0, 1, 2, 3]], 'beton')
    rr = np.linalg.norm(R, axis=1).min()
    if art in ('nadel', 'spindel'):
        b.rohr((0, 0, zt), (0, 0, zt + hoehe * .20), rr * .30, 'metall', 12, .15)
        for q in (.35, .62):
            z = hoehe * q
            r = np.linalg.norm(_umriss(art, w, q), axis=1).max() * 1.28
            for dz, rm in ((0, 1.), (4.2, 1.)):
                b.rohr((0, 0, z + dz), (0, 0, z + dz + .7), r * rm, 'beton', 48)
            b.rohr((0, 0, z + .7), (0, 0, z + 4.2), r * .95, 'glas_b', 48)
    else:
        for _ in range(3):
            x, y = rng.uniform(-.4, .4) * rr, rng.uniform(-.4, .4) * rr
            b.kiste((x, y, zt + 2.5), (rng.uniform(5, 10), rng.uniform(5, 9), 5), 'beton')
        b.rohr((0, 0, zt), (0, 0, zt + rng.uniform(18, 46)), .5, 'metall', 8, .08)
        for k in range(0, n, 6):
            baeume.append((R[k][0] * .74, R[k][1] * .74, zt))
    return b.netz(f'Turm_{art}', M), baeume


# ---------------------------------------------------------------- Kleinteile

def baum(M, seed):
    """Baum aus Stamm, Ästen und mehreren Tausend Einzelblättern."""
    r = np.random.default_rng(seed); b = Bau()
    H = r.uniform(5.2, 7.5)
    b.rohr((0, 0, 0), (.1, .05, H * .5), .16, 'stamm', 8, .10)
    zentren = []
    for k in range(9):
        a = k * 2.4 + r.uniform(-.4, .4); q = r.uniform(.5, 1.7)
        z = np.array([math.cos(a) * q, math.sin(a) * q, H * r.uniform(.52, .95)])
        b.rohr((.1, .05, H * .45), z, .07, 'stamm', 5, .025); zentren.append((z, r.uniform(.75, 1.25)))
    pts = []
    for z, rad in zentren:
        d = r.normal(size=(330, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
        pts.append(z + d * rad * r.uniform(.45, 1., (330, 1)) ** .5 * [1, 1, .72])
    p = np.vstack(pts); m = len(p)
    u = r.normal(size=(m, 3)); u /= np.linalg.norm(u, axis=1)[:, None]
    v = np.cross(u, r.normal(size=(m, 3))); v /= np.linalg.norm(v, axis=1)[:, None]
    g = r.uniform(.08, .16, (m, 1))
    V = np.stack([p - u * g, p + v * g * .55, p + u * g, p - v * g * .55], 1).reshape(-1, 3)
    b.roh(V, np.arange(4 * m).reshape(-1, 4), 'laub')
    return b.netz(f'Baum_{seed}', M)


def strauch(M, seed):
    r = np.random.default_rng(seed); b = Bau(); m = 900
    d = r.normal(size=(m, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d[:, 2] = np.abs(d[:, 2])
    p = d * [1.5, .55, .75] * r.uniform(.6, 1, (m, 1))
    u = r.normal(size=(m, 3)); u /= np.linalg.norm(u, axis=1)[:, None]
    v = np.cross(u, r.normal(size=(m, 3))); v /= np.linalg.norm(v, axis=1)[:, None]
    g = r.uniform(.05, .10, (m, 1))
    b.roh(np.stack([p - u * g, p + v * g * .5, p + u * g, p - v * g * .5], 1).reshape(-1, 3), np.arange(4 * m).reshape(-1, 4), 'laub')
    return b.netz('Strauch', M)


def gelaender(b, x, y0, y1, z, mat_oben='metall'):
    b.tafel((x, y0, z + .12), (0, y1 - y0, 0), (0, 0, .98), 'klarglas')
    b.kiste((x, (y0 + y1) / 2, z + 1.15), (.09, y1 - y0, .06), mat_oben)
    b.kiste((x, (y0 + y1) / 2, z + .07), (.16, y1 - y0, .14), 'dunkel')
    for y in np.arange(y0 + 1, y1, 2.):
        b.kiste((x, y, z + .6), (.05, .05, 1.1), 'metall')


def promenade_modul(M, L=24.):
    """24 m Hochstraße: Gehweg, Radweg, Grünstreifen, Bänke, Laternen, Tragwerk, Bahntrasse."""
    b = Bau()
    b.kiste((0, L / 2, -.35), (28, L, .7), 'beton')
    b.tafel((-13.6, 0, .012), (27.2, 0, 0), (0, L, 0), 'pflaster')
    b.tafel((6.2, 0, .024), (3.4, 0, 0), (0, L, 0), 'radweg')
    b.kiste((6.1, L / 2, .03), (.12, L, .05), 'weiss'); b.kiste((9.7, L / 2, .03), (.12, L, .05), 'weiss')
    for y in (3, 9, 15, 21):
        b.kiste((7.9, y, .028), (.10, 2.4, .012), 'weiss')
    for x in (-13.8, 13.8):
        gelaender(b, x, 0, L, 0)
    for x in (-5.4, 4.2):
        b.kiste((x, 7, .28), (1.9, 9, .55), 'beton'); b.kiste((x, 7, .50), (1.6, 8.7, .14), 'erde')
        b.kiste((x - (1.6 if x > 0 else -1.6), 17.5, .46), (.62, 2.8, .09), 'holz')
        for dy in (-1.1, 1.1):
            b.kiste((x - (1.6 if x > 0 else -1.6), 17.5 + dy, .21), (.5, .12, .42), 'dunkel')
        b.rohr((x, 20.5, 0), (x, 20.5, 5.6), .075, 'dunkel', 8, .05)
        b.kiste((x - .55, 20.5, 5.62), (1.5, .22, .10), 'dunkel'); b.kiste((x - .65, 20.5, 5.555), (1.1, .16, .04), 'licht')
    for y in (0, 12):                                    # Fachwerk darunter
        b.kiste((0, y + 6, -4.2), (2.2, 12, .9), 'beton')
        for s in (-1, 1):
            b.rohr((s * 12.5, y + 6, -.7), (s * .8, y + 6, -4.2), .28, 'beton', 8)
            b.rohr((s * 12.5, y, -.7), (s * .8, y + 6, -4.2), .16, 'metall', 6); b.rohr((s * 12.5, y + 12, -.7), (s * .8, y + 6, -4.2), .16, 'metall', 6)
    b.kiste((18.2, L / 2, 5.6), (1.1, L, 1.3), 'beton')   # Bahntrasse
    b.kiste((18.2, L / 2, 6.3), (.5, L, .12), 'metall')
    b.rohr((14, 1, -2.2), (18.2, 1, 5.), .42, 'beton', 10); b.kiste((13.6, 1, -1.4), (2.2, 1.4, 2.), 'beton')
    return b.netz('Promenade', M)


def bruecke_modul(M, L=6., B=12.):
    b = Bau()
    b.kiste((0, L / 2, -.3), (B, L, .6), 'beton'); b.tafel((-B / 2 + .3, 0, .012), (B - .6, 0, 0), (0, L, 0), 'pflaster')
    for x in (-B / 2 + .15, B / 2 - .15):
        gelaender(b, x, 0, L, 0)
        b.kiste((x - math.copysign(.75, x), L / 2, .22), (.8, L - .5, .44), 'beton'); b.kiste((x - math.copysign(.75, x), L / 2, .42), (.6, L - .7, .08), 'gruen')
    for s in (-1, 1):
        b.rohr((s * B * .44, 0, -.6), (s * B * .16, L / 2, -3.4), .17, 'metall', 6); b.rohr((s * B * .44, L, -.6), (s * B * .16, L / 2, -3.4), .17, 'metall', 6)
        b.rohr((s * B * .16, 0, -3.4), (s * B * .16, L, -3.4), .24, 'metall', 8)
        b.kiste((s * B * .46, L / 2, -.64), (.12, L, .05), 'licht')
    b.rohr((-B * .16, L / 2, -3.4), (B * .16, L / 2, -3.4), .16, 'metall', 6)
    return b.netz('Bruecke', M)


def bahn_wagen(M, L=17.):
    """Schwebebahnwagen mit abgerundetem Querschnitt, Fensterband und beleuchtetem Innenraum."""
    b = Bau()
    n = 28; a = np.arange(n) * 2 * np.pi / n
    e = 3.6
    r = 1 / (np.abs(np.cos(a)) ** e + np.abs(np.sin(a)) ** e) ** (1 / e)
    q = np.stack([1.5 * r * np.cos(a), 1.62 * r * np.sin(a)], 1)
    ys = np.r_[0, .25, .7, 1.4, np.linspace(1.7, L - 1.7, 8), L - 1.4, L - .7, L - .25, L]
    sk = np.r_[.55, .80, .93, 1, np.ones(8), 1, .93, .80, .55]
    for k in range(len(ys) - 1):
        for i in range(n):
            j = (i + 1) % n
            zz = (q[i, 1] + q[j, 1]) / 2; seit = abs(q[i, 0] + q[j, 0]) / 2 > 1.2
            fen = -.35 < zz < 1.05 and seit and (3 < k < len(ys) - 4 or k in (3, len(ys) - 4))
            V = [[q[i, 0] * sk[k], ys[k], q[i, 1] * sk[k]], [q[j, 0] * sk[k], ys[k], q[j, 1] * sk[k]], [q[j, 0] * sk[k + 1], ys[k + 1], q[j, 1] * sk[k + 1]], [q[i, 0] * sk[k + 1], ys[k + 1], q[i, 1] * sk[k + 1]]]
            b.roh(V, [[3, 2, 1, 0]], 'klarglas' if fen else ('orange' if -.62 < zz < -.35 and seit else 'weiss'))
    for y, s in ((0, .55), (L, .55)):
        b.roh(np.vstack([np.c_[q[:, 0] * s, np.full(n, y), q[:, 1] * s], [[0, y, 0]]]), [[i, (i + 1) % n, n, n] for i in range(n)], 'scheibe')
    b.kiste((0, L / 2, -1.05), (2.6, L - 1.2, .1), 'dunkel'); b.kiste((0, L / 2, 1.38), (.5, L - 3, .05), 'licht')
    for y in np.arange(3, L - 2, 2.):
        b.rohr((.7, y, -1), (.7, y, 1.4), .03, 'metall', 6)
    b.kiste((0, L / 2, -1.85), (1.7, L - 3, .55), 'dunkel')
    return b.netz('Bahn', M, glatt=('weiss', 'orange'))


def netz_feld(M, B, H):
    """Nebelnetz zwischen zwei Türmen: Rahmen, Gewebe, Sammelrinne."""
    b = Bau(); fe = 8.
    b.tafel((0, 0, 0), (0, B, 0), (0, 0, H), 'netz')
    for z in np.arange(0, H + .1, 12):
        b.rohr((0, 0, z), (0, B, z), .20, 'metall', 6)
    for y in np.arange(0, B + .1, fe):
        b.rohr((0, y, 0), (0, y, H), .14, 'metall', 6)
    b.kiste((0, B / 2, -.5), (1.6, B, .15), 'metall')
    for s in (-1, 1):
        b.kiste((s * .8, B / 2, -.15), (.1, B, .8), 'metall')
    b.tafel((-.75, 0, -.12), (1.5, 0, 0), (0, B, 0), 'wasser')
    return b.netz('Nebelnetz', M)


def drohne(M):
    b = Bau()
    b.kugel((0, 0, 0), 1., 'weiss', 24, (1.5, 3.3, 1.0)); b.kugel((0, -1.1, .32), 1., 'scheibe', 20, (1.18, 1.9, .85))
    for x in (-2.7, 2.7):
        for y in (-1.8, 2.):
            b.rohr((x, y, .1), (x, y, .45), 1.15, 'dunkel', 20); b.kiste((x / 2, y, .2), (2.7, .3, .16), 'metall')
    return b.netz('Drohne', M, glatt=('weiss', 'scheibe'))


# ---------------------------------------------------------------- Gelände

def _wolkenhoehe(n, groesse, seed):
    """Kachelbares Wolkenmeer aus überlagerten Kuppeln (Blumenkohl-Struktur)."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed)
    g = np.arange(n) * groesse / n
    X = np.stack(np.meshgrid(g, g, indexing='ij'), -1).reshape(-1, 2)
    H = np.zeros(len(X))
    for rad, amp in ((560, 40), (230, 46), (105, 40), (48, 21), (22, 9), (11, 3.5)):
        m = int((groesse / rad) ** 2 * 1.5)
        pts = r.uniform(0, groesse, (m, 2)); hh = r.uniform(.45, 1., m)
        d, i = cKDTree(pts, boxsize=groesse).query(X, k=3)
        H += amp * (np.sqrt(np.clip(1 - (d / (rad * 1.05)) ** 2, 0, 1)) * hh[i]).max(1)
    H = H.reshape(n, n)
    return H - np.percentile(H, 80)


def _relief(n, groesse, seed, rau=2.2):
    r = np.random.default_rng(seed)
    f = np.fft.fftfreq(n) * n; k = np.hypot(*np.meshgrid(f, f)); k[0, 0] = 1
    h = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * np.where(k > 1.5, k ** (-rau), 0)).real
    return h / h.std()


def flaeche(name, H, groesse, mat, M):
    n = H.shape[0]; H = np.pad(H, (0, 1), mode='wrap')
    g = np.arange(n + 1) * groesse / n - groesse / 2
    X, Y = np.meshgrid(g, g, indexing='ij')
    V = np.stack([X, Y, H], -1).reshape(-1, 3)
    i = (np.arange(n)[:, None] * (n + 1) + np.arange(n)).ravel()
    F = np.stack([i, i + n + 1, i + n + 2, i + 1], 1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32))
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32))
    me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    me.update(); me.validate()
    me.materials.append(getattr(M, mat))
    return me


# ---------------------------------------------------------------- Stadt

class Stadt:
    ARTEN = ('twist', 'garten', 'dreieck', 'spindel', 'stufen', 'welle', 'nadel')

    def __init__(self, M, umg, seed=1):
        self.M, self.u, self.rng, self.takt = M, umg, random.Random(seed), []
        self.szene = bpy.context.scene
        self.sam = bpy.data.collections.new('Stadt'); self.szene.collection.children.link(self.sam)
        self.baeume = [baum(M, s) for s in range(3)]; self.strauch = strauch(M, 9)
        self.brm, self.prm, self.wagen, self.drm = bruecke_modul(M), promenade_modul(M), bahn_wagen(M), drohne(M)
        self.himmel(); self.boden(seed); self.tuerme(); self.promenade(); self.bruecken(); self.netze(); self.verkehr(); self.gewoelbe()

    def setz(self, me, p=(0, 0, 0), rz=0., sk=1., name=None):
        o = bpy.data.objects.new(name or me.name, me)
        o.location = p; o.rotation_euler[2] = rz; o.scale = (sk,) * 3 if np.isscalar(sk) else sk
        self.sam.objects.link(o)
        return o

    def himmel(self):
        u = self.u
        w = bpy.data.worlds.new('Himmel'); self.szene.world = w; w.use_nodes = True
        nt = w.node_tree; nt.nodes.clear(); n = Netz(nt)
        d = n.k('ShaderNodeTexCoord').outputs['Generated']
        z = n.k('ShaderNodeSeparateXYZ', d).outputs[2]
        hz = n.m('POWER', n.m('SUBTRACT', 1., n.m('MAXIMUM', z, 0.)), 4.2)
        c = n.mix(hz, rgb(u['zenit']), rgb(u['horizont']))
        s = u['sonne_richtung']
        dk = n.k('ShaderNodeVectorMath', d, s, operation='DOT_PRODUCT'); self.M.sonnen_eingaenge.append((dk.inputs[1], 1))
        dot = n.m('MAXIMUM', dk.outputs['Value'], 0.)
        c = n.mix(n.m('MULTIPLY', n.m('POWER', dot, 6.), .55), c, rgb(u['dunst_sonne']))
        if u['name'] in ('wolken', 'megastadt', 'meer'):        # Schleierwolken
            v = n.k('ShaderNodeVectorMath', d, n.k('ShaderNodeCombineXYZ', *[n.m('ADD', n.m('MAXIMUM', z, 0.), .12)] * 3).outputs[0], operation='DIVIDE').outputs[0]
            v = n.k('ShaderNodeVectorMath', v, (1., .32, 0.), operation='MULTIPLY').outputs[0]
            ci = n.m('MULTIPLY', n.stufe(n.rausch(v, 1.1, 8., .62), .50, .82), n.stufe(z, .03, .30))
            c = n.mix(n.m('MULTIPLY', ci, .6), c, rgb([min(1.3, x * 1.25 + .06) for x in u['horizont']]))
        c = n.mix(n.stufe(z, -.02, .035), rgb(u['dunst']), c)
        lp = n.k('ShaderNodeLightPath').outputs['Is Camera Ray']
        st = n.m('ADD', n.m('MULTIPLY', lp, 1. - u['himmel']), u['himmel'])
        sonne = n.m('MULTIPLY', n.m('GREATER_THAN', dot, .99975), n.m('MULTIPLY', lp, 3. if u['name'] not in ('unterwasser', 'untergrund') else 0.))
        em = n.k('ShaderNodeAddShader', n.k('ShaderNodeBackground', c, st).outputs[0], n.k('ShaderNodeBackground', rgb([x ** .6 for x in u['sonne']]), sonne).outputs[0])
        o = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(em.outputs[0], o.inputs[0])
        w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 256
        L = bpy.data.lights.new('Sonne', 'SUN'); L.energy = u['kraft']; L.color = u['sonne']; L.angle = math.radians(.9)
        so = bpy.data.objects.new('Sonne', L); self.sam.objects.link(so)
        self.sonne_obj = so; self.sonne(u['azimut'], u['hoehe'])

    def sonne(self, azimut, hoehe):
        """Stellt die Sonne für eine Einstellung; Licht, Himmel und Dunst drehen sich gemeinsam."""
        from mathutils import Vector
        h, a = math.radians(hoehe), math.radians(azimut)
        s = (math.cos(h) * math.sin(a), math.cos(h) * math.cos(a), math.sin(h)); self.u['sonne_richtung'] = s
        for e, vz in self.M.sonnen_eingaenge:
            e.default_value = tuple(vz * x for x in s)
        self.sonne_obj.rotation_euler = Vector(s).to_track_quat('Z', 'Y').to_euler()

    def boden(self, seed):
        b, M = self.u['boden'], self.M
        if b == 'wolke':
            me = flaeche('Wolken', _wolkenhoehe(860, 3200., seed), 3200., 'wolke', M)
            ob = [self.setz(me, (x * 3200, y * 3200, 0)) for x in (-1, 0, 1) for y in (-1, 0, 1)]
            pos = [tuple(o.location) for o in ob]
            self.takt.append(lambda t: [setattr(o, 'location', (p[0] + 5. * t, p[1] + 2.5 * t, p[2])) for o, p in zip(ob, pos)])
        elif b == 'wasser':
            self.setz(flaeche('Meer', np.zeros((8, 8)), 14000., 'wasser', M))
        elif b == 'stadt':
            self.setz(flaeche('Grund', np.zeros((8, 8)), 14000., 'asphalt', M))
            rng = self.rng; bl = []
            for k in range(7):
                q = Bau(); w, d, h = rng.uniform(13, 24), rng.uniform(13, 24), rng.uniform(16, 95)
                g = rng.choice(('glas_a', 'glas_b', 'glas_c'))
                for x0, y0, dx, dy in ((-w, -d, 2 * w, 0), (w, -d, 0, 2 * d), (w, d, -2 * w, 0), (-w, d, 0, -2 * d)):
                    q.tafel((x0, y0, 0), (dx, dy, 0), (0, 0, h), g)
                q.kiste((0, 0, h + .6), (2 * w + 1, 2 * d + 1, 1.2), 'beton'); q.kiste((w * .3, 0, h + 3), (8, 7, 5), 'beton')
                q.kiste((0, 0, .15), (2 * w + 10, 2 * d + 10, .3), 'pflaster')
                bl.append(q.netz(f'Block{k}', M))
            for x in range(-26, 27):
                for y in range(-26, 27):
                    if rng.random() < .93 and not (-90 < x * 72 + 36 < 70 and -1130 < y * 72 + 36 < -790):      # Schneise für die Eröffnungsfahrt
                        self.setz(rng.choice(bl), (x * 72 + 36, y * 72 + 36, 0), rng.choice((0, math.pi / 2, math.pi)))
        else:
            H = _relief(420, 0, seed)
            H = {'sand': H * 14 - 6, 'mars': np.sign(H) * np.abs(H) ** 1.4 * 32 - 14, 'fels': H * 26 - 20}[b]
            me = flaeche('Gelaende', H, 3600., b, M)
            for x in (-1, 0, 1):
                for y in (-1, 0, 1):
                    self.setz(me, (x * 3600, y * 3600, 0))
            if self.u.get('decke'):
                H2 = np.abs(_relief(420, 0, seed + 5, 1.9)) ** 1.6 * -210 + 40          # Felsdecke mit hängenden Zapfen
                g = np.linspace(-1800, 1800, H2.shape[0]); X, Y = np.meshgrid(g, g); H2 = np.where(np.hypot(X, Y) < 1500, np.maximum(H2, -140), H2)     # über der Stadt Platz für die Kamera
                me2 = flaeche('Decke', H2, 3600., 'fels', M)
                for x in (-1, 0, 1):
                    for y in (-1, 0, 1):
                        self.setz(me2, (x * 3600, y * 3600, 760))
                # Höhlendecke darf die Hauptlichtquelle nicht verdecken
                for o in list(self.sam.objects):
                    if o.name.startswith('Decke'):
                        o.visible_shadow = False; o.visible_diffuse = False

    def tuerme(self):
        rng, M = self.rng, self.M
        self.typen = []
        for k in range(12):
            art = self.ARTEN[k % 7]
            h = rng.uniform(300, 470) if k < 7 else rng.uniform(210, 330)
            w = rng.uniform(19, 25) if art != 'nadel' else 21
            self.typen.append((*turm(M, art, h, w, ('glas_a', 'glas_b', 'glas_c')[(k + k // 7) % 3], rng), h, w))
        self.orte = []
        ys = [90, 200, 310, 420]
        folge = [0, 1, 3, 2, 5, 4, 0, 6, 1, 2, 4, 5, 3, 0, 1, 2]
        k = 0
        for y in [-q for q in ys] + ys:
            for x in (-64, 64):
                self.orte.append((x, y, folge[k % 16], 'held')); k += 1
        punkte = [(o[0], o[1]) for o in self.orte]
        versuche = 0
        while len(self.orte) < 230 and versuche < 20000:
            versuche += 1
            r = 1750 * rng.random() ** .62; a = rng.uniform(0, 2 * math.pi)
            x, y = r * math.cos(a), r * math.sin(a)
            if abs(x) < 125 and abs(y) < 640 or not frei((x, y)):       # freier Raum für Schwing-Szene
                continue
            if any(math.hypot(x - p[0], y - p[1]) < 76 + r * .022 for p in punkte):
                continue
            punkte.append((x, y)); self.orte.append((x, y, rng.randrange(12), 'rand'))
        self.turm_obj = []; self.hoch = []
        for x, y, t, rolle in self.orte:
            me, bm, h, w = self.typen[t]
            f = 1. if rolle == 'held' else max(.55, 1.12 - math.hypot(x, y) / 2600) * rng.uniform(.8, 1.12)
            self.hoch.append(h * f)
            rz = 0. if rolle == 'held' else rng.uniform(0, 6.28)
            self.turm_obj.append(self.setz(me, (x, y, 0), rz, (1, 1, f)))
            if rolle == 'held':
                for p in bm:
                    if p[2] > 20 and self.u['name'] not in ('unterwasser', 'mars'):
                        self.setz(rng.choice(self.baeume), (x + p[0], y + p[1], p[2]), rng.uniform(0, 6.28), rng.uniform(.38, .55), 'Himmelsgarten')

    def strecke(self, a, b, z, luft=9., breite=1.):
        """Brücke zwischen zwei Punkten aus 6-m-Segmenten. Gibt Objekte samt Endlage zurück."""
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); r = (b - a) / L
        rz = math.atan2(r[1], r[0]) - math.pi / 2; aus = []
        n = int((L - 2 * luft) / 6); start = (L - n * 6) / 2
        for k in range(n):
            p = a + r * (start + k * 6); aus.append(self.setz(self.brm, (p[0], p[1], z), rz, (breite, 1, 1)))
        return aus

    def bruecken(self):
        rng = self.rng; self.brueck = []
        idx = [i for i, o in enumerate(self.orte)]
        fertig = set()
        for i in idx:
            x, y, _, rolle = self.orte[i]
            if math.hypot(x, y) > 1150:
                continue
            nah = sorted(idx, key=lambda j: math.hypot(self.orte[j][0] - x, self.orte[j][1] - y))[1:4]
            for j in nah[:2 if rng.random() < .75 else 3]:
                k = (min(i, j), max(i, j))
                X, Y = self.orte[j][:2]
                if k in fertig or (rolle == 'held' and self.orte[j][3] == 'held') or math.hypot(X - x, Y - y) > 175:
                    continue
                fertig.add(k); z = rng.choice([h for h in (70, 104, 146, 188, 222) if h < .62 * min(self.hoch[i], self.hoch[j])] or [48])
                if not all(frei((x + (X - x) * q, y + (Y - y) * q), 12) for q in (.15, .5, .85)):
                    continue
                self.strecke((x, y), (X, Y), z); self.brueck.append(((x, y), (X, Y), z))
        for y, z in ((90, 232), (-200, 216), (310, 258), (-420, 240)):      # Querbrücken über der Promenade
            self.strecke((-64, y), (64, y), z); self.brueck.append(((-64, y), (64, y), z))

    def promenade(self):
        rng = self.rng
        for k in range(-20, 20):
            y = k * 24.
            if -36 < y + 12 < 36:
                continue
            self.setz(self.prm, (0, y, P))
            for x in (-5.4, 4.2):
                for dy in (4.2, 9.6):
                    self.setz(rng.choice(self.baeume), (x, y + dy, P + .5), rng.uniform(0, 6.28), rng.uniform(.8, 1.1))
                self.setz(self.strauch, (x, y + 7, P + .5), math.pi / 2, 1.05)
        M, b = self.M, Bau()                                                # Platz mit Wasserbecken
        n = 72; R0, R1 = 38., 13.
        b.rohr((0, 0, -1.2), (0, 0, 0), R0, 'beton', n)
        a = np.arange(n) * 2 * np.pi / n; i, j = np.arange(n), (np.arange(n) + 1) % n
        b.roh(np.vstack([np.c_[np.cos(a) * R0, np.sin(a) * R0, a * 0 + .012], np.c_[np.cos(a) * R1, np.sin(a) * R1, a * 0 + .012]]), np.stack([i, j, j + n, i + n], 1), 'pflaster')
        for r, h in ((13.9, .48), (13., .48)):
            b.roh(np.vstack([np.c_[np.cos(a) * r, np.sin(a) * r, a * 0], np.c_[np.cos(a) * r, np.sin(a) * r, a * 0 + h]]), np.stack([i, j, j + n, i + n], 1), 'beton')
        b.roh(np.vstack([np.c_[np.cos(a) * 13.9, np.sin(a) * 13.9, a * 0 + .48], np.c_[np.cos(a) * 13., np.sin(a) * 13., a * 0 + .48]]), np.stack([i, j, j + n, i + n], 1), 'holz')
        b.roh(np.vstack([np.c_[np.cos(a) * 13., np.sin(a) * 13., a * 0 + .30], [[0, 0, .30]]]), np.stack([i, j, i * 0 + n, i * 0 + n], 1), 'wasser')
        for r, z, h, tief in ((4.6, .1, 1.0, .75), (2.9, 1.1, 1.0, .95), (1.4, 2.1, .9, .85)):     # Kaskade: hier kommt das Wolkenwasser an
            b.rohr((0, 0, z), (0, 0, z + h), r * .35, 'beton', 40, r); b.rohr((0, 0, z + h), (0, 0, z + h + .05), r * .97, 'wasser', 40)
            b.rohr((0, 0, z + h - tief), (0, 0, z + h + .02), r * 1.05, 'wasserfall', 48, r * 1.01)
        self.setz(b.netz('Platz', M), (0, 0, P + .03))
        g = Bau()
        for k in range(n):
            w = a[k] + math.pi / n
            if min(abs(math.sin(w)), 1) > .93:
                continue
            p, q = [np.array([math.cos(v), math.sin(v), 0]) * (R0 - .3) for v in (a[k], a[k] + 2 * math.pi / n)]
            g.tafel(p + [0, 0, .12], q - p, (0, 0, .98), 'klarglas'); g.rohr(p + [0, 0, 1.13], q + [0, 0, 1.13], .05, 'metall', 6); g.rohr(p, p + [0, 0, 1.1], .03, 'metall', 6)
        self.setz(g.netz('Platzgelaender', M), (0, 0, P))
        for k in range(14):
            w = k * 2 * math.pi / 14 + .22
            if abs(math.sin(w)) < .9:
                self.setz(rng.choice(self.baeume), (math.cos(w) * 27, math.sin(w) * 27, P), rng.uniform(0, 6), rng.uniform(.95, 1.25))
        tr = Bau(); tr.kiste((18.2, 0, 5.6), (1.1, 100, 1.3), 'beton'); tr.kiste((18.2, 0, 6.3), (.5, 100, .12), 'metall')
        self.setz(tr.netz('Trasse', M), (0, 0, P))
        q = Bau(); q.kiste((0, 0, -.35), (44, 17, .7), 'beton'); q.tafel((-22, -8.5, .013), (44, 0, 0), (0, 17, 0), 'pflaster')
        for y in (-8.4, 8.4):
            q.kiste((0, y, .6), (44, .08, 1.1), 'klarglas'); q.kiste((0, y, 1.15), (44, .1, .06), 'metall')
        qm = q.netz('Vorplatz', M)
        for x, y, _, rolle in self.orte[:16]:
            self.setz(qm, (math.copysign(35.8, x), y, P - .004))
        s = Bau()
        for sx in (-1, 1):
            for sy in (-1, 1):
                s.rohr((sx * 9, 0, -2), (sx * 20, sy * 26, -P - 60), 1.5, 'beton', 16, 2.6)
        sm = s.netz('Pylon', M)
        for y in (-365, -255, -145, 145, 255, 365):
            self.setz(sm, (0, y, P))

    def gewoelbe(self):
        """Glasgewölbe über Promenade und Platz: nur dort, wo Menschen draußen nicht atmen könnten."""
        if self.u['name'] not in ('unterwasser', 'mars'):
            return
        n = 22; a = np.linspace(0, math.pi, n + 1); b = Bau(); r, h = 14.4, 11.5
        for i in range(n):
            p, q = (np.array([math.cos(w) * r, 0, math.sin(w) * h]) for w in (a[i], a[i + 1]))
            b.tafel(p, (0, 24, 0), q - p, 'klarglas')
            for y in (0, 8, 16):
                b.rohr(p + [0, y, 0], q + [0, y, 0], .13, 'metall', 6)
            if i % 3 == 0:
                b.rohr(p, p + [0, 24, 0], .08, 'metall', 6)
        me = b.netz('Gewoelbe', self.M)
        for k in range(-20, 20):
            if not -36 < k * 24 + 12 < 36:
                self.setz(me, (0, k * 24., P))
        k = Bau(); R, H = 38.6, 27.; ph = np.linspace(0, math.pi / 2, 9); th = np.arange(37) * 2 * math.pi / 36
        K = lambda i, j: np.array([math.cos(ph[i]) * math.cos(th[j]) * R, math.cos(ph[i]) * math.sin(th[j]) * R, math.sin(ph[i]) * H])
        for i in range(8):
            for j in range(36):
                k.roh([K(i, j), K(i, j + 1), K(i + 1, j + 1), K(i + 1, j)], [[0, 1, 2, 3]], 'klarglas'); k.rohr(K(i, j), K(i, j + 1), .13, 'metall', 5)
                if i < 7:
                    k.rohr(K(i, j), K(i + 1, j), .15, 'metall', 5)
        self.setz(k.netz('Kuppel', self.M), (0, 0, P))

    def netze(self):
        """Nebelnetze zwischen den Türmen beidseits der Promenade, dicht über der Wolkendecke."""
        self.netz_orte = []
        if self.u['name'] != 'wolken':
            return
        me = netz_feld(self.M, 72., 84.)
        for x in (-64, 64):
            for y0 in (-401, -291, 109, 219, 329):
                y0 = y0 + 0 if y0 > 0 else y0
                self.setz(me, (x, y0 + 0., 14)); self.netz_orte.append((x, y0))

    def verkehr(self):
        # Wagenboden liegt auf der Trasse; zwei Züge fahren gegenläufig versetzt
        self.zuege = []
        for start, v in ((-150., 16.), (240., 16.), (-420., 16.)):
            w = [self.setz(self.wagen, (18.2, 0, P + 8.35)) for _ in range(3)]
            self.zuege.append((w, start, v))

        def bahn(t):
            for w, s, v in self.zuege:
                for k, o in enumerate(w):
                    o.location[1] = (s + v * t + 17.5 * k + 480) % 960 - 480
        self.takt.append(bahn)
        rng = self.rng; self.flieger = []
        for _ in range(26):
            a = rng.uniform(0, 6.28); r = rng.uniform(110, 800); p = (r * math.cos(a), r * math.sin(a), rng.uniform(175, 400))
            w = rng.uniform(0, 6.28); self.flieger.append((self.setz(self.drm, p, w), p, w, rng.uniform(14, 26)))
        if self.u['name'] != 'unterwasser':
            self.takt.append(lambda t: [setattr(o, 'location', (p[0] + math.sin(w) * v * t, p[1] - math.cos(w) * v * t, p[2])) for o, p, w, v in self.flieger])

    def zeit(self, t):
        for f in self.takt:
            f(t)
        self.M.wasser_zeit.inputs[0].default_value = t * .35; self.M.wasser_zeit.inputs[2].default_value = t * .5; self.M.fall_zeit.inputs[2].default_value = t * 2.6
