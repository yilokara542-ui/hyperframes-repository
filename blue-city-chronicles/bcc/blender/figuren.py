"""Charaktergenerierung: blaue Menschen als organische 3D-Figuren.

Jede Figur entsteht aus einem Skelett, dessen Körperteile als weiche Kapseln (SDF) verschmolzen
und per Marching Cubes in ein Netz verwandelt werden. Der Gehzyklus wird in PHASEN Einzelnetze
gebacken und in assets/figuren zwischengespeichert. Farben kommen ausschließlich aus PALETTEN,
deshalb kann es technisch keine nicht-blaue Figur geben.
"""
import os
import sys
import numpy as np

PHASEN = 32            # Bilder pro Gehzyklus
ZYKLUS_S = 1.10        # Dauer eines Doppelschritts
VERSION = 5

# (Haut, Oberteil, Hose, Haar/Schuhe), linear RGB, immer B > G > R
PALETTEN = [
    [(.13, .27, .54), (.045, .11, .29), (.020, .050, .15), (.012, .030, .10)],
    [(.16, .31, .58), (.070, .19, .44), (.025, .065, .20), (.015, .038, .13)],
    [(.12, .24, .50), (.16, .32, .58), (.030, .075, .23), (.012, .030, .11)],
    [(.19, .34, .60), (.050, .13, .35), (.060, .15, .36), (.018, .045, .16)],
]
VARIANTEN = {
    'mann':  dict(h=1.80, schulter=.176, huefte=.095, brust=.125, taille=.112, becken=.118, rock=0, haar='kurz'),
    'frau':  dict(h=1.69, schulter=.150, huefte=.092, brust=.108, taille=.088, becken=.122, rock=1, haar='zopf'),
    'frau2': dict(h=1.73, schulter=.152, huefte=.096, brust=.108, taille=.092, becken=.120, rock=0, haar='lang'),
    'kind':  dict(h=1.18, schulter=.150, huefte=.092, brust=.118, taille=.112, becken=.115, rock=0, haar='kurz'),
}


def _gelenke(v, ph, art):
    """Gelenkpositionen für Phase ph (0..1). y ist die Blickrichtung (-y vorn), Einheit: Körpergröße 1,75 m."""
    J = {}
    s2 = np.sin
    tau = 2 * np.pi
    gehen = art == 'gehen'
    L1, L2 = .43, .43
    for seite, vz, off in (('l', 1, 0.), ('r', -1, .5)):
        p = (ph + off) % 1
        if gehen:
            hft = .42 * np.cos(tau * p) + .04
            knie = .10 + .98 * max(0, s2(tau * (p - .53) / .94)) ** 1.6 * (1 if .5 < p < 1 else 0) + .14 * max(0, s2(tau * p * 2)) * (p < .5)
            arm = -.42 * np.cos(tau * p)
            elle = .38 + .16 * max(0, -np.cos(tau * p))
        else:
            hft, knie, arm, elle = .02 * vz, .04, .04, .22
        x = vz * v['huefte']
        J['hf' + seite] = np.array([x, 0, 0.])
        kn = J['hf' + seite] + L1 * np.array([-.012 * vz, -s2(hft), -np.cos(hft)])
        w = hft - knie
        an = kn + L2 * np.array([-.012 * vz, -s2(w), -np.cos(w)])
        neig = np.clip(w * .55, -.75, .28)
        J['kn' + seite], J['an' + seite] = kn, an
        J['fu' + seite] = an + np.array([.012 * vz, -.155 * np.cos(neig), -.045 - .155 * s2(-neig) * .9])
        J['fe' + seite] = an + np.array([0, .045, -.045])
        J['_arm' + seite] = (arm, elle)
    lean = -.02 if gehen else 0
    J['bk'] = np.array([0, 0, .03]); J['ta'] = np.array([0, lean * .5 + .006, .20])
    J['br'] = np.array([0, lean + .008, .40]); J['ha'] = np.array([0, lean + .012, .56]); J['ko'] = np.array([0, lean - .012, .695])
    dreh = .10 * np.cos(tau * ph) if gehen else 0
    for seite, vz in (('l', 1), ('r', -1)):
        a, e = J['_arm' + seite]
        sch = np.array([vz * v['schulter'], lean + .012 + vz * dreh * .16, .475])
        el = sch + .285 * np.array([vz * .20, -s2(a), -np.cos(a)])
        hd = el + .255 * np.array([vz * .05, -s2(a + e), -np.cos(a + e)])
        J['sc' + seite], J['el' + seite], J['hd' + seite] = sch, el, hd
        J['fi' + seite] = hd + .095 * np.array([-vz * .01, -s2(a + e + .15), -np.cos(a + e + .15)])
    return J


def _kapsel(P, a, b, ra, rb, stauch=(1, 1, 1)):
    st = np.asarray(stauch, np.float32)
    p, a, b = P * st, a * st, b * st
    ab = b - a
    t = np.clip(((p - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
    d = np.linalg.norm(p - a - t[..., None] * ab, axis=-1)
    return d - (ra + (rb - ra) * t)


def _smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def baue_netz(name, ph, art='gehen', schritt=.0105):
    from skimage.measure import marching_cubes
    v = VARIANTEN[name]
    J = _gelenke(v, ph, art)
    kopf = 1.28 if name == 'kind' else 1.0
    lo = np.array([-.42, -.62, -1.0]); hi = np.array([.42, .62, .98])
    n = np.ceil((hi - lo) / schritt).astype(int)
    P = np.stack(np.meshgrid(*[lo[i] + schritt * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).astype(np.float32)
    fl = (1, 1.45, 1)
    G = {0: [], 1: [], 2: [], 3: []}
    k = J['ko']
    # Haut: Kopf mit Kiefer und Nase, Hals, Hände
    G[0] += [(_kapsel(P, k + [0, .012, .035 * kopf], k + [0, -.012, -.035], .088 * kopf, .066 * kopf, (1.14, 1, 1)), .03),
             (_kapsel(P, k + [0, -.082 * kopf, .012], k + [0, -.100 * kopf, -.020], .008, .014), .018),
             (_kapsel(P, k + [-.030, -.080 * kopf, .030], k + [.030, -.080 * kopf, .030], .013, .013), .02),
             (_kapsel(P, k + [-.016, -.082 * kopf, -.046], k + [.016, -.082 * kopf, -.046], .0085, .0085), .010),
             (_kapsel(P, k + [-.090 * kopf, .012, .012], k + [-.092 * kopf, .016, -.020], .012, .009), .012),
             (_kapsel(P, k + [.090 * kopf, .012, .012], k + [.092 * kopf, .016, -.020], .012, .009), .012),
             (_kapsel(P, J['ha'] - [0, 0, .06], k - [0, -.01, .04], .052, .048), .03)]
    # Oberteil
    G[1] += [(_kapsel(P, J['ta'], J['br'], v['taille'], v['brust'], (.86, 1.28, 1)), .06),
             (_kapsel(P, J['scl'] * [.8, 1, 1], J['scr'] * [.8, 1, 1], .062, .062), .075),
             (_kapsel(P, J['bk'] + [0, 0, .02], J['ta'], v['becken'] * 1.03, v['taille'], (.82, 1.2, 1)), .05),
             (_kapsel(P, J['br'] + [0, 0, .06], J['ha'] - [0, 0, .045], .085, .058), .05)]
    if name.startswith('frau'):
        for s in (1, -1):
            G[1].append((_kapsel(P, J['br'] + [s * .055, -.065, -.02], J['br'] + [s * .055, -.068, -.03], .052, .052), .05))
    for s in 'lr':
        G[0] += [(_kapsel(P, J['hd' + s], J['fi' + s], .030, .022, (1.5, 1, 1)), .02),
                 (_kapsel(P, J['hd' + s] + [0, -.012, -.02], J['hd' + s] + [0, -.046, -.055], .012, .010), .015)]
        G[1] += [(_kapsel(P, J['sc' + s], J['el' + s], .060, .044), .045), (_kapsel(P, J['el' + s], J['hd' + s], .043, .034), .02)]
        G[2] += [(_kapsel(P, J['hf' + s], J['kn' + s], .092, .060), .04), (_kapsel(P, J['kn' + s], J['an' + s] + [0, 0, .02], .060, .046), .03),
                 (_kapsel(P, J['kn' + s] + [0, .018, -.09], J['kn' + s] + [0, .012, -.18], .050, .046), .03)]
        G[3] += [(_kapsel(P, J['fe' + s], J['fu' + s], .043, .036), .025), (_kapsel(P, J['an' + s], J['fe' + s], .044, .044), .02)]
    if v['rock']:
        sch = np.maximum(np.abs(P[..., 2] + .13) - .19, 0)
        r = .125 + np.clip(.06 - P[..., 2], 0, .4) * .22
        G[1].append((np.sqrt(np.maximum(np.hypot(P[..., 0] * .92, P[..., 1] * 1.05) - r, 0) ** 2 + sch ** 2) - .012, .02))
    # Haar
    hk = k + [0, .022, .045 * kopf]
    haar = _kapsel(P, hk, hk + [0, .018, -.02], .094 * kopf, .088 * kopf, (1.1, 1, 1))
    haar = np.maximum(haar, (k[1] - .045 * kopf + .9 * (.05 * kopf - (P[..., 2] - k[2]))) - P[..., 1] - .02)
    haar = np.maximum(haar, (k[2] - .055) - P[..., 2])
    G[3].append((haar, .012))
    if v['haar'] == 'zopf':
        G[3].append((_kapsel(P, k + [0, .115, .07], k + [0, .165, -.09], .036, .018), .03))
    if v['haar'] == 'lang':
        G[3].append((_kapsel(P, k + [0, .062, .02], k + [0, .080, -.14], .078, .066, (.95, 1.5, 1)), .04))
    D = []
    for t in range(4):
        d = np.full(P.shape[:3], 9., np.float32)
        for feld, gl in G[t]:
            d = _smin(d, feld, gl)
        D.append(d)
    D = np.stack(D, -1)
    ges = _smin(_smin(_smin(D[..., 0], D[..., 1], .012), D[..., 2], .012), D[..., 3], .010)
    V, F, _, _ = marching_cubes(ges, 0, spacing=(schritt,) * 3)
    idx = np.clip(np.round(V / schritt).astype(int), 0, n - 1)
    teil = D[idx[:, 0], idx[:, 1], idx[:, 2]].argmin(1)
    V = V + lo
    if v['rock']:
        teil[(teil == 2) & (V[:, 2] > -.31) & (np.abs(V[:, 0]) < .21)] = 1
        teil[(teil == 0) & (V[:, 2] < .05) & (np.abs(V[:, 0]) < .195)] = 1
    else:                                 # gerader Bund statt schräger Übergänge
        rumpf = (np.abs(V[:, 0]) < .20) & (np.abs(V[:, 1]) < .19)
        teil[rumpf & (teil == 1) & (V[:, 2] < -.02)] = 2
        teil[rumpf & (teil == 2) & (V[:, 2] >= -.02)] = 1
    V[:, 2] -= V[:, 2].min()                          # Standfuß berührt immer den Boden
    V *= v['h'] / 1.75
    return V.astype(np.float32), F[:, ::-1].astype(np.int32), teil.astype(np.int8)


def _job(a):
    name, art, i, pfad = a
    V, F, T = baue_netz(name, i / PHASEN, art)
    np.savez_compressed(pfad, V=V, F=F, T=T)


def backe(ordner):
    """Erzeugt alle Figurennetze einmalig (danach aus dem Zwischenspeicher)."""
    os.makedirs(ordner, exist_ok=True)
    jobs = []
    for name in VARIANTEN:
        for art, n in (('gehen', PHASEN), ('stehen', 1)):
            for i in range(n):
                p = f'{ordner}/{name}_{art}_{i:02d}_v{VERSION}.npz'
                if not os.path.exists(p):
                    jobs.append((name, art, i, p))
    if jobs:
        from multiprocessing import Pool
        with Pool(4) as pool:
            pool.map(_job, jobs, chunksize=2)
    return len(jobs)


def schrittweite(name):
    """Zurückgelegter Weg pro Gehzyklus in Metern: passend zur Beinbewegung, damit Füße nicht rutschen."""
    return 1.40 * VARIANTEN[name]['h'] / 1.75


def _gesicht(V, F, farbe, pal):
    """Schlichtes, freundliches Gesicht: Augen, Brauen, kleines Lächeln. Lage wird an der Nasenspitze ausgerichtet."""
    oben = V[:, 2].max(); K = V[V[:, 2] > oben - .24]; nase = K[K[:, 1].argmin()].astype(float); m = np.array([(K[:, 0].min() + K[:, 0].max()) / 2, nase[1], nase[2]]); NV, NF, NC = [V], [F], [farbe]; n = len(V)
    def kugel(p, r, c):
        nonlocal n
        a = np.linspace(0, 2 * np.pi, 9)[:-1]; b = np.linspace(-np.pi / 2, np.pi / 2, 6); v = np.array([[np.cos(q) * np.cos(w), np.cos(q) * np.sin(w), np.sin(q)] for q in b for w in a]) * r + m + np.array(p); f = np.array([[i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j] for i in range(5) for j in range(8)])
        if F.shape[1] == 3:
            f = np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
        NV.append(v.astype(np.float32)); NF.append(f.astype(F.dtype) + n); NC.append(np.tile(np.array(c, np.float32), (len(v), 1))); n += len(v)
    for s in (-1, 1):
        kugel((s * .034, .028, .048), (.0175, .012, .021), (.80, .81, .82)); kugel((s * .033, .017, .047), (.0085, .006, .011), (.012, .014, .020)); kugel((s * .036, .022, .083), (.021, .008, .0055), pal[3])
    for x, z in ((-.024, -.036), (-.012, -.042), (0, -.044), (.012, -.042), (.024, -.036)):
        kugel((x, .020 + abs(x) * .25, z), (.009, .008, .005), pal[3])
    return np.vstack(NV), np.vstack(NF), np.vstack(NC)


def _diebeskopf(V, F, farbe):
    """Strickmütze und Augenmaske für Figuren der Art „dieb"; sitzt über die Nasenspitze in jeder Gehphase richtig."""
    oben = V[:, 2].max(); K = V[V[:, 2] > oben - .24]; m = K[K[:, 1].argmin()].astype(float); y, e = m[1] + .135, m[2] + .047; NV, NF, NC, n = [V], [F], [farbe], len(V)
    def band(R, c, w):
        nonlocal n
        k = len(w); zu = abs(w[-1] - w[0]) > 6; v = np.array([[np.cos(q) * r, y + np.sin(q) * t, z] for r, t, z in R for q in w]); f = [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(len(R) - 1) for j in range(k if zu else k - 1)]
        f = np.array(f); f = np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if F.shape[1] == 3 else f; NV.append(v.astype(np.float32)); NF.append(f.astype(F.dtype) + n); NC.append(np.tile(np.array(c, np.float32), (len(v), 1))); n += len(v)
    rund = np.linspace(0, 2 * np.pi, 33)[:-1]; vorn = np.linspace(-np.pi / 2 - 1.25, -np.pi / 2 + 1.25, 17); h = max(.10, oben - e)
    band([(.112, .131, e + .044), (.114, .133, e + .075), (.104, .122, e + h * .85), (.070, .083, e + h + .012), (.002, .002, e + h + .026)], (.016, .018, .022), rund)
    band([(.112, .131, e + .036), (.121, .140, e + .036), (.121, .140, e + .068), (.112, .131, e + .068)], (.095, .10, .115), rund)
    band([(.094, .110, e - .027), (.097, .113, e + .034)], (.016, .018, .022), vorn)
    return np.vstack(NV), np.vstack(NF), np.vstack(NC)


class Figuren:
    """Stellt Figurennetze in Blender bereit und bewegt sie durch Netzwechsel pro Bild."""

    def __init__(self, ordner, material):
        self.ordner, self.mat, self.netze, self.laeufer = ordner, material, {}, []

    def netz(self, name, art, i, pal):
        import bpy
        key = (name, art, i, pal)
        if key not in self.netze:
            d = np.load(f'{self.ordner}/{"mann" if name == "dieb" else name}_{art}_{i:02d}_v{VERSION}.npz')
            V, F, T = d['V'], d['F'], d['T']
            farbe = np.array(PALETTEN[pal], np.float32)[T]; V0, F0 = V, F; V, F, farbe = _gesicht(V, F, farbe, PALETTEN[pal])
            if name == 'dieb':
                nv = len(V); a_, b_, c_ = _diebeskopf(V0, F0, farbe[:len(V0)]); V = np.vstack([V, a_[len(V0):]]); farbe = np.vstack([farbe, c_[len(V0):]]); F = np.vstack([F, b_[len(F0):] - len(V0) + nv])
            me = bpy.data.meshes.new('Mensch_%s_%s_%02d_%d' % key)
            me.from_pydata(V, [], F.tolist())
            col = me.color_attributes.new('blau', 'FLOAT_COLOR', 'POINT')
            c = np.ones((len(V), 4), np.float32); c[:, :3] = farbe
            col.data.foreach_set('color', c.ravel())
            me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
            me.materials.append(self.mat)
            self.netze[key] = me
        return self.netze[key]

    def neu(self, sammlung, name, pos, ziel=None, pal=0, phase=0., tempo=1.0, blick=None):
        """ziel=None: stehende Figur. Sonst geht sie von pos in Richtung ziel."""
        import bpy
        o = bpy.data.objects.new(f'Mensch_{len(self.laeufer):03d}', self.netz(name, 'stehen', 0, pal))
        sammlung.objects.link(o)
        self.laeufer.append(dict(o=o, name=name, p=np.array(pos, float), z=None if ziel is None else np.array(ziel, float),
                                 pal=pal, ph=phase, tempo=tempo, blick=blick))
        return o

    def setze(self, t):
        for l in self.laeufer:
            o = l['o']
            if l['z'] is None:
                o.location = l['p']; o.rotation_euler[2] = l['blick'] or 0
                continue
            r = l['z'] - l['p']; w = np.linalg.norm(r); r = r / w
            zyk = t / ZYKLUS_S * l['tempo'] + l['ph']
            s = (t / ZYKLUS_S * l['tempo'] * schrittweite(l['name'])) % w
            o.location = l['p'] + r * s
            o.rotation_euler[2] = np.arctan2(r[1], r[0]) + np.pi / 2
            o.data = self.netz(l['name'], 'gehen', int(zyk % 1 * PHASEN) % PHASEN, l['pal'])


if __name__ == '__main__':
    print(backe(sys.argv[1]), 'Netze gebacken')
