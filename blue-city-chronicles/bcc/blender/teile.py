"""Bauteil-Baukasten. Jede Form liefert ein oder mehrere Einzelteile, die nacheinander montiert werden können.

Eine Form ist eine Funktion f(p) mit den Maßen p und liefert eine Liste von Stücken:
dict(b=Bau, pos=(x,y,z), dreh=(rx,ry,rz) in Grad, spin=(achse, umdrehungen_je_s), formen={'name': Verschiebung})
Alle Maße in Metern, Ursprung jeder Form ist die Mitte ihrer Unterseite.
"""
import math
import random
import bpy
import numpy as np
from .material import Netz, rgb
from .stadt import Bau

# Farbe (linear), Rauheit, Metall, Leuchten. Blau ist den Menschen vorbehalten und fehlt hier absichtlich.
PALETTE = {                                              # ruhige, natürliche Töne: (Farbe linear, Rauheit, Metall, Eigenlicht)
    'weiss': ((.72, .70, .66), .75, 0, 0), 'putz': ((.63, .56, .45), .85, 0, 0), 'beton': ((.40, .39, .37), .85, 0, 0), 'grau': ((.22, .225, .23), .75, 0, 0), 'dunkel': ((.045, .046, .048), .65, 0, 0),
    'stahl': ((.42, .43, .44), .45, .6, 0), 'holz': ((.34, .20, .105), .8, 0, 0), 'holz2': ((.235, .135, .07), .8, 0, 0), 'holz_hell': ((.50, .355, .215), .8, 0, 0),
    'rot': ((.40, .060, .046), .55, 0, 0), 'orange': ((.50, .215, .085), .65, 0, 0), 'gelb': ((.60, .42, .135), .65, 0, 0), 'gruen': ((.085, .135, .034), .85, 0, 0), 'hellgruen': ((.155, .205, .055), .85, 0, 0),
    'strasse': ((.105, .105, .108), .9, 0, 0), 'fell': ((.070, .050, .045), .85, 0, 0), 'rasen': ((.19, .245, .06), .9, 0, 0), 'tuerkis': ((.15, .255, .26), .7, 0, 0), 'rosa': ((.58, .36, .33), .75, 0, 0), 'sand': ((.56, .46, .32), .95, 0, 0), 'erde': ((.17, .105, .062), .95, 0, 0), 'fels': ((.26, .25, .235), .9, 0, 0),
    'kies': ((.33, .30, .255), .95, 0, 0), 'weizen': ((.44, .345, .165), .95, 0, 0), 'acker': ((.20, .14, .092), .95, 0, 0),
    'klinker': ((.30, .135, .09), .9, 0, 0), 'klinker2': ((.235, .105, .07), .9, 0, 0), 'patina': ((.21, .33, .27), .7, 0, 0), 'platte': ((.76, .75, .72), .8, 0, .10), 'pflaster': ((.39, .355, .30), .95, 0, 0), 'schale': ((.33, .325, .31), .6, 0, 0),
    'fassade_a': ((.30, .385, .385), .16, 0, 0), 'fassade_b': ((.19, .27, .275), .12, 0, 0), 'fassade_c': ((.47, .54, .535), .2, 0, 0),          # Glas mit grauen Punkten
    'mensch_a': ((.070, .19, .44), .8, 0, .05), 'mensch_b': ((.045, .11, .29), .8, 0, .05), 'mensch_c': ((.16, .32, .58), .8, 0, .05), 'mensch_d': ((.055, .145, .36), .8, 0, .05), 'mensch_h': ((.15, .29, .56), .8, 0, .05),      # nur für Zuschauer
    'leder_d': ((.10, .055, .030), .6, 0, 0), 'haar_d': ((.035, .025, .020), .6, 0, 0), 'post_d': ((.085, .110, .175), .85, 0, 0),
    'lampe_f': ((.75, .85, .90), .6, 0, 1.0), 'lampe_s': ((.90, .72, .45), .8, 0, .9), 'haar_t': ((.115, .055, .026), .6, 0, 0),
    'zimmer_a': ((.62, .50, .36), .85, 0, .42), 'zimmer_b': ((.60, .55, .46), .85, 0, .42), 'zimmer_w': ((.66, .62, .55), .85, 0, .34), 'zimmer_boden': ((.44, .30, .18), .85, 0, .30),      # Innenräume mit leichtem Eigenlicht, damit sie tagsüber nicht absaufen
    'l_rot': ((.40, .060, .046), .35, 0, 0), 'l_gelb': ((.58, .40, .12), .35, 0, 0), 'l_gruen': ((.10, .17, .075), .35, 0, 0), 'plastik': ((.70, .69, .65), .4, 0, 0), 'metall_c': ((.40, .41, .42), .35, .3, 0), 'chrom': ((.62, .62, .62), .25, .5, 0), 'gummi': ((.030, .030, .032), .85, 0, 0), 'rahmen': ((.70, .69, .66), .6, 0, 0), 'schwarz': ((.02, .02, .022), .5, 0, 0), 'lampe_c': ((.85, .82, .70), .4, 0, .3),      # Autos (pkw) auch im Bau-Format
    'schnee': ((.80, .80, .79), .8, 0, 0), 'gold': ((.52, .37, .15), .45, .6, 0), 'kupfer': ((.45, .24, .14), .45, .6, 0), 'ziegel': ((.33, .125, .075), .85, 0, 0), 'stoff': ((.66, .60, .50), .95, 0, 0),
    'licht': ((1., .84, .62), .5, 0, 3.), 'glut': ((.9, .28, .08), .6, 0, 1.4), 'kalt': ((.60, .80, .84), .6, 0, .8), 'wolke': ((.88, .89, .90), 1., 0, .10), 'matsch': ((.115, .072, .042), .5, 0, 0), 'leucht_rot': ((.75, .12, .09), .5, 0, 1.6), 'leucht_gruen': ((.35, .62, .22), .5, 0, 1.6), 'leucht_tuerkis': ((.25, .60, .58), .5, 0, 1.6),
}


def _maus(b, V, F, mat):
    return b.roh(V, F, mat)


def _st(b, pos=(0, 0, 0), dreh=(0, 0, 0), **k):
    return dict(b=b, pos=pos, dreh=dreh, **k)


def _drehkoerper(b, profil, mat, n=48, zu=True, a0=0., a1=2 * math.pi):
    """profil: [(r, z), ...] von unten nach oben."""
    pr = np.array(profil, float); m = len(pr); voll = abs(a1 - a0) > 6.28; k = n if voll else n + 1; a = a0 + (a1 - a0) * np.arange(k) / n
    V = np.stack([np.outer(pr[:, 0], np.cos(a)), np.outer(pr[:, 0], np.sin(a)), np.repeat(pr[:, 1:], k, 1)], -1).reshape(-1, 3)
    F = [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(m - 1) for j in range(n)]
    return b.roh(V, F, mat)


def _weg(b, P, r, mat, n=12):
    """Rohr entlang eines Linienzugs."""
    P = np.array(P, float)
    for p, q in zip(P, P[1:]):
        b.rohr(p, q, r, mat, n)
    for p in P[1:-1]:
        b.kugel(p, r * 1.01, mat, n)
    return b


def glaetten(P, n=10):
    """Catmull-Rom durch die Punkte."""
    P = np.array(P, float)
    if len(P) < 3:
        return np.array([P[0] + (P[-1] - P[0]) * t for t in np.linspace(0, 1, n + 1)])
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); aus = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            aus.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(aus + [P[-1]])


# ---------------------------------------------------------------- Grundformen
def kiste(p):
    b, t, h = p.get('b', 2), p.get('t', 2), p.get('h', 1); return [_st(Bau().kiste((0, 0, h / 2), (b, t, h), p.get('material', 'beton')))]


def zylinder(p):
    r, h = p.get('r', 1), p.get('h', 1); return [_st(Bau().rohr((0, 0, 0), (0, 0, h), r, p.get('material', 'beton'), 40, p.get('r2', r)))]


def kugel(p):
    r = p.get('r', 1); return [_st(Bau().kugel((0, 0, r), r, p.get('material', 'weiss'), 28), glatt=True)]


def rohr(p):
    return [_st(_weg(Bau(), glaetten(p['punkte'], 8) if p.get('rund', True) and len(p['punkte']) > 2 else p['punkte'], p.get('r', .15), p.get('material', 'stahl')), glatt=True)]


def ring(p):
    r, d = p.get('r', 2), p.get('dicke', .15); a = np.linspace(0, 2 * np.pi, 49); return [_st(_weg(Bau(), np.c_[np.cos(a) * r, np.sin(a) * r, a * 0 + d], d, p.get('material', 'stahl'), 10), glatt=True)]


def deck(p):
    """Holzdeck aus einzelnen Dielen."""
    b, t, h = p.get('b', 6), p.get('t', 4), p.get('h', .18); n = max(2, round(b / .45)); w = b / n; q = Bau()
    for i in range(n):
        q.kiste((-b / 2 + (i + .5) * w, 0, h / 2), (w * .93, t, h), ('holz', 'holz2', 'holz')[i % 3] if p.get('material') is None else p['material'])
    for y in (-t * .4, t * .4):
        q.kiste((0, y, -.08), (b, .2, .2), 'holz2')
    return [_st(q)]


def runddeck(p):
    """Rundes oder ringförmiges Holzdeck in Sektoren."""
    r, ri, h = p.get('r', 5), p.get('innen', 0.), p.get('h', .18); n = p.get('teile', 12); S = []
    for k in range(n):
        q = Bau(); a0, a1 = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n; m = 4
        for i in range(m):
            u, v = a0 + (a1 - a0) * (i + .03) / m, a0 + (a1 - a0) * (i + .97) / m
            _drehkoerper(q, [(ri, 0), (r, 0), (r, h), (ri, h), (ri, 0)], p.get('material') or ('holz', 'holz2')[(k * m + i) % 2], 2, a0=u, a1=v)
        S.append(_st(q))
    return S


def treppe(p):
    b, h, l = p.get('b', 1.6), p.get('h', 3), p.get('l', 4); n = max(3, round(h / .22)); q = Bau(); m = p.get('material', 'holz')
    for i in range(n):
        q.kiste((0, (i + .5) * l / n, (i + 1) * h / n - .05), (b, l / n * 1.05, .1), m)
    for s in (-1, 1):
        q.rohr((s * b / 2, 0, 0), (s * b / 2, l, h), .07, 'dunkel'); q.rohr((s * b / 2, 0, .95), (s * b / 2, l, h + .95), .045, 'dunkel')
        for i in range(0, n + 1, 3):
            q.rohr((s * b / 2, i * l / n, i * h / n), (s * b / 2, i * l / n, i * h / n + .95), .03, 'dunkel')
    return [_st(q)]


def wendeltreppe(p):
    r, h, w = p.get('r', 1.3), p.get('h', 4), p.get('windungen', 1.25); n = max(8, round(h / .24)); S = [_st(Bau().rohr((0, 0, 0), (0, 0, h + 1), .11, 'stahl', 16))]
    for g in range(0, n, 2):
        q = Bau()
        for i in range(g, min(n, g + 2)):
            a = i / n * w * 2 * math.pi; z = (i + 1) * h / n; c, s = math.cos(a), math.sin(a); d = .23
            q.roh([[.1 * c, .1 * s, z], [r * math.cos(a - d), r * math.sin(a - d), z], [r * math.cos(a + d), r * math.sin(a + d), z], [.1 * c, .1 * s, z - .08], [r * math.cos(a - d), r * math.sin(a - d), z - .08], [r * math.cos(a + d), r * math.sin(a + d), z - .08]],
                  [[0, 1, 2, 2], [5, 4, 3, 3], [1, 4, 5, 2], [0, 3, 4, 1], [2, 5, 3, 0]], p.get('material', 'holz'))
            q.rohr((r * c, r * s, z), (r * c, r * s, z + .95), .025, 'dunkel', 6)
            e = (i + 1) / n * w * 2 * math.pi; q.rohr((r * c, r * s, z + .95), (r * math.cos(e), r * math.sin(e), z + .95 + h / n), .04, 'dunkel', 6)
        S.append(_st(q))
    return S


def gelaender(p):
    P = [np.array(x, float) for x in p['punkte']]; q = Bau(); h = p.get('h', 1.); m = p.get('material', 'dunkel')
    for a, b in zip(P, P[1:]):
        n = max(1, round(np.linalg.norm(b - a) / 1.2))
        for i in range(n + 1):
            x = a + (b - a) * i / n; q.rohr(x, x + [0, 0, h], .035, m, 6)
        for z in (h, h * .5):
            q.rohr(a + [0, 0, z], b + [0, 0, z], .035, m, 6)
    return [_st(q)]


# ---------------------------------------------------------------- Behälter und Wasser
def wanne(p):
    """Runde Wanne mit Außenhaut, Rand und Sitzstufe."""
    r, h, w = p.get('r', 3), p.get('h', 1.2), p.get('wand', .16); q = Bau(); m = p.get('material', 'stahl')
    _drehkoerper(q, [(0, .0), (r, 0), (r, h), (r - w, h), (r - w, .18), (0, .18)], m); _drehkoerper(q, [(r + .02, h - .05), (r + .14, h - .05), (r + .14, h + .08), (r - w - .06, h + .08), (r - w - .06, h - .05)], p.get('rand', 'holz_hell'))
    for i in range(3):
        _drehkoerper(q, [(r + .002, h * (.2 + .25 * i)), (r + .03, h * (.2 + .25 * i)), (r + .03, h * (.2 + .25 * i) + .06), (r + .002, h * (.2 + .25 * i) + .06)], 'dunkel')
    return [_st(q)]


def wasser_rund(p):
    r = p.get('r', 2.8); q = Bau(); a = np.arange(48) * 2 * np.pi / 48; R = np.linspace(0, r, 12)[1:]; V = np.vstack([[[0, 0, 0]]] + [np.c_[np.cos(a) * x, np.sin(a) * x, a * 0] for x in R])
    F = [[0, 1 + j, 1 + (j + 1) % 48, 1 + (j + 1) % 48] for j in range(48)] + [[1 + i * 48 + j, 1 + (i + 1) * 48 + j, 1 + (i + 1) * 48 + (j + 1) % 48, 1 + i * 48 + (j + 1) % 48] for i in range(10) for j in range(48)]
    q.roh(V, F, 'pool'); return [_st(q, glatt=True)]


def wasser_eckig(p):
    b, t = p.get('b', 4), p.get('t', 3); return [_st(Bau().tafel((-b / 2, -t / 2, 0), (b, 0, 0), (0, t, 0), 'pool'))]


def becken_eckig(p):
    b, t, h, w = p.get('b', 6), p.get('t', 4), p.get('h', 1.3), .2; q = Bau(); m = p.get('material', 'weiss'); q.kiste((0, 0, .1), (b, t, .2), m)
    for x, y, u, v in ((0, -t / 2 + w / 2, b, w), (0, t / 2 - w / 2, b, w), (-b / 2 + w / 2, 0, w, t), (b / 2 - w / 2, 0, w, t)):
        q.kiste((x, y, h / 2), (u, v, h), m); q.kiste((x, y, h + .04), (u + .12, v + .12, .08), 'holz_hell')
    return [_st(q)]


def rutsche(p):
    """Offene Rutsche entlang der Punkte (oben beginnen)."""
    P = glaetten(p['punkte'], 12); r = p.get('r', .75); q = Bau(); m = p.get('material', 'orange'); n = 14; a = np.linspace(math.pi * 1.02, math.pi * 1.98, n); R = []
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S = np.cross(T, [0, 0, 1.]); S /= np.linalg.norm(S, axis=1)[:, None]; O = np.cross(S, T); S_ = []
    g = max(1, len(P) // 7)
    for s in range(0, len(P) - 1, g):
        q = Bau(); K = range(s, min(len(P), s + g + 1)); V = []
        for rr in (r, r * .92):
            for i in K:
                V += [P[i] + S[i] * math.cos(x) * rr + O[i] * (math.sin(x) * rr + r) for x in a]
        k = len(K); F = []
        for lage in (0, 1):
            for i in range(k - 1):
                for j in range(n - 1):
                    f = [lage * k * n + i * n + j, lage * k * n + i * n + j + 1, lage * k * n + (i + 1) * n + j + 1, lage * k * n + (i + 1) * n + j]; F.append(f if lage else f[::-1])
        for i in range(k - 1):
            for j in (0, n - 1):
                F.append([i * n + j, (i + 1) * n + j, k * n + (i + 1) * n + j, k * n + i * n + j])
        q.roh(V, F, m); S_.append(_st(q, glatt=True))
    return S_


# ---------------------------------------------------------------- Gebäude
def _wand(q, a, b, h, mat, oeffnung=None, d=.16, rahmen='weiss'):
    """Wand von a nach b (2D). oeffnung: (Mitte 0..1, Breite, Unterkante, Oberkante, 'fenster'|'tuer')."""
    a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b - a); r = (b - a) / l; rot = math.atan2(r[1], r[0])
    def st(x0, x1, z0, z1, m, dd=d):
        c = a + r * (x0 + x1) / 2; q.kiste((c[0], c[1], (z0 + z1) / 2), (x1 - x0, dd, z1 - z0), m, rot)
    if not oeffnung:
        return st(0, l, 0, h, mat)
    m, w, u, o, art = oeffnung; x0, x1 = l * m - w / 2, l * m + w / 2; st(0, x0, 0, h, mat); st(x1, l, 0, h, mat); st(x0, x1, o, h, mat)
    if u > 0:
        st(x0, x1, 0, u, mat)
    for s, t in ((x0, x0 + .08), (x1 - .08, x1)):
        st(s, t, u, o, rahmen, d + .06)
    st(x0, x1, o - .08, o, rahmen, d + .06); st(x0, x1, u, u + .08, rahmen, d + .06); st(x0 + .08, x1 - .08, u + .08, o - .08, 'scheibe' if art == 'fenster' else 'holz2', .05)


def haus(p):
    """Haus in Montageteilen: Bodenplatte, vier Wände mit Fenstern und Tür, Dach."""
    b, t, h = p.get('b', 6), p.get('t', 5), p.get('h', 3); m = p.get('material', 'weiss'); S = [_st(Bau().kiste((0, 0, .1), (b + .4, t + .4, .2), 'beton'))]; B, T = b / 2 - .08, t / 2 - .08
    fw = lambda l: (.5, min(l * .55, 2.6), .7, h - .5, 'fenster')
    for x, y, o in (((-B, -T), (B, -T), (.3, 1.1, 0., 2.2, 'tuer')), ((B, -T), (B, T), fw(t)), ((B, T), (-B, T), fw(b)), ((-B, T), (-B, -T), fw(t))):
        q = Bau(); _wand(q, x, y, h, m, o); S.append(_st(q, (0, 0, .2)))
    q = Bau(); dm = p.get('dach_material', 'ziegel')
    if p.get('dach', 'sattel') == 'sattel':
        g = p.get('dach_h', b * .34); u = .45; d = .16
        for s in (-1, 1):
            q.roh([[s * (b / 2 + u), -t / 2 - u, -u * g / b * 2], [0, -t / 2 - u, g], [0, t / 2 + u, g], [s * (b / 2 + u), t / 2 + u, -u * g / b * 2], [s * (b / 2 + u), -t / 2 - u, d - u * g / b * 2], [0, -t / 2 - u, g + d], [0, t / 2 + u, g + d], [s * (b / 2 + u), t / 2 + u, d - u * g / b * 2]],
                  [[0, 1, 2, 3], [4, 5, 6, 7], [0, 4, 5, 1], [3, 7, 6, 2], [0, 3, 7, 4]], dm)
        for y in (-T, T):
            q.roh([[-B, y, 0], [B, y, 0], [0, y, g - .08], [0, y, g - .08]], [[0, 1, 2, 2]], m)
    else:
        q.kiste((0, 0, .15), (b + .8, t + .8, .3), dm if 'dach_material' in p else 'grau')
    S.append(_st(q, (0, 0, h + .2))); return S


def stockwerke(p):
    """Turm aus Geschossen, jedes ist ein Montageteil."""
    b, t, n, e = p.get('b', 8), p.get('t', 8), p.get('n', 6), p.get('etage', 3.2); S = []
    for i in range(n):
        q = Bau(); q.kiste((0, 0, .15), (b + .5, t + .5, .3), p.get('material', 'weiss')); q.kiste((0, 0, e / 2 + .15), (b, t, e - .3), 'scheibe'); k = max(2, round(b / 2.2)); l = max(2, round(t / 2.2))
        for j in range(k + 1):
            for s in (-1, 1):
                q.kiste((-b / 2 + j * b / k, s * t / 2, e / 2 + .15), (.14, .14, e - .3), p.get('material', 'weiss'))
        for j in range(l + 1):
            for s in (-1, 1):
                q.kiste((s * b / 2, -t / 2 + j * t / l, e / 2 + .15), (.14, .14, e - .3), p.get('material', 'weiss'))
        S.append(_st(q, (0, 0, i * e)))
    S.append(_st(Bau().kiste((0, 0, .2), (b + .5, t + .5, .4), p.get('material', 'weiss')), (0, 0, n * e))); return S


def kuppel(p):
    """Glaskuppel aus einzelnen Scheiben mit Rahmen."""
    r, n, m = p.get('r', 5), p.get('felder', 12), p.get('ringe', 4); hz = p.get('stauch', 1.); S = [_st(ring(dict(r=r, dicke=.10, material=p.get('material', 'weiss')))[0]['b'], glatt=True)]
    pk = lambda i, j: np.array([r * math.cos(i / m * math.pi / 2) * math.cos(j * 2 * math.pi / n), r * math.cos(i / m * math.pi / 2) * math.sin(j * 2 * math.pi / n), r * math.sin(i / m * math.pi / 2) * hz])
    for i in range(m):
        for j in range(n):
            q = Bau(); A, B, C, D = pk(i, j), pk(i, j + 1), pk(i + 1, j + 1), pk(i + 1, j); q.roh([A, B, C, D], [[0, 1, 2, 3 if i < m - 1 else 2]], 'glas'); w = p.get('rahmen', .05)
            q.rohr(A, B, w, p.get('material', 'weiss'), 6); q.rohr(A, D, w, p.get('material', 'weiss'), 6); S.append(_st(q))
    return S


def glaswand(p):
    b, h = p.get('b', 4), p.get('h', 2.5); n = max(1, round(b / 2)); S = []
    for i in range(n):
        q = Bau(); w = b / n; q.tafel((-w / 2, 0, 0), (w, 0, 0), (0, 0, h), 'glas')
        for a, c in (((-w / 2, 0, 0), (w / 2, 0, 0)), ((w / 2, 0, 0), (w / 2, 0, h)), ((w / 2, 0, h), (-w / 2, 0, h)), ((-w / 2, 0, h), (-w / 2, 0, 0))):
            q.rohr(a, c, .05, p.get('material', 'weiss'), 6)
        S.append(_st(q, (-b / 2 + (i + .5) * w, 0, 0)))
    return S


def fasssauna(p):
    """Sauna in Form eines liegenden Holzfasses mit Tür, Fenster und Schornstein. Tür zeigt nach -y."""
    r, l = p.get('r', 1.35), p.get('l', 3.2); q = Bau(); n = 28
    for i in range(n):
        a, b = i * 2 * math.pi / n, (i + .96) * 2 * math.pi / n; V = [[x * math.cos(w), y, r + x * math.sin(w)] for y in (-l / 2, l / 2) for x in (r, r * .92) for w in (a, b)]
        q.roh(V, [[0, 1, 5, 4], [3, 2, 6, 7], [0, 2, 3, 1], [4, 5, 7, 6]], ('holz', 'holz2', 'holz_hell')[i % 3])
    for y in (-l * .33, l * .33):
        a = np.linspace(0, 2 * np.pi, 33); _weg(q, np.c_[np.cos(a) * r * 1.01, a * 0 + y, r + np.sin(a) * r * 1.01], .045, 'dunkel', 6)
    for y, m in ((-l / 2 + .25, 'holz_hell'), (l / 2 - .1, 'holz2')):
        q.rohr((0, y, r), (0, y + .06, r), r * .93, m, n)
    q.kiste((0, -l / 2 + .20, r * .92), (.85, .08, 1.65), 'holz2'); q.kiste((0, -l / 2 + .15, r * 1.12), (.5, .05, .75), 'fenster_warm'); q.kiste((.33, -l / 2 + .10, r * .75), (.05, .08, .3), 'dunkel')
    q.rohr((0, l * .25, 2 * r - .1), (0, l * .25, 2 * r + 1.), .13, 'dunkel', 14); q.rohr((0, l * .25, 2 * r + 1.), (0, l * .25, 2 * r + 1.2), .24, 'dunkel', 14, .05)
    for y in (-l * .3, l * .3):
        q.kiste((0, y, .1), (r * 1.5, .25, .3), 'dunkel')
    return [_st(q)]


# ---------------------------------------------------------------- Technik
def windrad(p):
    h, r = p.get('h', 9), p.get('r', 3); q = Bau(); q.rohr((0, 0, 0), (0, 0, h), .24, 'weiss', 24, .13); q.kiste((0, .1, h + .1), (.42, 1.1, .42), 'weiss'); f = Bau(); f.kugel((0, -.1, 0), .24, 'orange', 16)
    for k in range(3):
        a = k * 2 * math.pi / 3; c, s = math.cos(a), math.sin(a); V = []
        for x, w, d in ((.15, .13, .05), (r * .25, .24, .05), (r * .7, .15, .03), (r, .05, .01)):
            V += [[c * x - s * w, -.1 - d, s * x + c * w], [c * x + s * w * .5, -.1 + d, s * x - c * w * .5]]
        f.roh(V, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(3)], 'weiss')
    return [_st(q, glatt=True), _st(f, (0, -.62, h + .1), spin=('y', p.get('tempo', .55)))]


def waermepumpe(p):
    b, h = p.get('b', 2.4), p.get('h', 1.7); q = Bau(); q.kiste((0, 0, h / 2 + .1), (b, 1.1, h), 'weiss'); q.kiste((0, 0, .06), (b * .9, .9, .12), 'dunkel'); S = [_st(q)]
    for x in (-b / 4, b / 4):
        q.rohr((x, -.55, h / 2 + .1), (x, -.60, h / 2 + .1), b * .21, 'dunkel', 28); f = Bau()
        for k in range(5):
            a = k * 2 * math.pi / 5; c, s = math.cos(a), math.sin(a); R = b * .185; f.roh([[0, 0, 0], [c * R - s * .11, -.03, s * R + c * .11], [c * R + s * .11, .02, s * R - c * .11]], [[0, 1, 2, 2]], 'orange')
        S.append(_st(f, (x, -.64, h / 2 + .1), spin=('y', 1.4)))
    return S


def propeller(p):
    r = p.get('r', 1.5); q = Bau(); q.kugel((0, 0, 0), r * .13, 'dunkel', 14)
    for k in range(p.get('blaetter', 4)):
        a = k * 2 * math.pi / p.get('blaetter', 4); c, s = math.cos(a), math.sin(a); q.roh([[0, 0, .03], [c * r - s * .16 * r, s * r + c * .16 * r, .05 * r], [c * r + s * .10 * r, s * r - c * .10 * r, -.04 * r], [0, 0, -.03]], [[0, 1, 2, 3]], p.get('material', 'orange'))
    return [_st(q, spin=('z', p.get('tempo', 3.)))]


def schwimmer(p):
    """Liegender Auftriebskörper mit Streifen."""
    r, l = p.get('r', .9), p.get('l', 3.); q = Bau(); m = p.get('material', 'orange'); e = .35 * r
    for a, b, c in ((-l / 2, -l * .17, m), (-l * .17, l * .17, 'weiss'), (l * .17, l / 2, m)):
        q.rohr((0, a, 0), (0, b, 0), r, c, 36)
    q.rohr((0, -l / 2 - e, 0), (0, -l / 2, 0), r * .55, m, 36, r); q.rohr((0, l / 2, 0), (0, l / 2 + e, 0), r, m, 36, r * .55); return [_st(q)]


def fachwerk(p):
    """Stahlträger als Fachwerk von a nach b."""
    a, b = np.array(p['a'], float), np.array(p['b'], float); w = p.get('dicke', .5); l = np.linalg.norm(b - a); r = (b - a) / l; s = np.cross(r, [0, 0, 1.]); s = s / np.linalg.norm(s) if np.linalg.norm(s) > .01 else np.array([1., 0, 0]); o = np.cross(s, r); m = p.get('material', 'stahl'); n = max(2, round(l / (w * 1.4))); S = []; g = max(1, n // 5)
    E = [(s * i + o * j) * w / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k0 in range(0, n, g):
        q = Bau(); k1 = min(n, k0 + g)
        for e in E:
            q.rohr(a + r * l * k0 / n + e, a + r * l * k1 / n + e, w * .085, m, 8)
        for k in range(k0, k1):
            for i in range(4):
                q.rohr(a + r * l * k / n + E[i], a + r * l * (k + 1) / n + E[(i + 1) % 4], w * .05, m, 6)
        S.append(_st(q))
    return S


def seil(p):
    a, b = np.array(p['a'], float), np.array(p['b'], float); d = p.get('durchhang', 0.); t = np.linspace(0, 1, 13)[:, None]; P = a + (b - a) * t - np.array([0, 0, 1.]) * d * 4 * t * (1 - t); return [_st(_weg(Bau(), P, p.get('r', .05), p.get('material', 'dunkel'), 8), glatt=True)]


def lichterkette(p):
    a, b = np.array(p['a'], float), np.array(p['b'], float); d = p.get('durchhang', .5); n = p.get('lampen', 10); t = np.linspace(0, 1, n * 2 + 1)[:, None]; P = a + (b - a) * t - np.array([0, 0, 1.]) * d * 4 * t * (1 - t); q = _weg(Bau(), P, .02, 'dunkel', 5)
    for x in P[1::2]:
        q.kugel(x - [0, 0, .12], .10, 'licht', 10)
    return [_st(q)]


def laterne(p):
    h = p.get('h', 2.6); q = Bau(); q.rohr((0, 0, 0), (0, 0, h), .05, 'dunkel', 10); q.kugel((0, 0, h + .16), .19, 'licht', 18); q.rohr((0, 0, h - .02), (0, 0, h + .04), .13, 'dunkel', 14); return [_st(q)]


def trampolin(p):
    r, h = p.get('r', 3), p.get('h', 1.2); q = Bau(); a = np.linspace(0, 2 * np.pi, 49); _weg(q, np.c_[np.cos(a) * r, np.sin(a) * r, a * 0 + h], .11, p.get('material', 'orange'), 10); _drehkoerper(q, [(r * .84, h), (r * .98, h + .02)], 'gelb')
    for k in range(8):
        w = k * math.pi / 4; q.rohr((r * math.cos(w), r * math.sin(w), h), (r * 1.05 * math.cos(w), r * 1.05 * math.sin(w), 0), .06, 'stahl', 8)
    t = Bau(); _drehkoerper(t, [(0, 0), (r * .85, 0)], 'dunkel'); return [_st(q), _st(t, (0, 0, h))]


def ballon(p):
    r = p.get('r', 3); S = Bau(); n = 24; pr = [(r * .16, 0), (r * .55, r * .55), (r * .92, r * 1.2), (r, r * 1.75), (r * .86, r * 2.35), (r * .5, r * 2.75), (0, r * 2.9)]; F = glaetten([(a, 0, z) for a, z in pr], 5)
    for k in range(n // 2):
        _drehkoerper(S, [(max(0, x), z) for x, _, z in F], (p.get('material', 'orange'), 'weiss')[k % 2], 2, a0=k * 4 * math.pi / n, a1=(k + 1) * 4 * math.pi / n)
    return [_st(S, glatt=True)]


def kran(p):
    h, l = p.get('h', 12), p.get('l', 9); T = fachwerk(dict(a=[0, 0, 0], b=[0, 0, h], dicke=.8, material='gelb')) + fachwerk(dict(a=[-l * .3, 0, h], b=[l, 0, h], dicke=.6, material='gelb')); q = Bau(); q.kiste((-l * .27, 0, h - .3), (1.4, .9, 1.1), 'beton'); q.kiste((.55, -.5, h - .8), (.9, .9, 1.1), 'weiss'); q.rohr((l * .85, 0, h - .3), (l * .85, 0, h * .55), .03, 'dunkel', 6); q.kiste((l * .85, 0, h * .53), (.25, .25, .4), 'orange'); return T + [_st(q)]


def solarfeld(p):
    b, t = p.get('b', 3), p.get('t', 2); q = Bau(); q.kiste((0, 0, .8), (b, t, .06), 'dunkel'); q.kiste((0, 0, .76), (b + .1, t + .1, .05), 'stahl')
    for i in range(1, 4):
        q.kiste((-b / 2 + i * b / 4, 0, .835), (.03, t, .01), 'stahl')
    q.rohr((0, 0, 0), (0, 0, .75), .07, 'stahl', 10); return [_st(q, dreh=(p.get('neigung', 20), 0, 0))]


def boot(p):
    l = p.get('l', 5); q = Bau(); n = 14; V = []
    for i in range(n + 1):
        u = i / n; w = .32 * l * .5 * (1 - abs(2 * u - .9) ** 2.6) if abs(2 * u - .9) < 1 else 0; w = max(.02, w); y = (u - .5) * l; V += [[-w, y, .55 + .25 * u ** 3], [-w * .55, y, 0], [w * .55, y, 0], [w, y, .55 + .25 * u ** 3]]
    q.roh(V, [[4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4] for i in range(n) for j in range(3)], p.get('material', 'rot')); q.kiste((0, -.1 * l, .42), (l * .24, l * .5, .06), 'holz_hell'); return [_st(q)]


def frachter(p):
    """Containerschiff, Bug zeigt nach -y, Wasserlinie auf z=0."""
    l, b = p.get('l', 62), p.get('b', 11); q = Bau(); r = random.Random(p.get('seed', 4)); n = 24; h = 6.; V = []
    for i in range(n + 1):
        u = i / n; y = (u - .5) * l; w = b / 2 * min(1, (u / .22 + .02) ** .55) * (1 if u < .94 else 1 - (u - .94) * 1.6); hh = h + 1.9 * max(0, 1 - u / .16) ** 2; V += [[-w, y - max(0, .06 - u) * l * .5, hh], [-w * .82, y + max(0, .1 - u) * l * .3, -2.5], [w * .82, y + max(0, .1 - u) * l * .3, -2.5], [w, y - max(0, .06 - u) * l * .5, hh]]
    q.roh(V, [[4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4] for i in range(n) for j in range(3)], p.get('material', 'rot')); q.roh(V, [[4 * i + 3, 4 * i, 4 * i + 4, 4 * i + 7] for i in range(n)], 'grau'); q.roh(V[-4:], [[0, 1, 2, 3]], p.get('material', 'rot'))
    for i in range(1, n):
        for s in (0, 3):
            a, c = V[4 * i + s], V[4 * i + 4 + s]; q.rohr(np.array(a) + [0, 0, .1], np.array(c) + [0, 0, .1], .16, 'weiss', 6)
    F = ('orange', 'gelb', 'tuerkis', 'weiss', 'ziegel', 'gruen', 'rosa'); w = b * .86 / 4
    for y in np.arange(-l * .29, l * .24, 6.5):
        for x in range(4):
            for z in range(r.choice((2, 3, 3, 4))):
                q.kiste((-b * .43 + (x + .5) * w, y + 3, h + 1.2 + z * 2.45), (w * .95, 6.1, 2.35), F[r.randrange(7)])
    y = l * .36; q.kiste((0, y, h + 5.5), (b * .8, 5.5, 11), 'weiss'); q.kiste((0, y, h + 12), (b * 1.02, 4.5, 2.2), 'weiss'); q.kiste((0, y - 2.3, h + 12.2), (b * .96, .15, 1.2), 'scheibe'); q.rohr((0, y + 5, h), (0, y + 5, h + 12), 1.5, 'orange', 20)
    for k in range(4):
        q.kiste((0, y - 2.78, h + 1.8 + k * 2.4), (b * .66, .08, 1.), 'scheibe')
    return [_st(q)]


def ventilator(p):
    """Dachventilator: Gehäusering auf Stutzen mit drehendem Flügelrad."""
    r = p.get('r', 1.3); q = Bau(); q.rohr((0, 0, 0), (0, 0, .5), r * .8, 'grau', 32, r); _drehkoerper(q, [(r, .4), (r, 1.25), (r + .14, 1.25), (r + .14, .4)], p.get('material', 'gelb')); f = propeller(dict(r=r * .92, tempo=p.get('tempo', 2.6), blaetter=5))[0]; q.rohr((0, 0, .5), (0, 0, .8), .12, 'dunkel', 10)
    return [_st(q), dict(f, pos=(0, 0, .9))]


def beschlag(p):
    """Beschlagene Innenseite einer Glaskuppel (milchiger Schleier)."""
    r, hz = p.get('r', 5.5), p.get('stauch', 1.); a = np.linspace(0, math.pi / 2, 13); q = Bau(); _drehkoerper(q, [(max(.001, r * math.cos(x)), r * math.sin(x) * hz) for x in a], 'milchglas', 56); return [_st(q, glatt=True)]


def liegestuhl(p):
    q = Bau()
    for s in (-1, 1):
        q.kiste((s * .32, .1, .3), (.06, 1.5, .06), 'holz_hell'); q.rohr((s * .32, .75, .3), (s * .32, 1.25, .95), .035, 'holz_hell', 6)
        for y in (-.5, .6):
            q.kiste((s * .32, y, .15), (.06, .06, .3), 'holz_hell')
    m = p.get('material', 'orange'); q.kiste((0, .1, .36), (.6, 1.4, .06), m); q.roh([[-.3, .75, .38], [.3, .75, .38], [.3, 1.25, 1.], [-.3, 1.25, 1.]], [[0, 1, 2, 3]], m); return [_st(q)]


def sonnenschirm(p):
    r, h = p.get('r', 1.5), p.get('h', 2.6); q = Bau(); q.rohr((0, 0, 0), (0, 0, h), .04, 'holz_hell', 8)
    for k in range(10):
        _drehkoerper(q, [(r, h - .5), (0, h)], (p.get('material', 'rot'), 'weiss')[k % 2], 1, a0=k * math.pi / 5, a1=(k + 1) * math.pi / 5)
    return [_st(q)]


def hundehuette(p):
    g = p.get('g', 1.6); q = Bau(); q.kiste((0, 0, g * .4), (g, g * 1.1, g * .8), p.get('material', 'holz')); q.rohr((0, -g * .56, g * .32), (0, -g * .57, g * .32), g * .26, 'dunkel', 24)
    for s in (-1, 1):
        q.roh([[s * g * .62, -g * .68, g * .72], [0, -g * .68, g * 1.25], [0, g * .68, g * 1.25], [s * g * .62, g * .68, g * .72]], [[0, 1, 2, 3]], 'rot')
    for y in (-g * .55, g * .55):
        q.roh([[-g * .5, y, g * .8], [g * .5, y, g * .8], [0, y, g * 1.22]], [[0, 1, 2, 2]], p.get('material', 'holz'))
    return [_st(q)]


def fraese(p):
    """Großer Bohrkopf, der ein Loch in den Boden fräst."""
    r = p.get('r', 1.4); q = Bau(); q.rohr((0, 0, r * .2), (0, 0, r * .9), r, 'gelb', 30); q.rohr((0, 0, -r * .25), (0, 0, r * .2), r * .35, 'stahl', 30, r)
    for k in range(6):
        a = k * math.pi / 3; q.kiste((r * .97 * math.cos(a), r * .97 * math.sin(a), r * .3), (.25 * r, .16 * r, .5 * r), 'dunkel', a)
    s = Bau(); s.rohr((0, 0, r * .9), (0, 0, r * 6), r * .16, 'stahl', 16); return [_st(q, spin=('z', 1.3)), _st(s)]


# ---------------------------------------------------------------- Natur
def _blob(b, m, r, mat, seed, n=14, st=(1, 1, 1), rau=.16):
    k = len(b.V); b.kugel((0, 0, 0), r, mat, n, st); V = b.V[k]; R = np.random.default_rng(seed); w = R.normal(size=(5, 3)); w /= np.linalg.norm(w, axis=1)[:, None]; ph = R.uniform(0, 6, 5)
    b.V[k] = V * (1 + rau * np.sin(V / r @ w.T * 3.1 + ph).mean(1, keepdims=True) * 2) + np.array(m); return b


def baum(p):
    h = p.get('h', 6); r = random.Random(p.get('seed', 1)); q = Bau(); q.rohr((0, 0, 0), (0, 0, h * .55), h * .035, 'erde', 10, h * .02)
    for k in range(5):
        a = k * 2.4; d = h * .15 * (k > 0); _blob(q, (d * math.cos(a), d * math.sin(a), h * (.62 + .07 * k)), h * r.uniform(.17, .24), ('gruen', 'hellgruen')[k % 2], k + p.get('seed', 1))
    return [_st(q, glatt=True)]


def tanne(p):
    h = p.get('h', 7); q = Bau(); q.rohr((0, 0, 0), (0, 0, h * .3), h * .03, 'erde', 8)
    for k in range(4):
        q.rohr((0, 0, h * (.18 + .19 * k)), (0, 0, h * (.50 + .17 * k)), h * (.24 - .045 * k), 'gruen', 10, .01)
    if p.get('schnee'):
        for k in range(4):
            q.rohr((0, 0, h * (.33 + .19 * k)), (0, 0, h * (.505 + .17 * k)), h * (.24 - .045 * k) * .52, 'schnee', 10, .01)
    return [_st(q)]


def palme(p):
    h = p.get('h', 6); q = Bau(); r = random.Random(p.get('seed', 1)); P = glaetten([(0, 0, 0), (h * .07, 0, h * .5), (h * .18, 0, h)], 6); _weg(q, P, h * .025, 'holz2', 8); o = P[-1]
    for k in range(9):
        a = k * 2 * math.pi / 9 + r.uniform(-.15, .15); c, s = math.cos(a), math.sin(a); V = []; l = h * .42
        for i in range(7):
            u = i / 6; w = .11 * h * math.sin(math.pi * (.12 + .86 * u)) * .55; x = l * u; z = h * .10 * math.sin(u * 2.4) - l * .75 * u ** 2.2; V += [[o[0] + c * x - s * w, o[1] + s * x + c * w, o[2] + z - w * .5], [o[0] + c * x, o[1] + s * x, o[2] + z], [o[0] + c * x + s * w, o[1] + s * x - c * w, o[2] + z - w * .5]]
        q.roh(V, [[3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3] for i in range(6) for j in range(2)], ('gruen', 'hellgruen')[k % 2])
    return [_st(q)]


def busch(p):
    r = p.get('r', .8); q = Bau()
    for k in range(4):
        _blob(q, (r * .6 * math.cos(k * 2.1), r * .6 * math.sin(k * 2.1), r * (.45 + .1 * (k % 2))), r * .62, ('gruen', 'hellgruen')[k % 2], k + p.get('seed', 1))
    return [_st(q, glatt=True)]


def fels(p):
    r = p.get('r', 1.5); q = Bau(); _blob(q, (0, 0, r * .5), r, p.get('material', 'fels'), p.get('seed', 1), 10, (1.1, .9, .75), .28); return [_st(q)]


def wolke(p):
    r = p.get('r', 4); q = Bau(); z = random.Random(p.get('seed', 1))
    for k in range(9):
        a = k * 2.4; d = r * .28 * math.sqrt(k); _blob(q, (d * math.cos(a) * 1.7, d * math.sin(a), r * z.uniform(0, .25)), r * z.uniform(.36, .58) * (1.15 - .05 * k), 'wolke', k, 18, (1.1, 1, .8), .06)
    return [_st(q, glatt=True)]


def blume(p):
    """Große stilisierte Blüte auf einem Stiel."""
    h, r = p.get('h', 1.1), p.get('r', .42); q = Bau(); z = random.Random(p.get('seed', 1)); m = p.get('material', 'rosa')
    for k in range(3):
        a = k * 2.1 + z.random(); d = .55 * k * r; x, y, hh = d * math.cos(a), d * math.sin(a), h * z.uniform(.65, 1.); q.rohr((x * .5, y * .5, -.1), (x, y, hh), .035, 'gruen', 6)
        for i in range(6):
            w = i * math.pi / 3; q.kugel((x + math.cos(w) * r * .55, y + math.sin(w) * r * .55, hh + .03), r * .40, m, 8, (1, 1, .38))
        q.kugel((x, y, hh + .07), r * .30, 'gelb' if m != 'gelb' else 'orange', 8, (1, 1, .6))
    for k in range(4):
        a = k * 1.57; q.roh([[0, 0, .02], [math.cos(a - .3) * r * 1.5, math.sin(a - .3) * r * 1.5, .3], [math.cos(a) * r * 2.3, math.sin(a) * r * 2.3, .16], [math.cos(a + .3) * r * 1.5, math.sin(a + .3) * r * 1.5, .3]], [[0, 1, 2, 3]], 'hellgruen')
    return [_st(q, glatt=True)]


def blumenwiese(p):
    """Viele kleine Blüten und Grasbüschel: orte [[x, y], ...]."""
    z = random.Random(p.get('seed', 3)); q = Bau(); F = p.get('farben', ['weiss', 'weiss', 'gelb', 'weiss', 'rosa'])
    for i, (x, y) in enumerate(p['orte']):
        if i % 3 == 2:
            s = blume(dict(h=z.uniform(.55, .85), r=.26, material=F[z.randrange(len(F))], seed=i))[0]['b']
            for V, FF, M_ in zip(s.V, s.F, s.M):
                V = V + [x, y, 0]; q.roh(V, FF - FF.min(), s.mats[int(M_[0])])
        else:
            for _ in range(7):
                a, h = z.uniform(0, 6.28), z.uniform(.35, .75); c, d = math.cos(a), math.sin(a); u, v = x + c * .22, y + d * .22; q.roh([[u - d * .06, v + c * .06, 0], [u + d * .06, v - c * .06, 0], [u + c * h * .45, v + d * h * .45, h]], [[0, 1, 2, 2], [2, 1, 0, 0]], ('gruen', 'hellgruen')[_ % 2])
    return [_st(q)]


def bluetenbaum(p):
    """Baum mit leuchtend blühender Krone."""
    S = baum(p); q = S[0]['b']; m = p.get('material', 'rosa'); alt = [q.mats.index(x) for x in ('gruen', 'hellgruen') if x in q.mats]; i = q.mi(m); q.M = [np.where(np.isin(x, alt), i, x) for x in q.M]; return S


def koralle(p):
    h = p.get('h', 1.6); q = Bau(); z = random.Random(p.get('seed', 1)); m = p.get('material', 'rosa')
    for k in range(7):
        a = k * .9; e = (h * .4 * math.cos(a), h * .4 * math.sin(a), h * z.uniform(.6, 1.)); q.rohr((0, 0, 0), e, h * .07, m, 8, h * .05); q.kugel(e, h * .075, m, 8)
    return [_st(q, glatt=True)]


def massiv(p):
    """Naturkörper mit ebener Oberseite: Eisberg, Insel, schwebender Fels, Bergkuppe. Kann ein rundes Loch bekommen."""
    r, h, tief = p.get('r', 12), p.get('h', 9), p.get('tief', 8); lr, lt, lt2 = p.get('loch_r', 3), p.get('loch_tief', 1.2), p.get('loch_tief2', 6); n = 88; R = np.random.default_rng(p.get('seed', 3)); a = np.arange(n) * 2 * np.pi / n
    f = 1 + sum(R.uniform(.02, .10) / (k ** .35) * np.cos(k * a + R.uniform(0, 6.3)) for k in (2, 3, 5, 7, 11)); rad = [.35 * lr, .7 * lr, .97 * lr, lr * 1.0, lr * 1.25]; rad += list(np.linspace(lr * 1.6, r * .86, 7)); V = [[0, 0, h]]
    top = lambda x, y: h + (.05 * r * .35) * (np.sin(x * 2.1 / r + 1) + np.cos(y * 2.7 / r)) * np.clip((np.hypot(x, y) - lr * 1.5) / r, 0, 1) * 2
    for q in rad:
        m = np.clip((q - lr) / (r * .86 - lr), 0, 1); x, y = np.cos(a) * q * (1 + (f - 1) * m), np.sin(a) * q * (1 + (f - 1) * m); V += np.c_[x, y, top(x, y)].tolist()
    oben = len(rad); zs = np.concatenate([[h * .985, h * .80, h * .55, h * .3, h * .08, -.12 * tief], np.linspace(-.3 * tief, -tief, 3)]); spitz = p.get('unten', 'breit')
    for i, z in enumerate(zs):
        u = (h - z) / (h + tief); wb = 1 + .14 * math.sin(u * 3) if spitz == 'breit' else max(.06, 1 - u ** 1.25 * .95); zack = R.uniform(-.045, .045, n // 4).repeat(4) + R.uniform(-.018, .018, n); q = r * f * (.93 + .07 * min(1, i)) * wb * (1 + zack * (1 + .4 * i))
        V += np.c_[np.cos(a) * q, np.sin(a) * q, np.full(n, z) + R.uniform(-.02, .02, n) * h * (0 < i < len(zs) - 1) + (top(np.cos(a) * q, np.sin(a) * q) - h if i == 0 else 0)].tolist()
    ringe = oben + len(zs); F = [[0, 1 + j, 1 + (j + 1) % n, 1 + (j + 1) % n] for j in range(n)] + [[1 + i * n + j, 1 + (i + 1) * n + j, 1 + (i + 1) * n + (j + 1) % n, 1 + i * n + (j + 1) % n] for i in range(ringe - 1) for j in range(n)]
    V = np.array(V); d = np.hypot(V[:, 0], V[:, 1]); innen = (np.arange(len(V)) < 1 + 3 * n); L1, L2 = np.zeros_like(V), np.zeros_like(V); L1[innen, 2] = h - lt - V[innen, 2]; L2[innen, 2] = h - lt2 - V[innen, 2]
    q = Bau(); q.roh(V, F, p.get('material', 'eis')); return [_st(q, formen={'loch': L1, 'loch_tief': L2})]


def oeffnung(p):
    """Dunkle Tunnelöffnung in einer Seitenwand, zeigt nach -y."""
    r = p.get('r', 1.2); q = Bau(); q.rohr((0, 0, 0), (0, .3, 0), r, 'dunkel', 28); a = np.linspace(0, 2 * np.pi, 29); z = np.random.default_rng(2).uniform(.95, 1.12, 28); P = np.c_[np.cos(a) * r * 1.04, a * 0 + .05, np.sin(a) * r * 1.04]; [_blob(q, x, r * .30, p.get('material', 'eis'), i, 6, (1, .55, 1), .25) for i, x in enumerate(P[:-1:2])]; return [_st(q)]


# Name: (Funktion, Beschreibung mit Maßen für die Skript-KI)
FORMEN = {
    'kiste': (kiste, 'Quader: b, t, h, material'), 'zylinder': (zylinder, 'r, h, r2 (oben), material; auch Kegel, Säule, Plattform'), 'kugel': (kugel, 'r, material'),
    'rohr': (rohr, 'gebogenes Rohr: punkte [[x,y,z],...], r, material'), 'ring': (ring, 'liegender Ring: r, dicke, material'), 'deck': (deck, 'rechteckiges Dielendeck: b, t, h'),
    'runddeck': (runddeck, 'rundes Holzdeck: r, innen (Lochradius), h, teile'), 'treppe': (treppe, 'b, h, l; steigt in Richtung +y'), 'wendeltreppe': (wendeltreppe, 'r, h, windungen'),
    'gelaender': (gelaender, 'punkte, h'), 'wanne': (wanne, 'runde Wanne/Pool: r, h, material'), 'wasser_rund': (wasser_rund, 'runde Wasserfläche: r'), 'wasser_eckig': (wasser_eckig, 'b, t'),
    'becken_eckig': (becken_eckig, 'rechteckiger Pool: b, t, h'), 'rutsche': (rutsche, 'offene Rutsche: punkte von oben nach unten, r, material'), 'haus': (haus, 'b, t, h, material, dach (sattel|flach), dach_material'),
    'stockwerke': (stockwerke, 'Turm: b, t, n Geschosse, etage'), 'kuppel': (kuppel, 'Glaskuppel aus Scheiben: r, felder, ringe, stauch'), 'glaswand': (glaswand, 'b, h; entlang x'),
    'fasssauna': (fasssauna, 'r, l; Tür nach -y'), 'windrad': (windrad, 'h, r'), 'waermepumpe': (waermepumpe, 'Technikkasten mit Lüftern: b, h'), 'propeller': (propeller, 'waagrechter Propeller: r, tempo'),
    'schwimmer': (schwimmer, 'liegender Auftriebskörper: r, l, material'), 'fachwerk': (fachwerk, 'Stahlträger: a [x,y,z], b [x,y,z], dicke, material'), 'seil': (seil, 'a, b, durchhang, r, material'),
    'lichterkette': (lichterkette, 'a, b, durchhang, lampen'), 'laterne': (laterne, 'h'), 'trampolin': (trampolin, 'r, h, material'), 'ballon': (ballon, 'Heißluftballon-Hülle: r, material'), 'kran': (kran, 'h, l'),
    'solarfeld': (solarfeld, 'b, t'), 'boot': (boot, 'l, material'), 'liegestuhl': (liegestuhl, 'material'), 'sonnenschirm': (sonnenschirm, 'r, h, material'), 'hundehuette': (hundehuette, 'g (Größe), material; Eingang nach -y'),
    'frachter': (frachter, 'Containerschiff, Bug nach -y, Wasserlinie z=0: l, b, material'), 'ventilator': (ventilator, 'Dachventilator: r'), 'beschlag': (beschlag, 'beschlagene Kuppel-Innenseite: r etwas kleiner als die Kuppel, stauch'),
    'fraese': (fraese, 'Bohrkopf: r'), 'baum': (baum, 'h, seed'), 'tanne': (tanne, 'h, schnee (true)'), 'palme': (palme, 'h, seed'), 'busch': (busch, 'r, seed'), 'fels': (fels, 'r, seed'), 'wolke': (wolke, 'r, seed'), 'koralle': (koralle, 'h, material'),
    'blumenwiese': (blumenwiese, 'kleine Blumen und Gras: orte [[x,y],...], farben'), 'blume': (blume, 'h, r, material (rosa|rot|orange|gelb|weiss)'), 'bluetenbaum': (bluetenbaum, 'h, material, seed'),
    'massiv': (massiv, 'Naturkörper mit ebener Oberseite auf Höhe h: r, h, tief, unten (breit|spitz), material (eis|insel|felsberg|mond|sandinsel), loch_r, loch_tief, loch_tief2, seed'), 'oeffnung': (oeffnung, 'Tunnelöffnung in Seitenwand: r; zeigt nach -y'),
}


from .bahn import FORMEN_BAHN                              # noqa: E402 (nach den Grundformen, wegen gegenseitiger Nutzung)
FORMEN.update(FORMEN_BAHN)
from .garten import FORMEN_GARTEN                          # noqa: E402
FORMEN.update(FORMEN_GARTEN)
from .strasse import FORMEN_STRASSE                        # noqa: E402
FORMEN.update(FORMEN_STRASSE)
from .ort import FORMEN_ORT                                # noqa: E402
FORMEN.update(FORMEN_ORT)
from .hafen import FORMEN_HAFEN                            # noqa: E402
FORMEN.update(FORMEN_HAFEN)
from .siedlung import FORMEN_SIEDLUNG                       # noqa: E402
FORMEN.update(FORMEN_SIEDLUNG)
from .hotel import FORMEN_HOTEL                            # noqa: E402
FORMEN.update(FORMEN_HOTEL)


def satt(c, f=.80):
    """Grundfarbe leicht beruhigen (früher verstärkt), damit alle Videos gleich natürlich aussehen."""
    m = .3 * c[0] + .59 * c[1] + .11 * c[2]; return tuple(min(1., max(0., m + (x - m) * f)) for x in c)


class Palette:
    """Klare, matte Farben mit leichtem Entfernungsdunst. Lichtstimmung ist zur Laufzeit veränderbar."""

    def __init__(self, farben=None):
        self.farben = farben or {}; self.dunst_farbe, self.leuchter = [], []
        g = bpy.data.node_groups.new('Dunst', 'ShaderNodeTree'); g.interface.new_socket('S', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('S', in_out='OUTPUT', socket_type='NodeSocketShader'); n = Netz(g); e, a = g.nodes.new('NodeGroupInput'), g.nodes.new('NodeGroupOutput')
        d = n.k('ShaderNodeCameraData').outputs['View Distance']; self.weite = n.k('ShaderNodeValue'); self.weite.outputs[0].default_value = 900.
        f = n.m('SUBTRACT', 1., n.m('EXPONENT', n.m('MULTIPLY', n.m('DIVIDE', d, self.weite.outputs[0]), -1.))); f = n.m('MULTIPLY', f, n.k('ShaderNodeLightPath').outputs['Is Camera Ray']); self.dunst_em = n.k('ShaderNodeEmission', (1, 1, 1, 1), 1.)
        g.links.new(n.k('ShaderNodeMixShader', f, e.outputs[0], self.dunst_em.outputs[0]).outputs[0], a.inputs[0]); self.g = g
        for k, (c, r, me, l) in PALETTE.items():
            c = self.farben.get(k) or c
            n, fertig = self.neu(k); io = {'Base Color': rgb(c), 'Roughness': r, 'Metallic': me}
            if l:
                io.update({'Emission Color': rgb(c), 'Emission Strength': l})
            q = n.k('ShaderNodeBsdfPrincipled', io=io)
            fertig(q.outputs[0])
            if k == 'licht':
                self.leuchter.append((q.inputs['Emission Strength'], .5, 7.))
        self._besondere()

    def neu(self, name):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); n = Netz(nt)

        def fertig(sh, dunst=True):
            if dunst:
                g = nt.nodes.new('ShaderNodeGroup'); g.node_tree = self.g; nt.links.new(sh, g.inputs[0]); sh = g.outputs[0]
            o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(sh, o.inputs[0]); m.cycles.emission_sampling = 'NONE'; setattr(self, name, m); return m
        return n, fertig

    def _besondere(self):
        # Fensterscheiben, abends warm erleuchtet
        n, fertig = self.neu('scheibe'); q = n.k('ShaderNodeBsdfPrincipled', io={'Base Color': (.10, .16, .17, 1), 'Roughness': .08, 'Emission Color': (1, .62, .26, 1), 'Emission Strength': 0.}); fertig(q.outputs[0]); self.leuchter.append((q.inputs['Emission Strength'], 0., 1.7))
        n, fertig = self.neu('fenster_warm'); q = n.k('ShaderNodeBsdfPrincipled', io={'Base Color': (.5, .3, .12, 1), 'Roughness': .1, 'Emission Color': (1, .55, .2, 1), 'Emission Strength': .5}); fertig(q.outputs[0]); self.leuchter.append((q.inputs['Emission Strength'], .5, 3.))
        n, fertig = self.neu('glas'); fr = n.k('ShaderNodeLayerWeight', .22).outputs[1]
        fertig(n.k('ShaderNodeMixShader', n.m('ADD', .05, n.m('MULTIPLY', fr, .45)), n.k('ShaderNodeBsdfTransparent', (.93, .98, .97, 1)).outputs[0], n.k('ShaderNodeBsdfGlossy', (.95, 1, 1, 1), .03).outputs[0]).outputs[0], False)
        n, fertig = self.neu('milchglas'); r = n.rausch(n.k('ShaderNodeTexCoord').outputs['Object'], .55, 4.); a = n.m('ADD', .62, n.m('MULTIPLY', n.stufe(r, .3, .7), .26)); d = n.m('SUBTRACT', 1., a); self.milch = n.k('ShaderNodeEmission', (.80, .87, .89, 1), n.m('MULTIPLY', a, .92)); fertig(n.k('ShaderNodeAddShader', n.k('ShaderNodeBsdfTransparent', n.k('ShaderNodeCombineXYZ', d, d, d).outputs[0]).outputs[0], self.milch.outputs[0]).outputs[0], False)
        # Pool: warmes Türkis mit laufenden Wellen, leuchtet abends
        n, fertig = self.neu('pool'); pos = n.k('ShaderNodeNewGeometry').outputs['Position']; self.t1 = n.k('ShaderNodeCombineXYZ', 0., 0., 0.); v = n.k('ShaderNodeVectorMath', pos, self.t1.outputs[0]).outputs[0]
        h = n.rausch(v, 1.7, 2.); li = n.m('POWER', n.m('SUBTRACT', 1., n.m('ABSOLUTE', n.m('SUBTRACT', n.m('MULTIPLY', h, 2.), 1.))), 9.); q = n.k('ShaderNodeBsdfPrincipled', io={'Base Color': n.mix(n.m('MULTIPLY', li, .7), (.02, .42, .42, 1), (.45, .92, .86, 1)), 'Roughness': .07, 'Emission Color': (.03, .62, .58, 1), 'Emission Strength': .10,
              'Normal': n.k('ShaderNodeBump', io={'Strength': .25, 'Distance': .2, 'Height': h}).outputs[0]}); fertig(q.outputs[0]); self.leuchter.append((q.inputs['Emission Strength'], .08, .75))
        # Meer: tiefes Petrol, Schaum aus dem Netz, helle Flachstellen
        n, fertig = self.neu('meer'); pos = n.k('ShaderNodeNewGeometry').outputs['Position']; self.t2 = n.k('ShaderNodeCombineXYZ', 0., 0., 0.); v = n.k('ShaderNodeVectorMath', pos, self.t2.outputs[0]).outputs[0]; s = n.k('ShaderNodeVertexColor', layer_name='schaum').outputs[0]; sx = n.k('ShaderNodeSeparateXYZ', s)
        h = n.m('ADD', n.rausch(v, .42, 3.), n.m('MULTIPLY', n.rausch(v, 1.7, 2.), .30)); self.meer_c = n.k('ShaderNodeRGB'); self.meer_c.outputs[0].default_value = (*(self.farben.get('meer') or (.004, .17, .30)), 1); hell = n.k('ShaderNodeRGB'); self.meer_h = hell; hell.outputs[0].default_value = (*(self.farben.get('meer_hell') or (.01, .52, .54)), 1)
        c = n.mix(n.m('ADD', n.m('MULTIPLY', n.stufe(h, .55, .85), .35), n.m('MULTIPLY', sx.outputs[1], .85), klemm=True), self.meer_c.outputs[0], hell.outputs[0]); c = n.mix(n.m('MULTIPLY', sx.outputs[0], n.stufe(n.rausch(v, .9, 4.), .28, .55), klemm=True), c, (.88, .94, .95, 1))
        fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': c, 'Roughness': .16, 'Normal': n.k('ShaderNodeBump', io={'Strength': .5, 'Distance': .55, 'Height': h}).outputs[0], 'Specular IOR Level': .5}).outputs[0])
        n, fertig = self.neu('fluss'); v = n.k('ShaderNodeVectorMath', n.k('ShaderNodeNewGeometry').outputs['Position'], self.t2.outputs[0]).outputs[0]; v = n.k('ShaderNodeVectorMath', v, (.45, 1., 1.), operation='MULTIPLY').outputs[0]; h = n.m('ADD', n.rausch(v, .55, 3.), n.m('MULTIPLY', n.rausch(v, 2.1, 2.), .3)); self.fluss_c = n.k('ShaderNodeRGB'); self.fluss_c.outputs[0].default_value = (*(self.farben.get('fluss') or (.01, .32, .38)), 1); c = n.mix(n.m('MULTIPLY', n.stufe(h, .56, .84), .42), self.fluss_c.outputs[0], (.62, .86, .82, 1)); fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': c, 'Roughness': .14, 'Normal': n.k('ShaderNodeBump', io={'Strength': .5, 'Distance': .4, 'Height': h}).outputs[0]}).outputs[0])
        # Naturkörper: Oberseite und Flanken verschieden, nach der Neigung im Objekt (dreht sich also mit)
        for name, oben, seite, tief in (('eis', (.78, .84, .88), (.50, .74, .80), (.16, .50, .58)), ('insel', (.21, .42, .07), (.33, .25, .18), (.24, .18, .13)), ('felsberg', (.40, .38, .35), (.27, .25, .23), (.18, .17, .16)), ('mond', (.42, .42, .41), (.30, .30, .30), (.20, .20, .20)), ('sandinsel', (.78, .62, .38), (.60, .45, .27), (.40, .30, .18))):
            oben, seite, tief = self.farben.get(name) or (oben, satt(seite), satt(tief)); n, fertig = self.neu(name); tc = n.k('ShaderNodeTexCoord'); nz = n.k('ShaderNodeSeparateXYZ', n.k('ShaderNodeVectorTransform', n.k('ShaderNodeNewGeometry').outputs['True Normal'], vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT').outputs[0]).outputs[2]; z = n.k('ShaderNodeSeparateXYZ', tc.outputs['Object']).outputs[2]
            r = n.rausch(tc.outputs['Object'], .35, 4.); fl = n.mix(n.stufe(n.m('ADD', z, n.m('MULTIPLY', r, 3.)), -2., 7.), rgb(tief), rgb(seite)); fl = n.mix(n.m('MULTIPLY', n.stufe(r, .5, .7), .35), fl, rgb([min(1, x * 1.35) for x in seite]))
            io = {'Base Color': n.mix(n.stufe(n.m('ADD', nz, n.m('MULTIPLY', r, .15)), .60, .80), fl, rgb(oben)), 'Roughness': .55 if name == 'eis' else .9}
            fertig(n.k('ShaderNodeBsdfPrincipled', io=io).outputs[0])
        setattr(self, 'felsb', self.felsberg)
        for name, a, b in (('wiese', (.17, .36, .055), (.28, .47, .09)), ('duene', (.72, .53, .29), (.84, .66, .40)), ('schneefeld', (.80, .84, .87), (.90, .92, .93)), ('mondboden', (.32, .32, .315), (.46, .46, .45)), ('meeresgrund', (.42, .40, .27), (.60, .57, .40)), ('lava', (.045, .035, .035), (.12, .08, .07)), ('asphalt', (.10, .10, .105), (.16, .16, .165))):
            a, b = self.farben.get(name) or (satt(a), satt(b)); n, fertig = self.neu(name); r = n.rausch(n.k('ShaderNodeNewGeometry').outputs['Position'], .10, 6.); fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': n.mix(n.stufe(r, .35, .65), rgb(a), rgb(b)), 'Roughness': .95}).outputs[0])
        for name, attr in (('hund', 'farbe'), ('mensch', 'blau')):
            n, fertig = self.neu(name); c = n.k('ShaderNodeVertexColor', layer_name=attr).outputs[0]; fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': c, 'Roughness': .8, 'Emission Color': c, 'Emission Strength': .05 if name == 'hund' else .07}).outputs[0])
        # Dampf, Staub, Regen: Transparenz plus Eigenlicht addiert, dadurch rauschfrei auch mit wenigen Proben
        def schleier(name, farbe, alpha, weich=True):
            n, fertig = self.neu(name); al = n.k('ShaderNodeValue'); al.outputs[0].default_value = alpha; a = al.outputs[0]
            if weich:
                a = n.m('MULTIPLY', n.m('POWER', n.m('SUBTRACT', 1., n.k('ShaderNodeLayerWeight', .5).outputs[1]), 1.3), a)
            hell = n.k('ShaderNodeValue'); hell.outputs[0].default_value = .9; d = n.m('SUBTRACT', 1., a); fertig(n.k('ShaderNodeAddShader', n.k('ShaderNodeBsdfTransparent', n.k('ShaderNodeCombineXYZ', d, d, d).outputs[0]).outputs[0], n.k('ShaderNodeEmission', farbe, n.m('MULTIPLY', a, hell.outputs[0])).outputs[0]).outputs[0], False); return al, hell
        self.dampf_a, self.dampf_s = schleier('dampf', (.95, .96, .97, 1), .30); _, self.staub_s = schleier('staub', (.74, .70, .64, 1), .5)
        n, fertig = self.neu('gischt'); fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': (.80, .92, .94, 1), 'Roughness': .3, 'Emission Color': (.6, .85, .88, 1), 'Emission Strength': .18}).outputs[0])
        n, fertig = self.neu('spiegel'); v = n.k('ShaderNodeVectorMath', n.k('ShaderNodeNewGeometry').outputs['Position'], self.t1.outputs[0]).outputs[0]; h = n.rausch(v, .22, 3.); li = n.m('POWER', n.m('SUBTRACT', 1., n.m('ABSOLUTE', n.m('SUBTRACT', n.m('MULTIPLY', h, 2.), 1.))), 7.); self.spiegel = n.k('ShaderNodeEmission', n.mix(li, (.10, .58, .60, 1), (.62, 1., .95, 1)), 1.); self.spiegel_e = self.spiegel; fertig(self.spiegel.outputs[0]); setattr(self, 'spiegel', bpy.data.materials['spiegel'])
        _, q = schleier('sonnenstrahl', (1., .84, .42, 1), .30); q.outputs[0].default_value = 1.25
        from .erdreich import material as erdmaterial
        erdmaterial(self)
        schleier('regen', (.72, .82, .86, 1), .34, False)
