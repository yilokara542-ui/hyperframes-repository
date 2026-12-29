"""Farbwelten: jede Umgebung hat ihre Palette. projekt.json kann mit "farben" einzelne Töne je Geschichte ersetzen.

EINHEITLICHER STIL (feste Vorgabe): 70 % natürliche, neutrale Farben, 20 % dezente Akzente, 10 % stärkere Farben für wichtige
Objekte. Deshalb laufen alle Umgebungs- und Projektfarben durch natur(): nichts kann mehr neon oder übersättigt werden.
Farben linear RGB. Paare (a, b) mischen zwei Töne, Tripel (oben, seite, tief) gelten für Naturkörper.
himmel: (oben, horizont) am Tag. bild: Farbkorrektur im Schnitt (Sättigung, Kontrast, Gamma), für alle Videos gleich.
"""
BILD = (1.0, 1.03, 1.03)
HIMMEL = ((.14, .33, .64), (.64, .78, .88))
GRAS = ((.155, .205, .045), (.235, .285, .075))


def natur(c, f=.62, max_s=.80):
    """Farbe beruhigen: Richtung Grauwert ziehen und die HSV-Sättigung (linear) begrenzen."""
    m = .3 * c[0] + .59 * c[1] + .11 * c[2]; c = [max(0., m + (x - m) * f) for x in c]; h = max(c); t = min(c)
    if h > 0 and (h - t) / h > max_s:
        g = max_s * h / (h - t); c = [h - (h - x) * g for x in c]
    return tuple(round(min(1., x), 4) for x in c)


STANDARD = dict(bild=BILD, himmel=HIMMEL)
FARBWELTEN = {
    'polarmeer': dict(eis=((.88, .95, 1.), (.20, .66, .95), (.03, .36, .74)), meer=(.0, .17, .42), meer_hell=(.0, .58, .68), himmel=((.03, .25, .88), (.42, .78, 1.)), bild=(1.18, 1.06, 1.05)),
    'meer': dict(meer=(.0, .20, .42), meer_hell=(.0, .66, .62), sandinsel=((.95, .72, .34), (.80, .50, .20), (.5, .3, .1)), bild=(1.18, 1.05, 1.06)),
    'dschungel': dict(wiese=((.115, .36, .030), (.31, .55, .055)), gruen=(.030, .29, .040), hellgruen=(.32, .58, .045), erde=(.24, .095, .035), fluss=(.0, .38, .40), holz=(.60, .25, .06), holz2=(.44, .16, .035), rot=(.85, .03, .02), gelb=(1., .60, .01), orange=(1., .24, .005), matsch=(.20, .085, .03), himmel=((.03, .28, .90), (.45, .82, 1.)), bild=(1.06, 1.04, 1.12)),
    'wald': dict(wiese=((.12, .38, .03), (.30, .56, .05)), gruen=(.02, .26, .06), hellgruen=(.30, .52, .04), bild=(1.14, 1.05, 1.07)),
    'wiese': dict(wiese=((.18, .50, .03), (.42, .70, .06)), bild=(1.14, 1.05, 1.06)),
    'garten': dict(wiese=((.13, .40, .025), (.32, .60, .05)), gruen=(.03, .30, .04), hellgruen=(.30, .60, .045), rasen=(.16, .46, .03), erde=(.24, .095, .035), rot=(.85, .03, .02), gelb=(1., .60, .01), orange=(1., .24, .005), rosa=(1., .20, .36), holz=(.60, .25, .06), holz2=(.40, .16, .045), matsch=(.16, .07, .028), himmel=((.03, .28, .90), (.45, .82, 1.)), bild=(1.08, 1.04, 1.10)),
    'unterwasser': dict(meeresgrund=((.62, .52, .26), (.92, .78, .42)), rosa=(1., .16, .34), orange=(1., .28, .02), gelb=(1., .66, .02), bild=(1.20, 1.07, 1.07)),
    'wolken': dict(insel=((.24, .58, .04), (.62, .30, .13), (.38, .17, .08)), himmel=((.03, .22, .85), (.40, .74, 1.)), bild=(1.18, 1.05, 1.05)),
    'wueste': dict(duene=((.88, .50, .16), (1., .70, .28)), fels=(.62, .24, .10), himmel=((.02, .27, .80), (.55, .85, .96)), bild=(1.14, 1.05, 1.05)),
    'schnee': dict(schneefeld=((.78, .90, 1.), (.95, .98, 1.)), gruen=(.02, .30, .14), himmel=((.03, .24, .86), (.45, .80, 1.)), bild=(1.18, 1.06, 1.04)),
    'mond': dict(mondboden=((.34, .33, .40), (.54, .52, .60)), bild=(1.26, 1.08, 1.08)),
    'vulkan': dict(lava=((.10, .035, .04), (.24, .08, .06)), glut=(1., .16, .0), bild=(1.2, 1.07, 1.10)),
    'stadt': dict(bild=(1.18, 1.05, 1.05)),
}


def farbwelt(d):
    """Palette eines Projekts: Umgebung, dann eigene Farben der Geschichte, alles beruhigt. Himmel, Gras und Bildkorrektur sind fest."""
    alle = {**FARBWELTEN.get(d.get('umgebung'), {}), **d.get('farben', {})}; f = {}
    for k, v in alle.items():
        if k not in ('bild', 'himmel', 'wiese'):
            f[k] = tuple(natur(x) for x in v) if isinstance(v[0], (list, tuple)) else natur(v)
    return {**f, **STANDARD, 'wiese': GRAS}
