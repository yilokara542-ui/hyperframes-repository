"""Bauplan zu Video 007 „Hund klaut das Auto vom Nachbarn" (erzeugt projekt.json). Aufruf im Systemordner: python projekte/007.../bauplan.py"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import numpy as np
from bcc.blender.teile import glaetten
from bcc.blender.strasse import hang_hoehe, nestorte
G, M = 1.7, 1.45
T, SZ = [], []
def teil(id, form, pos=(0, 0, 0), gruppe='welt', **k): T.append(dict(id=id, form=form, pos=[round(float(x), 3) for x in pos], gruppe=gruppe, **k))
def szene(rolle, *E): SZ.append(dict(nr=len(SZ) + 1, rolle=rolle, einstellungen=list(E)))
def shot(text, bild, kamera, *A): return dict(text=text, bild=bild, kamera=kamera, aktionen=list(A))
def a(aktion, wort=None, **k): return dict(aktion=aktion, **({'wort': wort} if wort else {}), **k)
def cam(ziel, w, h, d, ziel2=None, w2=None, h2=None, d2=None, **k):
    r = dict(ziel=[round(float(x), 2) for x in ziel], winkel=w, hoehe=h, abstand=d, **k)
    for n, v in (('ziel_ende', ziel2 and [round(float(x), 2) for x in ziel2]), ('winkel_ende', w2), ('hoehe_ende', h2), ('abstand_ende', d2)):
        if v is not None: r[n] = v
    return r
rl = lambda A: [[round(float(x), 3) for x in p] for p in A]
HANG = dict(x0=-20., x1=14., h=14.); hz = lambda x, y=0: float(hang_hoehe(HANG, x, y))
be = dict(von_anfang=True, bestand=True)

# ---------------------------------------------------------------- Strecke: hin (Tal), hoch (Windrad), zurück (Stelzen)
K1 = [(-33, -2, .35), (-27, -2, .35), (-21, -4.0, .35), (-15, -8.2, .5), (-10, -10.4, .6), (-6, -10.6, .8), (-3.6, -10.4, 1.3), (-2, -10.3, 1.9), (1, -10.2, 4.4), (5, -10, 5.6), (8, -10, 4.4), (10, -9.9, 2.9), (13, -9.6, 1.3), (17, -8.6, .4), (21, -7, .35), (26, -4.9, .35), (30, -4, .35)]
P1 = glaetten(K1, 26); P1[:, 2] += np.array([hz(x) for x in P1[:, 0]])
bank = np.exp(-((P1[:, 0] + 11.5) / 4.2) ** 2) * .55; O1 = np.stack([bank * 0, bank, np.ones(len(P1))], 1)
HUB, R, SEIL, YA = 19., 11.35, 7.3, -4.                 # Nabe, Hakenradius, Seil bis Autoboden, Ebene des Hakens
haken = lambda f: np.array([30 + R * math.sin(math.radians(f)), YA, HUB - R * math.cos(math.radians(f)) - SEIL])
E1, E2 = haken(0), haken(195); RL, LX, LZ = 5.2, 3., 12.6
VOR = [E2, (20, -1.6, 20.6), (13, 4.5, 16.4), (8, 9.6, 13.6), (LX, 11.6, LZ)]
LOOP = [(LX - RL * math.sin(w), 11.6 + 6.4 * (w / (2 * math.pi)), LZ + RL * (1 - math.cos(w))) for w in np.linspace(0, 2 * math.pi, 61)]
NACH = [(LX, 18., LZ), (-4, 18.2, 12.9), (-12, 18.8, 14.4), (-22, 20.2, 15.8), (-32, 20.8, 16.0), (-41, 17.5, 15.6), (-45.8, 9.5, 15.3), (-43.6, 2, 14.9), (-38, -2, 14.5), (-33, -2, 14.35)]
A_, C_ = glaetten(VOR, 24), glaetten(NACH, 24); P2 = np.vstack([A_[:-1], LOOP[:-1], C_]); nA, nL = len(A_) - 1, len(LOOP) - 1
O2 = np.tile([0., 0, 1], (len(P2), 1)); O2[nA:nA + nL] = [(math.sin(w), 0, math.cos(w)) for w in np.linspace(0, 2 * math.pi, 61)[:-1]]
kurve = np.exp(-((P2[:, 0] + 44) / 6.) ** 2) * .35 * (np.arange(len(P2)) > nA + nL); O2[:, 0] += kurve
bl = lambda P: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); S1, S2 = bl(P1), bl(P2)
ix = lambda x: int(np.argmin(abs(P1[:, 0] - x))); f1 = lambda x: round(float(S1[ix(x)] / S1[-1]), 4); f2 = lambda i: round(float(S2[i] / S2[-1]), 4)
def bahn(id, P, O, i, j, st=5, **k): teil(id, 'strasse', punkte=rl(P[i:j + 1]), oben=rl(O[i:j + 1]), stueck=st, **k)
bahn('einfahrt', P1, O1, 0, ix(-27), 6, **be); bahn('str1', P1, O1, ix(-27), ix(-19), 7); bahn('kurve', P1, O1, ix(-19), ix(-6.3), 7); bahn('rampe', P1, O1, ix(-6.3), ix(-2), 6); bahn('landung', P1, O1, ix(9.2), ix(15.5), 6)
bahn('str2', P1, O1, ix(15.5), ix(20.4), 6); bahn('str3', P1, O1, ix(20.4), len(P1) - 1, 8)
bahn('hoch1', P2, O2, 0, nA, 7); bahn('looping', P2, O2, nA, nA + nL, 4); bahn('hoch2', P2, O2, nA + nL, len(P2) - 1, 8)
ST = []; naechst = 4.
for i in range(len(P2)):
    x, y, z = P2[i]
    if S2[i] >= naechst and not (nA + 2 < i < nA + nL - 2) and z - hz(x) > .9:
        d = P2[min(len(P2) - 1, i + 1)] - P2[max(0, i - 1)]; ST.append([round(float(v), 3) for v in (x, y, z - .5, hz(x), math.atan2(d[1], d[0]) + math.pi / 2)]); naechst = S2[i] + 8.5
teil('stelzen', 'stelzen', orte=ST, b=4.4); teil('rampenbock', 'stelzen', orte=[[-2.7, -10.35, hz(-2.7) + 1.15, hz(-2.7), math.pi / 2]], b=4.4); teil('landebock', 'stelzen', orte=[[10.2, -9.9, hz(10.2) + 2.2, hz(10.2), math.pi / 2]], b=4.4)
# ---------------------------------------------------------------- Dorf: Haus, Zaun, Kuh, Wäscheleine, Stall
HX, HY = -31., 12.
teil('nachbarhaus', 'haus', (HX, HY, 14), b=6.6, t=5., h=3.3, material='putz', dach_material='ziegel', skala=1.5, **be); teil('tisch', 'kiste', (-26.9, 7.0, 14.0), b=1.7, t=1.1, h=1.1, material='holz2', **be); teil('wecker', 'wecker', (0, 0, 0), 'weckerg', r=.95, **be)
teil('zaun', 'zaun', (0, 0, 0), 'zaung', dreh=[0, 24, 0], b=11, h=1.25, **be)
teil('kuh', 'kuh', (0, 0, 0), 'kuhg', g=1.15, **be); teil('zzz', 'schlafz', (-3.3, -.4, 2.6), 'kuhg', g=1., **be)
LEX = 5.6; LH = 8.6
teil('leine', 'waescheleine', (LEX, -10, hz(LEX)), l=12.5, h=LH, luecke=5.2, **be); teil('hose', 'unterhose', (LEX, -10, hz(LEX) + LH - .05), b=4.6, h=3.1, **be)
STX, STY = 24.2, -5.8
teil('stall', 'stall', (STX, STY, 0), b=5., t=7.4, h=3.7, dreh=[0, 0, 22], **be)
HU = [[17.4, -13.0, 0, -30], [19.2, -13.6, 0, 20], [21.6, -13.2, 0, -60], [24.2, -12.4, 0, 40], [25.8, -11.0, 0, 0], [16.2, -14.2, 0, 60], [22.8, -14.6, 0, 10], [26.6, -13.4, 0, -40], [18.4, -15.2, 0, -10], [20.6, -15.4, 0, 45], [24.6, -14.8, 0, -20], [27.8, -11.8, 0, 30]]
teil('huehner_hof', 'huehner', orte=[[x + 2.6, y + .8, z, w] for x, y, z, w in HU], g=1.35, **be)
rng = np.random.default_rng(7); O = []
def frei(x, y, m=3.6): return min(np.hypot(P1[:, 0] - x, P1[:, 1] - y).min(), np.hypot(P2[:, 0] - x, P2[:, 1] - y).min()) > m
while len(O) < 260:
    x, y = rng.uniform(-19, 13), rng.uniform(-34, 34)
    if frei(x, y) and math.hypot(x - 30, y - 1.6) > 4 and not (abs(x - HX) < 7 and 6 < y < 18): O.append([round(float(x), 2), round(float(y), 2), round(hz(x), 2)])
for k in range(4):                                       # Blumen in Höhenbändern, damit sie am Hang aufliegen
    B = sorted(O)[k * 65:(k + 1) * 65]
    for j in range(0, 65, 13): teil(f'blumen{k}_{j}', 'blumenwiese', (0, 0, np.mean([b[2] for b in B[j:j + 5]])), orte=[b[:2] for b in B[j:j + 5]], seed=k * 13 + j, von_anfang=True)
BA = [(-24, 13, 7.5, 'baum', None), (-39, 9, 7, 'baum', None), (-36.5, 27, 9, 'baum', None), (-14, 8, 7.5, 'baum', None), (-17, 28, 8.5, 'baum', None), (-3, 5, 7, 'baum', None), (-6, 28, 8, 'baum', None), (3, 29, 8, 'baum', None), (9, 27, 8, 'baum', None), (48, -17, 7, 'baum', None), (-24, -14, 6.5, 'baum', None), (-37, -11, 7, 'baum', None)]
for i, (x, y, h, f, m) in enumerate(BA): teil(f'baum{i}', f, (x, y, hz(x) - .2), h=h, seed=i + 1, von_anfang=True, **({'material': m} if m else {}))
for i, (x, y, r) in enumerate([(-22.6, 8.2, 1.2), (-38.5, 6.5, 1.1), (-9, -1, 1.3), (-1, -2.5, 1.1), (9, 1, 1.4), (-13, -16.5, 1.2), (-28, -9, 1.1)]): teil(f'busch{i}', 'busch', (x, y, hz(x) - .1), r=r, seed=i, von_anfang=True)
# ---------------------------------------------------------------- Umgebung: oben Wohnsiedlung, am Hang Kuhweide, unten Bauernhof
fest = dict(von_anfang=True, bestand=True); n_ = [0]
def boden(x0, x1, y0, y1, m, dz=.04, **k): n_[0] += 1; teil(f'boden{n_[0]}', 'bodenflaeche', x0=x0, x1=x1, y0=y0, y1=y1, material=m, dz=dz, **({'hang': HANG} if x1 > -20 and x0 < 14 else {'pos': (0, 0, 14)} if x1 <= -20 else {}), **fest, **k)
boden(-57, -50, -110, 130, 'strasse'); boden(-50, -48.6, -110, 130, 'beton', .09); boden(-58.4, -57, -110, 130, 'beton', .09); boden(-53.6, -53.4, -110, 130, 'strasse', .06, streifen=['weiss', 3.])
boden(-48.6, -24, -5.2, 1.2, 'beton', .06); boden(-33.2, -30.8, 1.2, 7.4, 'beton', .06)
HA = [(-66, -54, 90, 'weiss', 'ziegel'), (-66, -34, 90, 'putz', 'grau'), (-66, -13, 90, 'weiss', 'ziegel'), (-66, 8, 90, 'putz', 'ziegel'), (-66, 29, 90, 'stoff', 'grau'), (-66, 50, 90, 'weiss', 'ziegel'), (-66, 72, 90, 'putz', 'grau'), (-41, -27, -90, 'weiss', 'grau'), (-41, 42, -90, 'stoff', 'ziegel'), (-41, 64, -90, 'weiss', 'grau'), (-41, -50, -90, 'putz', 'ziegel'), (-92, -20, 0, 'putz', 'ziegel'), (-94, 18, 0, 'weiss', 'grau'), (-92, 52, 0, 'stoff', 'ziegel')]
for i, (x, y, w, m, dm) in enumerate(HA):
    teil(f'wohnhaus{i}', 'wohnhaus', (x, y, 14), dreh=[0, 0, w], material=m, dach_material=dm, **fest)
    if w == 90: boden(-63.4, -58.4, y + 4.8, y + 8.2, 'beton', .05); teil(f'hecke{i}', 'hecke', (-59.6, y - 3.5, 14), dreh=[0, 0, 90], b=11., **fest)
    if w == -90: boden(-48.6, -43.6, y - 8.2, y - 4.8, 'beton', .05); teil(f'hecke{i}', 'hecke', (-47.4, y + 3.5, 14), dreh=[0, 0, 90], b=11., **fest)
for i, (x, y, w, m) in enumerate([(-60.8, 14.5, 90, 'grau'), (-46, 35.5, -90, 'weiss'), (-60.8, -27.5, 90, 'stahl')]): teil(f'parkauto{i}', 'auto', (x, y, 14.05), dreh=[0, 0, w], material=m, **fest)
for i, (x, z) in enumerate([(-34.4, 16.4), (-28.6, 16.4), (-31, 20.1)]): teil(f'hausfenster{i}', 'gartendinge', (x, 8.24, z), art='fenster', **fest)
teil('tuerloch', 'kiste', (-31.97, 8.33, 14.32), b=1.5, t=.12, h=3.15, material='dunkel'); teil('tuerblatt', 'kiste', (-32.62, 7.62, 14.32), b=.1, t=1.4, h=3.12, material='holz2')
teil('hecke_n', 'hecke', (-35.5, 24.6, 14), b=23, **fest); teil('briefkasten', 'gartendinge', (-47.6, 2.4, 14), art='briefkasten', dreh=[0, 0, -90], **fest); teil('tonnen', 'gartendinge', (-37.6, 6.6, 14), art='tonnen', **fest)
for i, y in enumerate((-40, -8, 24, 56)): teil(f'laterne{i}', 'laterne', (-49.3, y, 14), h=5.5, **fest)
for i, (x, y, b, z) in enumerate([(-20.4, 10.5, 15, 14), (-20.4, -28, 30, 14), (-20.4, 42, 32, 14), (14.6, 14, 30, 0), (14.6, -29, 24, 0), (14.6, 44, 26, 0)]): teil(f'weidezaun{i}', 'zaun', (x, y, z), dreh=[0, 0, 90], b=b, h=1.25, material='holz', **fest)
boden(15.4, 46, -21, 29.5, 'kies'); boden(15.4, 160, 29.5, 33.5, 'kies', .05); boden(46, 160, -25, -21, 'kies', .05)
boden(16, 47, 35, 100, 'weizen', streifen=['sand', 2.2], quer='x'); boden(49, 82, 35, 100, 'rasen', streifen=['hellgruen', 2.6], quer='x'); boden(84, 130, 35, 100, 'acker', streifen=['erde', 1.6], quer='x')
boden(16, 60, -85, -27, 'rasen', streifen=['hellgruen', 2.6], quer='x'); boden(62, 110, -85, -27, 'weizen', streifen=['sand', 2.2], quer='x'); boden(62, 110, -18, 27, 'acker', streifen=['erde', 1.6])
teil('scheune', 'scheune', (31, 19.5, 0), **fest); teil('bauernhaus', 'wohnhaus', (53, 17, 0), material='putz', garage=False, b=11., **fest); teil('silo1', 'gartendinge', (42.5, 24, 0), art='silo', **fest); teil('silo2', 'gartendinge', (42.5, 19.2, 0), art='silo', **fest)
teil('traktor', 'traktor', (39.5, 5.5, 0), dreh=[0, 0, 35], **fest); teil('stroh', 'strohballen', orte=[[18.4, 24, 0, 20], [20.6, 25.2, 0, 10], [19.2, 27.2, 0, 90], [24, 48, 0, 30], [36, 60, 0, 70], [29, 78, 0, 10], [42, 44, 0, 50]], **fest); teil('trog', 'gartendinge', (17.4, -17.6, 0), art='trog', **fest)
for i, (x, y, w, m) in enumerate([(120, 14, 0, 'weiss'), (134, 24, 0, 'putz'), (120, 112, 0, 'putz'), (98, 118, 0, 'weiss'), (76, 116, 0, 'stoff')]): teil(f'fernhaus{i}', 'wohnhaus', (x, y, 0), dreh=[0, 0, w], material=m, **fest)
# ---------------------------------------------------------------- Auto und was dazukommt
teil('auto', 'auto', (0, 0, 0), 'auto', material='rot', **be); teil('wurst', 'wurst', (.62, .0, 1.62), 'auto', l=1.1, r=.19, **be); teil('hebel', 'zylinder', (0, 0, 0), 'hebelg', r=.08, h=1.15, material='stahl', **be); teil('hebelknopf', 'kugel', (0, 0, 1.25), 'hebelg', r=.26, material='gelb', **be)
teil('maulwurst', 'wurst', (-.62, -.98, 2.72), 'auto', l=1.25, r=.19)
teil('hose2', 'unterhose', (0, -1.42, 3.40), 'auto', b=4.2, h=2.5, art='scheibe'); teil('schirm', 'hosenschirm', (0, 3.1, 1.5), 'auto', r=2.4, l=3.6, dreh=[30, 0, 0])
teil('huehner_auto', 'huehner', (0, 0, 0), 'auto', g=1.1, orte=[[.7, -.1, 1.34, 10], [-.9, 1.3, 1.34, -20], [0, 1.35, 1.34, 15], [.9, 1.3, 1.34, 40], [-.8, 2.45, 1.55, 160], [.1, 2.5, 1.55, -30], [.9, 2.4, 1.55, 200], [-.8, -1.75, 1.46, 20], [.2, -2.0, 1.46, -15], [.9, -1.6, 1.46, 35], [1.36, .7, 1.52, 80], [-1.36, .7, 1.52, -80]])
RE = dict(b=3.3, z0=1.62, y0=1.12, y1=3.2)
teil('nestregal', 'nestregal', (0, 0, 0), 'auto', **RE); teil('huehner_nest', 'huehner', (0, 0, 0), 'auto', g=.98, orte=nestorte(**RE)); teil('hebeseil', 'hebeseil', (0, 0, 0), 'auto', h=SEIL, b=1.4, l=2.75, z=1.3)
teil('windturm', 'windturm', (30, YA + 5.6, 0), h=HUB, r=2.); teil('fluegel', 'fluegel', (0, 0, 0), 'rotor', r=11.5, arm=2.6)
TUER = (-31.95, 7.2, 14.15); teil('muetze', 'schlafmuetze', (TUER[0], TUER[1], 14.15 + 1.80 * M), r=.24); teil('muetze2', 'schlafmuetze', (.70, -.05, 1.1 + 1.80 * M), 'auto', r=.24)

# ---------------------------------------------------------------- Szenen
F = lambda von, bis, d, v=0., wort=None, s='hin', **k: a('fahrt', wort, ids=['auto'], strecke=s, von=von, bis=bis, dauer=d, versatz=v, **k)
du = lambda pose, wort=None, **k: a('person', wort, id='du', pose=pose, gross=M, **k)
na = lambda pose, wort=None, **k: a('person', wort, id='nachbar', pose=pose, gross=M, **k)
bau = lambda ids, wort=None, d=.9, v=-.1, art='fallen', aus=(0, 0, 5), **k: a('bauen', wort, ids=ids, art=art, aus=list(aus), dauer=d, versatz=v, **k)
split = lambda x, y, m='matsch', wort=None, z=0., **k: a('spritzer', wort, pos=[x, y, round(hz(x) + z, 2)], material=m, **{**dict(menge=50, staerke=5, breite=1.6, gross=.22, leben=1.), **k})
C0 = f1(-31.); auf = lambda x, dz=0.: (x, float(P1[ix(x), 1]), float(P1[ix(x), 2]) + dz)

szene('Wunsch',
  shot('Dein Hund klaut aus Versehen', 'Der Hund sitzt in Nachbars rotem Auto und schaut auf die Wurst, das Auto rollt an', cam(auf(-30.4, 1.9), 50, 14, 9.3, w2=36, d2=8.4), F(C0, C0 + .001, .01, -1), a('hund', pose='sitzen', pos=[-.62, .02, 1.30], blick=8, gruppe='auto', gross=G, versatz=-1), a('bewegen', ids=['hebelg'], dreh=[-24, 0, 0], dauer=.01, versatz=-1), F(C0, f1(-28.6), 1.5, 0, 'klaut', kurve='ein')),
  shot('das Auto von deinem Nachbarn.', 'Das Auto rollt aus der Einfahrt vom Haus weg auf den steilen Hang zu', cam((-27.5, 1.5, 16.0), 22, 11, 20, ziel2=(-26, 0, 15.3), w2=10, d2=19), F(f1(-29.4), f1(-26.4), 1.7)))
szene('Bau',
  shot('Also rennst du hinterher', 'Der blaue Bauherr rennt hinter dem Auto her', cam((-28.6, -2.6, 15.9), -34, 9, 12.5, ziel2=(-26.6, -2.6, 15.6), w2=-26), F(f1(-27.4), f1(-25.6), 1.3), du('gehen', weg=[[-35.0, -5.6, 14.05], [-28.6, -5.6, 14.05]], dauer=1.2, tempo=1.7), bau(['str1'], 'hinterher', .9, .2)),
  shot('und legst ihm eine Straße vor die Räder.', 'Eine Platte nach der anderen fällt direkt vor die Räder', cam(auf(-22.5, 1.3), 40, 22, 14.5, ziel2=auf(-21, 1.0), w2=28, d2=14), F(f1(-26.0), f1(-20.4), 2.0), du('stehen', pos=[-23.4, 0.2, hz(-23.4)], blick=30)),
  shot('Denn er wollte nur die Wurst vom Sitz', 'Der Hund hat die Wurst im Maul, das Auto rollt', cam((0, 0, 2.2), 62, 10, 7.6, w2=78, d2=7.0, folgt='auto'), F(f1(-22.6), f1(-20.0), 2.0), a('weg', 'Wurst', ids=['wurst'], art='sofort'), bau(['maulwurst'], 'Wurst', .3, 0, 'poppen')),
  shot('und hat dabei die Bremse gelöst.', 'Der gelbe Bremshebel klappt nach vorn um', cam((.3, -1.0, 2.2), 22, 14, 5.4, w2=12, d2=4.9, folgt='auto'), F(f1(-21.4), f1(-19.6), 1.8), a('bewegen', 'Bremse', ids=['hebelg'], dreh=[52, 0, 0], dauer=.35, kurve='ruck', versatz=-.1)),
  shot('Am Hang baust du eine schräge Kurve,', 'Schräge Platten schieben sich am Hang zu einer Kurve zusammen', cam((-14, -7.6, 12.2), -12, 27, 23, ziel2=(-13, -8, 11.6), w2=2, d2=22), F(f1(-20.6), f1(-18.6), 2.0), bau(['kurve'], 'baust', 1.3, -.25, 'schieben', (0, -7, 2)), du('stehen', pos=[-15.5, -3.2, hz(-15.5)], blick=-20)),
  shot('damit er nicht in den Zaun fährt.', 'Das Auto liegt schräg in der Kurve und rast knapp am Zaun vorbei', cam((-12, -10.4, 11.4), 30, 27, 15.5, ziel2=(-9, -10.8, 10), w2=20, d2=14), F(f1(-17.5), f1(-8.4), 1.7)))
szene('Problem',
  shot('Doch mitten auf der Wiese schläft eine Kuh,', 'Eine riesige Kuh schläft genau in der Fahrbahn', cam((1.6, -10, hz(2.0) + 2.2), -20, 9, 10, w2=-8, d2=8.8), F(f1(-9.4), f1(-8.8), 1.8), a('bewegen', ids=['zzzg'], pos=[0, 0, .3], dauer=.01, versatz=-1), a('wackeln', ids=['kuhg'], grad=2.5, tempo=.8, dauer=3.5, achse='x'), a('wackeln', ids=['zzz'], grad=8, tempo=.9, dauer=3.5, achse='y')),
  shot('und sie steht nicht auf.', 'Der Bauherr schiebt vergeblich, hinten kommt das Auto', cam((1.8, -9.6, hz(1) + 2.0), -44, 16, 14, w2=-34, d2=12.5), F(f1(-9.6), f1(-7.6), 1.3), du('stehen', pos=[3.3, -12.1, hz(3.3)], blick=172), a('hund', pose='sitzen', pos=[-.62, .02, 1.30], blick=0, gruppe='auto', gross=G), a('wackeln', ids=['kuhg'], grad=6, tempo=3, dauer=1.2, achse='x'), a('wackeln', ids=['zzz'], grad=8, tempo=.9, dauer=2, achse='y')))
szene('Lösung',
  shot('Also baust du davor eine Rampe,', 'Direkt vor der Kuh klappt eine Rampe hoch, dahinter die Landebahn', cam((-1.4, -10, 7.6), 12, 9, 16.5, ziel2=(-.4, -10, 7.4), w2=2, d2=18), F(f1(-9.2), f1(-6.6), 1.5), bau(['rampenbock'], None, .4, .05, 'wachsen'), bau(['rampe'], 'baust', .7, -.1, 'schieben', (-3, 0, 4)), bau(['landebock', 'landung'], 'Rampe', .7, -.35, 'fallen', (0, 0, 7)), du('stehen', pos=[-6.4, -5.8, hz(-6.4)], blick=30)),
  shot('und das Auto fliegt in hohem Bogen', 'Das Auto hebt an der Rampe ab', cam((-1, -10, 9.4), -18, 3, 14.5, ziel2=(1.6, -10, 8.9), w2=-6, d2=15.5), F(f1(-5.6), f1(1.6), 1.45, kurve='linear')),
  shot('über sie hinweg.', 'Von unten: Das Auto fliegt über die schlafende Kuh', cam((1.6, -10.2, 6.3), 58, -1, 13.5, ziel2=(2.6, -10.1, 6.6), w2=48), F(f1(-1.6), f1(4.0), 1.0), a('wackeln', ids=['zzz'], grad=8, tempo=.9, dauer=2, achse='y')))
szene('Problem',
  shot('Dabei reißt es die Wäscheleine mit,', 'Das Auto fliegt durch die Wäscheleine, Wäsche schwingt, die Unterhose reißt ab', cam((4.8, -10, 8.8), -34, 6, 15.5, ziel2=(6.6, -10, 7.8), w2=-24, d2=15), F(f1(1.4), f1(9.4), 1.35), a('weg', ids=['hose'], art='sofort', versatz=.55), bau(['hose2'], None, .3, .55, 'poppen'), a('wackeln', ids=['leine'], grad=9, tempo=2.2, dauer=2.4, achse='y', versatz=.5)),
  shot('und eine riesige Unterhose klebt auf der Scheibe.', 'Die gepunktete Unterhose klebt vorn auf der Scheibe, der Hund sieht nichts', cam((.4, 0, 2.3), 66, 12, 10, w2=44, d2=8.4, folgt='auto'), F(f1(9.4), f1(14.6), 2.6), bau(['str2'], None, .5, 0), a('wackeln', 'Unterhose', ids=['hose2'], grad=7, tempo=4, dauer=1.5, achse='x'), a('wackeln', ids=['auto'], grad=5, tempo=2.2, dauer=2.2, achse='z')))
szene('Lösung',
  shot('Deshalb bindest du die Unterhose hinten an,', 'Der Bauherr macht die Unterhose am Heck fest, sie bläht sich auf', cam((-3.6, 0, 3.2), -14, 11, 17, w2=-4, d2=18, folgt='auto'), F(f1(14.6), f1(16.4), 2.0), a('weg', 'Unterhose', ids=['hose2'], art='sofort', versatz=-.1), bau(['schirm'], 'Unterhose', .7, -.1, 'poppen'), du('stehen', pos=[11.6, -13.2, hz(11.6)], blick=150)),
  shot('und sie bremst das Auto wie ein Fallschirm.', 'Das Auto rollt langsam aus, dahinter der gepunktete Hosen-Fallschirm', cam((-3.8, 0, 3.4), 14, 8, 18.5, w2=26, d2=17.5, folgt='auto'), F(f1(16.2), f1(17.6), 2.3, kurve='aus'), a('wackeln', ids=['schirm'], grad=5, tempo=1.6, dauer=2.4, achse='z')))
KR = f1(21.4)
szene('Problem',
  shot('Trotzdem rollt es mitten durch den Hühnerstall,', 'Das Auto rollt durch den Stall, die Bretter fliegen', cam((23.0, -6.6, 3.0), 28, 12, 17.5, w2=16, d2=16, ruetteln=.6), F(f1(17.4), f1(26.8), 2.0), a('weg', 'mitten', ids=['stall'], art='fliegen', richtung=[2.5, 6, 8], dauer=1.25, versatz=.05), a('spritzer', 'mitten', pos=[STX, STY, 1.5], material='schnee', menge=170, staerke=7, breite=5, gross=.2, leben=1.6, versatz=.1), a('spritzer', 'mitten', pos=[STX, STY, .4], material='holz_hell', menge=90, staerke=8, breite=5, gross=.26, versatz=.1), bau(['str3'], 'durch', .9, 0, 'schieben', (0, 0, -1)), a('weg', 'Hühnerstall', ids=['huehner_hof'], art='sofort', versatz=.1)),
  shot('und 12 Hühner steigen ein.', 'Hühner auf Sitzen, Haube und Kofferraum, der Hund mittendrin', cam((0, .3, 2.0), 48, 16, 9.6, w2=30, d2=8.8, folgt='auto'), F(f1(26.8), f1(27.9), 1.7, kurve='aus'), bau(['huehner_auto'], None, .8, -.1, 'poppen')))
szene('Lösung',
  shot('Dafür baust du aus den Brettern ein Regal', 'Bretter vom Stall werden zu einem Regal auf dem Heck', cam((-1.0, 0, 3.0), -56, 13, 12.5, w2=-42, d2=11.5, folgt='auto'), F(f1(27.9), f1(28.8), 1.9, kurve='aus'), a('weg', ids=['schirm'], art='sofort'), bau(['nestregal'], 'baust', 1.1, -.1, 'fallen', (0, 0, 4)), du('stehen', pos=[27.4, .4, 0], blick=-20)),
  shot('mit 12 Nestern aufs Auto.', 'Jedes Huhn sitzt in seinem eigenen Nest', cam((-.6, 0, 3.2), 44, 8, 12, w2=30, d2=11, folgt='auto'), a('weg', 'Nestern', ids=['huehner_auto'], art='sofort', versatz=-.3), bau(['huehner_nest'], 'Nestern', .8, -.3, 'poppen'), F(f1(28.8), 1., .8)))
szene('Problem',
  shot('Jetzt steht das Auto unten im Tal,', 'Das Auto steht klein im Tal, weit oben das Haus vom Nachbarn', cam((22, -3.5, 4.6), 66, 7, 20, ziel2=(19, -3.2, 5.4), w2=60, d2=25), du('stehen', pos=[26.0, -8.4, 0], blick=40), a('hund', pose='stehen', pos=[-.62, .02, 1.30], blick=-20, gruppe='auto', gross=G)),
  shot('und oben klingelt beim Nachbarn schon der Wecker.', 'Vor dem Haus tanzt der große gelbe Wecker auf dem Tisch', cam((-27.4, 7, 16.3), 24, 8, 9.3, w2=12, d2=8), a('wackeln', 'klingelt', ids=['weckerg'], grad=16, tempo=7, dauer=3.6, achse='y', versatz=-.1), a('bewegen', 'klingelt', ids=['weckerg'], pos=[0, 0, .35], dauer=.25, kurve='ruck', versatz=-.1)))
N = 13; TL = 3.0; kf = [195 * k / N for k in range(1, N + 1)]
heben = [a('bewegen', 'Flügel', ids=['rotor'], dreh=[0, -195, 0], dauer=TL, kurve='linear', versatz=.15)] + [a('bewegen', 'Flügel', ids=['auto'], pos=[round(float(x), 3) for x in haken(f) - E1], dreh=[0, 0, round(180 * max(0, min(1, (f - 60) / 110)), 1)], dauer=round(TL / N, 4), kurve='linear', versatz=round(.15 + TL * k / N, 4)) for k, f in enumerate(kf)]
szene('Lösung',
  shot('Darum baust du ein Windrad,', 'Der rot-weiße Turm wächst, vier bunte Flügel rasten ein', cam((30, -2, 13.5), -28, 4, 36, w2=-16, d2=39), bau(['windturm'], 'baust', .8, -.3, 'fallen', (0, 0, 16)), bau(['fluegel'], 'Windrad', .6, -.2, 'poppen'), a('hund', pose='sitzen', pos=[-.62, .02, 1.30], blick=0, gruppe='auto', gross=G)),
  shot('und der Flügel hebt das Auto', 'Das Auto hängt am Flügel und steigt wie im Riesenrad', cam((33, -4, 9), 16, 5, 34, ziel2=(35, -4, 13), w2=8, d2=38), bau(['hebeseil'], None, .3, 0, 'poppen'), *heben),
  shot('20 Meter in die Höhe.', 'Hoch über dem Tal schwebt das Auto über den höchsten Punkt', cam((0, 0, 3), -34, -4, 19, w2=-20, h2=4, d2=24, folgt='auto')))
szene('Ausbau',
  shot('Von dort legst du eine Straße auf Stelzen zurück,', 'Bunte Stelzen wachsen über den Hang, darauf fällt Platte um Platte', cam((7, 6, 14.5), 38, 14, 46, ziel2=(-3, 9, 14), w2=26, d2=52), bau(['stelzen'], 'dort', 1.3, -.2, 'wachsen'), bau(['hoch1'], 'Straße', .7, -.3), bau(['hoch2'], 'Stelzen', 1.1, -.25)),
  shot('mit einem Looping in der Mitte.', 'In der Mitte dreht sich die Straße zu einem Looping hoch', cam((3, 14, 17), 24, 5, 29, w2=8, d2=27), bau(['looping'], 'Looping', 1.0, -.45, 'fallen', (0, 0, 9))))
iL = nA + nL // 2
szene('Finale',
  shot('Das Ergebnis: 200 Meter Straße,', 'Die ganze Rennstrecke vom Berg bis ins Tal', cam((11, 1, 14.0), 56, 22, 82, w2=47, d2=77)),
  shot('12 Hühner', 'Zwölf Hühner in ihren Nestern', cam((1.5, 0, 3.4), 34, 6, 9.5, w2=24, d2=8.6, folgt='auto')),
  shot('und eine Kuh, die immer noch schläft.', 'Die Kuh schläft unter der Rampe weiter', cam((1.4, -10, hz(2) + 2.6), 4, 13, 12, w2=12, d2=10.5), a('wackeln', ids=['kuhg'], grad=2.5, tempo=.8, dauer=3.5, achse='x'), a('wackeln', ids=['zzz'], grad=8, tempo=.9, dauer=3.5, achse='y')),
  shot('Dein Hund rast durch den Looping', 'Das Auto rast kopfüber durch den Looping', cam((3, 13, 17.4), 22, 3, 25, w2=10, d2=23), a('weg', ids=['hebeseil'], art='sofort'), a('bewegen', ids=['auto'], pos=[0, 0, 0], dreh=[0, 0, 0], dauer=.001), F(f2(nA - 26), f2(nA + nL + 20), 1.9, 0, s='zurueck')),
  shot('und parkt genau in der Einfahrt.', 'Das Auto kommt um die letzte Kurve und bremst genau vor dem Haus', cam((-35, 0, 15.6), 30, 14, 27, ziel2=(-33, 0, 15.6), w2=18, d2=23), F(f2(len(P2) - 78), 1., 1.9, 0, s='zurueck', kurve='aus'), a('weg', ids=['maulwurst'], art='sofort')),
  shot('Der Nachbar macht die Tür auf', 'Der Nachbar steht mit roter Schlafmütze vor der Tür und sieht das Auto', cam((-32.3, 7, 15.9), 46, 8, 8.8, w2=36, d2=7.8), na('stehen', pos=list(TUER), blick=8), bau(['muetze', 'tuerloch', 'tuerblatt'], None, .01, -.05, 'sofort')),
  shot('und will auch mal fahren.', 'Der Nachbar steht neben dem Hund im Auto, beide rollen los', cam((.2, 0, 2.7), 74, 9, 10, w2=60, d2=9.2, folgt='auto'), a('weg', ids=['muetze'], art='sofort'), na('stehen', pos=[.70, -.05, 1.1], blick=0, gruppe='auto'), bau(['muetze2'], None, .01, -.05, 'sofort'), F(C0, f1(-26), 1.7, -.05, kurve='ein')),
  shot('Fertig ist seine Rennstrecke.', 'Das Auto fährt noch eine Runde, die Kamera fährt zurück, bis die ganze Rennstrecke zu sehen ist', cam((-8, -9.6, 11), 34, 10, 25, ziel2=(11.5, 1, 14.0), w2=52, h2=22, d2=82), F(f1(-22), 1., 5.5), a('hund', pose='sitzen', pos=[-.62, .02, 1.30], blick=0, gruppe='auto', gross=G), du('stehen', pos=[-15.5, -3.2, hz(-15.5)], blick=-20)))

VERW = ['str1', 'kurve', 'rampe', 'landung', 'str2', 'str3', 'nestregal', 'huehner_nest', 'windturm', 'fluegel', 'stelzen', 'hoch1', 'looping', 'hoch2', 'rampenbock', 'landebock']
IDEEN = [('Eine Kuh schläft mitten auf der Fahrbahn und steht nicht auf', 'Eine Rampe lässt das Auto über sie fliegen', 'tier'), ('Das Auto fliegt durch die Wäscheleine, eine riesige Unterhose verdeckt die Scheibe', 'Die Unterhose wird hinten angebunden und bremst als Fallschirm', 'technik'), ('Das Auto fährt durch den Hühnerstall und 12 Hühner sitzen drin', 'Die Bretter werden zu einem Regal mit 12 Nestern auf dem Heck', 'huehner'), ('Das Auto steht im Tal und oben klingelt der Wecker vom Nachbarn', 'Ein Windrad hebt das Auto hoch, eine Straße auf Stelzen mit Looping führt zurück', 'nachbar'),
         ('Der Hund drückt aus Versehen auf die Hupe und alle Schafe rennen los', 'Die Schafe ziehen das Auto', 'hund'), ('Das Auto rollt in den Dorfteich', 'Fässer machen es zum Boot', 'wasser'), ('Ein Heuballen rollt hinterher und wird immer größer', 'Er wird zum weichen Puffer am Ende der Strecke', 'pflanze'), ('Die Straße kreuzt ein Fußballspiel', 'Eine Unterführung mit Tor als Eingang', 'menschen'), ('Der Postbote liefert ein Paket mitten auf die Fahrbahn', 'Im Paket ist ein Ersatzreifen', 'post'), ('Eine Ente mit Küken überquert die Straße', 'Eine kleine Brücke nur für Enten', 'ente')]
json.dump(dict(format='bau', titel='Dein Hund klaut aus Versehen das Auto von deinem Nachbarn', einstieg='Dein Hund klaut', idee='Das Auto rollt den Berg hinunter, und du baust ihm die Straße direkt vor die Räder. Jede Panne macht die Strecke besser, bis eine Rennstrecke im Kreis entsteht.',
    beschreibung='Er wollte doch nur die Wurst. 🐶🚗 Mit 12 Hühnern im Gepäck. #Hund #Auto #Nachbar #Rennstrecke #Animation', thema='Auto von deinem Nachbarn', wunsch='Rennstrecke', umgebung='dorf', seed=7, freiflaeche=52, hang=HANG, hauptobjekt=VERW,
    umgebungsplan=dict(warum='Der Nachbar wohnt in einer normalen Siedlung am Rand eines Dorfes. Die Straße liegt oben am Hang, darunter beginnt die Kuhweide, unten im Tal liegt der Bauernhof: Das Auto rollt also ganz logisch von der Einfahrt über die Weide bis auf den Hof und muss wieder hinauf.',
        orte={'Wohnsiedlung oben': ['Haus des Nachbarn mit Einfahrt, Fensterläden, Briefkasten und Mülltonnen', 'Straße mit Gehweg und Laternen', '14 Einfamilienhäuser mit Garagen und Vorgärten', 'geparkte Autos', 'Hecken und Zäune'], 'Kuhweide am Hang': ['Holzzaun oben und unten', 'schlafende Kuh und Wassertrog', 'Wäscheleine vom Hof', 'Obstbäume und Büsche'], 'Bauernhof im Tal': ['große Holzscheune', 'Bauernhaus und zwei Silos', 'Hühnerstall und Hühner auf dem Hof', 'Traktor und Strohballen', 'Weizenfeld, Acker und Feldwege']},
        szenen={'1': 'Wohnsiedlung oben', '2': 'Wohnsiedlung oben + Kuhweide am Hang', '3': 'Kuhweide am Hang', '4': 'Kuhweide am Hang', '5': 'Kuhweide am Hang', '6': 'Kuhweide am Hang', '7': 'Bauernhof im Tal', '8': 'Bauernhof im Tal', '9': 'Bauernhof im Tal + Wohnsiedlung oben', '10': 'Bauernhof im Tal', '11': 'Kuhweide am Hang', '12': 'Wohnsiedlung oben + Kuhweide am Hang + Bauernhof im Tal'}),
    streu_aus=[[-62, -36, -115, 135], [-100, -60, -70, 90], [-50, 62, -32, 34], [15, 132, 28, 102], [15, 112, -87, -14], [60, 140, -30, 34]],
    problemideen=[dict(problem=p, loesung=l, art=k, gewaehlt=i < 4) for i, (p, l, k) in enumerate(IDEEN)], fakten=['Bremsfallschirme gibt es wirklich, zum Beispiel bei Rennwagen: belegt', 'Strecke, Maße und Ablauf sind erfunden'],
    strecken=dict(hin=dict(punkte=rl(P1), oben=rl(O1)), zurueck=dict(punkte=rl(P2), oben=rl(O2))), personen=[dict(id='du', art='mann', palette=1), dict(id='nachbar', art='mann', palette=3)],
    gruppen=dict(auto=dict(pos=[0, 0, 0]), hebelg={'in': 'auto', 'pos': [-1.66, -.75, 1.25]}, kuhg=dict(pos=[2.6, -10, hz(2.6) + .15]), zzzg=dict(pos=[0, 0, 0]), rotor=dict(pos=[30, YA + 2.6, HUB]), weckerg=dict(pos=[-26.9, 7.0, 15.1]), zaung=dict(pos=[-11, -15.4, hz(-11) - .1], )), teile=T, szenen=SZ), open(pathlib.Path(__file__).parent / 'projekt.json', 'w'), ensure_ascii=False)
print(len(T), 'Teile', sum(len(s['einstellungen']) for s in SZ), 'Einstellungen', len(ST), 'Stelzen', round(float(S1[-1] + S2[-1])), 'm')
