"""Achterbahn-Baukasten: Strecke mit Neigung, Schienen, Stützen, Wagen, Kette, Wasserrad, Bahnhof, Tunnel."""
import math
import numpy as np
from .stadt import Bau


def gleis(punkte, schritt=.4, kurve=0., looping=0., glatt=True):
    """Gleichmäßig abgetastete Strecke mit Oben-Vektor. kurve: Schräglage in Kurven, looping: volle Fliehkraft (Zahl oder je Stützpunkt)."""
    from .teile import glaetten
    P = np.array(punkte, float); n0 = len(P); Q = glaetten(P, 14) if glatt and n0 > 2 else P; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = max(2, round(s[-1] / schritt)); t = np.linspace(0, s[-1], n + 1); R = np.stack([np.interp(t, s, Q[:, i]) for i in range(3)], 1)
    je = lambda w: np.interp(t / s[-1] * (n0 - 1), np.arange(n0), w) if np.ndim(w) else np.full(n + 1, float(w)); u = np.interp(t, s, np.linspace(0, n0 - 1, len(Q))); je = lambda w: np.interp(u, np.arange(n0), w) if np.ndim(w) else np.full(n + 1, float(w))
    T = np.gradient(R, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; K = np.gradient(T, axis=0) / schritt; k = np.ones(9) / 9; K = np.stack([np.convolve(np.pad(K[:, i], 4, mode='edge'), k, 'valid') for i in range(3)], 1); H = K * [1, 1, 0]; O = np.array([0, 0, 1.]) + H * je(kurve)[:, None] + K * je(looping)[:, None]
    O -= (O * T).sum(1)[:, None] * T; O /= np.linalg.norm(O, axis=1)[:, None]; O = np.stack([np.convolve(np.pad(O[:, i], 4, mode='edge'), k, 'valid') for i in range(3)], 1); O -= (O * T).sum(1)[:, None] * T; O /= np.linalg.norm(O, axis=1)[:, None]; return R, O


def _st(b, **k):
    return dict(b=b, pos=(0, 0, 0), dreh=(0, 0, 0), **k)


def _po(p):
    P = np.array(p['punkte'], float); O = np.array(p['oben'], float) if p.get('oben') is not None else gleis(P, kurve=p.get('kurve', 0))[1]; P = P if len(P) == len(O) else gleis(P)[0]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; return P, O, T, np.cross(T, O)


def _band(q, P, S, O, x, z, r, mat, n=8):
    """Durchgehendes Rohr parallel zur Strecke (seitlich x, Höhe z)."""
    M = P + S * x + O * z; a = np.arange(n) * 2 * np.pi / n; V = (M[:, None] + np.cos(a)[None, :, None] * S[:, None] * r + np.sin(a)[None, :, None] * O[:, None] * r).reshape(-1, 3); k = len(M); q.roh(V, [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(k - 1) for j in range(n)], mat)


def schiene(p):
    """Gleis in Montagestücken: zwei Schienen, Mittelrohr, Schwellen."""
    P, O, T, S = _po(p); m, g = p.get('material', 'rot'), p.get('stueck', 8); w = .62; L = []
    for a in range(0, len(P) - 1, g):
        b = min(len(P), a + g + 1); q = Bau(); X = slice(a, b)
        if b - a < 2:
            continue
        for x in (-w, w):
            _band(q, P[X], S[X], O[X], x, 0, .10, m)
        _band(q, P[X], S[X], O[X], 0, -.42, .17, p.get('rohr', 'weiss'), 10)
        for i in range(a, b - 1, 2):
            for x in (-w, w):
                q.rohr(P[i] + S[i] * x, P[i] - O[i] * .42, .055, p.get('rohr', 'weiss'), 6)
            q.rohr(P[i] - S[i] * w, P[i] + S[i] * w, .05, m, 6)
        L.append(_st(q))
    return L


def bahnbeine(p):
    """Holzstützen: spitzen [[x,y,z],...]; je Stütze ein Montageteil mit Querstreben."""
    L = []; m = p.get('material', 'holz'); tief = p.get('tief', 1.2)
    for i, s in enumerate(p['spitzen']):
        x, y, z = s; q = Bau(); b = .55 + z * .085; w = p.get('winkel', [0] * 999)[i]; c, d = math.cos(w), math.sin(w); f = lambda u, h: (x + c * u, y + d * u, h); br = lambda h: .28 + (b - .28) * (1 - h / max(z, .1))
        for v in (-1, 1):
            q.rohr(f(v * br(-tief), -tief), f(v * .28, z), .15, m, 8)
        n = max(1, round(z / 2.6))
        for k in range(1, n + 1):
            h0, h1 = z * (k - 1) / n, z * k / n * .985; q.rohr(f(-br(h1), h1), f(br(h1), h1), .09, 'holz2', 6)
            if k > 1 or n == 1:
                q.rohr(f(-br(h0), h0), f(br(h1), h1), .07, 'holz2', 6)
        L.append(_st(q))
    return L


def wagen(p):
    """Achterbahnwagen, Fahrtrichtung -y, Schienenoberkante auf z=0."""
    m = p.get('material', 'gelb'); l, b = 2.9, 1.75; q = Bau(); V = []; n = 12
    for y, w, z0, z1 in ((-l * .62, .10, .42, .55), (-l * .5, .62, .30, .95), (-l * .30, 1., .24, 1.12), (l * .38, 1., .24, 1.12), (l * .5, .92, .28, 1.55)):
        V += [[-b / 2 * w, y, z1], [-b / 2 * w, y, z0 + .2], [-b / 2 * w * .75, y, z0], [b / 2 * w * .75, y, z0], [b / 2 * w, y, z0 + .2], [b / 2 * w, y, z1]]
    q.roh(V, [[6 * i + j, 6 * i + j + 1, 6 * i + j + 7, 6 * i + j + 6] for i in range(4) for j in range(5)], m); q.roh(V, [[6 * i + 5, 6 * i, 6 * i + 6, 6 * i + 11] for i in (0, 1)], m); q.roh(V[-6:], [[0, 1, 4, 5], [1, 2, 3, 4]], m)
    q.kiste((0, .25, .36), (b * .8, l * .62, .1), 'dunkel'); q.kiste((0, l * .40, .95), (b * .8, .16, 1.0), 'dunkel'); q.kiste((0, -l * .18, .62), (b * .92, .5, .1), 'dunkel')
    for s in (-1, 1):
        q.kiste((s * b * .47, .1, 1.12), (.10, l * .72, .10), 'weiss'); q.kiste((s * b * .43, -l * .52, .62), (.22, .12, .22), 'licht')
        for y in (-l * .3, l * .32):
            q.rohr((s * .52, y, .16), (s * .74, y, .16), .20, 'dunkel', 18)
    return [_st(q)]


def unterraeder(p):
    """Räder, die die Schiene von unten umgreifen."""
    q = Bau()
    for s in (-1, 1):
        for y in (-.87, .93):
            q.kiste((s * .86, y, -.02), (.10, .34, .75), 'stahl'); q.rohr((s * .50, y, -.26), (s * .80, y, -.26), .15, 'orange', 18); q.rohr((s * .80, y, .02), (s * .74, y, .02), .13, 'orange', 18)
    return [_st(q)]


def kette(p):
    P, O, T, S = _po(p); L = []; g = 6
    for a in range(0, len(P), g):
        q = Bau()
        for i in range(a, min(len(P), a + g)):
            c = P[i] - O[i] * .12; q.rohr(c - T[i] * .15, c + T[i] * .15, .11 if i % 2 else .075, 'dunkel' if i % 2 else 'stahl', 6)
        L.append(_st(q))
    return L


def wasserrad(p):
    """Wasserrad, Achse entlang y, Nabe im Ursprung. Gestell steht bis tief m darunter."""
    r, b, tief = p.get('r', 3.4), p.get('b', 1.5), p.get('tief', 4); q = Bau(); n = 14
    for y in (-b / 2, b / 2):
        a = np.linspace(0, 2 * np.pi, 41)
        for rr, w in ((r * .92, .17), (r * .62, .11)):
            for i in range(40):
                q.rohr((rr * math.cos(a[i]), y, rr * math.sin(a[i])), (rr * math.cos(a[i + 1]), y, rr * math.sin(a[i + 1])), w, 'holz', 6)
        for k in range(n // 2):
            c, s = math.cos(k * 2 * math.pi / n * 2), math.sin(k * 2 * math.pi / n * 2); q.rohr((0, y, 0), (r * .92 * c, y, r * .92 * s), .08, 'holz2', 6)
    for k in range(n):
        w = k * 2 * math.pi / n; q.roh([[r * u * math.cos(w), y, r * u * math.sin(w)] for u, y in ((.74, -b / 2), (1.06, -b / 2), (1.06, b / 2), (.74, b / 2))], [[0, 1, 2, 3]], ('holz_hell', 'holz')[k % 2])
    q.rohr((0, -b * .8, 0), (0, b * .8, 0), .20, 'stahl', 14); g = Bau()
    for y in (-b * .78, b * .78):
        for s in (-1, 1):
            g.rohr((s * 1.7, y, -tief), (0, y, .1), .16, 'holz2', 8)
    return [_st(g), dict(_st(q), spin=('y', p.get('tempo', .16)))]


def bahnhof(p):
    """Bahnsteig mit gestreiftem Dach, Gleis verläuft entlang x auf der -y-Seite davor."""
    l, t, h = p.get('l', 12), p.get('t', 3.4), p.get('h', 1.5); a = Bau()
    for i in range(int(l / .5)):
        a.kiste((-l / 2 + (i + .5) * .5, 0, h - .1), (.47, t, .2), ('holz', 'holz2')[i % 2])
    for x in np.linspace(-l / 2 + .4, l / 2 - .4, 5):
        for y in (-t / 2 + .3, t / 2 - .3):
            a.rohr((x, y, -.5), (x, y, h - .1), .13, 'holz2', 8)
    b = Bau()
    for x in (-l / 2 + .5, 0, l / 2 - .5):
        for y in (-t / 2 + .3, t / 2 - .3):
            b.rohr((x, y, h), (x, y, h + 3.6), .10, 'weiss', 8)
    c = Bau(); n = 14
    for i in range(n):
        x0, x1 = -l / 2 - .5 + i * (l + 1) / n, -l / 2 - .5 + (i + 1) * (l + 1) / n; m = ('rot', 'weiss')[i % 2]
        for s in (-1, 1):
            c.roh([[x0, s * (t / 2 + .6), h + 3.4], [x1, s * (t / 2 + .6), h + 3.4], [x1, 0, h + 4.7], [x0, 0, h + 4.7]], [[0, 1, 2, 3]], m); c.roh([[x0, s * (t / 2 + .6), h + 3.4], [x1, s * (t / 2 + .6), h + 3.4], [(x0 + x1) / 2, s * (t / 2 + .6), h + 2.95]], [[0, 1, 2, 2]], m)
    return [_st(a), _st(b), _st(c)]


def tunnel(p):
    """Steintunnel über einem Gleisstück, innen voller leuchtender Punkte."""
    P, O, T, S = _po(p); r = p.get('r', 2.6); L = []; g = p.get('stueck', 5); a = np.linspace(-.85, math.pi + .85, 13); rng = np.random.default_rng(4); zack = rng.uniform(.98, 1.16, (len(P), 13)); hz = lambda v: v * [1, 1, 0] / np.linalg.norm(v * [1, 1, 0], axis=1)[:, None]; S = hz(S); up = np.array([0, 0, 1.])
    for b in range(0, len(P) - 1, g):
        e = min(len(P), b + g + 1); q = Bau(); k = e - b; V = []
        if k < 2:
            continue
        for rr in (1.22, 1.):
            for i in range(b, e):
                f = zack[i] if rr > 1 else np.ones(13); V += [P[i] + up * .2 + S[i] * math.cos(x) * r * rr * f[j] + up * math.sin(x) * r * rr * f[j] for j, x in enumerate(a)]
        for lage, m in ((0, 'fels'), (1, 'dunkel')):
            o = lage * k * 13; F = [[o + i * 13 + j, o + i * 13 + j + 1, o + (i + 1) * 13 + j + 1, o + (i + 1) * 13 + j] for i in range(k - 1) for j in range(12)]; z = rng.random(len(F)) < (.45 if lage == 0 else 0.); q.roh(V, [f for f, g_ in zip(F, z) if not g_], m)
            if z.any():
                q.roh(V, [f for f, g_ in zip(F, z) if g_], 'gruen')
        for i in ((0,) if b == 0 else ()) + ((k - 1,) if e == len(P) else ()):
            q.roh(V, [[i * 13 + j, i * 13 + j + 1, k * 13 + i * 13 + j + 1, k * 13 + i * 13 + j] for j in range(12)], 'fels')
        for _ in range(16):
            i, x = rng.integers(b, e), rng.uniform(.1, math.pi - .1); q.kugel(P[i] + up * .2 + (S[i] * math.cos(x) + up * math.sin(x)) * r * rng.uniform(.80, .95), rng.uniform(.045, .10), ('leucht_gruen', 'licht')[int(rng.integers(4) == 0)], 8)
        L.append(_st(q))
    return L


def lichter(p):
    """Bunte Lämpchen links und rechts am Gleis."""
    P, O, T, S = _po(p); L = []; f = ('licht', 'leucht_rot', 'leucht_gruen', 'leucht_tuerkis'); k = 0
    for a in range(0, len(P), 24):
        q = Bau()
        for i in range(a, min(len(P), a + 24), 3):
            for x in (-.86, .86):
                q.kugel(P[i] + S[i] * x + O[i] * .02, .13, f[k % 4], 8)
            k += 1
        L.append(_st(q))
    return L


def urwaldbaum(p):
    """Riesiger Dschungelbaum mit Brettwurzeln, Lianen und Schirmkrone."""
    from .teile import _blob
    h = p.get('h', 24); s = p.get('seed', 1); r = np.random.default_rng(s); q = Bau(); w = h * .042; q.rohr((0, 0, -1), (0, 0, h * .80), w * 1.25, 'erde', 16, w * .75)
    for k in range(6):
        a = k * math.pi / 3 + r.uniform(-.2, .2); c, d = math.cos(a), math.sin(a); q.roh([[c * w, d * w, h * .17], [c * w * 3.2, d * w * 3.2, -.5], [c * w * .5, d * w * .5, -.5]], [[0, 1, 2, 2], [2, 1, 0, 0]], 'erde')
    for k in range(5):
        a = k * 1.257 + r.uniform(-.2, .2); e = np.array([math.cos(a) * h * .22, math.sin(a) * h * .22, h * r.uniform(.84, .93)]); q.rohr((0, 0, h * .66), e, w * .5, 'erde', 8, w * .25); _blob(q, e + [0, 0, h * .02], h * .155, ('gruen', 'hellgruen')[k % 2], k + s, 16, (1.25, 1.25, .55))
    _blob(q, (0, 0, h * .97), h * .19, 'gruen', s + 9, 16, (1.25, 1.25, .55))
    for k in range(5):
        a = r.uniform(0, 6.28); e = h * .2; x, y = math.cos(a) * e, math.sin(a) * e; q.rohr((x, y, h * .86), (x * 1.05, y * 1.05, h * r.uniform(.35, .6)), .05, 'gruen', 5)
    return [dict(_st(q), glatt=True)]


def flusswasser(p):
    b, t = p.get('b', 420), p.get('t', 8.4); n, m = 160, 12; u = np.linspace(-1, 1, n); x = np.sign(u) * (np.abs(u) * 40 + np.abs(u) ** 3 * (b / 2 - 40)); V = [[a, (j / m - .5) * t + _maeander(a), 0] for a in x for j in range(m + 1)]; q = Bau(); q.roh(V, [[i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1] for i in range(n - 1) for j in range(m)], 'fluss'); return [dict(_st(q), glatt=True)]


def _maeander(x):
    return 9 * np.sin(np.maximum(np.abs(x) - 34, 0) * .035) * np.sign(x)


def pfuetzen(p):
    r = np.random.default_rng(p.get('seed', 2)); L = []
    for x, y, g in p['orte']:
        q = Bau(); a = np.arange(20) * 2 * np.pi / 20; f = g * (1 + .22 * np.sin(a * 2 + r.uniform(0, 6)) + .12 * np.sin(a * 3 + r.uniform(0, 6))); V = [[x, y, .03]] + [[x + c * math.cos(b) * 1.3, y + c * math.sin(b), .03] for b, c in zip(a, f)]; q.roh(V, [[0, i + 1, (i + 1) % 20 + 1, (i + 1) % 20 + 1] for i in range(20)], 'matsch'); L.append(_st(q))
    return L


def _quader(q, m, w, b, t, z0, z1, mat, oben=1.):
    """Quader mit Mitte m (x,y), um w gedreht, Länge b, Tiefe t; oben: Verjüngung der Oberseite."""
    c, d = math.cos(w), math.sin(w); V = [[m[0] + c * x * f - d * y * f, m[1] + d * x * f + c * y * f, z] for z, f in ((z0, 1.), (z1, oben)) for x, y in ((-b / 2, -t / 2), (b / 2, -t / 2), (b / 2, t / 2), (-b / 2, t / 2))]; q.roh(V, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4] for i in range(4)], mat)


def fundamente(p):
    """Betonsockel unter bahnbeine: gleiche spitzen und winkel. Je Sockel ein Montageteil mit aufgeworfener Erde."""
    L = []; r = np.random.default_rng(3)
    for i, (x, y, z) in enumerate(p['spitzen']):
        w = p.get('winkel', [0] * 999)[i]; b = .55 + z * .085; q = Bau(); l = 2 * b + 1.25; a = np.arange(16) * math.pi / 8; f = 1 + .10 * np.sin(a * 3 + i); c, d = math.cos(w), math.sin(w); u, v = np.cos(a) * f * (l / 2 + .55), np.sin(a) * f * 1.35
        if p.get('erde'):  # eigenes Teil: Der Erdfleck liegt immer am Boden und fällt nie mit dem Sockel vom Himmel
            q.roh([[0, 0, .10]] + [[c * e - d * g, d * e + c * g, .02] for e, g in zip(u, v)], [[0, k + 1, (k + 1) % 16 + 1, (k + 1) % 16 + 1] for k in range(16)], 'matsch'); L.append({**_st(q), 'pos': (x, y, 0)}); continue
        _quader(q, (x, y), w, l, 1.35, -1., .42, 'beton', .90)
        for s in (-1, 1):
            q.rohr((x + c * s * b, y + d * s * b, .42), (x + c * s * b, y + d * s * b, .54), .30, 'stahl', 12)
        L.append(_st(q))
    return L


def erdflecken(p):
    """Aufgeworfene Erde unter fundamente (gleiche spitzen und winkel), mit art poppen kurz nach dem Aufsetzen bauen."""
    return fundamente({**p, 'erde': True})


def seilturm(p):
    """Portal über dem Gleis (Ursprung am Boden): h, breite (halber Abstand der Beine), quer (Höhe des unteren Querbalkens), winkel (Bogenmaß)."""
    h, b, w, m = p.get('h', 14), p.get('breite', 2.1), p.get('winkel', 0.), p.get('material', 'weiss'); c, d = math.cos(w), math.sin(w); f = lambda x, z: (c * x, d * x, z); n = p.get('stueck', 4); L = []; q = Bau(); g = lambda z: b + .55 * (1 - z / h)
    for s in (-1, 1):
        _quader(q, (c * s * g(0), d * s * g(0)), w, 1.7, 1.7, -1.2, .5, 'beton', .9)
    L.append(_st(q))
    for k in range(n):
        q = Bau(); z0, z1 = h * k / n, h * (k + 1) / n
        for s in (-1, 1):
            q.rohr(f(s * g(z0), z0 - .02), f(s * g(z1), z1), .27, m, 12); q.rohr(f(s * g(z1), z1 - .18), f(s * g(z1), z1 + .02), .34, 'rot', 12)
        if z1 > p.get('quer', h * .6):
            q.rohr(f(-g(z1), z1 - .1), f(g(z1), z1 - .1), .20, m, 10)
        L.append(_st(q))
    q = Bau(); [q.kugel(f(s * g(h), h + .25), .42, 'rot', 12) for s in (-1, 1)]; q.rohr(f(-g(h * .12), h * .12), f(g(h * .12), h * .12), .14, m, 8) if p.get('unten') else None; L.append(_st(q)); return L


def stangen(p):
    """Einzelne Stangen oder Seile: paare [[a, b], ...], r, material, je (Anzahl pro Montageteil), knoten (Schraubplatten an den Enden)."""
    L = []; P = p['paare']; g = p.get('je', 1); r, m = p.get('r', .1), p.get('material', 'orange')
    for i in range(0, len(P), g):
        q = Bau(); W = np.array(P[i:i + g], float); o = W.mean((0, 1)) if p.get('knoten') else W[:, 0].mean(0)  # Drehpunkt: Stangen wachsen aus der Mitte, Seile vom Turm aus
        for a, b in W - o:
            q.rohr(a, b, r, m, 8)
            if p.get('knoten'):
                [q.kugel(x, r * 1.7, 'stahl', 8) for x in (a, b)]
        L.append({**_st(q), 'pos': tuple(map(float, o))})
    return L


def sockel(p):
    """Kleine Betonsockel: orte [[x,y],...]."""
    L = []
    for x, y in p['orte']:
        q = Bau(); _quader(q, (x, y), .4, 1.3, 1.3, -.8, .32, 'beton', .85); L.append(_st(q))
    return L


def planlinie(p):
    """Leuchtende Strichlinie entlang punkte: zeigt einen geplanten Weg."""
    P, O, T, S = _po(p); L = []
    for a in range(0, len(P) - 3, 5):
        q = Bau(); q.rohr(P[a], P[a + 3], p.get('r', .22), p.get('material', 'licht'), 8); L.append(_st(q))
    return L


FORMEN_BAHN = {
    'fundamente': (fundamente, 'Betonsockel unter bahnbeine, gleiche spitzen und winkel'), 'erdflecken': (erdflecken, 'Erde rund um fundamente, gleiche spitzen und winkel, art poppen'), 'seilturm': (seilturm, 'Portalturm über dem Gleis: h, breite, quer, winkel'), 'stangen': (stangen, 'Streben oder Seile: paare [[a,b],...], r, material, je, knoten'), 'sockel': (sockel, 'kleine Betonsockel: orte'), 'planlinie': (planlinie, 'leuchtende Strichlinie entlang punkte'),
    'schiene': (schiene, 'Achterbahngleis entlang punkte (dicht), optional oben, material'), 'bahnbeine': (bahnbeine, 'Holzstützen: spitzen [[x,y,z],...]'), 'wagen': (wagen, 'Achterbahnwagen, fährt nach -y'), 'unterraeder': (unterraeder, 'Zusatzräder unter der Schiene, gehört in die Wagengruppe'),
    'kette': (kette, 'Zugkette entlang punkte'), 'wasserrad': (wasserrad, 'r, b, tief; Achse entlang y, Nabe im Ursprung'), 'bahnhof': (bahnhof, 'Bahnsteig mit Dach: l, t, h; Gleis auf der -y-Seite'), 'tunnel': (tunnel, 'Steintunnel mit Glühwürmchen über punkte: r'),
    'lichter': (lichter, 'bunte Lämpchen entlang punkte'), 'urwaldbaum': (urwaldbaum, 'Dschungelriese: h, seed'), 'flusswasser': (flusswasser, 'Wasserfläche des Flusses entlang x: b, t (nur mit Feld fluss)'), 'pfuetzen': (pfuetzen, 'Matschpfützen: orte [[x,y,r],...]'),
}
