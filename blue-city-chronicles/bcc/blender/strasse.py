"""Bauteile für Straßen, Autos und Bauernhof: Auto, Straße mit Looping, Stelzen, Kuh, Hühner, Wäscheleine, Windrad mit Haken ..."""
import math
import random
import numpy as np
from .stadt import Bau


def _t():
    from . import teile
    return teile


def _st(b, pos=(0, 0, 0), dreh=(0, 0, 0), **k):
    return dict(b=b, pos=tuple(map(float, pos)), dreh=dreh, **k)


# ---------------------------------------------------------------- Gelände
def hang_hoehe(h, x, y):
    """Hang entlang x: oben (Höhe h['h']) links von x0, unten 0 rechts von x1."""
    u = np.clip((h['x1'] - np.asarray(x, float)) / (h['x1'] - h['x0']), 0, 1); return h['h'] * u * u * (3 - 2 * u)


# ---------------------------------------------------------------- Auto
def auto(p):
    """Offenes Auto, fährt nach -y, Ursprung am Boden: l, b, material. Platz für Figuren bei y=-0.1 (Sitz z=0.95) und hinten."""
    l, b, m = p.get('l', 6.2), p.get('b', 3.0), p.get('material', 'rot'); q = Bau(); g = Bau(); T = _t(); L = []
    pr = [(-.50, .62), (-.49, 1.02), (-.42, 1.32), (-.17, 1.46), (-.16, 1.02), (.30, 1.02), (.31, 1.50), (.44, 1.46), (.50, 1.18), (.50, .62)]      # Seitenriss
    ob = [(-.50, .62), (-.49, 1.02), (-.42, 1.32), (-.17, 1.46), (.31, 1.50), (.44, 1.46), (.50, 1.18), (.50, .62)]
    for s in (-1, 1):                                                # Seitenwände mit runder Kante
        x0, x1 = s * (b / 2 - .28), s * b / 2; V = [(x0, y * l, z) for y, z in ob] + [(x1 * .985, y * l, z - .07) for y, z in ob]; n = len(ob); F = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]; q.roh(V, F, m); q.roh([V[n + i] for i in range(n)], [[0, 1, 2, 7], [2, 3, 6, 7], [3, 4, 5, 6]], m); q.roh([V[i] for i in range(n)], [[0, 1, 2, 7], [2, 3, 6, 7], [3, 4, 5, 6]], m)
    w = b - .5
    V = [(s * w / 2, y * l, z) for y, z in pr for s in (-1, 1)]; q.roh(V, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(pr) - 1)], m)
    q.kiste((0, 0, .60), (b - .1, l * .985, .16), 'dunkel'); q.kiste((0, .065 * l, 1.0), (w - .1, .44 * l, .08), 'holz2')
    q.kiste((0, -.335 * l, 1.425), (.55, .30 * l, .05), 'schnee'); q.kiste((0, .40 * l, 1.50), (.55, .16 * l, .05), 'schnee')
    for y in (-.02, .20):                                             # Sitzbänke
        q.kiste((0, y * l + .1, 1.16), (w - .2, .9, .3), 'holz_hell'); q.kiste((0, y * l + .62, 1.45), (w - .2, .22, .85), 'holz_hell')
    q.rohr((-w / 2, -.165 * l, 1.45), (-w / 2, -.13 * l, 2.25), .06, 'schnee', 8); q.rohr((w / 2, -.165 * l, 1.45), (w / 2, -.13 * l, 2.25), .06, 'schnee', 8); q.rohr((-w / 2, -.13 * l, 2.25), (w / 2, -.13 * l, 2.25), .06, 'schnee', 8)
    g.tafel((-w / 2, -.165 * l, 1.47), (w, 0, 0), (0, .035 * l, .76), 'glas')
    k = 20; W = [(-.55 + .27 * math.cos(a), -.105 * l + .05 * math.sin(a), 1.72 + .27 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, k)]; T._weg(q, W, .035, 'dunkel', 6)
    for s in (-1, 1):
        q.kugel((s * b * .33, -.492 * l, 1.05), .27, 'schnee', 16, (1, .5, 1)); q.kugel((s * b * .33, -.505 * l, 1.05), .19, 'licht', 14, (1, .5, 1)); q.kiste((s * b * .36, .502 * l, 1.08), (.42, .06, .22), 'orange')
    q.kiste((0, -.51 * l, .72), (b * .94, .22, .24), 'stahl'); q.kiste((0, .51 * l, .72), (b * .94, .22, .24), 'stahl'); q.kiste((0, -.525 * l, .98), (.9, .05, .20), 'dunkel')
    L.append(_st(q)); L.append(_st(g))
    for y in (-.31, .31):
        for s in (-1, 1):
            r = Bau(); r.rohr((-.21, 0, 0), (.21, 0, 0), .62, 'dunkel', 26); r.rohr((-.23, 0, 0), (.23, 0, 0), .34, 'stahl', 18); r.rohr((-.25, 0, 0), (.25, 0, 0), .12, 'grau', 10)
            for a in np.arange(5) * 1.2566:
                r.kiste((s * .235, .22 * math.cos(a), .22 * math.sin(a)), (.03, .08, .08), 'dunkel')
            L.append(_st(r, (s * (b / 2 - .10), y * l, .62), spin=('x', 1.6)))
    return L


def wurst(p):
    """Große Wurst entlang x: l, r."""
    l, r = p.get('l', 1.3), p.get('r', .2); q = Bau(); P = [((u - .5) * l, 0, .16 * l * (2 * u - 1) ** 2) for u in np.linspace(0, 1, 9)]; _t()._weg(q, P, r, 'ziegel', 14)
    for e in (P[0], P[-1]):
        q.kugel(e, r * 1.0, 'ziegel', 14)
    q.rohr(P[0], (P[0][0] - r * 1.5, 0, P[0][2] + r * .8), r * .25, 'holz', 8); q.rohr(P[-1], (P[-1][0] + r * 1.5, 0, P[-1][2] + r * .8), r * .25, 'holz', 8); return [_st(q, glatt=True)]


# ---------------------------------------------------------------- Straße
def strasse(p):
    """Fahrbahn entlang punkte (dicht) mit oben: b, stueck (Punkte je Bauteil), rand, dicke. Rot-weiße Ränder, gelbe Mittelstriche."""
    P, O = np.array(p['punkte'], float), np.array(p['oben'], float); b = p.get('b', 4.6); m = p.get('stueck', 6); d = p.get('dicke', .30); L = []
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; O = O - (O * T).sum(1)[:, None] * T; O /= np.linalg.norm(O, axis=1)[:, None]; X = np.cross(T, O); fr = ('weiss', 'beton') if not p.get('rand') else ('weiss', p['rand'])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    def leiste(q, I, x0, x1, z0, z1, mat):
        V = [P[i] + X[i] * x + O[i] * z for i in I for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]; n = len(I); F = [[4 * k + j, 4 * k + (j + 1) % 4, 4 * k + 4 + (j + 1) % 4, 4 * k + 4 + j] for k in range(n - 1) for j in range(4)] + [[0, 1, 2, 3], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]]; q.roh(V, F, mat)
    for a in range(0, len(P) - 1, m):
        I = list(range(a, min(len(P), a + m + 1))); c = P[I[len(I) // 2]]; q = Bau(); leiste(q, I, -b / 2, b / 2, -d, 0, 'strasse')
        for i in I[:-1]:
            f = fr[int(s[i] / 1.1) % 2]
            for v in (-1, 1):
                leiste(q, [i, i + 1], v * (b / 2 - .02), v * (b / 2 + .42), -d * 1.1, .16, f)
        for i in I[:-1]:
            if (s[i] % 2.6) < 1.4:
                leiste(q, [i, i + 1], -.12, .12, 0, .025, 'gelb')
        for k in range(len(q.V)):
            q.V[k] = q.V[k] - c
        L.append(_st(q, c))
    return L


def stelzen(p):
    """Bunte Stützen: orte [[x, y, z_oben, z_unten, winkel], ...], b."""
    L = []; b = p.get('b', 4.2); F = p.get('farben_', ['holz', 'holz2'])
    for i, (x, y, z, u, w) in enumerate(p['orte']):
        q = Bau(); h = z - u; c, s = math.cos(w), math.sin(w); m = F[i % len(F)]; f = lambda a, zz: (c * a, s * a, zz); sp = b * .36
        for v in (-1, 1):
            q.rohr(f(v * (sp + h * .05), -.5), f(v * sp, h), .24, m, 12); q.rohr(f(v * (sp + h * .05), -.4), f(v * (sp + h * .05), .22), .5, 'schnee', 14)
        q.rohr(f(-b * .55, h), f(b * .55, h), .24, m, 10)
        for k in range(1, int(h // 4) + 1):
            zz = h - k * 4 + .4; e = sp + (h - zz) * .05; q.rohr(f(-e, zz), f(e, zz), .13, 'schnee', 8)
        L.append(_st(q, (x, y, u)))
    return L


# ---------------------------------------------------------------- Bauernhof
def kuh(p):
    """Schlafende Kuh, liegt, Kopf nach -x, Flanke nach -y: g."""
    g = p.get('g', 1.); q = Bau(); e = lambda *a: tuple(x * g for x in a); r = random.Random(2)
    q.kugel(e(0, 0, .85), 1.0 * g, 'schnee', 30, (1.55, .85, .86)); q.kugel(e(-1.0, 0, .95), .72 * g, 'schnee', 24, (1., .95, 1.)); q.kugel(e(1.1, 0, .85), .75 * g, 'schnee', 24, (1., 1., .95))
    for x, z, s in ((-.45, 1.10, .46), (.55, 1.25, .50), (1.35, .80, .38), (.10, .45, .32)):
        y = -.85 * math.sqrt(max(.05, 1 - (x / 1.62) ** 2 - ((z - .85) / .9) ** 2)); q.kugel(e(x, y * .97, z), s * g, 'dunkel', 18, (1., .22, .85))
    q.kugel(e(.35, .05, 1.62), .52 * g, 'dunkel', 18, (1.2, 1., .22))
    q.rohr(e(-1.35, -.1, 1.0), e(-1.95, -.25, .95), .40 * g, 'schnee', 18, .36 * g); q.kugel(e(-2.10, -.30, .88), .50 * g, 'schnee', 22, (1.05, .95, .95)); q.kugel(e(-2.55, -.40, .66), .36 * g, 'rosa', 20, (.95, 1., .80))
    q.kugel(e(-2.0, -.70, 1.02), .27 * g, 'dunkel', 14, (1.1, .4, 1.))
    for s in (-1, 1):
        q.kugel(e(-2.80, -.42 + s * .14, .74), .055 * g, 'dunkel', 8); q.rohr(e(-1.98, -.30 + s * .30, 1.28), e(-1.98, -.30 + s * .52, 1.62), .085 * g, 'holz_hell', 10, .02); q.kugel(e(-1.85, -.30 + s * .58, 1.10), .24 * g, 'schnee', 12, (.6, 1.2, .5))
        for k in range(5):                                            # geschlossenes Auge mit Wimpernbogen
            a = math.pi * (.15 + .175 * k); q.kugel(e(-2.33 + .11 * math.cos(a), -.30 + s * .455, 1.03 - .07 * math.sin(a)), .028 * g, 'schnee' if s < 0 else 'dunkel', 6)
    for x in (-.75, .85):
        q.rohr(e(x, -.70, .30), e(x - .75, -1.05, .16), .17 * g, 'schnee', 12); q.kugel(e(x - .80, -1.07, .16), .19 * g, 'dunkel', 12, (1.1, 1., .85))
    q.rohr(e(1.80, 0, .9), e(2.15, -.45, .22), .06 * g, 'schnee', 8); q.kugel(e(2.18, -.50, .18), .16 * g, 'dunkel', 10); q.kugel(e(.95, -.80, .32), .26 * g, 'rosa', 14)
    q.rohr(e(-1.52, -.40, .72), e(-1.52, -.52, .50), .03 * g, 'rot', 6); q.kugel(e(-1.52, -.56, .42), .17 * g, 'gold', 12); return [_st(q, glatt=True)]


def schlafz(p):
    """Zzz über einer schlafenden Figur: g."""
    g = p.get('g', 1.); L = []
    for i, (x, z, s) in enumerate(((0, 0, .5), (-.45, .8, .7), (-.2, 1.8, .95))):
        q = Bau(); r = .10 * s * g; w = .5 * s * g; q.rohr((-w, 0, w), (w, 0, w), r, 'schnee', 8); q.rohr((w, 0, w), (-w, 0, -w), r, 'schnee', 8); q.rohr((-w, 0, -w), (w, 0, -w), r, 'schnee', 8); L.append(_st(q, (x * g, 0, z * g)))
    return L


def _huhn(q, o, w, g, k=0):
    m = ('schnee', 'orange', 'holz_hell', 'schnee')[k % 4]; c, s = math.cos(w), math.sin(w); f = lambda x, y, z: (o[0] + (c * x - s * y) * g, o[1] + (s * x + c * y) * g, o[2] + z * g)
    q.kugel(f(0, .02, .36), .34 * g, m, 14, (.95, .95, .88)); q.rohr(f(0, -.18, .48), f(0, -.24, .78), .17 * g, m, 12, .14 * g); q.kugel(f(0, -.24, .82), .165 * g, m, 12); q.rohr(f(0, -.38, .80), f(0, -.54, .77), .055 * g, 'gelb', 8, .01)
    for j in range(3):
        q.kugel(f(0, -.32 + j * .09, .98 + .02 * (j == 1)), .062 * g, 'rot', 8); q.rohr(f((j - 1) * .1, .26, .42), f((j - 1) * .2, .56, .78), .09 * g, m, 8, .03 * g)
    q.kugel(f(0, -.39, .69), .05 * g, 'rot', 8, (1, 1, 1.4))
    for v in (-1, 1):
        q.kugel(f(v * .125, -.31, .86), .032 * g, 'dunkel', 8); q.kugel(f(v * .31, .04, .38), .2 * g, m, 10, (.35, 1.1, .8))


def huehner(p):
    """Hühner: orte [[x, y, z, grad], ...] (0 = schaut nach -y), g."""
    L = []
    for i, (x, y, z, w) in enumerate(p['orte']):
        q = Bau(); _huhn(q, (0, 0, 0), math.radians(w), p.get('g', 1.), i); L.append(_st(q, (x, y, z), glatt=True))
    return L


def stall(p):
    """Hühnerstall aus einzelnen Brettern, offen für eine Durchfahrt entlang x: b (x), t (y), h."""
    b, t, h = p.get('b', 5.), p.get('t', 6.4), p.get('h', 3.6); L = []; r = random.Random(3)
    def brett(c, g, m, dreh=(0, 0, 0)):
        q = Bau(); q.kiste((0, 0, 0), g, m); L.append(_st(q, c, dreh))
    for s in (-1, 1):
        for i in range(int(t / .8)):
            brett((s * b / 2, -t / 2 + .4 + i * .8, h / 2), (.16, .74, h), ('holz', 'holz_hell')[i % 2])
        for i in range(int(b / .84)):
            brett((-b / 2 + .42 + i * .84, s * t / 2, h / 2), (.78, .16, h), ('holz', 'holz_hell')[i % 2])
        for i in range(5):
            brett((-b / 2 - .2 + (i + .5) * (b + .4) / 5, s * t * .27, h + .85), ((b + .4) / 5 - .05, t * .66, .16), 'ziegel', (-s * 28, 0, 0))
    return L


def waescheleine(p):
    """Wäscheleine entlang y: l, h, mit Wäsche außer der Mitte; luecke = freie Breite in der Mitte."""
    l, h = p.get('l', 11), p.get('h', 7); q = Bau(); L = []; f = p.get('luecke', 4.4)
    for s in (-1, 1):
        k = Bau(); k.rohr((0, 0, -1.), (0, 0, h), .15, 'holz2', 10); k.rohr((0, -.9, h), (0, .9, h), .11, 'holz2', 8); k.rohr((0, 0, h - 1.), (0, -s * .8, h), .08, 'holz2', 8); L.append(_st(k, (0, s * l / 2, 0)))
    k = Bau(); k.rohr((0, -l / 2, h), (0, l / 2, h), .045, 'dunkel', 6); L.append(_st(k)); F = ['stoff', 'tuerkis', 'sand', 'schnee']; y = -l / 2 + .8; i = 0
    while y < l / 2 - 1.1:
        if abs(y + .5) > f / 2:
            k = Bau(); w = 1.15; z = 1.5 + .4 * (i % 2); k.kiste((0, 0, -z / 2), (.06, w, z), F[i % 4]); k.kiste((0, 0, -z * .35), (.075, w, .18), 'schnee')
            for v in (-.4, .4):
                k.kiste((0, v, .04), (.13, .08, .26), 'holz_hell')
            L.append(_st(k, (0, y + .5, h)))
        y += 1.35; i += 1
    return L


def _hose(b, h, n=18):
    """Umriss einer riesigen Unterhose als Punktgitter (u quer, v von oben): Liste von Vierecken in u,v."""
    F = []; du = b / n
    for i in range(n):
        u0, u1 = -b / 2 + i * du, -b / 2 + (i + 1) * du; um = abs((u0 + u1) / 2) / (b / 2)
        unten = h * (.98 if um > .38 else .66 + .05 * (1 - um / .38)); m = 6
        for j in range(m):
            F.append((u0, u1, unten * j / m, unten * (j + 1) / m))
    return F


def unterhose(p):
    """Riesige gepunktete Unterhose in der y-z-Ebene (art leine) oder x-Ebene (art scheibe): b, h."""
    b, h, art = p.get('b', 3.6), p.get('h', 2.8), p.get('art', 'leine'); q = Bau()
    if art == 'leine':
        f = lambda u, v, t=0.: (.16 * math.sin(u * 2.1 + v) + t, u, -v)
    else:                                                             # klebt vorn auf der Scheibe und den Seiten
        f = lambda u, v, t=0.: (u, -(.10 * math.sin(u * 2.6 + v * 1.4) + .06 + t) - v * .22 + .05 * u * u, -v)
    for u0, u1, v0, v1 in _hose(b, h):
        for t in (0., .07):
            q.roh([f(u0, v0, t), f(u1, v0, t), f(u1, v1, t), f(u0, v1, t)], [[0, 1, 2, 3]], 'schnee')
    for i in range(18):
        u0, u1 = -b / 2 + i * b / 18, -b / 2 + (i + 1) * b / 18
        for t in (-.03, .10):
            q.roh([f(u0, -.02, t), f(u1, -.02, t), f(u1, h * .11, t), f(u0, h * .11, t)], [[0, 1, 2, 3]], 'rosa')
    for i, (u, v) in enumerate([(a * b * .19 + (.09 * b if k % 2 else 0), h * (.24 + .20 * k)) for k in range(4) for a in range(-2, 3)]):
        if abs(u) > b * .45 or (v > h * .6 and abs(u) < b * .22):
            continue
        for t in (-.03, .10):
            c = np.array(f(u, v, t)); q.kugel(c, .17, 'rot', 12, (.2, 1, 1) if art == 'leine' else (1, .2, 1))
    return [_st(q)]


def hosenschirm(p):
    """Unterhose als Bremsfallschirm, hängt hinter dem Auto (+y): r, l."""
    r, l = p.get('r', 2.6), p.get('l', 6.); q = Bau(); n, m = 28, 9; V, F = [], []
    for i in range(m + 1):
        a = math.pi * .5 * i / m
        for j in range(n):
            w = 2 * math.pi * j / n; k = r * math.sin(a) * (1 + .05 * math.cos(6 * w) * math.sin(a)); V.append((k * math.cos(w), l + r * .85 * math.cos(a), k * math.sin(w) * .92))
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m) for j in range(n)]; q.roh(V, F, 'schnee')
    P = []
    for j in range(n):
        w = 2 * math.pi * j / n; P.append(np.array((r * 1.05 * math.cos(w), l, r * .97 * math.sin(w))))
    _t()._weg(q, P + [P[0]], .15, 'rosa', 8)
    for i in range(3, m):
        for j in range(0, n, 4):
            c = np.array(V[i * n + (j + 2 * (i % 2)) % n]);
            if i % 2:
                q.kugel(c, .24, 'rot', 10)
    for j in range(0, n, 4):
        q.rohr((.5 * math.copysign(1, P[j][0] + 1e-6), 0, 0), P[j], .035, 'dunkel', 5)
    for s in (-1, 1):                                                 # zwei Beinlöcher verraten die Unterhose
        a = math.radians(38); c = np.array((s * r * math.sin(a), l + r * .85 * math.cos(a), -.15 * r)); K = [c + np.array((.42 * math.cos(w) * math.cos(a), -s * .42 * math.cos(w) * math.sin(a), .52 * math.sin(w))) * .95 for w in np.linspace(0, 2 * math.pi, 15)]; _t()._weg(q, K, .11, 'rosa', 8)
    return [_st(q, glatt=True)]


def nestregal(p):
    """Regal mit Nestern auf dem Heck: b, zwei Etagen zu je n Nestern in zwei Reihen, rotes Dach. Ursprung am Boden des Autos."""
    b, z0 = p.get('b', 3.3), p.get('z0', 1.55); y0, y1 = p.get('y0', .55), p.get('y1', 3.0); L = []; hs = 1.45; q = Bau()
    for x in (-b / 2, b / 2):
        for y in (y0, y1):
            q.kiste((x, y, z0 + hs + .15), (.16, .16, 2 * hs + .3), 'holz')
    L.append(_st(q))
    for k in range(2):
        q = Bau(); z = z0 + k * hs + .1; q.kiste((0, (y0 + y1) / 2, z), (b + .2, y1 - y0 + .2, .14), 'holz_hell' if k else 'holz')
        for x in (-1, 0, 1):
            for y in (y0 + .5, y1 - .5):
                _t()._drehkoerper(q, [(.10, .10), (.42, .12), (.52, .36), (.40, .38), (.30, .20), (.02, .18)], 'holz_hell', 16); q.V[-1] = q.V[-1] + np.array([x * b * .32, y, z])
        L.append(_st(q))
    for s in (-1, 1):
        q = Bau(); c = (y0 + y1) / 2; h = z0 + 2 * hs + .28; w = (y1 - y0) / 2 + .35; q.roh([(-b / 2 - .3, c + s * w, h), (b / 2 + .3, c + s * w, h), (b / 2 + .3, c, h + .8), (-b / 2 - .3, c, h + .8), (-b / 2 - .3, c + s * w, h + .14), (b / 2 + .3, c + s * w, h + .14), (b / 2 + .3, c, h + .94), (-b / 2 - .3, c, h + .94)], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [3, 0, 4, 7]], 'ziegel'); L.append(_st(q))
    return L


def nestorte(b=3.3, z0=1.55, y0=.55, y1=3.):
    """Sitzplätze der 12 Hühner im Regal."""
    return [[x * b * .32, y, z0 + k * 1.45 + .33, w] for k in range(2) for x in (-1, 0, 1) for y, w in ((y0 + .5, 0), (y1 - .5, 180))]


# ---------------------------------------------------------------- Windrad, Wecker, Mütze
def windturm(p):
    """Turm des Windrads, Nabe auf Höhe h zeigt nach -y: h, r."""
    h, r = p.get('h', 15), p.get('r', 2.); L = []; T = _t(); n = 5
    for i in range(n):
        q = Bau(); a, c = i / n, (i + 1) / n; f = lambda u: r * (1 - .52 * u); T._drehkoerper(q, [(f(a), a * h), (f(c), c * h)], ('weiss', 'putz')[i % 2], 32); L.append(_st(q, glatt=False))
    q = Bau(); q.kugel((0, 0, h), r * .62, 'ziegel', 24, (1, 1.2, 1)); q.rohr((0, 0, h), (0, -r * 1.5, h), r * .26, 'stahl', 16); q.kiste((0, -r * 1.0 + .02, 1.1), (1.1, .2, 2.2), 'holz2'); L.append(_st(q, glatt=True)); return L


def fluegel(p):
    """Vier Flügel in der x-z-Ebene um den Ursprung: r, haken am unteren Flügel (ragt nach -y)."""
    r = p.get('r', 11.); L = []; F = ('stoff',) * 4
    for k in range(4):
        a = -math.pi / 2 + k * math.pi / 2; c, s = math.cos(a), math.sin(a); q = Bau(); f = lambda u, v, y=0.: (c * u - s * v, y, s * u + c * v); q.rohr(f(0, 0), f(r, 0), .24, 'holz2', 10, .15)
        for i in range(6):
            u0, u1 = 2.4 + i * (r - 2.7) / 6, 2.4 + (i + .88) * (r - 2.7) / 6; V = [f(u0, .15, -.05), f(u1, .15, -.05), f(u1, 2.1, -.05), f(u0, 2.1, -.05)]; V += [(x, y + .1, z) for x, y, z in V]; q.roh(V, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'rot' if i == 5 else F[k])
        if k == 0:
            q.rohr(f(r - .15, 0), f(r - .15, 0, -p.get('arm', 2.6)), .18, 'stahl', 10); q.kugel(f(r - .15, 0, -p.get('arm', 2.6)), .32, 'stahl', 12)
        L.append(_st(q))
    q = Bau(); q.rohr((0, -.5, 0), (0, .5, 0), .85, 'grau', 24); q.kugel((0, -.5, 0), .6, 'stahl', 18); L.append(_st(q, glatt=True)); return L


def hebeseil(p):
    """Seile vom Haken (Höhe h über dem Ursprung) zu den vier Ecken des Autos: h, b, l, z."""
    h, b, l, z = p.get('h', 7.4), p.get('b', 1.35), p.get('l', 2.7), p.get('z', 1.3); q = Bau(); q.rohr((0, 0, h - .8), (0, 0, h), .08, 'dunkel', 8); q.kugel((0, 0, h - .8), .22, 'stahl', 10)
    for x in (-b, b):
        for y in (-l, l):
            q.rohr((x, y, z), (0, 0, h - .8), .055, 'dunkel', 6)
    return [_st(q)]


def wecker(p):
    """Großer Wecker, Zifferblatt nach -y: r."""
    r = p.get('r', .9); q = Bau(); q.rohr((0, .25 * r, r * 1.2), (0, -.25 * r, r * 1.2), r, 'rot', 32); q.rohr((0, -.2 * r, r * 1.2), (0, -.29 * r, r * 1.2), r * .84, 'schnee', 32)
    q.kiste((0, -.31 * r, r * 1.45), (r * .09, .05 * r, r * .55), 'dunkel'); q.kiste((.20 * r, -.31 * r, r * 1.2), (r * .45, .05 * r, r * .09), 'dunkel'); q.kugel((0, -.31 * r, r * 1.2), r * .09, 'rot', 10)
    for k in range(12):
        a = k * math.pi / 6; q.kugel((r * .70 * math.sin(a), -.30 * r, r * (1.2 + .70 * math.cos(a))), r * .055, 'dunkel', 6)
    for s in (-1, 1):
        q.kugel((s * r * .62, 0, r * 2.12), r * .40, 'gold', 18, (1, 1, .75)); q.rohr((s * r * .5, 0, r * .5), (s * r * .8, 0, 0), r * .09, 'dunkel', 8)
    q.rohr((0, 0, r * 2.15), (0, 0, r * 2.5), r * .06, 'dunkel', 8); q.kugel((0, 0, r * 2.55), r * .13, 'dunkel', 10); return [_st(q)]


def schlafmuetze(p):
    """Schlafmütze mit Bommel: r."""
    r = p.get('r', .2); q = Bau(); q.rohr((0, 0, 0), (0, 0, r * .5), r * 1.12, 'schnee', 20); q.rohr((0, 0, r * .4), (0, .2 * r, r * 1.7), r * 1.0, 'tuerkis', 20, r * .5); q.rohr((0, .2 * r, r * 1.7), (r * .9, .3 * r, r * 2.0), r * .5, 'tuerkis', 14, r * .18); q.rohr((r * .9, .3 * r, r * 2.0), (r * 1.4, .3 * r, r * 1.3), r * .2, 'tuerkis', 10); q.kugel((r * 1.45, .3 * r, r * 1.1), r * .34, 'schnee', 12); return [_st(q, glatt=True)]


FORMEN_STRASSE = {
    'auto': (auto, 'offenes Auto, fährt nach -y, Sitz z=0.95: l, b, material'), 'wurst': (wurst, 'l, r'), 'strasse': (strasse, 'Fahrbahn entlang punkte (dicht) mit oben: b, stueck; kann Kurven, Rampen und Loopings'),
    'stelzen': (stelzen, 'Straßenstützen aus Holz: orte [[x,y,z_oben,z_unten,winkel],...], b'), 'kuh': (kuh, 'schlafende Kuh, Kopf nach -x: g'), 'schlafz': (schlafz, 'Zzz über Schlafenden: g'), 'huehner': (huehner, 'orte [[x,y,z,grad],...], g'),
    'stall': (stall, 'Hühnerstall aus einzelnen Brettern: b, t, h'), 'waescheleine': (waescheleine, 'entlang y: l, h, luecke'), 'unterhose': (unterhose, 'riesig, gepunktet: b, h, art (leine|scheibe)'), 'hosenschirm': (hosenschirm, 'Unterhose als Bremsfallschirm nach +y: r, l'),
    'nestregal': (nestregal, 'Regal mit 12 Nestern auf dem Autoheck: b'), 'windturm': (windturm, 'Turm, Nabe nach -y: h, r'), 'fluegel': (fluegel, 'vier Windradflügel mit Haken: r'), 'hebeseil': (hebeseil, 'h, b, l, z'),
    'wecker': (wecker, 'großer Wecker: r'), 'schlafmuetze': (schlafmuetze, 'r')}
