"""Hamburger Hafen und Konzerthaus: Lagerhaus aus Backstein, Konzertsaal auf Federn, Glasbau mit Wellendach, Kai, Speicherstadt, Kräne."""
import math
import random
import numpy as np
from .stadt import Bau

YV, YH, BV, BH = -17., 17., 23., 30.                     # Grundriss: vorn schmal (zum Wasser), hinten breit
SPALTEN = (16, 12, 20, 12)                               # Glasfelder vorn, rechts, hinten, links


def _t():
    from . import teile
    return teile


def _st(b, pos=(0, 0, 0), dreh=(0, 0, 0), **k):
    return dict(b=b, pos=tuple(map(float, pos)), dreh=dreh, **k)


def halb(y):
    return BV + (BH - BV) * (y - YV) / (YH - YV)


def grundriss(d=0.):
    """Eckpunkte gegen den Uhrzeigersinn, um d nach innen versetzt."""
    return [(-halb(YV + d) + d, YV + d), (halb(YV + d) - d, YV + d), (halb(YH - d) - d, YH - d), (-halb(YH - d) + d, YH - d)]


def welle(x, y):
    """Zusätzliche Dachhöhe: spitze Kämme an Ecken und Kantenmitten, dazwischen durchhängende Bögen, vorn am höchsten."""
    x, y = np.asarray(x, float), np.asarray(y, float); v = np.clip(y / YH, -1, 1); u = np.clip(x / halb(y), -1, 1); k = (1 - v) / 2
    seite = (1 - np.abs(np.sin(np.pi * v))) * np.abs(u) ** 3 * (4.5 + 8.5 * k); vorn = (1 - np.abs(np.sin(np.pi * u))) * np.abs(v) ** 4 * (3. + 7. * k); return 1.2 + 2.2 * k + np.maximum(seite, vorn)


def prisma(q, P, z0, z1, mat, oben=None):
    n = len(P); V = [(x, y, z0) for x, y in P] + [(x, y, z1) for x, y in P]
    q.roh(V, [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)], mat)
    for i in range(1, n - 1, 2):
        j = min(i + 2, n - 1); q.roh(V[n:], [[0, i, i + 1, j if j != i + 1 else i + 1]], oben or mat); q.roh(V[:n], [[0, i + 1, i, i]] + ([[0, j, i + 1, i + 1]] if j != i + 1 else []), mat)
    return q


def _wandpunkte(a, b, n):
    a, b = np.array(a, float), np.array(b, float); return [a + (b - a) * i / n for i in range(n + 1)]


def _quader(q, a, b, z0, z1, tief, mat, aus=0.):
    """Quader entlang der Strecke a-b; aus: Versatz nach außen (rechts der Laufrichtung)."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); d = d / l; n = np.array([d[1], -d[0]]); m = (a + b) / 2 + n * aus; q.kiste((m[0], m[1], (z0 + z1) / 2), (l, tief, z1 - z0), mat, math.atan2(d[1], d[0]))


def schlauch(q, P, r, mat, n=10):
    """Glatter Schlauch entlang vieler Punkte."""
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.cross(T, [0, 0, 1.]); A /= np.linalg.norm(A, axis=1)[:, None] + 1e-9; B = np.cross(A, T); w = np.arange(n) * 2 * math.pi / n
    V = (P[:, None] + r * (np.cos(w)[None, :, None] * A[:, None] + np.sin(w)[None, :, None] * B[:, None])).reshape(-1, 3); q.roh(V, [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(P) - 1) for j in range(n)], mat)


# ---------------------------------------------------------------- Lagerhaus
def speicher(p):
    """Altes Lagerhaus aus Backstein: teil = huelle | front. h."""
    h = p.get('h', 18.); P = grundriss(); q = Bau(); r = random.Random(5)
    def wand(a, b):
        l = math.dist(a, b); _quader(q, a, b, 0, h, .7, 'klinker', -.35); n = int(l / 2.5); W = _wandpunkte(a, b, n)
        for z in (h - .5, .5):
            _quader(q, a, b, z - .5, z + .5, .3, 'klinker2', .05)
        _quader(q, a, b, h + .01, h + .4, 1.1, 'beton', -.35)          # Mauerkrone
        for i, (c, d) in enumerate(zip(W, W[1:])):
            m = (c + d) / 2; e = (d - c) / np.linalg.norm(d - c) * .55
            for k in range(6):
                z = 2.4 + k * 2.55
                if i % 5 == 2:                                        # senkrechte Ladeluken
                    _quader(q, m - e * 1.35, m + e * 1.35, z - .95, z + .95, .12, 'holz2', .02)
                else:
                    _quader(q, m - e, m + e, z - .6, z + .6, .10, 'dunkel', .01); _quader(q, m - e * 1.2, m + e * 1.2, z - .78, z - .6, .22, 'beton', .06)
    if p.get('teil') == 'front':
        wand(P[0], P[1]); return [_st(q)]
    for a, b in ((P[1], P[2]), (P[2], P[3]), (P[3], P[0])):
        wand(a, b)
    I = grundriss(.8)
    for k in range(1, 6):                                             # Zwischenböden im hinteren Teil
        z = k * 3.; prisma(q, [(-halb(0) + .8, 0), (halb(0) - .8, 0), I[2], I[3]], z - .3, z, 'beton')
        _quader(q, (-halb(0) + .8, 0), (halb(0) - .8, 0), z - .35, z + .02, .25, 'holz2', .1)
    prisma(q, I, 0., .12, 'beton')
    for x in np.arange(-24, 25, 8.):
        q.kiste((x, .6, 9), (.6, .6, 17.6), 'holz2')
    for k in range(6):                                                # Säcke, Kisten und Fässer
        x = -23.
        while x < 23:
            a = r.random(); z = k * 3. + (.12 if k == 0 else 0)
            if a < .4:
                g = r.uniform(1., 1.7); q.kiste((x, 2.2, z + g / 2), (g, g, g), ('holz', 'holz_hell')[r.randrange(2)])
            elif a < .7:
                q.rohr((x, 2.2, z), (x, 2.2, z + 1.5), .55, ('holz', 'tuerkis')[r.randrange(2)], 14)
            elif a < .9:
                for j in range(3):
                    q.kugel((x + (j - 1) * .5 * (j < 2), 2.2, z + .4 + .55 * (j == 2)), .6, 'stoff', 10, (1.1, .8, .7))
            x += r.uniform(1.9, 3.4)
    # Dach mit Öffnung für die Rolltreppe
    x0, x1, y0, y1 = p.get('loch', (15.4, 21.2, -11., -6.2)); d = lambda y: halb(y) - .3
    for Q in ([(-d(YV + .3), YV + .3), (d(YV + .3), YV + .3), (d(y0), y0), (-d(y0), y0)], [(-d(y0), y0), (x0, y0), (x0, y1), (-d(y1), y1)], [(x1, y0), (d(y0), y0), (d(y1), y1), (x1, y1)], [(-d(y1), y1), (d(y1), y1), (d(YH - .3), YH - .3), (-d(YH - .3), YH - .3)]):
        prisma(q, Q, h - .35, h, 'beton', 'kies')
    return [_st(q)]


def rolltreppe(p):
    """Gebogene Rolltreppe entlang punkte (von unten nach oben): b."""
    P = _t().glaetten(p['punkte'], 6); b = p.get('b', 3.); S = []; g = max(1, len(P) // 10)
    for s in range(0, len(P) - 1, g):
        q = Bau(); K = P[s:s + g + 1]
        for a, c in zip(K, K[1:]):
            d = c - a; l = np.linalg.norm(d); n = max(1, round(l / .55)); e = d / l; o = np.cross(e, [0, 1., 0]); o = o if o[2] > 0 else -o
            for i in range(n):
                m = a + d * (i + .5) / n; q.kiste(m + [0, 0, -.12], (l / n * 1.04, b - .5, .34), ('grau', 'stahl')[i % 2])
            for y in (-b / 2, b / 2):
                A, B = a + [0, y, -.35], c + [0, y, -.35]; q.roh([A, B, B + [0, 0, 1.55], A + [0, 0, 1.55]], [[0, 1, 2, 3]], 'weiss'); q.rohr(A + [0, 0, 1.6], B + [0, 0, 1.6], .11, 'dunkel', 8)
            q.roh([a + [0, -b / 2, -.4], a + [0, b / 2, -.4], c + [0, b / 2, -.4], c + [0, -b / 2, -.4]], [[0, 1, 2, 3]], 'weiss')
        S.append(_st(q))
    return S


# ---------------------------------------------------------------- Konzertsaal
def buehne(p):
    """Runde Holzbühne: r, h."""
    r, h = p.get('r', 4.2), p.get('h', .7); q = Bau(); D = _t()._drehkoerper; D(q, [(0, 0), (r, 0), (r, h - .08)], 'holz2', 40); D(q, [(r + .1, h - .12), (r + .1, h), (0, h)], 'holz_hell', 40)
    for x in np.arange(-r + .5, r, .7):
        w = math.sqrt(max(0, r * r - x * x)) - .1; q.kiste((x, 0, h + .004), (.05, 2 * w, .012), 'holz2')
    return [_st(q)]


def mikrofon(p):
    q = Bau(); h = p.get('h', 2.2); q.rohr((0, 0, 0), (0, 0, .08), .45, 'dunkel', 20); q.rohr((0, 0, 0), (0, 0, h), .05, 'stahl', 8); q.rohr((0, 0, h), (0, .30, h + .18), .07, 'dunkel', 8); q.kugel((0, .38, h + .22), .19, 'grau', 12); return [_st(q)]


def noten(p):
    """Fliegende Musiknoten: orte [[x,y,z],...], g."""
    g = p.get('g', .5); S = []
    for i, o in enumerate(p['orte']):
        q = Bau(); m = p.get('material', 'dunkel'); q.kugel((0, 0, 0), g * .42, m, 22, (1.25, .5, .9)); q.kiste((g * .46, 0, g * .95), (g * .12, g * .14, g * 1.9), m)
        if i % 2:
            q.kugel((g * 1.5, 0, .1 * g), g * .42, m, 22, (1.25, .5, .9)); q.kiste((g * 1.96, 0, g * 1.05), (g * .12, g * .14, g * 1.9), m); q.kiste((g * 1.21, 0, g * 1.93), (g * 1.6, g * .14, g * .3), m)
        else:
            q.kiste((g * .72, 0, g * 1.65), (g * .55, g * .12, g * .22), m)
        S.append(_st(q, o, (0, 0, p.get('blick', 0))))
    return S


def publikum(p):
    """Viele kleine blaue Zuschauer: orte [[x,y,z,grad],...], pose sitzen|stehen, stuhl, g, stuecke."""
    g = p.get('g', 1.45); O = p['orte']; n = max(1, p.get('stuecke', 1)); S = []; r = random.Random(p.get('seed', 3)); F = ('mensch_a', 'mensch_c', 'mensch_d'); sitz = p.get('pose', 'sitzen') == 'sitzen'
    for k in range(n):
        q = Bau()
        for x, y, z, w in O[k * len(O) // n:(k + 1) * len(O) // n]:
            c, s = math.cos(math.radians(w)), math.sin(math.radians(w)); f = g * r.uniform(.93, 1.06); o = lambda a, b, h: (x + (a * c - b * s) * f, y + (a * s + b * c) * f, z + h * f); m = F[r.randrange(3)]; e = p.get('ecken', 8); rot = math.radians(w)
            if sitz:
                if p.get('stuhl', True):
                    q.kiste(o(0, .05, .24), (.46 * f, .46 * f, .48 * f), 'holz2', rot); q.kiste(o(0, .26, .62), (.46 * f, .07 * f, .42 * f), 'holz2', rot)
                q.kugel(o(0, .06, .82), .27 * f, m, e, (.95, .72, 1.25)); q.kiste(o(0, -.18, .53), (.36 * f, .46 * f, .16 * f), 'mensch_b', rot); q.kiste(o(0, -.38, .28), (.30 * f, .13 * f, .5 * f), 'mensch_b', rot); q.kugel(o(0, .0, 1.30), .155 * f, 'mensch_h', e, (1, 1, 1.15))
            else:
                q.kiste(o(-.09, 0, .40), (.14 * f, .16 * f, .8 * f), 'mensch_b', rot); q.kiste(o(.09, 0, .40), (.14 * f, .16 * f, .8 * f), 'mensch_b', rot); q.kugel(o(0, 0, 1.12), .25 * f, m, e, (.95, .66, 1.45)); q.kugel(o(0, 0, 1.64), .15 * f, 'mensch_h', e, (1, 1, 1.15))
                for i in (-1, 1):
                    q.rohr(o(i * .25, 0, 1.36), o(i * .30, -.06, .80), .055 * f, m, 5)
        S.append(_st(q, glatt=('mensch_a', 'mensch_c', 'mensch_d', 'mensch_h')))
    return S


REIHEN = [(5.4 + 1.3 * k, .35 + .80 * k) for k in range(7)]          # Innenradius und Höhe der Sitzreihen


def sitzorte(stehen=False):
    """Plätze im Rund, Blick zur Mitte."""
    O = []
    for k, (r, z) in enumerate(REIHEN):
        R = r + .62; n = int(2 * math.pi * R / 1.02)
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (k % 2)) / n
            if min(abs((math.degrees(a) - g + 180) % 360 - 180) for g in (20, 92, 160, 228, 312)) * math.radians(1) * R > .75:
                O.append([round(R * math.cos(a), 2), round(R * math.sin(a), 2), z, round(math.degrees(a) - 90, 1)])
    return O


def weinberg(p):
    """Sitzreihen rund um die Bühne, jede Reihe höher (ein Teil je Reihe), mit hellen Mauern und Treppen."""
    S = []; D = _t()._drehkoerper; q = Bau(); D(q, [(0, 0), (6.5, 0), (14.62, 4.4), (14.62, 6.0), (14.36, 6.0), (14.36, 5.0)], 'weiss', 72); S.append(_st(q))
    for k, (r, z) in enumerate(REIHEN):
        q = Bau(); z0 = max(0., z - 1.6); D(q, [(r, z0), (r + 1.3, z0), (r + 1.3, z), (r, z), (r, z0)], 'holz_hell', 72)
        if k in (2, 4, 6):
            for a0, a1 in ((25, 88), (96, 155), (165, 222), (234, 306), (318, 374)):
                D(q, [(r - .05, z0), (r - .05, z + .62), (r + .14, z + .62), (r + .14, z - .1)], 'weiss', 14, a0=math.radians(a0 + 3 * k), a1=math.radians(a1 - 2 * k))
        for w in (20, 92, 160, 228, 312):                            # Treppen zwischen den Blöcken
            a = math.radians(w); q.kiste(((r + .65) * math.cos(a), (r + .65) * math.sin(a), z + .03), (1.25, 1.1, .1), 'weiss', a); q.kiste(((r + .1) * math.cos(a), (r + .1) * math.sin(a), z - .33), (.45, 1.1, .42), 'weiss', a)
        S.append(_st(q))
    return S


RS, ZS = 14.35, 5.9


def _schalenprofil(n=16):
    """Innenseite der Saalhülle: Wand, dann flache Kuppel."""
    P = [(RS, ZS), (RS, ZS + 5.2)] + [(RS * math.cos(a), ZS + 5.2 + 6.6 * math.sin(a)) for a in np.linspace(.12, math.pi / 2, n)]; return P


def schale(p):
    """Glatte Hülle des Saals zwischen a0 und a1 Grad, in Streifen."""
    S = []; D = _t()._drehkoerper; a0, a1, n = p.get('a0', 6), p.get('a1', 174), p.get('teile', 6); I = _schalenprofil(); A = [(r + .45, z) if z < ZS + 5.4 else (r * 1.03, z + .45) for r, z in I]
    for k in range(n):
        q = Bau(); u, v = (math.radians(a0 + (a1 - a0) * (k + j) / n) for j in (0, 1)); D(q, I[::-1], 'schale', 8, a0=u, a1=v); D(q, A, 'weiss', 8, a0=u, a1=v)
        for r_, z_, R_, Z_, m_ in ((*I[0], *A[0], 'weiss'),):
            D(q, [(r_, z_), (R_, Z_)], m_, 8, a0=u, a1=v)
        if k in (0, n - 1):                                           # saubere Schnittkante
            w = u if k == 0 else v; V = [(r * math.cos(w), r * math.sin(w), z) for r, z in I + A]; m = len(I); q.roh(V, [[i, i + 1, i + 1 + m, i + m] for i in range(m - 1)], 'weiss')
        S.append(_st(q, glatt=False))
    return S


def hautplatten(p):
    """Weiße Akustikplatten mit Dellen auf der Innenseite der Hülle, jede anders."""
    S = []; r = random.Random(8); I = np.array(_schalenprofil(40)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(I, axis=0), axis=1))]; a0, a1, n = p.get('a0', 6), p.get('a1', 174), p.get('teile', 14); f = lambda x: np.array([np.interp(x, s, I[:, 0]), np.interp(x, s, I[:, 1])])
    for k in range(n):
        q = Bau(); u0 = a0 + (a1 - a0) * k / n; u1 = a0 + (a1 - a0) * (k + 1) / n; x = .15; w = 1.55
        while x + w < s[-1] - .4:
            m = f(x + w / 2); L = math.radians(u1 - u0) * m[0]; c = max(1, round(L / 1.7))
            for i in range(c):
                V = []; ti = [r.uniform(.12, .42) for _ in range(4)]; g = .05
                for (ds, da), t in zip(((0, 0), (0, 1), (1, 1), (1, 0)), ti):
                    e = f(x + g + ds * (w - 2 * g)); a = math.radians(u0 + (u1 - u0) * (i + (g / 1.6 if da == 0 else 1 - g / 1.6)) / c); t2 = f(min(s[-1], x + w)) - f(x); t2 /= np.linalg.norm(t2); nr = np.array([-t2[1], t2[0]]); e = e + nr * t; V.append((e[0] * math.cos(a), e[0] * math.sin(a), e[1]))
                V = np.array(V); M = V.mean(0); q.roh(V[::-1], [[0, 1, 2, 3]], 'platte'); nn = np.cross(V[1] - V[0], V[3] - V[0]); nn /= np.linalg.norm(nn); nn = nn if nn @ (np.array([0, 0, 8.]) - M) > 0 else -nn
                for _ in range(r.randrange(3, 6)):                    # Dellen
                    a_, b_ = r.uniform(.18, .82), r.uniform(.18, .82); o = (V[0] * (1 - a_) + V[1] * a_) * (1 - b_) + (V[3] * (1 - a_) + V[2] * a_) * b_ + nn * .02; ex = V[1] - V[0]; ex /= np.linalg.norm(ex); ey = np.cross(nn, ex); R = r.uniform(.07, .13); W = [o + (ex * math.cos(j * math.pi / 3) + ey * math.sin(j * math.pi / 3)) * R for j in range(6)]; q.roh(W, [[0, 1, 2, 3], [0, 3, 4, 5]], 'beton')
            x += w
        S.append(_st(q))
    return S


def federn(p):
    """Dicke Stahlfedern: orte [[x,y],...], h, r."""
    S = []; h, r = p.get('h', 4.), p.get('r', .62)
    for x, y in p['orte']:
        q = Bau(); q.rohr((0, 0, 0), (0, 0, .22), r * 1.35, 'grau', 20); q.rohr((0, 0, h - .22), (0, 0, h), r * 1.35, 'grau', 20); n = 120; A = np.linspace(0, 5 * 2 * math.pi, n + 1); P = np.c_[np.cos(A) * r, np.sin(A) * r, np.linspace(.3, h - .3, n + 1)]
        schlauch(q, P, .16, p.get('material', 'gelb'))
        S.append(_st(q, (x, y, 0), glatt=True))
    return S


# ---------------------------------------------------------------- Glasbau
def plaza(p):
    """Offener Platz auf dem Lagerhaus: Holzboden, Glasgeländer, Säulen. h."""
    h = p.get('h', 4.); A = Bau(); prisma(A, grundriss(.25), .02, .14, 'holz_hell'); P = grundriss(.35); G = Bau(); B = Bau()
    for i, n in enumerate(SPALTEN):
        a, b = P[i], P[(i + 1) % 4]; W = _wandpunkte(a, b, n)
        for c, d in zip(W, W[1:]):
            G.roh([(*c, .15), (*d, .15), (*d, 1.35), (*c, 1.35)], [[0, 1, 2, 3]], 'glas'); G.rohr((*c, .1), (*c, 1.4), .045, 'stahl', 6)
        G.rohr((*a, 1.4), (*b, 1.4), .07, 'stahl', 8)
    Q = grundriss(3.2)
    for i, n in enumerate((6, 4, 8, 4)):
        for c in _wandpunkte(Q[i], Q[(i + 1) % 4], n)[:-1]:
            B.rohr((*c, .1), (*c, h), .38, 'weiss', 16)
    return [_st(A), _st(G), _st(B)]


def zimmer(p):
    """Hotel- und Wohnungsetagen als offener Ring um den Saal, ein Teil je Etage: n, etage."""
    S = []; e = p.get('etage', 3.4); r = random.Random(4); A, I = grundriss(.55), grundriss(1.95)
    for k in range(p.get('n', 7)):
        q = Bau()
        for i, n in enumerate((8, 6, 10, 6)):
            a, b, c, d = A[i], A[(i + 1) % 4], I[(i + 1) % 4], I[i]; prisma(q, [a, b, c, d], 0, .32, 'beton'); m = np.array(d), np.array(c); q.roh([(*d, .3), (*c, .3), (*c, e), (*d, e)], [[0, 1, 2, 3]], 'putz'); W, V = _wandpunkte(a, b, n), _wandpunkte(d, c, n)
            for j in range(n + 1):
                q.roh([(*W[j], .3), (*V[j], .3), (*V[j], e), (*W[j], e)], [[0, 1, 2, 3]], 'weiss')
            for j in range(n):                                        # einfache Möbel
                o = (W[j] + W[j + 1]) / 2 * .45 + (V[j] + V[j + 1]) / 2 * .55; w = math.atan2(*(W[j + 1] - W[j])[::-1]); t = r.randrange(4)
                if t == 0:
                    q.kiste((*o, .62), (2.1, 1.3, .5), 'schnee', w); q.kiste((*o, .92), (1.4, 1.32, .12), ('ziegel', 'tuerkis', 'gelb')[r.randrange(3)], w)
                elif t == 1:
                    q.kiste((*o, .62), (1.9, .8, .55), ('tuerkis', 'orange', 'grau')[r.randrange(3)], w)
                elif t == 2:
                    q.kiste((*o, .95), (1.5, .8, .1), 'holz', w); q.rohr((*o, .3), (*o, .95), .1, 'dunkel', 6)
                else:
                    q.rohr((*o, .3), (*o, 2.1), .05, 'dunkel', 6); q.rohr((*o, 2.0), (*o, 2.5), .35, 'stoff', 12, .2)
        S.append(_st(q, (0, 0, k * e)))
    q = Bau(); prisma(q, grundriss(.4), 0, .3, 'beton'); S.append(_st(q, (0, 0, p.get('n', 7) * e))); return S


def _formen(q, hoehe, z0=0.):
    """Verschiebung der Punkte für die Wellenform: unten fest, oben voll."""
    V = np.vstack(q.V); D = np.zeros_like(V); s = np.clip((V[:, 2] + z0 - hoehe * .40) / (hoehe * .60), 0, 1.02); D[:, 2] = welle(V[:, 0], V[:, 1]) * s; return D


def glashaut(p):
    """Gebogene Glasscheiben rundherum, ein Teil je Reihe; Formziel 'welle' zieht die oberen Reihen mit dem Dach hoch. n, etage."""
    n, e = p.get('n', 7), p.get('etage', 3.4); H = n * e; S = []; r = random.Random(6); P = grundriss(-.12)
    for k in range(n):
        q = Bau()
        for i, m in enumerate(SPALTEN):
            W = _wandpunkte(P[i], P[(i + 1) % 4], m); d = W[1] - W[0]; d /= np.linalg.norm(d); o = np.array([d[1], -d[0]])
            for j, (a, b) in enumerate(zip(W, W[1:])):
                l = np.linalg.norm(b - a); u = lambda x, z, t: (*(a + d * x + o * t), z); g = .11
                q.roh([u(0, 0, 0), u(l, 0, 0), u(l, e, 0), u(0, e, 0)], [[0, 1, 2, 3]], 'weiss')
                if r.random() < .10 and 0 < k < n - 1:                # nach außen gewölbte Öffnung mit weißem Rahmen
                    q.roh([u(g, g, .05), u(l - g, g, .05), u(l - g, e - g, .05), u(g, e - g, .05)], [[0, 1, 2, 3]], 'fassade_c'); A = np.linspace(-.35, math.pi + .35, 15); R = [np.array(u(l / 2 + math.cos(w) * l * .36, e * .46 + math.sin(w) * e * .36, .10 + .22 * max(0, math.sin(w)))) for w in A]
                    for x, y in zip(R, R[1:]):
                        q.rohr(x, y, .13, 'schnee', 7)
                    M = np.array(u(l / 2, e * .44, .07)); q.roh([M] + [M + (x - M) * .94 * np.array([1, 1, 1]) for x in R], [[0, t + 1, t + 2, t + 2] for t in range(len(R) - 1)], 'dunkel')
                else:
                    mat = r.choices(('fassade_a', 'fassade_b', 'fassade_c'), (5, 3, 2))[0]; X = np.linspace(g, l - g, 4); T_ = .05 + .16 * np.sin(np.linspace(0, math.pi, 4)) * (r.random() < .5)
                    for x0, x1, t0, t1 in zip(X, X[1:], T_, T_[1:]):
                        q.roh([u(x0, g, t0), u(x1, g, t1), u(x1, e - g, t1), u(x0, e - g, t0)], [[0, 1, 2, 3]], mat)
        S.append(_st(q, (0, 0, k * e), formen={'welle': _formen(q, H, k * e)}))
    return S


def wellendach(p):
    """Weißes Dach mit runden Blechscheiben; Formziel 'welle'. hoehe = Dachhöhe über dem Glasbau-Fuß (Lage pos dort)."""
    H = p.get('hoehe', 23.8); q = Bau(); nu, nv = 48, 36; V = []; r = random.Random(2)
    for j in range(nv + 1):
        y = (YV - .35) + (YH - YV + .7) * j / nv
        for i in range(nu + 1):
            V.append(((halb(y) + .35) * (2 * i / nu - 1), y, H + .50))
    k = nu + 1; q.roh(V, [[j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i] for j in range(nv) for i in range(nu)], 'weiss')
    R = [j * k for j in range(nv + 1)], [j * k + nu for j in range(nv + 1)], list(range(nu + 1)), [nv * k + i for i in range(nu + 1)]
    for L in R:                                                       # Dachkante
        for a, b in zip(L, L[1:]):
            A, B = np.array(V[a]), np.array(V[b]); q.roh([A - [0, 0, .75], B - [0, 0, .75], B + [0, 0, .12], A + [0, 0, .12]], [[0, 1, 2, 3]], 'schnee')
    for j in range(17):
        for i in range(27):
            y = YV + 1.6 + (YH - YV - 3.2) * j / 16; x = (halb(y) - 1.8) * (2 * (i + .5 * (j % 2) * .5) / 26.5 - 1); w = r.uniform(.27, .42); q.roh([(x + math.cos(a) * w, y + math.sin(a) * w, H + .62) for a in np.arange(6) * math.pi / 3], [[0, 1, 2, 3], [0, 3, 4, 5]], 'stahl')
    D = np.zeros((sum(len(v) for v in q.V), 3)); A = np.vstack(q.V); D[:, 2] = welle(A[:, 0], A[:, 1]); return [_st(q, formen={'welle': D})]


# ---------------------------------------------------------------- Hafen und Stadt
def kai(p):
    """Kaifläche mit Mauer: ecken [[x,y],...], z (Oberkante), kleinteile (Poller, Fender) an der ersten n Kanten."""
    P = [tuple(x) for x in p['ecken']]; z = p.get('z', 2.5); q = Bau(); prisma(q, P, -5, z, 'klinker2' if p.get('alt') else 'beton', p.get('material', 'pflaster'))
    for i in range(p.get('kanten', 0)):
        a, b = P[i], P[(i + 1) % len(P)]; _quader(q, a, b, z, z + .35, .8, 'beton', -.4); W = _wandpunkte(a, b, max(1, round(math.dist(a, b) / 7)))
        for c, d in zip(W, W[1:]):
            m = (c + d) / 2; n = np.array([(d - c)[1], -(d - c)[0]]) / np.linalg.norm(d - c); q.rohr((*(m - n * 1.5), z), (*(m - n * 1.5), z + .8), .26, 'dunkel', 12, .36); f = m + n * .25; q.kiste((*f, z - 1.6), (.5, .5, 3.4), 'holz2')
    return [_st(q)]


def speicherzeile(p):
    """Reihe alter Backsteinspeicher mit grünen Kupferdächern, Front nach -y: n Häuser, h."""
    n, h = p.get('n', 5), p.get('h', 17.); q = Bau(); r = random.Random(p.get('seed', 1)); x = -n * 6.5
    for k in range(n):
        b = 13.; t = 15.; hh = h + r.uniform(-1.5, 1.5); m = ('klinker', 'klinker2', 'klinker')[k % 3]; g = 5.; xm = x + b / 2; q.kiste((xm, 0, hh / 2), (b - .1, t, hh), m)
        for s in (-1, 1):
            q.roh([(x, s * t / 2, hh), (x + b, s * t / 2, hh), (x + b, 0, hh + g), (x, 0, hh + g)], [[0, 1, 2, 3]], 'patina')
            q.roh([(xm - 3.2, s * (t / 2 + .15), hh - .5), (xm + 3.2, s * (t / 2 + .15), hh - .5), (xm + 3.2, s * (t / 2 + .15), hh + 3.4), (xm, s * (t / 2 + .15), hh + 7.), (xm - 3.2, s * (t / 2 + .15), hh + 3.4)], [[0, 1, 2, 4], [4, 2, 3, 3]], m); [q.roh([(xm + u * 3.3, s * (t / 2 + .3), hh + 3.3), (xm, s * (t / 2 + .3), hh + 7.2), (xm, 0, hh + 7.2 - 2.2), (xm + u * 3.3, 0, hh + 3.3)], [[0, 1, 2, 3]], 'patina') for u in (-1, 1)]
            for i in range(5):
                for z in np.arange(2.2, hh - .5, 2.9):
                    X = x + (i + .5) * b / 5
                    if i == 2:
                        q.kiste((X, s * t / 2, z), (1.6, .3, 2.3), 'patina' if z < 3 else 'holz2')
                    else:
                        q.kiste((X, s * t / 2, z), (1.2, .22, 1.7), 'scheibe'); q.kiste((X, s * (t / 2 + .02), z), (.08, .3, 1.7), 'weiss')
        x += b
    return [_st(q)]


def neubau(p):
    """Modernes Haus der HafenCity: b, t, h, material."""
    b, t, h = p.get('b', 18), p.get('t', 14), p.get('h', 20); q = Bau(); m = p.get('material', 'weiss'); e = 3.3; q.kiste((0, 0, h / 2), (b - .7, t - .7, h), 'scheibe'); n = max(1, round(h / e))
    for k in range(n + 1):
        q.kiste((0, 0, k * h / n + (.25 if k == 0 else 0)), (b, t, .75), m)
    for i in range(round(b / 3) + 1):
        for s in (-1, 1):
            q.kiste((-b / 2 + i * b / round(b / 3), s * (t / 2 - .15), h / 2), (.9 if i % 2 else .4, .3, h), m)
    for i in range(round(t / 3) + 1):
        for s in (-1, 1):
            q.kiste((s * (b / 2 - .15), -t / 2 + i * t / round(t / 3), h / 2), (.3, .9 if i % 2 else .4, h), m)
    q.kiste((b * .15, 0, h + 1.2), (b * .35, t * .4, 2.4), 'grau'); return [_st(q)]


def haeuserzeile(p):
    """Weit entfernte Häuser als Kulisse: x0, x1, tief, hmin, hmax, seed."""
    r = random.Random(p.get('seed', 1)); q = Bau(); x = p['x0']; F = ('putz', 'weiss', 'klinker', 'stoff', 'beton', 'klinker2'); D = ('ziegel', 'grau', 'patina', 'ziegel')
    while x < p['x1']:
        b = r.uniform(9, 19); h = r.uniform(p.get('hmin', 10), p.get('hmax', 22)); t = r.uniform(11, 16); y = r.uniform(0, p.get('tief', 25)); m = F[r.randrange(6)]; q.kiste((x + b / 2, y, h / 2), (b, t, h), m); d = D[r.randrange(4)]
        for s in (-1, 1):
            q.roh([(x - .3, y + s * (t / 2 + .3), h), (x + b + .3, y + s * (t / 2 + .3), h), (x + b + .3, y, h + t * .36), (x - .3, y, h + t * .36)], [[0, 1, 2, 3]], d)
            q.roh([((x, x + b)[s > 0], y - t / 2, h), ((x, x + b)[s > 0], y + t / 2, h), ((x, x + b)[s > 0], y, h + t * .36)], [[0, 1, 2, 2]], m)
            for z in np.arange(2.2, h - 1, 3.1):
                k = max(2, round(b / 3.2))
                for i in range(k):
                    q.kiste((x + (i + .5) * b / k, y + s * t / 2, z), (1.3, .2, 1.7), 'scheibe')
        x += b + r.uniform(0, 1.5) + (r.uniform(4, 9) if r.random() < .2 else 0)
    return [_st(q)]


def michel(p):
    """Hamburger Kirchturm (Michel): Backsteinschiff, Turm mit Säulen und Kupferhaube. h."""
    h = p.get('h', 60.); q = Bau(); w = h * .13; q.kiste((0, h * .22, h * .12), (h * .42, h * .34, h * .24), 'klinker')
    for s in (-1, 1):
        q.roh([(s * h * .22, h * .04, h * .24), (s * h * .22, h * .40, h * .24), (0, h * .38, h * .36), (0, h * .06, h * .36)], [[0, 1, 2, 3]], 'patina')
    q.kiste((0, 0, h * .26), (w, w, h * .52), 'klinker'); q.kiste((0, 0, h * .53), (w * 1.15, w * 1.15, h * .02), 'stoff')
    for s in (-1, 1):
        for x, y, g in ((0, s * w * .51, (h * .06, .3, h * .06)), (s * w * .51, 0, (.3, h * .06, h * .06))):
            q.kiste((x, y, h * .47), g, 'weiss')
    for i in range(10):
        a = i * math.pi / 5; q.rohr((math.cos(a) * w * .42, math.sin(a) * w * .42, h * .54), (math.cos(a) * w * .42, math.sin(a) * w * .42, h * .68), h * .009, 'stoff', 8)
    q.rohr((0, 0, h * .54), (0, 0, h * .68), w * .28, 'patina', 16); q.rohr((0, 0, h * .68), (0, 0, h * .70), w * .55, 'patina', 20); D = _t()._drehkoerper; D(q, [(w * .5, h * .70), (w * .46, h * .76), (w * .22, h * .82), (w * .16, h * .86), (w * .18, h * .87), (w * .05, h * .93), (.05, h)], 'patina', 20); return [_st(q)]


def containerkran(p):
    """Große Containerbrücke, Ausleger nach -y: h, material."""
    h = p.get('h', 42.); q = Bau(); m = p.get('material', 'tuerkis')
    for x in (-8, 8):
        for y in (0, 16):
            q.kiste((x, y, h / 2), (1.3, 1.3, h), m)
        q.kiste((x, 8, h * .32), (1., 16, 1.2), m); q.kiste((x * .55, -6, h), (.9, 62, 1.6), m); q.rohr((x, 0, h * .32), (x, 16, h), .4, m, 6)
    for y in (0, 16):
        q.kiste((0, y, h * .55), (16, 1., 1.2), m); q.kiste((0, y, h), (17, 1.2, 1.4), m)
    q.kiste((0, 16, h + 2.8), (9, 8, 4.4), 'weiss'); [q.rohr((x, 2, h + 14), (x, y, h + .6), .22, m, 6) for x in (-4.4, 4.4) for y in (-34, 22)]; [q.rohr((x, 2, h), (x, 2, h + 14), .5, m, 6) for x in (-4.4, 4.4)]
    q.kiste((0, -18, h - 1.6), (3.4, 3, 2), 'weiss'); return [_st(q)]


def containerstapel(p):
    """Gestapelte Container: nx, ny, hoch, seed."""
    r = random.Random(p.get('seed', 1)); q = Bau(); F = ('ziegel', 'tuerkis', 'grau', 'orange', 'weiss', 'gruen', 'stoff')
    for i in range(p.get('nx', 6)):
        for j in range(p.get('ny', 3)):
            for k in range(r.randint(1, p.get('hoch', 4))):
                q.kiste((i * 6.4, j * 2.7, 1.25 + k * 2.5), (6.1, 2.45, 2.42), F[r.randrange(7)])
    return [_st(q)]


def hafenkran(p):
    """Alter Hafenkran: teil = turm | arm. h, l. Arm zeigt nach +x, Drehachse im Ursprung."""
    h, l = p.get('h', 40.), p.get('l', 34.); q = Bau(); m = p.get('material', 'gruen'); T = _t()
    if p.get('teil', 'turm') == 'turm':
        S = []
        for x in (-2.6, 2.6):
            for y in (-2.6, 2.6):
                q.kiste((x, y, .35), (1.5, 1.5, .7), 'dunkel'); q.rohr((x, y, .4), (x * .45, y * .45, h * .55), .42, m, 8)
        for z in np.linspace(5, h * .5, 5):
            f = 2.6 * (1 - .55 * z / (h * .55)); [q.rohr((sx * f, sy * f, z), (tx * f, ty * f, z), .16, m, 6) for sx, sy, tx, ty in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
        q.rohr((0, 0, h * .55), (0, 0, h - 1.4), 1.2, m, 16); q.rohr((0, 0, h * .53), (0, 0, h * .57), 2.2, 'dunkel', 20); return [_st(q)]
    for a, b, d in (((-9, 0, 0), (l + 1.5, 0, 0), 1.7),):
        for s in T.fachwerk(dict(a=a, b=b, dicke=d, material=m)):
            for V, F, M_ in zip(s['b'].V, s['b'].F, s['b'].M):
                q.roh(V, F - F.min(), s['b'].mats[int(M_[0])])
    q.kiste((-7.5, 0, -.6), (3.6, 2.6, 2.6), 'beton'); q.kiste((1.8, -1.9, -1.4), (2.4, 2., 2.4), 'weiss'); q.kiste((1.9, -2.0, -1.1), (2.45, 2.05, 1.1), 'scheibe'); q.rohr((0, 0, -1.4), (0, 0, 6), .35, m, 8); q.rohr((0, 0, 6), (l * .92, 0, .8), .09, 'dunkel', 6); q.rohr((0, 0, 6), (-8, 0, .8), .09, 'dunkel', 6); q.kiste((l, 0, -1.1), (1.6, 1.4, .8), 'dunkel'); return [_st(q)]


def tragseile(p):
    """Vier Seile von der runden Bühne zum Haken und weiter nach oben: r, h, hoch."""
    q = Bau(); r, h, H = p.get('r', 3.9), p.get('h', 9.), p.get('hoch', 5.)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2; q.rohr((math.cos(a) * r, math.sin(a) * r, .6), (0, 0, h), .07, 'dunkel', 6); q.kugel((math.cos(a) * r, math.sin(a) * r, .7), .2, 'gelb', 8)
    q.kugel((0, 0, h + .2), .5, 'gelb', 12, (1, .6, 1.3)); q.rohr((0, 0, h + .5), (0, 0, h + H), .08, 'dunkel', 6); return [_st(q)]


def barkasse(p):
    """Kleines Hafenrundfahrtschiff, fährt nach -y."""
    l = p.get('l', 14.); b = l * .27; q = Bau(); V = []; n = 12
    for i in range(n + 1):
        u = i / n; w = b / 2 * min(1, (u / .3 + .02) ** .6); y = (u - .5) * l; V += [(-w, y, 1.3 + .7 * (1 - u) ** 3), (-w * .8, y, -.6), (w * .8, y, -.6), (w, y, 1.3 + .7 * (1 - u) ** 3)]
    q.roh(V, [[4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4] for i in range(n) for j in range(3)], p.get('material', 'gruen')); q.roh(V, [[4 * i + 3, 4 * i, 4 * i + 4, 4 * i + 7] for i in range(n)], 'holz'); q.roh(V[-4:], [[0, 1, 2, 3]], p.get('material', 'gruen'))
    q.kiste((0, l * .08, 2.1), (b * .78, l * .55, 1.5), 'weiss'); q.kiste((0, l * .08, 2.25), (b * .80, l * .50, .8), 'scheibe'); q.kiste((0, l * .08, 2.95), (b * .86, l * .60, .18), 'holz2'); q.kiste((0, -l * .16, 3.5), (b * .5, l * .12, 1.1), 'weiss'); q.kiste((0, -l * .165, 3.6), (b * .52, l * .125, .5), 'scheibe'); return [_st(q)]


def segelboot(p):
    h = p.get('h', 11.); q = Bau(); B = _t().boot(dict(l=h * .75, material=p.get('material', 'weiss')))[0]['b']
    for V, F, M_ in zip(B.V, B.F, B.M):
        q.roh(V, F - F.min(), B.mats[int(M_[0])])
    q.rohr((0, 0, .3), (0, 0, h), .08, 'holz', 8); q.roh([(0, .15, 1.3), (0, h * .32, 1.3), (0, .1, h * .95)], [[0, 1, 2, 2]], 'stoff'); q.roh([(0, -.2, 1.1), (0, -h * .30, 1.1), (0, -.1, h * .8)], [[0, 1, 2, 2]], 'weiss'); return [_st(q)]


FORMEN_HAFEN = {
    'speicher': (speicher, 'altes Backstein-Lagerhaus, fester Grundriss: teil (huelle|front), h'), 'rolltreppe': (rolltreppe, 'gebogene Rolltreppe entlang punkte von unten nach oben: b'), 'buehne': (buehne, 'runde Holzbühne: r, h'), 'mikrofon': (mikrofon, 'h'),
    'noten': (noten, 'fliegende Musiknoten: orte [[x,y,z],...], g'), 'publikum': (publikum, 'viele blaue Zuschauer: orte [[x,y,z,grad],...], pose (sitzen|stehen), stuhl, g, stuecke'), 'weinberg': (weinberg, 'Sitzreihen im Rund um eine Bühne'), 'schale': (schale, 'glatte Saalhülle: a0, a1 (Grad), teile'),
    'hautplatten': (hautplatten, 'weiße Akustikplatten auf der Hülle: a0, a1, teile'), 'federn': (federn, 'dicke Stahlfedern: orte [[x,y],...], h, r'), 'plaza': (plaza, 'offener Platz mit Glasgeländer und Säulen: h'), 'zimmer': (zimmer, 'Hotel- und Wohnungsetagen: n, etage'), 'glashaut': (glashaut, 'Glasfassade, Formziel welle: n, etage'),
    'wellendach': (wellendach, 'Dach, Formziel welle: hoehe'), 'kai': (kai, 'Kaifläche: ecken, z, kanten, material'), 'speicherzeile': (speicherzeile, 'Backsteinspeicher mit Kupferdächern: n, h'), 'neubau': (neubau, 'modernes Haus: b, t, h, material'), 'haeuserzeile': (haeuserzeile, 'ferne Häuser: x0, x1, tief, hmin, hmax, seed'),
    'michel': (michel, 'Kirchturm: h'), 'containerkran': (containerkran, 'h, material'), 'containerstapel': (containerstapel, 'nx, ny, hoch, seed'), 'hafenkran': (hafenkran, 'teil (turm|arm), h, l'), 'tragseile': (tragseile, 'r, h, hoch'), 'barkasse': (barkasse, 'l, material'), 'segelboot': (segelboot, 'h'),
}
