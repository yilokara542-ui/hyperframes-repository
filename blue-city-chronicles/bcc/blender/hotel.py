"""Hotel für Einbrecher: Zimmeretagen mit offener Front, Betten, Außentreppe, Leuchtschild, Empfang, Polizeiwache mit Zelle, Diebeszubehör."""
import math
import numpy as np
from .stadt import Bau

W, TIEF, HE = 3.5, 5., 3.3                               # Zimmerbreite, Zimmertiefe, Etagenhöhe
ORDNUNG = {'H': ['101', '101', '111', '101', '101'], 'O': ['111', '101', '101', '101', '111'], 'T': ['111', '010', '010', '010', '010'], 'E': ['111', '100', '111', '100', '111'], 'L': ['100', '100', '100', '100', '111'], 'P': ['111', '101', '111', '100', '100'], 'I': ['1', '1', '1', '1', '1'], 'Z': ['111', '001', '010', '100', '111']}


def _st(b, pos=(0, 0, 0), dreh=(0, 0, 0), **k):
    return dict(b=b, pos=tuple(map(float, pos)), dreh=dreh, **k)


def schrift(q, text, x, y, z, g, mat, tief=.25, rot=0.):
    """Blockbuchstaben in der x-z-Ebene, lesbar von -y; x = Mitte, z = Unterkante, g = Pixelgröße. rot dreht um die z-Achse durch (x, y)."""
    b = sum(len(ORDNUNG[c][0]) + 1 for c in text) - 1; u = -b / 2; c_, s_ = math.cos(rot), math.sin(rot)
    for c in text:
        R = ORDNUNG[c]
        for i, r in enumerate(R):
            j = 0
            while j < len(r):
                if r[j] == '1':
                    k = j
                    while k < len(r) and r[k] == '1':
                        k += 1
                    m = (u + (j + k) / 2) * g; q.kiste((x + m * c_, y + m * s_, z + (4.5 - i) * g), ((k - j) * g, tief, g * 1.0), mat, rot); j = k
                else:
                    j += 1
        u += len(R[0]) + 1


def hoteltuer(p):
    """Rote Zimmertür im weißen Rahmen, ohne Schloss (rundes Loch), Front nach -y: n nebeneinander."""
    n = p.get('n', 5); S = []
    for i in range(n):
        q = Bau(); q.kiste((0, 0, 1.18), (1.12, .10, 2.3), p.get('material', 'ziegel')); [q.kiste((s * .64, 0, 1.24), (.16, .24, 2.48), 'weiss') for s in (-1, 1)]; q.kiste((0, 0, 2.48), (1.44, .24, .16), 'weiss')
        q.rohr((.36, -.055, 1.12), (.36, -.075, 1.12), .13, 'dunkel', 18); q.rohr((.36, -.05, 1.12), (.36, -.065, 1.12), .18, 'gold', 18); [q.kiste((0, -.06, z), (.7, .03, .62), 'klinker') for z in (.55, 1.82)]
        S.append(_st(q, ((i - (n - 1) / 2) * W - 1.0, 0, 0)))
    return S


def etage(p):
    """Eine Etage mit fünf offenen Zimmern: Boden, Rückwand, Trennwände; oben mit Laubengang und Geländer (gang)."""
    n = p.get('n', 5); b = n * W; F = p.get('farben', ['zimmer_a', 'zimmer_b', 'zimmer_a', 'zimmer_b', 'zimmer_a']); S = []; g = p.get('gang', True); t = TIEF
    q = Bau(); y0 = -1.7 if g else -.2; q.kiste((0, (y0 + t) / 2, .1), (b + .3, t - y0, .2), 'beton'); q.kiste((0, t / 2 + .1, .215), (b - .1, t - .3, .03), 'zimmer_boden'); S.append(_st(q))
    for i in range(n):                                    # je Zimmer Rückwand mit Fenster
        q = Bau(); x = (i - (n - 1) / 2) * W; q.kiste((x, t - .1, HE / 2 + .1), (W, .2, HE - .2), F[i % len(F)]); q.kiste((x + .75, t - .22, 1.95), (1.1, .06, 1.1), 'weiss'); q.kiste((x + .75, t - .25, 1.95), (.92, .06, .92), 'scheibe'); q.kiste((x + 1.35, t - .5, .55), (.5, .5, .7), 'holz2'); q.rohr((x + 1.35, t - .5, .9), (x + 1.35, t - .5, 1.15), .04, 'dunkel', 8); q.rohr((x + 1.35, t - .5, 1.12), (x + 1.35, t - .5, 1.4), .2, 'lampe_s', 14, .12); S.append(_st(q))
    q = Bau()
    for i in range(n + 1):
        x = (i - n / 2) * W; q.kiste((x, t / 2, HE / 2 + .1), (.18, t, HE - .2), 'zimmer_w' if 0 < i < n else 'weiss')
    q.kiste((0, .02, HE - .12), (b + .18, .16, .24), 'weiss'); S.append(_st(q))
    if g:
        q = Bau(); [q.rohr((x, y0 + .06, .2), (x, y0 + .06, 1.2), .03, 'dunkel', 6) for x in np.arange(-b / 2, b / 2 + .1, W / 4)]; [q.rohr((-b / 2, y0 + .06, z), (b / 2, y0 + .06, z), .04, 'dunkel', 6) for z in (.7, 1.2)]; S.append(_st(q))
    return S


def flachdach(p):
    """Dach des Hotels mit niedrigem Rand, rechts offen für die Rutsche."""
    b = p.get('n', 5) * W; q = Bau(); q.kiste((0, TIEF / 2 - .85, .15), (b + .5, TIEF + 1.9, .3), 'beton'); q.kiste((0, TIEF / 2 - .85, .32), (b, TIEF + 1.4, .05), 'kies')
    for y in (-1.75, TIEF + .05):
        q.kiste((0, y, .5), (b + .5, .18, .5), 'weiss')
    q.kiste((-b / 2 - .16, TIEF / 2 - .85, .5), (.18, TIEF + 1.9, .5), 'weiss'); return [_st(q)]


def bett(p):
    """Bett, Kopfende nach +y: material (Decke), seile (Höhe)."""
    q = Bau(); m = p.get('material', 'orange'); q.kiste((0, 0, .30), (1.5, 2.3, .16), 'holz2'); [q.kiste((x, y, .13), (.12, .12, .26), 'holz2') for x in (-.66, .66) for y in (-1.05, 1.05)]
    q.kiste((0, 1.17, .62), (1.56, .1, .95), 'holz2'); q.kiste((0, 0, .47), (1.42, 2.2, .2), 'schnee'); q.kiste((0, -.32, .56), (1.5, 1.6, .14), m); q.kiste((0, .42, .635), (1.5, .22, .05), 'schnee'); q.kiste((0, .82, .64), (.95, .42, .16), 'schnee')
    if p.get('seile'):
        [q.rohr((x, y, .3), (x, y, p['seile']), .03, 'gold', 6) for x in (-.7, .7) for y in (-1.05, 1.05)]
    return [_st(q)]


def aussentreppe(p):
    """Zickzacktreppe neben dem Haus, steigt in der y-z-Ebene: n Etagen, b Breite."""
    n, b = p.get('n', 4), p.get('b', 1.7); q = Bau(); l = TIEF; m = 'gelb'
    for k in range(n):
        y0, y1 = (-.8, l - .9) if k % 2 == 0 else (l - .9, -.8); x = -b * .5 if k % 2 == 0 else b * .5; z0 = k * HE; s = 14
        for i in range(s):
            u = (i + .5) / s; q.kiste((x, y0 + (y1 - y0) * u, z0 + HE * (i + 1) / s), (b * .92, abs(y1 - y0) / s * 1.2, .09), 'holz_hell')
        for e in (-1, 1):
            a = np.array([x + e * b * .46, y0, z0]); c = np.array([x + e * b * .46, y1, z0 + HE]); q.rohr(a, c, .08, m, 8); q.rohr(a + [0, 0, 1.], c + [0, 0, 1.], .05, m, 8); [q.rohr(a + (c - a) * v, a + (c - a) * v + [0, 0, 1.], .035, m, 6) for v in np.linspace(0, 1, 6)]
        q.kiste((0, y1 + (.55 if k % 2 == 0 else -.55), z0 + HE), (b * 2, 1.2, .12), 'holz_hell')
    [q.rohr((x, y, 0), (x, y, n * HE + 1.), .08, m, 8) for x in (-b, b) for y in (-1.9, l + .2)]; return [_st(q)]


def hotelschild(p):
    """Riesiges Dachschild HOTEL mit Bett-Symbol auf Stützen, lesbar von -y."""
    q = Bau(); g = p.get('g', .62); b = 21 * g
    [q.rohr((x, .3, 0), (x, .3, 6 * g + 3.3), .12, 'dunkel', 8) for x in np.linspace(-b / 2 + .6, b / 2 - .6, 4)]; q.kiste((0, .2, 3.3 + 2.7 * g), (b + .3, .14, 6.6 * g), 'holz2'); schrift(q, 'HOTEL', 0, -.05, 3.3 + .2 * g, g, 'lampe_s', .34); return [_st(q)]


def empfang(p):
    """Empfangstresen mit goldener Klingel, kleinem Dach und Podest für den Hund (steht dahinter, schaut nach -y)."""
    q = Bau(); q.kiste((0, 0, .5), (3., .8, 1.), 'holz2'); q.kiste((0, 0, 1.05), (3.3, 1.05, .12), 'holz_hell'); [q.kiste((x, -.42, .5), (.8, .06, .7), 'holz') for x in (-1, 0, 1)]
    q.kiste((0, 1.15, .28), (2.4, 1.4, .56), 'holz_hell'); [q.rohr((x, 1.75, 0), (x, 1.75, 3.7), .08, 'weiss', 10) for x in (-1.6, 1.6)]; [q.rohr((x, -.3, 1.1), (x, -.3, 3.5), .06, 'weiss', 10) for x in (-1.55, 1.55)]
    for i in range(8):
        q.roh([(-1.9 + i * .475, -.85, 3.3), (-1.425 + i * .475, -.85, 3.3), (-1.425 + i * .475, 1.95, 3.8), (-1.9 + i * .475, 1.95, 3.8)], [[0, 1, 2, 3]], ('ziegel', 'stoff')[i % 2])
    return [_st(q)]


def zimmerglas(p):
    """Dicke Glasscheiben mit goldenem Rahmen neben den fünf Zimmertüren einer Etage."""
    S = []
    for i in range(p.get('n', 5)):
        q = Bau(); w, h = 1.62, 2.75; q.tafel((-w / 2, 0, 0), (w, 0, 0), (0, 0, h), 'glas'); [q.kiste((s * w / 2, 0, h / 2), (.09, .16, h), 'gold') for s in (-1, 1)]; [q.kiste((0, 0, z), (w, .16, .09), 'gold') for z in (.04, h)]; S.append(_st(q, ((i - (p.get('n', 5) - 1) / 2) * W + .60, 0, 0)))
    return S


def tischklingel(p):
    """Goldene Tischklingel."""
    k = Bau(); k.rohr((0, 0, 0), (0, 0, .07), .3, 'dunkel', 24); V = [(.27 * math.cos(a), .07 + .24 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 7)]; [k.rohr((0, 0, z0), (0, 0, z1), r0, 'gold', 24, max(.02, r1)) for (r0, z0), (r1, z1) in zip(V, V[1:])]; k.kugel((0, 0, .36), .065, 'gold', 10); return [_st(k)]


def bettseile(p):
    """Goldene Seile von der Decke nach unten: orte [[x,y],...], l. Ursprung an der Decke, damit sie sich strecken lassen."""
    q = Bau(); [q.rohr((x + a, y + b, 0), (x + a, y + b, -p.get('l', 1.)), .03, 'gold', 6) for x, y in p['orte'] for a in (-.7, .7) for b in (-1.05, 1.05)]; return [_st(q)]


def sack(p):
    """Diebessack über der Schulter, r."""
    from .teile import _blob
    r = p.get('r', .30); q = Bau(); _blob(q, (0, 0, r * .95), r, p.get('material', 'stoff'), 3, 14, (1, .85, 1.05), .05); q.rohr((0, 0, r * 1.75), (0, 0, r * 2.25), r * .22, p.get('material', 'stoff'), 12, r * .42); q.rohr((0, 0, r * 1.78), (0, 0, r * 1.88), r * .27, 'rot', 12); return [_st(q, glatt=(p.get('material', 'stoff'),))]


def hundeknochen(p):
    """Großer Knochen entlang x: l, r."""
    l, r = p.get('l', .8), p.get('r', .075); q = Bau(); q.rohr((-l / 2, 0, 0), (l / 2, 0, 0), r, 'schnee', 14); [q.kugel((sx * l / 2, 0, sz * r * .95), r * 1.45, 'schnee', 12) for sx in (-1, 1) for sz in (-1, 1)]; return [_st(q, glatt=True)]


def polizeiwache(p):
    """Polizeiwache mit Schriftband, Gitterfenstern und Garage, Front nach -y: b, t, h."""
    b, t, h = p.get('b', 14), p.get('t', 9), p.get('h', 7.); q = Bau(); q.kiste((0, 0, .2), (b + .4, t + .4, .4), 'beton'); q.kiste((0, 0, h / 2), (b, t, h), 'putz'); q.kiste((0, 0, h + .2), (b + .7, t + .7, .4), 'grau'); q.kiste((0, -t / 2 - .06, h * .64), (b + .1, .14, 1.55), 'gruen')
    schrift(q, 'POLIZEI', 0, -t / 2 - .16, h * .64 - .57, .23, 'schnee', .12); q.kiste((0, -t / 2 - .05, 1.35), (2., .2, 2.7), 'dunkel'); q.kiste((0, -t / 2 - .7, 3.0), (3., 1.5, .16), 'gruen')
    for x in (-b * .36, -b * .2, b * .2, b * .36):
        for z in (1.7, h - 1.2):
            q.kiste((x, -t / 2 - .03, z), (1.5, .14, 1.3), 'weiss'); q.kiste((x, -t / 2 - .06, z), (1.3, .14, 1.1), 'scheibe'); [q.rohr((x + d, -t / 2 - .17, z - .62), (x + d, -t / 2 - .17, z + .62), .03, 'dunkel', 6) for d in (-.45, -.15, .15, .45)]
    return [_st(q)]


def zelle(p):
    """Offene Gitterzelle: b, t, h, luecke [x0, x1] oben an der +y-Seite für die Rutsche, Matratze innen. Montageteile: Boden, vier Gitter, Dachgitter."""
    b, t, h = p.get('b', 9), p.get('t', 7), p.get('h', 4.2); S = []; q = Bau(); q.kiste((0, 0, .1), (b + .5, t + .5, .2), 'beton'); q.kiste((0, t * .12, .42), (b * .45, t * .62, .42), 'rosa'); S.append(_st(q))
    for x0, y0, x1, y1, offen in ((-b / 2, -t / 2, b / 2, -t / 2, 0), (b / 2, -t / 2, b / 2, t / 2, 0), (b / 2, t / 2, -b / 2, t / 2, 1), (-b / 2, t / 2, -b / 2, -t / 2, 0)):
        q = Bau(); l = math.hypot(x1 - x0, y1 - y0); n = round(l / .42)
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n; o = 1.9 if offen and abs(x) < 1.15 else h; q.rohr((x, y, .2), (x, y, o), .045, 'dunkel', 6)
        for z in (.35, 1.9, h):
            q.rohr((x0, y0, z), (x1, y1, z), .06, 'dunkel', 6)
        S.append(_st(q))
    return S


def stadthaus(p):
    """Schmales Stadthaus mit Laden im Erdgeschoss, Front nach -y: b, t, h, material, dach_material, laden."""
    b, t, h = p.get('b', 9.), p.get('t', 9.), p.get('h', 10.); m = p.get('material', 'putz'); q = Bau(); g = 2.6; n = max(2, round(b / 2.6)); e = max(2, round((h - 3.4) / 3.1)); q.kiste((0, 0, h / 2), (b, t, h), m); q.kiste((0, 0, 3.45), (b + .16, t + .16, .22), 'weiss')
    for s in (-1, 1):
        q.roh([(-b / 2 - .2, s * (t / 2 + .4), h - .1), (b / 2 + .2, s * (t / 2 + .4), h - .1), (b / 2 + .2, 0, h + g), (-b / 2 - .2, 0, h + g), (-b / 2 - .2, s * (t / 2 + .4), h + .15), (b / 2 + .2, s * (t / 2 + .4), h + .15), (b / 2 + .2, 0, h + g + .25), (-b / 2 - .2, 0, h + g + .25)], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [3, 0, 4, 7]], p.get('dach_material', 'ziegel')); q.roh([(s * b / 2, -t / 2, h), (s * b / 2, t / 2, h), (s * b / 2, 0, h + g)], [[0, 1, 2, 2]], m)
    for sy in (-1, 1):
        for k in range(e):
            for i in range(n):
                x = -b / 2 + (i + .5) * b / n; z = 5. + k * (h - 4.2) / e; q.kiste((x, sy * t / 2, z), (1.3, .14, 1.7), 'weiss'); q.kiste((x, sy * t / 2, z), (1.06, .2, 1.46), 'scheibe'); q.kiste((x, sy * t / 2, z), (.07, .24, 1.46), 'weiss')
    q.kiste((-b * .16, -t / 2 - .02, 1.55), (b * .52, .14, 2.3), 'weiss'); q.kiste((-b * .16, -t / 2 - .05, 1.55), (b * .48, .14, 2.1), 'scheibe'); q.kiste((b * .30, -t / 2 - .03, 1.3), (1.2, .14, 2.5), 'holz2')
    for i in range(8):
        w = b * .56 / 8; x = -b * .44 + i * w; q.roh([(x, -t / 2 - .1, 3.2), (x + w, -t / 2 - .1, 3.2), (x + w, -t / 2 - 1.3, 2.7), (x, -t / 2 - 1.3, 2.7)], [[0, 1, 2, 3]], (p.get('laden', 'gruen'), 'stoff')[i % 2])
    return [_st(q)]


def brunnen(p):
    """Marktbrunnen: r."""
    from .teile import _drehkoerper
    r = p.get('r', 2.2); q = Bau(); _drehkoerper(q, [(0, 0), (r, 0), (r, .8), (r - .3, .8), (r - .3, .5), (0, .5)], 'fels', 28); q.rohr((0, 0, .4), (0, 0, 2.2), .22, 'fels', 14); q.kugel((0, 0, 2.35), .35, 'fels', 12); w = Bau(); w.rohr((0, 0, .55), (0, 0, .6), r - .32, 'pool', 28); return [_st(q), _st(w)]


def weiche(p):
    """Gelber Stellhebel mit rotem Pfeil an der Rutsche."""
    q = Bau(); q.kiste((0, 0, .1), (.5, .5, .2), 'dunkel'); q.rohr((0, 0, .1), (.35, 0, 1.3), .07, 'gelb', 8); q.kugel((.35, 0, 1.35), .16, 'rot', 10); return [_st(q)]


def rutschstuetzen(p):
    """Stahlstützen unter der Rutsche: orte [[x,y,z_oben],...]."""
    S = []
    for x, y, z in p['orte']:
        q = Bau(); q.rohr((x, y, 0), (x, y, z), .13, 'stahl', 10); q.kiste((x, y, .1), (.8, .8, .2), 'beton'); q.rohr((x - .7, y, z), (x + .7, y, z), .09, 'stahl', 8); S.append(_st(q))
    return S


FORMEN_HOTEL = {k: (f, (f.__doc__ or '').strip().split('\n')[0]) for k, f in dict(hoteltuer=hoteltuer, etage=etage, flachdach=flachdach, bett=bett, aussentreppe=aussentreppe, hotelschild=hotelschild, empfang=empfang, tischklingel=tischklingel, zimmerglas=zimmerglas, bettseile=bettseile, sack=sack, hundeknochen=hundeknochen, polizeiwache=polizeiwache, zelle=zelle, stadthaus=stadthaus, brunnen=brunnen, weiche=weiche, rutschstuetzen=rutschstuetzen).items()}
