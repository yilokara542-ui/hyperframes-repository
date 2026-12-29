"""Bauplan zu Video 008 „Konzert im Hafen" (Elbphilharmonie, erzeugt projekt.json). Aufruf im Systemordner: python projekte/008.../bauplan.py"""
import json, math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import numpy as np
from bcc.blender.hafen import SPALTEN, grundriss, sitzorte, _wandpunkte
G, M = 1.75, 1.45
T, SZ = [], []
def teil(id, form, pos=(0, 0, 0), gruppe='welt', **k): T.append(dict(id=id, form=form, pos=[round(float(x), 3) for x in pos], gruppe=gruppe, **k))
def pub(id, orte, gruppe='welt', **k):                    # Zuschauer mit eigenem Mittelpunkt, damit sie an Ort und Stelle wackeln
    m = np.array([o[:3] for o in orte]).mean(0); m[2] = min(o[2] for o in orte); teil(id, 'publikum', m, gruppe, orte=[[round(o[0] - m[0], 2), round(o[1] - m[1], 2), round(o[2] - m[2], 2), o[3]] for o in orte], **k)
def szene(rolle, *E): SZ.append(dict(nr=len(SZ) + 1, rolle=rolle, einstellungen=list(E)))
def shot(text, bild, kamera, *A): return dict(text=text, bild=bild, kamera=kamera, aktionen=list(A))
def a(aktion, wort=None, **k): return dict(aktion=aktion, **({'wort': wort} if wort else {}), **k)
def cam(ziel, w, h, d, ziel2=None, w2=None, h2=None, d2=None, **k):
    r = dict(ziel=[round(float(x), 2) for x in ziel], winkel=w, hoehe=h, abstand=d, **k)
    for n, v in (('ziel_ende', ziel2 and [round(float(x), 2) for x in ziel2]), ('winkel_ende', w2), ('hoehe_ende', h2), ('abstand_ende', d2)):
        if v is not None: r[n] = v
    return r
fest = dict(von_anfang=True, bestand=True)
KZ, LH, ZR = 2.5, 18., 20.5                              # Kai, Höhe Lagerhaus, dessen Dach
PH, ET, N = 4., 3.4, 7                                   # Höhe Plaza, Etage, Etagen
ZG = ZR + PH; HG = ET * N                                # Fuß und Höhe Glasbau
SX, SY = -52., -25.                                      # erste Bühne am Wasser

# ---------------------------------------------------------------- Lagerhaus (steht schon), Kai, Hafen, Stadt
teil('lager', 'speicher', (0, 0, KZ), teil='huelle', h=LH, **fest); teil('lagerfront', 'speicher', (0, 0, KZ), 'frontg', teil='front', h=LH, **fest)
teil('kai', 'kai', ecken=[[-70, -36], [38, -36], [44, 60], [44, 130], [-70, 130]], z=KZ, kanten=2, **fest)
def boden(id, x0, x1, y0, y1, m, dz, **k): teil(id, 'bodenflaeche', (0, 0, KZ), x0=x0, x1=x1, y0=y0, y1=y1, material=m, dz=dz, **fest, **k)
boden('strasse', -70, 43, 26, 34, 'strasse', .05); boden('mittelstrich', -70, 43, 29.85, 30.15, 'strasse', .07); boden('strasse2', -70, -62, -20, 26, 'strasse', .05)
for i, x in enumerate(range(-66, 42, 7)): teil(f'strich{i}', 'kiste', (x, 30, KZ + .06), b=3., t=.22, h=.02, material='weiss', **fest)
for i, (x, y, n, w) in enumerate([(-28, 47, 4, 0), (24, 47, 2, 0), (-28, 82, 4, 0), (22, 82, 2, 0)]): teil(f'speicherzeile{i}', 'speicherzeile', (x, y, KZ), n=n, seed=i + 2, dreh=[0, 0, w], **fest)
for i, (x, y, b, t, h, m) in enumerate([(-58, 62, 15, 16, 24, 'weiss'), (-59, 88, 15, 18, 20, 'putz'), (-30, 112, 22, 14, 26, 'stoff'), (4, 112, 24, 14, 21, 'weiss'), (31, 112, 18, 15, 28, 'klinker')]): teil(f'neubau{i}', 'neubau', (x, y, KZ), b=b, t=t, h=h, material=m, **fest)
teil('land_nord', 'kai', ecken=[[-420, 175], [420, 175], [420, 700], [-420, 700]], z=3., material='rasen', **fest)
for i, (x0, x1, y, hm, s) in enumerate([(-300, -128, 190, 20, 3), (-100, 40, 190, 22, 4), (52, 300, 190, 20, 5), (-340, 340, 235, 27, 6), (-380, 380, 290, 34, 7)]): teil(f'ferne{i}', 'haeuserzeile', (0, y, 3), x0=x0, x1=x1, hmin=12, hmax=hm, tief=18, seed=s, **fest)
teil('michel', 'michel', (-112, 196, 3), h=82, **fest)
teil('land_west', 'kai', ecken=[[-420, -60], [-185, -60], [-185, 172], [-420, 172]], z=3., material='rasen', **fest)
teil('fernewest', 'haeuserzeile', (-196, 50, 3), x0=-105, x1=105, hmin=10, hmax=20, tief=14, seed=9, dreh=[0, 0, 90], **fest); teil('fernewest2', 'haeuserzeile', (-226, 50, 3), x0=-105, x1=105, hmin=16, hmax=28, tief=14, seed=10, dreh=[0, 0, 90], **fest)
teil('land_ost', 'kai', ecken=[[150, -40], [420, -40], [420, 172], [150, 172]], z=3., material='rasen', **fest); teil('ferneost', 'haeuserzeile', (165, 60, 3), x0=-90, x1=100, hmin=10, hmax=22, tief=14, seed=11, dreh=[0, 0, -90], **fest)
teil('land_sued', 'kai', ecken=[[-460, -500], [460, -500], [460, -215], [-460, -215]], z=3., material='kies', **fest)
for i, (x, m) in enumerate([(-190, 'tuerkis'), (-120, 'tuerkis'), (-45, 'grau'), (30, 'tuerkis'), (105, 'grau'), (180, 'tuerkis')]): teil(f'containerkran{i}', 'containerkran', (x, -236, 3), h=44, material=m, dreh=[0, 0, 180], **fest)
for i, x in enumerate(range(-230, 230, 44)): teil(f'container{i}', 'containerstapel', (x, -268, 3), nx=6, ny=5, hoch=5, seed=i, **fest)
for i, (x, y, w, l, m) in enumerate([(-96, -70, 70, 15, 'gruen'), (78, -46, -110, 13, 'ziegel'), (70, 40, 185, 14, 'gruen')]): teil(f'barkasse{i}', 'barkasse', (x, y, 0), l=l, material=m, dreh=[0, 0, w], **fest)
for i, (x, y, w) in enumerate([(-125, -20, 20), (-140, 60, 200), (90, 100, 160), (118, -30, 40)]): teil(f'segel{i}', 'segelboot', (x, y, 0), h=12, dreh=[0, 0, w], **fest)
for i, (x, y) in enumerate([(-66, -31), (-40, -31), (-14, -31), (12, -31), (34, -31), (-61, 24), (-40, 24), (38, 24)]): teil(f'laterne{i}', 'laterne', (x, y, KZ), h=5.2, **fest)
for i, (x, y, h) in enumerate([(-66, 10, 6.5), (-66, 20, 7), (-44, 37, 6), (-58, 38, 7), (36, 38, 6.5), (-8, 37.2, 6)]): teil(f'baum{i}', 'baum', (x, y, KZ), h=h, seed=i + 1, von_anfang=True)
teil('stapel_kai', 'containerstapel', (-58, 14, KZ), nx=2, ny=2, hoch=2, seed=31, **fest)
teil('auto1', 'auto', (-20, 28, KZ + .06), dreh=[0, 0, 90], material='weiss', **fest); teil('auto2', 'auto', (12, 32, KZ + .06), dreh=[0, 0, -90], material='grau', **fest)
CX, CY = -33.5, 1.5; KH = 38.; R1 = math.hypot(SX - CX, SY - CY); R2 = math.hypot(CX, CY); KL = 34.5
teil('kranturm', 'hafenkran', (CX, CY, KZ), teil='turm', h=KH, **fest); teil('kranarm', 'hafenkran', (0, 0, 0), 'armg', teil='arm', l=KL, h=KH, **fest)
teil('schiff', 'frachter', (0, 0, 0), 'schiffg', l=86, b=15, material='ziegel', **fest)

# ---------------------------------------------------------------- was gebaut wird
teil('buehne', 'buehne', (0, 0, 0), 'buehneg', r=4.2, h=.7); teil('mikro', 'mikrofon', (0, -1.75, .7), 'buehneg', h=1.75, **fest)
teil('kiste0', 'kiste', (SX, SY, KZ), b=2.6, t=2.6, h=.9, material='holz2', **fest)
teil('noten0', 'noten', (0, 0, 0), 'notg', orte=[[-1.9, 0, .2], [1.6, .2, .9], [-1.2, 0, 2.2], [2.3, 0, 2.7]], g=.55, **fest)
VS = np.array([math.cos(math.radians(30)), math.sin(math.radians(30))])      # Blick des Hundes am Kai: schräg nach rechts hinten
ST = []
for r in range(4):
    for i in range(10):
        x = np.array([SX, SY]) + VS * (7.4 + 2.05 * r) + np.array([-VS[1], VS[0]]) * (i - 4.5 + .25 * (r % 2)) * 1.42
        ST.append([round(float(x[0]), 2), round(float(x[1]), 2), KZ, 120. - 180 + 0])
SW = math.degrees(math.atan2(-VS[1], -VS[0])) + 90; ST = [[x, y, z, round(SW, 1)] for x, y, z, _ in ST]
pub('gaeste1', orte=ST, pose='sitzen', g=M, stuecke=8, ecken=12)
rng = random.Random(4); UN = [[round(-34 + 1.5 * i + rng.uniform(-.4, .4), 2), round(-22.6 - 1.7 * j + rng.uniform(-.4, .4), 2), KZ, round(180 + rng.uniform(-25, 25), 1)] for j in range(3) for i in range(18)]
pub('gaeste2', orte=UN, pose='stehen', g=M, stuecke=1, ecken=12)
RT = [[-19.5, -8.6, 0], [-15.5, -8.6, 4.4], [-10, -8.6, 9.3], [-4, -8.6, 13.2], [3, -8.6, 16.2], [10, -8.6, 17.7], [17.6, -8.6, 18.05]]
teil('rolltreppe', 'rolltreppe', (0, 0, KZ + .1), punkte=RT, b=3.2)
from bcc.blender.teile import glaetten
P = glaetten(RT, 6); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; RP = lambda u, dy=0.: [round(float(np.interp(u * s[-1], s, P[:, 0])), 2), round(-8.6 + dy, 2), round(float(np.interp(u * s[-1], s, P[:, 2])) + KZ + .16, 2)]
TRL = [[*RP(u, d)[:2], RP(u, d)[2], 90] for u, d in zip(np.linspace(.03, .97, 34), [(-.6, .55)[i % 2] for i in range(34)])]
pub('treppenleute', orte=TRL, pose='stehen', g=M * .92, stuecke=17, ecken=12)
FL = [[round((-9.5 + 1.38 * i) + .5 * (j % 2), 2), round(6.2 + 1.55 * j, 2), ZR, 0] for j in range(6) for i in range(15)]; FL = [[x, -y, z, 180] for x, y, z, w in FL]
pub('gaeste3', orte=FL, pose='stehen', g=M, stuecke=6, ecken=10)
teil('sitze', 'weinberg', (0, 0, .02), 'saalg'); O = sitzorte(); teil('gaeste4', 'publikum', (0, 0, 0), 'saalg', orte=O, pose='sitzen', stuhl=False, g=1.12, stuecke=12, ecken=8)
teil('schale1', 'schale', (0, 0, 0), 'saalg', a0=8, a1=172, teile=8); teil('platten', 'hautplatten', (0, 0, 0), 'saalg', a0=8, a1=172, teile=16); teil('schale2', 'schale', (0, 0, 0), 'saalg', a0=172, a1=368, teile=8); teil('platten2', 'hautplatten', (0, 0, 0), 'saalg', a0=172, a1=368, teile=4)
FO = [[round(7.6 * math.cos(w), 2), round(7.6 * math.sin(w), 2)] for w in np.arange(8) * math.pi / 4] + [[round(11.6 * math.cos(w), 2), round(11.6 * math.sin(w), 2)] for w in (np.arange(14) + .5) * math.pi / 7]
teil('federn', 'federn', (0, 0, ZR + .1), orte=FO, h=PH - .1, r=.66); teil('federn2', 'federn', (0, 0, ZR + .1), orte=[[0, 0]], h=PH - .1, r=.66)
teil('platz', 'plaza', (0, 0, ZR), h=PH); teil('zimmer', 'zimmer', (0, 0, ZG), n=N, etage=ET); teil('glas', 'glashaut', (0, 0, ZG), n=N, etage=ET); teil('dach', 'wellendach', (0, 0, ZG), hoehe=HG)
PL = []; Q = grundriss(1.3)
for i, n in enumerate((20, 12, 0, 12)):
    if n:
        for j, c in enumerate(_wandpunkte(Q[i], Q[(i + 1) % 4], n)[1:-1]):
            if j % 5 != 3 and not (i == 0 and abs(c[0]) < 3.4): PL.append([round(float(c[0]), 2), round(float(c[1]), 2), ZR + .15, {0: 0, 1: 90, 3: -90}[i]])
pub('gaeste5', orte=PL, pose='stehen', g=M * .92, stuecke=8, ecken=12)
KI = [[round(-30 + 2.4 * i + rng.uniform(-.8, .8), 2), round(-22.5 - 2.1 * j + rng.uniform(-.6, .6), 2), KZ, round(180 + rng.uniform(-30, 30), 1)] for j in range(4) for i in range(26) if rng.random() < .75]
pub('gaeste6', orte=KI, pose='stehen', g=M, stuecke=1, ecken=10)
teil('noten1', 'noten', (0, 0, 0), 'notg2', orte=[[-3.4, 0, 1.5], [2.6, .2, 2.2], [-1.8, 0, 3.6], [3.6, 0, 4.2]], g=.8)

# ---------------------------------------------------------------- Aktionen
du = lambda pose, wort=None, **k: a('person', wort, id='du', pose=pose, gross=M, **k)
bau = lambda ids, wort=None, d=.9, v=-.1, art='fallen', aus=(0, 0, 5), **k: a('bauen', wort, ids=ids, art=art, aus=list(aus), dauer=d, versatz=v, **k)
weg = lambda ids, wort=None, v=0., **k: a('weg', wort, ids=ids, art='sofort', versatz=v, **k)
hund = lambda pos, blick=0, pose='sitzen', gruppe='buehneg', **k: a('hund', pose=pose, pos=list(pos), blick=blick, gruppe=gruppe, gross=G, **k)
bew = lambda ids, wort=None, d=1., v=0., **k: a('bewegen', wort, ids=ids, dauer=d, versatz=v, **k)
wack = lambda ids, wort=None, g=4, tempo=2., d=1.5, v=0., achse='x', **k: a('wackeln', wort, ids=ids, grad=g, tempo=tempo, dauer=d, versatz=v, achse=achse, **k)
schiff = lambda x0, x1, d, wort=None, v=0.: [bew(['schiffg'], None, .001, -.04, pos=[x0, 0, 0]), bew(['schiffg'], wort, d, v, pos=[x1, 0, 0], kurve='linear')]
horn = lambda wort, v=0., d=1.6: a('dampf', wort, pos=[0, 36, 19], gruppe='schiffg', r=1.6, gross=1.5, hoehe=9, dauer=d, menge=20, wind=3., versatz=v, ton='horn')
singt = lambda g='notg', d=2.4: [wack([g], None, 9, 1.1, d + 1, 0, 'y'), bew([g], None, d, 0, pos=[0, 0, 1.5], kurve='linear')]
BZ = KZ                                                    # Bühnengruppe steht zuerst am Kai
def kranfahrt(wort, D, v):
    """Bühne hängt am Kranarm: erst hoch, dann im Bogen herum über das Dach."""
    A = [bew(['buehneg'], None, .001, -.04, pos=[0, 0, 21.5])]; w0 = math.atan2(SY - CY, SX - CX); w1 = math.atan2(-CY, -CX); w1 += 2 * math.pi * (w1 < w0); n = 14
    for k in range(1, n + 1):
        u = k / n; u = u * u * (3 - 2 * u); w = w0 + (w1 - w0) * u; r = R1 + (R2 - R1) * u; x, y = CX + r * math.cos(w), CY + r * math.sin(w)
        A.append(bew(['buehneg'], wort, round(D / n, 4), round(v + D * (k - 1) / n, 4), pos=[round(x - SX, 3), round(y - SY, 3), 21.5], dreh=[0, 0, round(math.degrees(w - w0) * 0, 2)], kurve='linear'))
        A.append(bew(['armg'], wort, round(D / n, 4), round(v + D * (k - 1) / n, 4), dreh=[0, 0, round(math.degrees(w), 3)], kurve='linear'))
    return A
W0 = math.degrees(math.atan2(SY - CY, SX - CX)); DB = [-SX, -SY, ZR - KZ]          # Bühne auf dem Dach
HUB = [0, 0, PH]

szene('Wunsch',
  shot('Dein Hund will ein Konzert im Hafen geben.', 'Der Hund sitzt am Kai vor dem Mikrofon und singt, Noten steigen auf, dahinter der Hafen', cam((SX, SY + .2, KZ + 2.5), 58, 7, 11, w2=40, d2=9.5),
       hund((0, 0, .9), 40, versatz=-1), a('bewegen', ids=['notg'], pos=[0, 0, 0], dauer=.01, versatz=-1), bew(['armg'], None, .01, -1, dreh=[0, 0, round(W0, 2)]), bew(['schiffg'], None, .01, -1, dreh=[0, 0, 90], pos=[300, 0, 0]), *singt(d=2.6)))
szene('Bau',
  shot('Also baust du ihm eine Bühne ans Wasser', 'Eine runde Holzbühne schiebt sich unter den Hund', cam((SX, SY, KZ + 1.8), 20, 17, 17, w2=8, d2=16), weg(['noten0']), weg(['kiste0'], 'baust', .30), hund((0, 0, .9), 30), bau(['buehne'], 'baust', .7, -.15, 'schieben', (0, -7, 0)), hund((0, 0, .7), 30, wort='baust', versatz=.36), du('stehen', pos=[SX + 6.4, SY - 3.2, KZ], blick=-70)),
  shot('und stellst 40 Stühle davor.', 'Vier Reihen mit Zuschauern ploppen vor der Bühne auf', cam((SX + 7, SY + 4, KZ + 1.4), 128, 21, 24, w2=140, d2=22.5), bau(['gaeste1'], 'stellst', .9, 0, 'poppen'), hund((0, 0, .7), 120), du('stehen', pos=[SX + 5.2, SY - 5.4, KZ], blick=140)))
SP = lambda wort, v, x, y, n=150, st=11: a('spritzer', wort, pos=[x, y, KZ + .4], material='gischt', menge=int(n * 1.7), staerke=st, breite=9, gross=.25, leben=1.5, richtung=[0, 5.5, 2.], versatz=v)
szene('Problem',
  shot('Doch beim ersten Ton rauscht ein riesiges Schiff vorbei', 'Ein haushohes Containerschiff zieht direkt hinter dem singenden Hund vorbei', cam((SX + 2, SY - 2, KZ + 4.8), 164, 9, 30, w2=172, d2=28.5), *schiff(-165, -40, 2.7), horn('Schiff', -.1), hund((0, 0, .7), 160)),
  shot('und alle werden klatschnass.', 'Die Bugwelle schwappt über den Kai auf Hund und Zuschauer', cam((SX + 6, SY + 2, KZ + 2.4), 116, 13, 22, w2=126, d2=21), *schiff(-62, -20, 1.7), SP(None, -.02, SX - 4, SY - 11, 190, 12), SP('alle', -.1, SX + 9, SY - 10, 190, 12), SP('klatschnass', -.2, SX + 2, SY - 10, 130, 10), wack(['gaeste1'], 'alle', 7, 3.2, 1.2, 0, 'x'), hund((0, 0, .7), 120, 'frieren')))
szene('Lösung',
  shot('Also hebst du die Bühne mit dem Kran', 'Der grüne Hafenkran zieht die Bühne samt Hund nach oben', cam((SX + 1, SY + 1, KZ + 9), 24, -4, 34, ziel2=(SX + 2, SY + 1, KZ + 11), w2=14, d2=36), weg(['gaeste1']), bau(['gaeste2'], None, .01, -.05, 'sofort'), bau(['seile'], None, .01, -.05, 'sofort'), hund((0, 0, .7), 60), *schiff(300, 330, 2.), bew(['buehneg'], 'hebst', 1.7, -.15, pos=[0, 0, 10.5], kurve='weich'), du('stehen', pos=[SX + 8.4, SY - 3, KZ], blick=250)),
  shot('auf das alte Lagerhaus nebenan.', 'Die Bühne schwebt im Bogen über das Dach und setzt auf', cam((-14, -6, 21), 22, 21, 74, w2=12, d2=70), weg(['seile'], None, -.03), bau(['seile2'], None, .01, -.03, 'sofort'), *kranfahrt(None, 1.45, 0.), bew(['buehneg'], None, .45, 1.5, pos=DB, kurve='aufprall')))
szene('Problem',
  shot('Nur stehen die Zuschauer jetzt unten', 'Die Zuschauer stehen vor der hohen Backsteinwand und schauen hoch', cam((-15, -20.5, KZ + 6.4), 14, -3, 27, w2=26, d2=26, brennweite=24), weg(['seile2']), bew(['armg'], None, 1.4, 0, dreh=[0, 0, 110]), hund((0, -1.6, .7), 0), wack(['gaeste2'], 'Zuschauer', 3, 2.4, 1.6, 0, 'x'), du('stehen', pos=[-8, -24, KZ], blick=180)),
  shot('und finden keine Treppe.', 'Hoch oben singt der Hund allein auf dem Dach, unten wimmelt es', cam((-2, -12, 15), -18, 27, 56, w2=-8, d2=53), wack(['gaeste2'], None, 5, 3., 1.6, 0, 'z'), bew(['gaeste2'], None, 1.4, 0, pos=[5, 0, 0], kurve='hin_her')))
szene('Lösung',
  shot('Deshalb baust du eine Rolltreppe quer durchs Lagerhaus,', 'Die Vorderwand fährt nach unten weg, innen wächst eine gebogene Rolltreppe bis aufs Dach', cam((-1, -8, 12.4), -8, 10, 56, w2=2, d2=53), bew(['frontg'], None, .7, -.05, pos=[0, 0, -26], kurve='weich'), weg(['gaeste2'], None, .0), bau(['rolltreppe'], 'Rolltreppe', 1.5, -.35, 'schieben', (-2, 0, 5)), du('stehen', pos=[-23.6, -21.5, KZ], blick=150)),
  shot('82 Meter lang und krumm wie eine Wurst.', 'Dicht an dicht fahren die Zuschauer die krumme Rolltreppe hinauf', cam((-5, -8.6, 13.0), -34, 6, 30, ziel2=(1, -8.6, 15.4), w2=-22, d2=29), bau(['treppenleute'], '82', 1.5, -.05, 'poppen'), bew(['treppenleute'], 'lang', 1.6, 0, pos=[.5, 0, .30], kurve='linear')))
szene('Problem',
  shot('Oben sieht die letzte Reihe aber nur Hinterköpfe.', 'Aus der letzten Reihe: lauter Köpfe, der Hund ist kaum zu sehen', cam((0, -7.4, ZR + 3.05), 0, 7, 11.5, ziel2=(0, -6.6, ZR + 3.0), w2=8, d2=10.6), bau(['gaeste3'], None, .01, -.05, 'sofort'), hund((0, -.4, .7), 0), wack(['gaeste3'], 'letzte', 5, 2., 2., 0, 'x'), du('stehen', pos=[1.2, -15.6, ZR], blick=180)))
szene('Lösung',
  shot('Also baust du die Sitze rund um die Bühne,', 'Ringe aus Holz fallen um die Bühne, der Hund ist die Mitte', cam((0, 0, ZR + 1.5), 24, 38, 42, w2=12, d2=39), weg(['gaeste3']), hund((0, 0, .7), 10), weg(['treppenleute']), bau(['sitze'], 'Sitze', 1.7, -.3, 'fallen', (0, 0, 9)), du('stehen', pos=[15.6, -13.6, ZR], blick=130)),
  shot('Reihe für Reihe höher, wie an einem Weinberg.', 'Die Zuschauer füllen den Weinberg von unten nach oben', cam((0, 1.5, ZR + 2.8), -26, 20, 32, w2=-14, d2=30), bau(['gaeste4'], None, 1.9, .05, 'poppen'), hund((0, 0, .7), -20)),
  shot('Jetzt passen 2.100 Leute hinein, und jeder sieht deinen Hund.', 'Der Hund singt in der Mitte, rundherum volle Reihen', cam((0, .8, ZR + 2.2), 14, 31, 18, w2=26, d2=17, brennweite=36), hund((0, 0, .7), 20), bew(['notg2'], None, .01, -.05, pos=[0, 0, -PH], skala=.72), bau(['noten1'], None, .4, .1, 'poppen'), *singt('notg2b', 3.2)))
beb = lambda wort, d=1.6, g=2.2, v=0.: [wack(['saalg'], wort, g, 6., d, v, 'x'), wack(['saalg'], wort, g * .8, 5., d, v + .05, 'y')]
szene('Problem',
  shot('Doch dann hupt das Schiff so laut,', 'Unten fährt das große Schiff vorbei und bläst eine dicke Dampfwolke aus', cam((-20, -30, 16), 40, 11, 84, w2=30, d2=80, brennweite=22), weg(['noten1']), *schiff(-22, 4, 1.7), horn('hupt', -.05, 1.8), bew(['frontg'], None, .01, -.05, pos=[0, 0, 0])),
  shot('dass der Saal zittert.', 'Der ganze Saal bebt, der Hund klammert sich an die Bühne', cam((0, 0, ZR + 2.6), -20, 25, 27, w2=-26, d2=25.5, ruetteln=2.4), *beb(None, 1.6, 3.4), wack(['buehneg'], None, 3.4, 6., 1.6, 0, 'x'), hund((0, 0, .7), -20, 'frieren')))
szene('Lösung',
  shot('Darum hebst du den Saal hoch', 'Der volle Saal steigt samt Hund vier Meter in die Höhe', cam((0, 0, ZR + 3), 12, 3, 46, w2=4, d2=44), bew(['saalg'], 'hebst', 1.1, -.1, pos=HUB, kurve='weich'), bew(['buehneg'], 'hebst', 1.1, -.1, pos=[DB[0], DB[1], DB[2] + PH], kurve='weich'), hund((0, 0, .7), 0), du('stehen', pos=[-17.4, -13.6, ZR], blick=160)),
  shot('und stellst ihn auf 362 dicke Federn.', 'Dicke gelbe Federn wachsen unter dem Saal', cam((0, -5, ZR + 2.6), -26, 4, 25, w2=-16, d2=23.5), bau(['federn', 'federn2'], 'stellst', 1.6, -.1, 'wachsen'), du('stehen', pos=[-8, -14.8, ZR], blick=170)),
  shot('Die schlucken jedes Zittern.', 'Die Federn drücken sich zusammen, der Saal bleibt ruhig', cam((-3, -10, ZR + 3.0), 22, 3, 13.5, w2=30, d2=13), *[bew(['federn'], None, .36, .12 + .38 * i, skala=[1.05, 1.05, .93], kurve='hin_her') for i in range(4)], *[bew(['saalg'], None, .36, .12 + .38 * i, pos=[0, 0, PH - .26], kurve='hin_her') for i in range(4)], *[bew(['buehneg'], None, .36, .12 + .38 * i, pos=[DB[0], DB[1], DB[2] + PH - .26], kurve='hin_her') for i in range(4)]))
E = lambda: a('fluss', None, punkte=[[0, -1.5, ZG + 3.6], [9.5, 9.6, ZG + 9], [-9.8, 9.2, ZG + 11.5], [3.5, 13., ZG + 7.5], [11.5, 7.2, ZG + 12.2], [-12.6, 5., ZG + 8.2], [6.5, 11.6, ZG + 12.5], [0, -1.5, ZG + 3.6]], menge=34, gross=.26, tempo=21., dauer=1.75, material='gelb', versatz=.1)
szene('Problem',
  shot('Mit Wänden und Dach hallt es wie im Badezimmer,', 'Glatte graue Wände schließen sich hinter dem Saal, vorn bleibt er offen', cam((0, 1, ZG + 6.5), 8, 20, 42, w2=-2, d2=41), bau(['schale1'], 'Wänden', 1.2, -.2, 'fallen', (0, 0, 14)), hund((0, 0, .7), 0)),
  shot('weil jeder Ton hin und her springt.', 'Gelbe Töne prallen von Wand zu Wand, der Hund schaut hinterher', cam((0, 2.5, ZG + 5.6), -14, 20, 29, w2=-4, d2=28), E(), wack(['schale1'], None, 1.2, 7., 1.8, .1, 'x'), hund((0, 0, .7), 150, 'stehen')))
szene('Lösung',
  shot('Deshalb klebst du 10.000 weiße Platten an die Wände.', 'Weiße Platten mit Dellen ploppen Streifen für Streifen auf die Wand', cam((0, 3, ZG + 6.4), 12, 19, 29, w2=20, d2=27), bau(['platten'], 'klebst', 2.2, -.05, 'poppen'), hund((0, 0, .7), 10)),
  shot('Jede lenkt den Ton in eine andere Richtung.', 'Nah an der weißen Wand: jede Platte steht anders, Töne verteilen sich sanft', cam((3, 11, ZG + 9.4), -20, -3, 11, w2=-12, d2=10), a('fluss', None, punkte=[[-3, -2, ZG + 6], [2, 11.5, ZG + 9.6], [8, 2, ZG + 6.4]], menge=12, gross=.17, tempo=9., dauer=2.2, material='gelb'), a('fluss', None, punkte=[[1, -2, ZG + 6], [5, 10.8, ZG + 11.4], [-4, 3, ZG + 8.4]], menge=12, gross=.17, tempo=9., dauer=2.2, material='gelb', versatz=.2)))
szene('Ausbau',
  shot('Rund um den Saal stapelst du ein Hotel und Wohnungen,', 'Etage für Etage mit Zimmern fällt um den Saal herum', cam((0, 0, ZR + 9), -30, 13, 92, ziel2=(0, 0, ZR + 12), w2=-18, d2=96), bau(['platz'], None, .45, .02, 'wachsen'), bau(['schale2'], None, .5, .1, 'fallen', (0, 0, 14)), bau(['platten2'], None, .01, .62, 'sofort'), *schiff(300, 330, 2.), bau(['zimmer'], 'stapelst', 2.0, -.45, 'fallen', (0, 0, 18))),
  shot('packst alles in 1.100 Glasscheiben', 'Reihe für Reihe klappen gebogene Glasscheiben vor die Zimmer', cam((-3, -8, ZG + 11), 26, 5, 74, w2=36, d2=70), bau(['glas'], 'packst', 1.6, -.1, 'wachsen'), bau(['dach'], 'Glasscheiben', .6, .0, 'fallen', (0, 0, 22))),
  shot('und ziehst das Dach an den Ecken hoch,', 'Das flache Dach steigt an den Ecken in spitzen Wellen nach oben', cam((0, -4, ZG + 19), 30, 7, 84, w2=22, d2=80), a('form', 'ziehst', ids=['glas', 'dach'], form='welle', wert=1., dauer=1.7, versatz=0., kurve='weich')),
  shot('wie riesige Wellen.', 'Von schräg oben: das weiße Wellendach mit runden Blechscheiben', cam((0, 0, ZG + 27), -36, 31, 62, w2=-28, d2=59)),
  shot('Dazwischen bleibt ein Platz mit Hafenblick frei.', 'Zwischen Backstein und Glas stehen Leute am Geländer und schauen auf den Hafen', cam((-7, -18, ZR + 1.9), -146, 4, 11, w2=-138, d2=10.4), bau(['gaeste5'], 'Platz', .7, -.4, 'poppen'), *schiff(-42, -12, 2.4), du('stehen', pos=[-7.6, -15.2, ZR + .15], blick=0)))
szene('Finale',
  shot('Jetzt hupt das Schiff wieder,', 'Das Schiff fährt dicht vorbei und bläst Dampf aus', cam((-14, -26, 27), 46, 9, 104, w2=38, d2=100, brennweite=22), *schiff(-24, 0, 1.6), horn('hupt', -.05, 1.6)),
  shot('aber drinnen hört es keiner.', 'Im weißen Saal singt der Hund, alle hören zu', cam((0, 2.5, ZG + 4.0), 16, 21, 13.6, w2=26, d2=13.2), hund((0, 0, .7), 18), bew(['notg2'], None, .01, -.05, pos=[0, 0, 0], skala=.72), bau(['noten2'], None, .3, .05, 'poppen'), bew(['notg2'], None, 1.6, .1, pos=[0, 0, .9], skala=.72, kurve='linear')),
  shot('Du hast gerade die Elbphilharmonie in Hamburg gebaut,', 'Die fertige Elbphilharmonie über dem Hafen, dahinter die Speicherstadt und der Michel', cam((0, 0, 31), 34, 13, 122, w2=26, d2=116), weg(['noten2']), bau(['gaeste6'], None, .01, -.05, 'sofort'), *schiff(120, 140, 4.)),
  shot('110 Meter hoch.', 'Steil von unten an der Glasfront hinauf bis zu den Wellenspitzen', cam((3, -17, 40), -24, -17, 58, w2=-18, d2=56, brennweite=24)),
  shot('Fertig ist sein Konzerthaus.', 'Der Hund singt am Geländer, die Kamera fährt zurück, bis das ganze Konzerthaus im Hafen zu sehen ist', cam((0, -15.6, ZR + 2.1), -10, 3, 9, ziel2=(0, 0, 32), w2=-34, h2=13, d2=142), hund((0, -15.3, ZR + .95), 0, gruppe='welt'), bau(['podest'], None, .01, -.05, 'sofort'), du('stehen', pos=[-2.6, -15.3, ZR + .15], blick=0), *schiff(-150, 10, 7.)))
teil('podest', 'kiste', (0, -15.3, ZR + .14), b=2., t=2., h=.8, material='holz2'); teil('seile', 'tragseile', (0, 0, .1), 'buehneg', r=3.9, h=8., hoch=KH - 9.); teil('seile2', 'tragseile', (0, 0, .1), 'buehneg', r=3.9, h=8., hoch=KH - 1.2 - 29.5)
teil('noten2', 'noten', (0, 0, 0), 'notg2', orte=[[-3., 0, 1.5], [2.4, .2, 2.2], [-1.6, 0, 3.4], [3.2, 0, 3.8]], g=.8)
for s_ in SZ:                                              # Hilfsname aus der Schleife ersetzen
    for e in s_['einstellungen']:
        e['aktionen'] = [x for x in e['aktionen'] if 'notg2b' not in x.get('ids', [])]

VERW = ['buehne', 'rolltreppe', 'sitze', 'federn', 'federn2', 'schale1', 'schale2', 'platten', 'platz', 'zimmer', 'glas', 'dach']
IDEEN = [('Ein Containerschiff rauscht vorbei und spritzt Hund und Zuschauer nass', 'Der Hafenkran hebt die Bühne auf das alte Lagerhaus', 'schiff'), ('Die Zuschauer stehen unten vor der Backsteinwand', 'Eine gebogene Rolltreppe führt quer durch das Lagerhaus', 'menschen'), ('Die letzte Reihe sieht nur Hinterköpfe', 'Die Sitze steigen rund um die Bühne an wie ein Weinberg', 'sicht'), ('Das Schiffshorn lässt den Saal zittern', 'Der Saal steht auf 362 Federn und berührt das Haus nicht', 'schwingung'), ('Zwischen glatten Wänden springt jeder Ton hin und her', '10.000 unterschiedliche weiße Platten verteilen den Ton', 'klang'),
         ('Möwen klauen dem Hund das Mikrofon', 'Eine Möwe wird Backgroundsängerin', 'tier'), ('Bei Flut steht der Eingang unter Wasser', 'Der Eingang liegt höher als die höchste Flut', 'wasser'), ('Im Sommer wird es hinter dem Glas heiß wie im Backofen', 'Graue Punkte auf den Scheiben halten die Sonne ab', 'sonne'), ('Die Hotelgäste können wegen der Musik nicht schlafen', 'Der Saal wird eine eigene Kiste im Haus', 'hotel')]
OU = {'Kai am Wasser': ['Kaimauer mit Pollern und Fendern', 'grüner Hafenkran', 'Laternen und Container', 'Containerschiff, Barkassen und Segelboote', 'Containerbrücken am anderen Ufer'], 'altes Lagerhaus': ['Backsteinwände mit kleinen Fenstern', 'Ladeluken aus Holz', 'Kisten, Säcke und Fässer innen', 'flaches Kiesdach'],
      'Konzertsaal auf dem Dach': ['runde Holzbühne', 'Sitzreihen wie ein Weinberg', 'gelbe Federn', 'weiße Platten mit Dellen'], 'Hafenstadt': ['Speicherstadt aus Backstein mit grünen Kupferdächern', 'Michel', 'moderne Häuser der HafenCity', 'Straße mit Autos und Bäumen']}
json.dump(dict(format='bau', titel='Dein Hund will ein Konzert im Hafen geben', idee='Aus einer kleinen Bühne am Wasser wird Schritt für Schritt ein echtes Bauwerk: die Elbphilharmonie in Hamburg. Jede Lösung gibt es dort wirklich.',
    beschreibung='Er wollte doch nur singen. 🐶🎤 Am Ende steht die Elbphilharmonie. #Hund #Hamburg #Elbphilharmonie #Architektur #Animation', thema='Konzert im Hafen', wunsch='Konzerthaus', umgebung='hafen', seed=8, seegang=.10, hauptobjekt=VERW, untertitel_woerter=3, lampen=[dict(pos=[0, -2, 12.5], gruppe='saalg', kraft=5200, ab=21), dict(pos=[-14.5, -8.6, ZR + 2.9], kraft=1500, r=1.5, ab=29), dict(pos=[0, -13.2, ZR + 2.9], kraft=900, r=1.5, ab=29)],
    farben=dict(meer=(.030, .085, .105), meer_hell=(.10, .20, .215)),
    umgebungsplan=dict(warum='Der Hund will im Hafen singen, und die Elbphilharmonie steht wirklich auf einem alten Lagerhaus im Hamburger Hafen. Kai, Lagerhaus, Saal und Stadt sind ein einziger zusammenhängender Ort.', orte=OU,
        szenen={'1': 'Kai am Wasser', '2': 'Kai am Wasser', '3': 'Kai am Wasser', '4': 'Kai am Wasser + altes Lagerhaus', '5': 'altes Lagerhaus', '6': 'altes Lagerhaus', '7': 'altes Lagerhaus + Konzertsaal auf dem Dach', '8': 'Konzertsaal auf dem Dach', '9': 'Kai am Wasser + Konzertsaal auf dem Dach', '10': 'Konzertsaal auf dem Dach', '11': 'Konzertsaal auf dem Dach', '12': 'Konzertsaal auf dem Dach', '13': 'Hafenstadt + altes Lagerhaus', '14': 'Hafenstadt + Konzertsaal auf dem Dach + Kai am Wasser'}),
    problemideen=[dict(problem=p, loesung=l, art=k, gewaehlt=i < 5) for i, (p, l, k) in enumerate(IDEEN)],
    fakten=['Elbphilharmonie: rund 82 m lange, gebogene Rolltreppe; Großer Saal mit rund 2.100 Plätzen auf 362 Federpaketen; rund 10.000 Gipsfaserplatten; rund 1.100 Glaselemente; 110 m hoch; steht auf dem früheren Kaispeicher A (Allgemeinwissen, nicht online nachgeprüft)', 'Hund, Schiff und Ablauf sind erfunden, Proportionen vereinfacht'],
    personen=[dict(id='du', art='mann', palette=1)],
    gruppen=dict(frontg=dict(pos=[0, 0, 0]), buehneg=dict(pos=[SX, SY, BZ]), saalg=dict(pos=[0, 0, ZR]), notg=dict(pos=[SX, SY, KZ + 3.2]), notg2=dict(pos=[0, 0, ZG + 2.6]), armg=dict(pos=[CX, CY, KZ + KH]), schiffg=dict(pos=[0, -50, 0])), teile=T, szenen=SZ), open(pathlib.Path(__file__).parent / 'projekt.json', 'w'), ensure_ascii=False)
print(len(T), 'Teile', sum(len(s['einstellungen']) for s in SZ), 'Einstellungen', len(O), 'Plätze')
