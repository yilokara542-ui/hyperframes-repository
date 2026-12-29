"""Organische 3D-Teile als weiche Volumenkörper (SDF): Kopf, Haare, Mantel, Schal, Hände. Ausgabe als JSON für three.js."""
import json, numpy as np
from skimage.measure import marching_cubes
from skimage.filters import gaussian
V3 = lambda *a: np.array(a, np.float32)
class Feld:
    def __init__(s, lo, hi, h):
        s.lo, s.h = V3(*lo), h; n = np.ceil((V3(*hi) - s.lo) / h).astype(int); s.P = np.stack(np.meshgrid(*[s.lo[i] + h * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).astype(np.float32); s.d = np.full(s.P.shape[:3], 9., np.float32)
    def kap(s, a, b, ra, rb=None, st=(1, 1, 1)):
        rb = ra if rb is None else rb; k = V3(*st); p, a, b = s.P / k, V3(*a) / k, V3(*b) / k; ab = b - a; t = np.clip(((p - a) @ ab) / max(float(ab @ ab), 1e-9), 0, 1); return (np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)) * min(st)
    def plus(s, d, k=.01): h = np.clip(.5 + .5 * (d - s.d) / k, 0, 1); s.d = d + (s.d - d) * h - k * h * (1 - h); return s
    def minus(s, d, k=.01): d = -d; h = np.clip(.5 - .5 * (d - s.d) / k, 0, 1); s.d = d + (s.d - d) * h + k * h * (1 - h); return s
    def netz(s, name, glatt=.8):
        d = gaussian(s.d, glatt) if glatt else s.d; V, F, N, _ = marching_cubes(d, 0, spacing=(s.h,) * 3); V = V + s.lo
        json.dump(dict(p=np.round(V, 4).ravel().tolist(), i=F.ravel().tolist()), open(f'netz/{name}.json', 'w')); print(name, len(V), 'Punkte', V.min(0).round(2), V.max(0).round(2))
# Achsen wie three.js: x rechts, y oben, z nach vorn. Kopf: Mitte im Ursprung, Blick nach +z, Meter.
def kopf(name, schmal=1., nase=1., kinn=1.):
    f = Feld((-.13, -.2, -.14), (.13, .16, .17), .0036); K = f.kap
    f.plus(K((0, .025, -.012), (0, .02, .0), .098, .096, (.90 * schmal, 1.06, 1)))                                   # Schädel
    f.plus(K((0, -.045, .028), (0, -.082, .040), .066, .040 * kinn, (1.0 * schmal, 1, 1)), .05)                       # Kiefer, Kinn
    for s in (-1, 1):
        f.plus(K((s * .046, -.026, .058), (s * .050, -.030, .050), .026), .03)                                       # Wangen
        f.plus(K((s * .089 * schmal, .0, -.006), (s * .091 * schmal, -.022, -.004), .017, .012, (.5, 1, .8)), .008)     # Ohren
        f.minus(K((s * .036, .012, .108), (s * .036, .012, .104), .021), .020)                                       # Augenhöhlen
    f.plus(K((0, .010, .090), (0, -.022, .110 * nase), .010, .0125), .016); [f.plus(K((s * .009, -.027, .100 * nase), (s * .009, -.027, .098 * nase), .0085), .008) for s in (-1, 1)]
    f.plus(K((-.016, -.0545, .083), (.016, -.0545, .083), .0085, .0085, (1, .75, 1)), .010); f.plus(K((-.012, -.067, .082), (.012, -.067, .082), .0085), .010); f.minus(K((-.021, -.0605, .0925), (.021, -.0605, .0925), .0022), .003)
    f.plus(K((0, -.06, -.02), (0, -.19, -.035), .043, .047), .03)                                                    # Hals
    f.netz(name)
kopf('kopf_frau', .95, 1.0, .92); kopf('kopf_du', 1., 1.05, 1.1)
f = Feld((-.17, -.2, -.17), (.17, .17, .15), .0045); K = f.kap                                                           # Bob mit Pony, glatt nach innen
f.plus(K((0, .036, -.018), (0, .028, -.014), .117, .117, (.96, 1.04, 1.02)))
for a in np.linspace(-2.35, 2.35, 23):
    x, z = np.sin(a) * .100, -np.cos(a) * .100 - .018
    f.plus(K((x * .93, .03, z), (x * 1.10, -.100 - .012 * np.cos(a * 5), z * 1.06), .024, .020), .020)
f.minus(K((0, -.03, .10), (0, -.13, .10), .072, .082, (1.0, 1, 1.25)), .012); f.minus(K((0, -.12, -.02), (0, -.2, -.02), .070, .075), .015)
for s in (-1, 1):                                                                                                        # Vorhangpony ab Scheitel, liegt am Kopf an
    for j, w in enumerate(np.linspace(0, 1, 6)):
        u = np.linspace(0, 1, 7); x = .022 + s * u ** .8 * (.082 + .020 * w) - .022 * u; y = .122 - .012 * w - u ** 1.7 * (.075 + .055 * w); z = np.sqrt(np.maximum(0, .107 ** 2 - (x * .92) ** 2 - np.maximum(0, y - .03) ** 2)) - .014 + .004 - .010 * w
        P = np.c_[x, y, z]; [f.plus(K(p, q, .0135 - .004 * u[i], .0135 - .004 * u[i + 1]), .008) for i, (p, q) in enumerate(zip(P, P[1:]))]
ang = np.arctan2(f.P[..., 0], f.P[..., 2] + .018); f.d += .0026 * np.sin(ang * 34 + 6 * np.maximum(0, .06 - f.P[..., 1])) * np.clip((.13 - f.P[..., 1]) / .05, 0, 1)
f.netz('haar_frau')
f = Feld((-.16, -.16, -.17), (.16, .2, .16), .0045); K = f.kap                                                           # kurzes, strubbeliges Haar
f.plus(K((0, .045, -.022), (0, .036, -.018), .110, .110, (.96, 1.05, 1.02))); r = np.random.default_rng(4)
for i in range(46):
    a, b = r.uniform(0, 6.28), r.uniform(.1, 1.25); n = V3(np.sin(b) * np.cos(a), np.cos(b), np.sin(b) * np.sin(a)); p = V3(0, .035, -.018) + n * .10; q = p + n * .022 + V3(r.uniform(-.02, .02), -.004, .022); f.plus(K(p, q, .020, .006), .010)
f.minus(K((0, -.035, .115), (0, -.12, .11), .083, .10, (1.05, 1, 1.0)), .010); f.minus(K((0, -.10, -.03), (0, -.17, -.03), .10, .12), .02); [f.minus(K((s * .10, -.03, .01), (s * .11, -.09, .02), .035), .01) for s in (-1, 1)]
f.netz('haar_du')
# Mantel: Rumpf vom Boden aus, Ursprung zwischen den Füßen
f = Feld((-.34, .40, -.26), (.34, 1.52, .26), .0105); K = f.kap
f.plus(K((0, 1.30, -.01), (0, .98, .0), .150, .140, (1.12, 1, .80))); f.plus(K((0, .98, 0), (0, .46, .01), .150, .205, (1.05, 1, .84)), .08); f.plus(K((-.135, 1.345, -.012), (.135, 1.345, -.012), .068), .07); f.plus(K((0, 1.38, -.012), (0, 1.45, -.018), .072, .056), .04)
f.minus(K((0, .50, .22), (0, .95, .215), .010, .004, (1, 1, 3)), .012); f.minus(K((-.3, .40, 0), (.3, .40, 0), .045, .045, (1, 1, 6)), .01); f.netz('mantel')
f = Feld((-.34, .60, -.24), (.34, 1.56, .26), .0105); K = f.kap                                                          # Kapuzenjacke fürs Spiegelbild
f.plus(K((0, 1.32, -.01), (0, .86, 0), .160, .150, (1.14, 1, .82))); f.plus(K((-.15, 1.375, -.012), (.15, 1.375, -.012), .072), .07); f.plus(K((0, .86, 0), (0, .74, 0), .152, .150, (1.12, 1, .86)), .03); f.plus(K((-.075, 1.425, -.05), (.075, 1.425, -.05), .060, .060, (1, 1, 1.1)), .04); f.netz('jacke')
f = Feld((-.17, -.10, -.16), (.17, .12, .17), .005); K = f.kap                                                          # Schal
for w, h, r0 in ((0, .0, .036), (.5, .036, .031), (1.1, -.032, .030)):
    A = np.linspace(0, 2 * np.pi, 25); P = np.c_[np.cos(A) * .088, h + .012 * np.sin(A * 2 + w), np.sin(A) * .080 - .012]
    [f.plus(K(a, b, r0), .010) for a, b in zip(P, P[1:])]
f.netz('schal')
# Hand rechts: Handgelenk im Ursprung, Finger nach +y, Handfläche nach +z, Daumen nach -x
def hand(name, beug, daumen, spreiz=1.):
    f = Feld((-.13, -.06, -.06), (.09, .23, .15), .0031); K = f.kap
    f.plus(K((0, -.012, 0), (0, .004, 0), .025, .025, (1.10, 1, .85))); f.plus(K((-.016, .02, .0), (-.020, .080, .0), .026, .024, (1, 1, .62)), .02); f.plus(K((.016, .02, .0), (.022, .078, .0), .024, .022, (1, 1, .62)), .02)
    for j, (x, l, w0) in enumerate(((-.031, .074, .10), (-.0105, .083, .02), (.0105, .078, -.05), (.031, .062, -.14))):
        p = V3(x, .088 - .006 * (j == 3) - .003 * (j == 0), 0); a = 0.; b = beug[j]
        for q, (t, rr) in enumerate(((.44, .0118), (.32, .0108), (.26, .0098))):
            a += b[q]; e = p + l * t * 1.12 * V3(-np.sin(w0 * spreiz) * np.cos(a), np.cos(a) * np.cos(w0 * spreiz), np.sin(a)); f.plus(K(p, e, rr, rr * .93), .006); p = e
    p0, p1, p2, p3 = [V3(*q) for q in daumen]; f.plus(K(p0, p1, .019, .0155), .014); f.plus(K(p1, p2, .0148, .0125), .006); f.plus(K(p2, p3, .0125, .0105), .005); f.netz(name, .7)
o = (.12, .16, .12)
hand('hand_locker', [(.28, .34, .22), (.34, .38, .25), (.40, .42, .28), (.46, .46, .3)], [(-.020, .018, .010), (-.046, .050, .026), (-.056, .082, .036), (-.056, .108, .038)])
hand('hand_zeig', [(.06, .06, .05), (1.25, 1.5, .8), (1.35, 1.5, .8), (1.4, 1.5, .8)], [(-.020, .018, .012), (-.036, .046, .036), (-.022, .070, .050), (.002, .084, .052)], .6)
hand('hand_greif', [(.75, .95, .55), (.78, .98, .55), (.80, 1.0, .55), (.85, 1.0, .55)], [(-.020, .018, .012), (-.046, .044, .034), (-.050, .058, .064), (-.036, .064, .090)], .7)
hand('hand_flach', [(.10, .12, .08), (.10, .12, .08), (.12, .14, .08), (.16, .16, .1)], [(-.020, .018, .008), (-.054, .044, .016), (-.076, .070, .020), (-.090, .092, .022)], 1.7)
# Schal in der Faust: Knäuel oben, zwei gefaltete Enden hängen herunter
f = Feld((-.12, -.50, -.09), (.12, .08, .09), .0048); K = f.kap
for a, b, q in (((-.045, .0, .0), (.045, .012, .01), .034), ((-.03, .02, -.02), (.035, -.02, .02), .030)): f.plus(K(a, b, q), .015)
for x0, L, w, ph in ((-.030, .44, .038, 0.), (.034, .33, .034, 1.7)):
    y = np.linspace(-.01, -L, 15); P = np.c_[x0 + .014 * np.sin(y * 13 + ph) + np.sign(x0) * -.03 * y, y, .016 * np.sin(y * 17 + ph)]
    [f.plus(K(p, q, w * (.72 + .28 * i / 14), w * (.72 + .28 * (i + 1) / 14), (1, 1, .42)), .008) for i, (p, q) in enumerate(zip(P, P[1:]))]
f.d += .0022 * np.sin(f.P[..., 0] * 210 + 9 * np.sin(f.P[..., 1] * 7)) * np.clip(-f.P[..., 1] / .06, 0, 1)
f.netz('schal_hand', .7)
# Mama: schulterlanges, welliges Haar mit Seitenscheitel; Schürze als Schale vor dem Kleid
f = Feld((-.19, -.27, -.19), (.19, .18, .16), .0048); K = f.kap
f.plus(K((0, .046, -.016), (0, .030, -.014), .121, .119, (.97, 1.06, 1.03)))
for a in np.linspace(-2.25, 2.25, 25):
    y = np.linspace(.03, -.205 - .015 * np.cos(a * 4), 8); w = 1 + .22 * np.clip((.03 - y) / .22, 0, 1) + .05 * np.sin(y * 42 + a * 3); P = np.c_[np.sin(a) * .098 * w, y, -np.cos(a) * .098 * w - .018]
    [f.plus(K(p, q, .025, .022), .018) for p, q in zip(P, P[1:])]
f.minus(K((0, -.03, .11), (0, -.22, .13), .076, .098, (1.0, 1, 1.35)), .012); f.minus(K((0, -.13, -.01), (0, -.29, -.01), .070, .078), .015)
for s, n in ((1, 7), (-1, 5)):
    for w in np.linspace(0, 1, n):
        u = np.linspace(0, 1, 8); x = -.035 + s * u ** .75 * ((.128 if s > 0 else .066) + .012 * w) ; y = .128 - .010 * w - u ** 1.9 * (.085 + .075 * w); z = np.sqrt(np.maximum(0, .108 ** 2 - (x * .90) ** 2 - np.maximum(0, y - .03) ** 2)) - .012 - .010 * w
        P = np.c_[x, y, z]; [f.plus(K(p, q, .0145 - .004 * u[i], .0145 - .004 * u[i + 1]), .008) for i, (p, q) in enumerate(zip(P, P[1:]))]
ang = np.arctan2(f.P[..., 0], f.P[..., 2] + .018); f.d += .0024 * np.sin(ang * 30 + 5 * np.sin(f.P[..., 1] * 22)) * np.clip((.13 - f.P[..., 1]) / .05, 0, 1); f.netz('haar_mama')
f = Feld((-.30, .48, -.02), (.30, 1.36, .30), .0085); K = f.kap
f.plus(K((0, 1.30, -.01), (0, .98, .0), .150, .140, (1.12, 1, .80))); f.plus(K((0, .98, 0), (0, .46, .01), .150, .205, (1.05, 1, .84)), .08); innen = f.d.copy(); X, Y, Z = f.P[..., 0], f.P[..., 1], f.P[..., 2]
breit = np.where(Y > 1.0, .088, .088 + (1.0 - Y) * .22); f.d = np.maximum.reduce([innen - .026, -(innen - .006), np.abs(X) - breit, Y - 1.27, .56 - Y, .03 - Z]); f.netz('schuerze', 1.3)
