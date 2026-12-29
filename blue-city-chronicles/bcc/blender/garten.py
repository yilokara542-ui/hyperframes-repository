"""Bauteile für Gärten und alles unter der Erde: Maulwurf, Möhrenbeet, Gartenzwerg, Apfelbaum, Rinne, Wasserfall ..."""
import math
import random
import numpy as np
from .stadt import Bau


def _t():
    from . import teile
    return teile


def _st(b, pos=(0, 0, 0), dreh=(0, 0, 0), **k):
    return dict(b=b, pos=tuple(map(float, pos)), dreh=dreh, **k)


def moehrenbeet(p):
    """Gemüsebeet: b, t; Möhren mit Länge lang, die mittlere (vorn) mit lang2. Die Spitzen ragen nach unten durch die Decke."""
    b, t, l, l2 = p.get('b', 4.2), p.get('t', 3.4), p.get('lang', 3.2), p.get('lang2', 4.6); q = Bau(); r = random.Random(4)
    for x in (-1, 1):
        q.kiste((x * b / 2, 0, .22), (.18, t + .18, .5), 'holz'); q.kiste((0, x * t / 2, .22), (b, .18, .5), 'holz')
    q.kiste((0, 0, .1), (b - .1, t - .1, .5), 'matsch'); V = q; T = _t()
    for i, (x, y) in enumerate([(u * b * .30, v * t * .27) for v in (-1, 1) for u in (-1, 0, 1)]):
        gr = i == 1; L = l2 if gr else l * r.uniform(.9, 1.1); R = .46 if gr else .30
        pr = [(.02, -L), (R * .22, -L * .9), (R * .52, -L * .62), (R * .80, -L * .3), (R, .1), (R * .8, .42), (.02, .5)]; k = len(V.V); T._drehkoerper(V, pr, 'orange', 18); V.V[k] = V.V[k] + np.array([x, y, 0])
        for z in np.arange(-L * .8, 0, .55):
            f = np.interp(z, [a[1] for a in pr], [a[0] for a in pr]); k = len(V.V); T._drehkoerper(V, [(f * .98, z - .03), (f * 1.05, z), (f * 1.0, z + .03)], 'rot' if False else 'ziegel', 14); V.V[k] = V.V[k] + np.array([x, y, 0])
        for j in range(7):
            a = j * .9; h = (1.5 if gr else 1.05) * r.uniform(.8, 1.1); c, s = math.cos(a), math.sin(a); d = h * .42; V.rohr((x, y, .45), (x + c * d * .5, y + s * d * .5, .45 + h * .6), .05, 'gruen', 6); V.kugel((x + c * d * .75, y + s * d * .75, .45 + h * .85), h * .19, 'hellgruen' if j % 2 else 'gruen', 8, (1, 1, 1.5))
    return [_st(q)]


def zwerg(p):
    """Gartenzwerg: h."""
    h = p.get('h', 1.3); q = Bau(); k = h / 1.3; e = lambda *a: tuple(x * k for x in a)
    for s in (-1, 1):
        q.kugel(e(s * .15, -.08, .08), .15 * k, 'dunkel', 12, (.8, 1.3, .7)); q.rohr(e(s * .32, 0, .70), e(s * .40, -.18, .42), .08 * k, 'tuerkis', 10); q.kugel(e(s * .40, -.20, .40), .08 * k, 'rosa', 10)
    _t()._drehkoerper(q, [(.02, .08 * k), (.30 * k, .10 * k), (.34 * k, .38 * k), (.24 * k, .74 * k), (.02, .80 * k)], 'tuerkis', 20); q.rohr(e(0, 0, .40), e(0, 0, .47), .345 * k, 'dunkel', 20)
    q.kugel(e(0, 0, .88), .20 * k, 'rosa', 16); q.kugel(e(0, -.14, .74), .21 * k, 'schnee', 14, (1, .75, 1.35)); q.kugel(e(0, -.22, .90), .065 * k, 'rosa', 10)
    for s in (-1, 1):
        q.kugel(e(s * .075, -.18, .97), .028 * k, 'dunkel', 8)
    q.rohr(e(0, 0, .99), e(0, .05, 1.45), .235 * k, 'rot', 20, .01); return [_st(q, glatt=True)]


def maulwurf(p):
    """Maulwurf, schaut nach -y: h."""
    h = p.get('h', 2.); k = h / 2.; q = Bau(); B = _t()._blob; e = lambda *a: tuple(x * k for x in a); m = 'fell'
    q.kugel(e(0, 0, .78), .78 * k, m, 28, (.92, .86, 1.05)); q.kugel(e(0, -.10, 1.42), .55 * k, m, 26, (1., .98, .95)); q.kugel(e(0, -.60, .72), .40 * k, 'holz_hell', 20, (1.15, .55, 1.25))
    q.rohr(e(0, -.45, 1.36), e(0, -.86, 1.30), .27 * k, m, 18, .12 * k); q.kugel(e(0, -.90, 1.30), .15 * k, 'rosa', 14)
    for s in (-1, 1):
        q.kugel(e(s * .20, -.56, 1.60), .085 * k, 'schnee', 12); q.kugel(e(s * .20, -.63, 1.60), .050 * k, 'dunkel', 10); q.rohr(e(s * .05, -.86, 1.24), e(s * .42, -.80, 1.30), .012 * k, 'schnee', 5)
        q.rohr(e(s * .58, -.10, 1.02), e(s * .80, -.48, .90), .17 * k, m, 12); q.kugel(e(s * .84, -.62, .92), .23 * k, 'rosa', 14, (1.15, .55, 1.))
        for j in range(4):
            a = (j - 1.5) * .42; q.rohr(e(s * .84 + .16 * math.sin(a), -.68, .92 + .16 * math.cos(a)), e(s * .84 + .42 * math.sin(a), -.76, .92 + .40 * math.cos(a)), .055 * k, 'schnee', 8, .015 * k)
        q.kugel(e(s * .36, -.30, .10), .20 * k, 'rosa', 14, (.9, 1.6, .55))
    return [_st(q, glatt=True)]


def helm(p):
    """Bauhelm: r; Ursprung an der Unterkante."""
    r = p.get('r', .5); q = Bau(); T = _t(); m = p.get('material', 'gelb'); T._drehkoerper(q, [(r * 1.0, 0), (r * 1.02, r * .15), (r * .92, r * .50), (r * .62, r * .80), (r * .02, r * .92)], m, 28); T._drehkoerper(q, [(r * .9, .0), (r * 1.22, -.02), (r * 1.22, .04), (r * .9, .07)], m, 28)
    q.kiste((0, -r * .25, r * .74), (r * .24, r * 1.2, r * .34), m); q.rohr((0, -r * 1.0, r * .42), (0, -r * 1.16, r * .42), r * .22, 'stahl', 14); q.kugel((0, -r * 1.16, r * .42), r * .19, 'licht', 12, (1, .4, 1)); return [_st(q, glatt=True)]


def sonnenbrille(p):
    k = p.get('g', 1.); q = Bau()
    for s in (-1, 1):
        q.kugel((s * .21 * k, 0, 0), .19 * k, 'dunkel', 14, (1, .3, .8)); q.rohr((s * .38 * k, 0, .02), (s * .50 * k, .42 * k, .05), .025 * k, 'rot', 6)
    q.rohr((-.1 * k, 0, .05 * k), (.1 * k, 0, .05 * k), .03 * k, 'rot', 6); return [_st(q, glatt=True)]


def leiter(p):
    """Holzleiter: h, b."""
    h, b = p.get('h', 10), p.get('b', .9); q = Bau()
    for s in (-1, 1):
        q.kiste((s * b / 2, 0, h / 2), (.13, .16, h), p.get('material', 'gelb'))
    for z in np.arange(.4, h - .2, .5):
        q.rohr((-b / 2, 0, z), (b / 2, 0, z), .06, p.get('material', 'gelb'), 8)
    return [_st(q)]


def rahmen(p):
    """Balkenrahmen: b, h, dicke; zwei Pfosten, Querbalken, Schrägen. Steht in der x-z-Ebene."""
    b, h, d = p.get('b', 20), p.get('h', 7.6), p.get('dicke', .5); m = p.get('material', 'holz_hell'); L = []
    for s in (-1, 1):
        q = Bau(); q.kiste((0, 0, h / 2), (d, d, h), m); L.append(_st(q, (s * (b / 2 - d / 2), 0, 0)))
    q = Bau(); q.kiste((0, 0, h - d / 2), (b + .3, d * 1.1, d), m); L.append(_st(q))
    for s in (-1, 1):
        q = Bau(); q.rohr((s * (b / 2 - d), 0, h - 2.4), (s * (b / 2 - 2.4), 0, h - d), d * .30, m, 8); L.append(_st(q))
    return L


def rollrasen(p):
    """Rasenbahnen im Rechteck x0,x1,y0,y1 mit ausgesparten Kreisen frei [[x,y,r],...] und runden Ecken."""
    x0, x1, y0, y1 = p['x0'], p['x1'], p['y0'], p['y1']; n = p.get('bahnen', 10); w = (x1 - x0) / n; L = []; s = .2; e = p.get('ecke', 1.2)
    for i in range(n):
        q = Bau(); V, F, I = [], [], {}; m = round(w / s); c = x0 + i * w
        def ecke(a, b):
            if (a, b) not in I:
                x, y = c + a * w / m, y0 + b * s; I[a, b] = len(V); V.append([x - c - w / 2, y, .07 + .025 * math.sin(x * 2.1) * math.cos(y * 1.7)])
            return I[a, b]
        for a in range(m):
            for b in range(int((y1 - y0) / s)):
                x, y = c + (a + .5) * w / m, y0 + (b + .5) * s; dx, dy = max(0, abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + e), max(0, y - y1 + e)
                if math.hypot(dx, dy) > e or any(math.hypot(x - u, y - v) < r for u, v, r in p.get('frei', [])):
                    continue
                F.append([ecke(a, b), ecke(a + 1, b), ecke(a + 1, b + 1), ecke(a, b + 1)])
        if F:
            q.roh(V, F, ('hellgruen', 'rasen')[i % 2]); q.kiste((0, y0, .0), (w, .04, .16), 'gruen'); L.append(_st(q, (c + w / 2, 0, 0), glatt=True))
    return L


def knochenhecke(p):
    """Hecke in Form eines Hundeknochens, steht aufrecht in der x-z-Ebene: l, r."""
    l, r = p.get('l', 3.2), p.get('r', .5); q = Bau(); B = _t()._blob
    for i, u in enumerate(np.linspace(-.5, .5, 7)):
        B(q, (u * l, 0, r * 1.9), r * 1.0, 'gruen', i, st=(1, .8, 1))
    for s in (-1, 1):
        for t in (-1, 1):
            B(q, (s * l * .56, 0, r * 1.9 + t * r * .95), r * 1.12, 'hellgruen', s + 3 * t + 9, st=(1, .8, 1))
    return [_st(q, glatt=True)]


def apfelbaum(p):
    """Großer Apfelbaum mit freier Vorderseite (-y) für ein Baumhaus: h (Stamm bis Kronenmitte), r (Kronenradius)."""
    h, r = p.get('h', 14.5), p.get('r', 4.4); q = Bau(); T = _t(); d = p.get('dick', .62); z = random.Random(5)
    T._weg(q, T.glaetten([(0, 0, 0), (.18, .1, h * .33), (-.15, 0, h * .66), (0, 0, h)], 6), d, 'holz2', 14)
    for a in np.arange(5) * 1.257:
        q.rohr((math.cos(a) * d * .5, math.sin(a) * d * .5, 1.1), (math.cos(a) * d * 2.6, math.sin(a) * d * 2.6, -.25), d * .55, 'holz2', 8, d * .15)
    K = []
    for i, w in enumerate(np.radians([-28, 8, 42, 74, 106, 138, 172, 208])):
        K.append((math.cos(w) * r * .70, math.sin(w) * r * .70, h - .2 + 1.6 * max(0, math.sin(w)), r * .42))
    K += [(0, r * .62, h + 3.3, r * .46), (-r * .42, r * .55, h + 2.4, r * .42), (r * .42, r * .55, h + 2.4, r * .42), (0, 0, h - .75, r * .46)]
    for i, (x, y, c, R) in enumerate(K):
        q.rohr((0, 0, h - 2.6), (x * .8, y * .8, c - .3), d * .38, 'holz2', 8, d * .16); T._blob(q, (x, y, c), R, ('gruen', 'hellgruen')[i % 2], i + 3, 18)
        for _ in range(5):
            a, b = z.uniform(0, 6.28), z.uniform(-.5, .9); q.kugel((x + math.cos(a) * math.cos(b) * R * 1.03, y + math.sin(a) * math.cos(b) * R * 1.03, c + math.sin(b) * R * 1.03), .26, 'rot', 12)
    return [_st(q, glatt=True)]


def rinne(p):
    """Offene Wasserrinne an Haltern: punkte, r, decke (Höhe der Aufhängung). In Stücken montierbar."""
    T = _t(); S = T.rutsche(dict(punkte=p['punkte'], r=p.get('r', .34), material=p.get('material', 'kupfer'))); P = np.array(p['punkte'], float); L = list(S); q = Bau()
    for u in np.linspace(.06, .94, p.get('halter', 5)):
        x = np.array([np.interp(u, np.linspace(0, 1, len(P)), P[:, i]) for i in range(3)]); q.rohr(x + [0, .33, .3], (x[0], x[1] + .33, p.get('decke', -2.2)), .045, 'stahl', 6); q.rohr(x + [0, -.33, .3], (x[0], x[1] - .33, p.get('decke', -2.2)), .045, 'stahl', 6)
    L.append(_st(q)); return L


def wasserband(p):
    """Fließendes Wasser entlang punkte: b (Breite), dick."""
    P = _t().glaetten(p['punkte'], 10); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; s = np.cross(T, [0, 1., 0]) if p.get('quer') == 'y' else None; b = p.get('b', .5); q = Bau(); n = 7; V = []
    X = np.array(p.get('richtung', [0, 1, 0]), float)
    for i, x in enumerate(P):
        N = np.cross(T[i], X); N /= max(1e-6, np.linalg.norm(N)); w = b * (1 + .35 * i / len(P))
        V += [x + X * (u * w / 2) + N * (.07 * math.sin(u * 5 + i * .7) + p.get('dick', .10) * (1 - u * u)) for u in np.linspace(-1, 1, n)]
    q.roh(V, [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(len(P) - 1) for j in range(n - 1)], 'pool'); return [_st(q, glatt=True)]


def steinring(p):
    """Ring aus runden Steinen um einen Teich: r, n."""
    r, n = p.get('r', 2.8), p.get('n', 22); L = []; z = random.Random(8); m = max(1, n // 11)
    for k in range(0, n, m):
        q = Bau()
        for i in range(k, min(n, k + m)):
            a = i * 2 * math.pi / n; g = z.uniform(.30, .44); q.kugel((math.cos(a) * r, math.sin(a) * r, .10), g, ('beton', 'sand', 'weiss')[i % 3], 12, (1.1, .95, .7))
        L.append(_st(q, glatt=True))
    return L


def rasensprenger(p):
    q = Bau(); q.rohr((0, 0, 0), (0, 0, .75), .07, 'stahl', 10); q.kiste((0, 0, .06), (.9, .16, .12), 'rot'); q.kiste((0, 0, .06), (.16, .9, .12), 'rot'); q.rohr((-.45, 0, .82), (.45, 0, .82), .08, 'gelb', 10); q.kugel((0, 0, .82), .15, 'rot', 12); return [_st(q)]


def zaun(p):
    """Lattenzaun entlang x: b, h."""
    b, h = p.get('b', 20), p.get('h', 1.5); q = Bau(); m = p.get('material', 'weiss')
    for x in np.arange(-b / 2, b / 2, .55):
        q.kiste((x, 0, h * .46), (.34, .08, h * .92), m); q.roh([[x - .17, -.04, h * .92], [x + .17, -.04, h * .92], [x, -.04, h * 1.08], [x - .17, .04, h * .92], [x + .17, .04, h * .92], [x, .04, h * 1.08]], [[0, 1, 2, 2], [4, 3, 5, 5], [0, 2, 5, 3], [1, 4, 5, 2]], m)
    for z in (.3, .72):
        q.kiste((0, .08, h * z), (b, .08, .14), m)
    return [_st(q)]


def lichtkegel(p):
    """Sonnenstrahlen: a (Mitte oben), b (Mitte unten), r1, r2."""
    A, B = np.array(p['a'], float), np.array(p['b'], float); q = Bau(); q.rohr(A, B, p.get('r1', 2.), 'sonnenstrahl', 40, p.get('r2', 3.)); return [_st(q, glatt=True)]


def baumhausdeck(p):
    """Deck mit Geländer, vorn eine Öffnung für die Rutsche: b, t."""
    b, t = p.get('b', 5.4), p.get('t', 5.0); T = _t(); L = [T.deck(dict(b=b, t=t, h=.2))[0]]; q = Bau(); m = p.get('material', 'gelb'); o = p.get('luecke', [.2, 1.8]); W = [[(-b / 2, t / 2), (-b / 2, -t / 2), (o[0], -t / 2)], [(o[1], -t / 2), (b / 2, -t / 2), (b / 2, t / 2)]]
    for w in W:
        for (x, y), (u, v) in zip(w, w[1:]):
            l = math.hypot(u - x, v - y); n = max(1, round(l / .5))
            for i in range(n + 1):
                q.kiste((x + (u - x) * i / n, y + (v - y) * i / n, .65), (.10, .10, .95), m)
            q.rohr((x, y, 1.12), (u, v, 1.12), .07, m, 8)
    L.append(_st(q)); q = Bau()
    for s in (-1, 1):
        q.rohr((s * b * .42, -t * .3, 0), (s * .3, 0, -2.6), .16, 'holz', 8); q.rohr((s * b * .42, t * .3, 0), (s * .3, 0, -2.6), .16, 'holz', 8)
    L.append(_st(q)); return L


def gartenplan(p):
    """Leuchtende Zeichnung auf der Schnittwand: Linienzüge [[ [x,z],... ],...], r."""
    L = []; r = p.get('r', .09); m = p.get('material', 'licht')
    for Z in p['linien']:
        P = np.array([[x, 0, z] for x, z in Z], float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(s[-1] / .8)); f = lambda u: np.array([np.interp(u, s, P[:, i]) for i in range(3)])
        for k in range(0, n, 4):
            q = Bau(); [q.rohr(f(s[-1] * j / n), f(s[-1] * (j + .62) / n), r, m, 8) for j in range(k, min(n, k + 4))]; L.append(_st(q))
    return L


def inselchen(p):
    """Kleine schwebende Gartenscholle als Wunschmodell: r."""
    r = p.get('r', 1.); q = Bau(); T = _t(); T._drehkoerper(q, [(.02, -r * .9), (r * .45, -r * .62), (r * .86, -r * .22), (r * .98, -r * .04)], 'erde', 20); T._drehkoerper(q, [(r * .98, -r * .06), (r * 1.02, .02), (r * .9, r * .06), (.02, r * .09)], 'hellgruen', 24)
    q.rohr((0, r * .2, 0), (0, r * .2, r * .8), r * .08, 'holz2', 8)
    for k in range(4):
        T._blob(q, (r * .24 * math.cos(k * 2.1), r * .2 + r * .2 * math.sin(k * 2.1), r * (.95 + .12 * k)), r * .30, ('gruen', 'hellgruen')[k % 2], k)
    for k in range(9):
        a = k * .7; x, y = r * .7 * math.cos(a), r * .7 * math.sin(a); q.rohr((x, y, 0), (x, y, r * .28), .02, 'gruen', 5); q.kugel((x, y, r * .30), r * .10, ('rot', 'gelb', 'rosa', 'orange')[k % 4], 8)
    for k in range(5):
        a = k * 1.4; q.kugel((r * .24 * math.cos(a), r * .2 + r * .38 * math.sin(a) - .08, r * 1.05 + r * .1 * k), r * .07, 'rot', 8)
    return [_st(q, glatt=True)]


def fossil(p):
    """Fund in der Schnittwand, liegt in der x-z-Ebene: art knochen | ammonit | schaedel | kiste, g (Größe)."""
    g = p.get('g', 1.); q = Bau(); m = p.get('material', 'stoff'); art = p.get('art', 'knochen')
    if art == 'knochen':
        q.rohr((-g, 0, 0), (g, 0, 0), g * .20, m, 14); [q.kugel((s * g * 1.05, 0, t * g * .22), g * .30, m, 14) for s in (-1, 1) for t in (-1, 1)]
    elif art == 'ammonit':
        w = np.linspace(0, 5.2 * math.pi, 70); r = g * .10 * np.exp(w * .15); P = np.c_[r * np.cos(w), w * 0, r * np.sin(w)]
        for a, b, x in zip(P, P[1:], r):
            q.rohr(a, b, x * .36, m, 10)
        for i in range(20, 70, 4):
            q.kugel(P[i] * 1.0 + [0, -r[i] * .1, 0], r[i] * .40, 'holz_hell', 10, (1, .9, 1))
    elif art == 'schaedel':                                # Dinosaurier mit Rippen
        q.kugel((0, 0, 0), g * .62, m, 20, (1.15, .5, .85)); q.rohr((-g * .3, 0, -g * .05), (-g * 1.45, 0, -g * .22), g * .36, m, 16, g * .20); q.rohr((g * .1, 0, -g * .52), (-g * 1.25, 0, -g * .72), g * .12, m, 10, g * .08); q.kugel((-g * .12, -g * .30, g * .12), g * .17, 'dunkel', 14, (1, .5, 1)); q.kugel((-g * 1.25, -g * .16, -g * .08), g * .06, 'dunkel', 8)
        for k in range(7):
            q.rohr((-g * (.45 + .14 * k), -.02, -g * (.42 + .012 * k)), (-g * (.45 + .14 * k), -.02, -g * (.60 + .01 * k)), g * .045, 'schnee', 6, .01)
        W = _t().glaetten([(g * .6, 0, 0), (g * 1.6, 0, g * .35), (g * 2.8, 0, g * .25), (g * 4.0, 0, -g * .25), (g * 5.2, 0, -g * .2)], 5)
        for k, x in enumerate(W):
            q.kugel(x, g * .19 * (1 - .5 * k / len(W)), m, 10)
            if 3 < k < 15 and k % 2:
                l = g * (1.15 - abs(k - 9) * .09); q.rohr(x, x + [g * .10, -.02, -l * .6], g * .07, m, 8); q.rohr(x + [g * .10, -.02, -l * .6], x + [-g * .08, -.02, -l], g * .07, m, 8, g * .03)
    else:
        q.kiste((0, 0, g * .3), (g * 1.5, g * .8, g * .6), 'holz'); q.rohr((-g * .76, 0, g * .6), (g * .76, 0, g * .6), g * .40, 'holz2', 18)
        for x in (-.6, 0, .6):
            q.kiste((x * g, 0, g * .3), (g * .12, g * .84, g * .62), 'gold'); q.rohr(((x - .06) * g, 0, g * .6), ((x + .06) * g, 0, g * .6), g * .42, 'gold', 18)
        q.kiste((0, -g * .42, g * .55), (g * .26, g * .08, g * .3), 'gold')
        for k in range(9):
            q.rohr((g * (.95 + .09 * k), -.05, -.02 + .06 * (k % 3)), (g * (.95 + .09 * k), -.05 - .07, -.02 + .06 * (k % 3)), g * .10, 'gold', 12)
    return [_st(q, glatt=art != 'kiste')]


FORMEN_GARTEN = {
    'fossil': (fossil, 'Fund in der Schnittwand: art knochen|ammonit|schaedel|kiste, g'),
    'moehrenbeet': (moehrenbeet, 'Gemüsebeet mit Riesenmöhren, die nach unten ragen: b, t, lang, lang2'), 'zwerg': (zwerg, 'Gartenzwerg: h'), 'maulwurf': (maulwurf, 'Maulwurf, schaut nach -y: h'), 'helm': (helm, 'Bauhelm mit Lampe: r'), 'sonnenbrille': (sonnenbrille, 'g'),
    'leiter': (leiter, 'h, b, material'), 'rahmen': (rahmen, 'Balkenrahmen in der x-z-Ebene: b, h, dicke'), 'rollrasen': (rollrasen, 'Rasenbahnen: x0, x1, y0, y1, bahnen, frei [[x,y,r]]'), 'knochenhecke': (knochenhecke, 'Hecke als Hundeknochen: l, r'),
    'apfelbaum': (apfelbaum, 'großer Baum mit Platz für ein Baumhaus: h, r, dick'), 'rinne': (rinne, 'Wasserrinne an der Decke: punkte, r, decke'), 'wasserband': (wasserband, 'fließendes Wasser, Wasserfall: punkte, b, richtung'), 'steinring': (steinring, 'Teichrand: r, n'),
    'rasensprenger': (rasensprenger, ''), 'zaun': (zaun, 'Lattenzaun entlang x: b, h, material'), 'lichtkegel': (lichtkegel, 'Sonnenstrahl: a, b, r1, r2'), 'baumhausdeck': (baumhausdeck, 'b, t, luecke [x0,x1] vorn'), 'gartenplan': (gartenplan, 'leuchtende Zeichnung: linien [[[x,z],...]]'), 'inselchen': (inselchen, 'Gartenscholle als Wunschmodell: r'),
}
