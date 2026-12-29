"""Schauplätze: Bausteine für glaubwürdige Orte (Wohnsiedlung, Weide, Bauernhof). Jede Geschichte bekommt damit ihre eigene Welt."""
import math
import random
import numpy as np
from .stadt import Bau


def _t():
    from . import teile
    return teile


def _st(b, pos=(0, 0, 0), dreh=(0, 0, 0), **k):
    return dict(b=b, pos=tuple(map(float, pos)), dreh=dreh, **k)


def bodenflaeche(p):
    """Rechteck auf dem Boden, folgt dem Hang: x0,x1,y0,y1, material, dz, hang; streifen=[material2, breite] in Richtung quer ('x'|'y')."""
    from .strasse import hang_hoehe
    x0, x1, y0, y1 = (float(p[k]) for k in ('x0', 'x1', 'y0', 'y1')); z = p.get('dz', .04); h = p.get('hang'); q = Bau(); m2 = p.get('streifen'); quer = p.get('quer', 'y')
    X = sorted({x0, x1, *[float(v) for v in range(math.ceil(x0), math.floor(x1) + 1)]}) if h else [x0, x1]; Y = [y0, y1]
    if m2:
        w = m2[1]; L = lambda a, b: sorted({a, b, *np.arange(a, b, w).tolist()}); X, Y = (L(x0, x1), Y) if quer == 'x' and not h else (X, L(y0, y1))
    for i, (a, b) in enumerate(zip(X, X[1:])):
        za, zb = (float(hang_hoehe(h, v, 0)) + z for v in (a, b)) if h else (z, z)
        for j, (c, d) in enumerate(zip(Y, Y[1:])):
            q.roh([(a, c, za), (b, c, zb), (b, d, zb), (a, d, za)], [[0, 1, 2, 3]], m2[0] if m2 and (i if quer == 'x' else j) % 2 else p.get('material', 'strasse'))
    return [_st(q)]


def wohnhaus(p):
    """Normales Einfamilienhaus, Front nach -y: b, t, h, material, dach_material, garage (true|false)."""
    b, t, h = p.get('b', 9.), p.get('t', 7.5), p.get('h', 5.); m, dm = p.get('material', 'putz'), p.get('dach_material', 'ziegel'); q = Bau(); g = t * .42; u = .5
    q.kiste((0, 0, .15), (b + .3, t + .3, .3), 'beton'); q.kiste((0, 0, h / 2 + .2), (b, t, h), m)
    for s in (-1, 1):                                                 # Satteldach, First entlang x
        q.roh([(-b / 2 - u, s * (t / 2 + u), h - .1), (b / 2 + u, s * (t / 2 + u), h - .1), (b / 2 + u, 0, h + g), (-b / 2 - u, 0, h + g), (-b / 2 - u, s * (t / 2 + u), h + .12), (b / 2 + u, s * (t / 2 + u), h + .12), (b / 2 + u, 0, h + g + .24), (-b / 2 - u, 0, h + g + .24)], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [3, 0, 4, 7]], dm)
        q.roh([(s * b / 2, -t / 2, h), (s * b / 2, t / 2, h), (s * b / 2, 0, h + g)], [[0, 1, 2, 2]], m)
    q.kiste((b * .24, t * .16, h + g * .95), (.75, .75, 1.7), 'ziegel')
    def fenster(x, y, z, w, hh, seite=False):
        gr = lambda a, c: (a, c) if not seite else (c, a)
        q.kiste((x, y, z), (*gr(w + .24, .10), hh + .24), 'weiss'); q.kiste((x, y, z), (*gr(w, .16), hh), 'scheibe'); q.kiste((x, y, z), (*gr(.07, .20), hh), 'weiss')
    for sy in (-1, 1):
        for x in (-b * .30, b * .02, b * .32):
            fenster(x, sy * t / 2, h * .74, 1.25, 1.25)
        for x in ((-b * .30, b * .32) if sy < 0 else (-b * .25, b * .2)):
            fenster(x, sy * t / 2, h * .28, 1.7, 1.35)
    for sx in (-1, 1):
        for y in (-t * .22, t * .22):
            fenster(sx * b / 2, y, h * .74, 1.1, 1.25, True); fenster(sx * b / 2, y, h * .28, 1.1, 1.25, True)
    q.kiste((b * .02, -t / 2 - .02, 1.35), (1.25, .14, 2.3), 'holz2'); q.kiste((b * .02, -t / 2 - .7, .12), (2., 1.3, .24), 'beton'); q.kiste((b * .02, -t / 2 - .6, 2.75), (2.1, 1.3, .12), dm)
    if p.get('garage', True):
        x = b / 2 + 2.; q.kiste((x, .6, 1.4), (3.8, t * .8, 2.8), m); q.kiste((x, .6, 2.88), (4.1, t * .8 + .3, .2), 'grau'); q.kiste((x, .6 - t * .4 - .02, 1.2), (2.9, .10, 2.3), 'weiss')
        for z in (.6, 1.2, 1.8):
            q.kiste((x, .6 - t * .4 - .05, z), (2.9, .08, .05), 'grau')
    return [_st(q)]


def scheune(p):
    """Große Holzscheune, Tor nach -y: b, t, h."""
    b, t, h = p.get('b', 13.), p.get('t', 17.), p.get('h', 6.); q = Bau(); g = b * .36; n = int(b / .8)
    q.kiste((0, 0, .2), (b + .3, t + .3, .4), 'beton'); q.kiste((0, 0, h / 2), (b, t, h), 'holz2')
    for i in range(n):                                                # Bretterfugen
        x = -b / 2 + (i + .5) * b / n; f = g * (1 - abs(x) / (b / 2)); [q.kiste((x, s * (t / 2 + .03), (h + f) / 2), (b / n - .10, .08, h + f - .1), 'holz') for s in (-1, 1)]
    for i in range(int(t / .8)):
        [q.kiste((s * (b / 2 + .03), -t / 2 + .4 + i * .8, h / 2), (.08, .70, h - .1), 'holz') for s in (-1, 1)]
    for s in (-1, 1):
        q.roh([(s * (b / 2 + .7), -t / 2 - .7, h - .35), (0, -t / 2 - .7, h + g), (0, t / 2 + .7, h + g), (s * (b / 2 + .7), t / 2 + .7, h - .35), (s * (b / 2 + .7), -t / 2 - .7, h - .1), (0, -t / 2 - .7, h + g + .28), (0, t / 2 + .7, h + g + .28), (s * (b / 2 + .7), t / 2 + .7, h - .1)], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 4, 5, 1], [3, 7, 6, 2], [0, 3, 7, 4]], 'ziegel')
    y = -t / 2 - .12; q.kiste((0, y, 2.3), (4.8, .12, 4.6), 'holz2'); [q.kiste((x, y - .06, 2.3), (.16, .1, 4.6), 'weiss') for x in (-2.4, 0, 2.4)]; [q.kiste((0, y - .06, z), (4.8, .1, .16), 'weiss') for z in (.1, 4.55)]; q.kiste((0, y, h + g * .35), (1.5, .12, 1.5), 'dunkel')
    return [_st(q)]


def hecke(p):
    """Gestutzte Hecke entlang x: b, h, t."""
    b, h, t = p.get('b', 8.), p.get('h', 1.3), p.get('t', .9); q = Bau(); T = _t(); n = max(2, int(b / .85))
    q.kiste((0, 0, h * .45), (b, t * .8, h * .9), 'gruen')
    for i in range(n):
        T._blob(q, (-b / 2 + (i + .5) * b / n, 0, h * .62), t * .60, 'gruen', i, 10, (1, .9, h / t * .75), .10)
    return [_st(q, glatt=True)]


def strohballen(p):
    """Runde Strohballen: orte [[x,y,z,grad],...], r."""
    r = p.get('r', .95); L = []
    for x, y, z, w in p['orte']:
        q = Bau(); q.rohr((-.75, 0, r), (.75, 0, r), r, 'sand', 26); q.rohr((-.77, 0, r), (.77, 0, r), r * .62, 'holz_hell', 20); q.rohr((-.79, 0, r), (.79, 0, r), r * .28, 'sand', 14); L.append(_st(q, (x, y, z), (0, 0, w)))
    return L


def traktor(p):
    """Traktor, fährt nach -y: material."""
    m = p.get('material', 'gruen'); q = Bau(); q.kiste((0, -1.1, 1.35), (1.0, 2.2, .85), m); q.kiste((0, -2.22, 1.3), (.8, .08, .65), 'dunkel'); q.kiste((0, .75, 1.15), (1.5, 1.7, .5), m); q.kiste((0, .75, 2.95), (1.7, 1.8, .12), m)
    for x in (-.75, .75):
        for y in (-.05, 1.5):
            q.kiste((x, y, 2.15), (.09, .09, 1.6), 'dunkel')
        q.kiste((x * 1.45, 1.0, 1.85), (.5, 1.7, .10), m)
        for y, r, w in ((.95, .98, .5), (-1.75, .58, .32)):
            a = x / .75; q.rohr((a * (1.05 - w / 2), y, r), (a * (1.05 + w / 2), y, r), r, 'dunkel', 28); q.rohr((a * (1.05 - w / 2 - .02), y, r), (a * (1.05 + w / 2 + .03), y, r), r * .5, 'gelb', 18)
    q.kiste((0, .9, 1.65), (.7, .6, .5), 'dunkel'); q.rohr((.32, -1.3, 1.7), (.32, -1.3, 2.6), .06, 'dunkel', 8); return [_st(q)]


def gartendinge(p):
    """Kleine Dinge vor einem Haus: art = briefkasten | tonnen | trog | silo."""
    a = p.get('art', 'briefkasten'); q = Bau()
    if a == 'briefkasten':
        q.rohr((0, 0, 0), (0, 0, 1.1), .05, 'stahl', 8); q.kiste((0, 0, 1.25), (.42, .3, .5), 'grau'); q.kiste((0, -.16, 1.35), (.3, .03, .05), 'dunkel')
    elif a == 'tonnen':
        for i, m in enumerate(('grau', 'dunkel')):
            q.kiste((i * .8, 0, .58), (.6, .65, 1.05), m); q.kiste((i * .8, -.03, 1.14), (.66, .74, .1), m); q.rohr((i * .8 - .3, .3, .12), (i * .8 + .3, .3, .12), .12, 'dunkel', 10)
    elif a == 'fenster':                                              # Fenster mit Läden, Front nach -y
        q.kiste((0, 0, 0), (1.7, .16, 1.7), 'weiss'); q.kiste((0, -.03, 0), (1.44, .16, 1.44), 'scheibe'); q.kiste((0, -.06, 0), (.08, .16, 1.44), 'weiss'); q.kiste((0, -.06, .15), (1.44, .16, .08), 'weiss'); q.kiste((0, -.12, -.92), (1.9, .32, .1), 'beton'); [q.kiste((s * 1.28, -.04, 0), (.72, .10, 1.7), 'tuerkis') for s in (-1, 1)]
    elif a == 'trog':
        q.kiste((0, 0, .32), (2.4, .9, .65), 'beton'); q.kiste((0, 0, .655), (2.1, .62, .02), 'scheibe')
    else:
        q.rohr((0, 0, 0), (0, 0, 9.), 1.9, 'stahl', 28); q.rohr((0, 0, 9.), (0, 0, 10.6), 1.95, 'grau', 28, .2); [q.rohr((0, 0, z), (0, 0, z + .08), 1.94, 'grau', 28) for z in (2.2, 4.5, 6.8)]
    return [_st(q)]


FORMEN_ORT = {
    'bodenflaeche': (bodenflaeche, 'Straße, Einfahrt, Feld, Hof auf dem Boden: x0,x1,y0,y1, material, dz, hang, streifen [material2, breite], quer (x|y)'), 'wohnhaus': (wohnhaus, 'Einfamilienhaus, Front nach -y: b, t, h, material, dach_material, garage'),
    'scheune': (scheune, 'Holzscheune, Tor nach -y: b, t, h'), 'hecke': (hecke, 'entlang x: b, h, t'), 'strohballen': (strohballen, 'orte [[x,y,z,grad],...], r'), 'traktor': (traktor, 'fährt nach -y: material'), 'gartendinge': (gartendinge, 'art (briefkasten|tonnen|fenster|trog|silo)')}
