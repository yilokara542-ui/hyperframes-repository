"""Bauplan zu Video 006 „Garten unter deinem Garten" (erzeugt projekt.json). Aufruf im Systemordner: python projekte/006.../bauplan.py"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import numpy as np
from bcc.blender.teile import glaetten
G, M = 1.7, 1.45
T, SZ = [], []
def teil(id, form, pos=(0, 0, 0), gruppe='welt', **k): T.append(dict(id=id, form=form, pos=[round(float(x), 3) for x in pos], gruppe=gruppe, **k))
def szene(rolle, *E): SZ.append(dict(nr=len(SZ) + 1, rolle=rolle, einstellungen=list(E)))
def shot(text, bild, kamera, *A): return dict(text=text, bild=bild, kamera=kamera, aktionen=list(A))
def a(aktion, wort=None, **k): return dict(aktion=aktion, **({'wort': wort} if wort else {}), **k)
def cam(ziel, w, h, d, ziel2=None, w2=None, h2=None, d2=None, **k):
    r = dict(ziel=list(ziel), winkel=w, hoehe=h, abstand=d, **k)
    for n, v in (('ziel_ende', ziel2 and list(ziel2)), ('winkel_ende', w2), ('hoehe_ende', h2), ('abstand_ende', d2)):
        if v is not None: r[n] = v
    return r
rl = lambda A: [[round(float(x), 3) for x in p] for p in A]

B, D = -10., -2.2                                   # Höhlenboden, Decke
SX, SY = -8.6, -5.9; TX, TY = -4.9, -2.6; BX, BY = 6.9, -1.6; AX, AY = 0., 2.2      # Schacht, Teich, Beet/Kuppel, Apfelbaum
HOHL = [dict(id='schacht', art='schacht', x=SX, y=SY, r=1.35, tief=10.), dict(id='gang', art='gang', a=[-1.5, -6.1, -8.6], b=[-7.8, -6.0, -8.7], r=1.45),
        dict(id='hoehle', art='raum', x0=-11., x1=11., y1=7.2, z0=B, z1=D), dict(id='teichloch', art='mulde', x=TX, y=TY, z=B, r=2.8, tief=1.3),
        dict(id='beetloch', art='loch', x=BX, y=BY, r=2.65, z0=-4., z1=0), dict(id='baumloch', art='loch', x=AX, y=AY, r=3.2, z0=-4., z1=0)]
# ---------------------------------------------------------------- dein Garten (war schon da)
be = dict(von_anfang=True, bestand=True)
teil('wohnhaus', 'haus', (-13, 19, 0), b=11, t=8, h=5.2, material='weiss', dach_material='ziegel', **be); teil('zaun', 'zaun', (0, 11.5, 0), b=44, h=1.7, **be)
teil('gartenhaus', 'haus', (0, 0, 0), 'hausg', b=3.5, t=2.9, h=2.35, material='orange', dach_material='rot', **be)
teil('beet', 'moehrenbeet', (0, 0, 0), 'beetg', b=4.2, t=3.4, lang=3.3, lang2=4.7, **be); teil('zwerg', 'zwerg', (-1.45, -1.05, .34), 'beetg', h=1.75, **be); teil('sprenger', 'rasensprenger', (-4.6, .6, 0), **be)
for i, (x, y, h, f, m) in enumerate([(-18, 8, 7, 'bluetenbaum', 'rosa'), (14.5, 9.5, 7.5, 'baum', None), (19, 13, 7, 'bluetenbaum', 'orange'), (6, 17, 8, 'baum', None), (-3, 21, 9, 'baum', None), (-24, 14, 8, 'baum', None), (25, 7, 6.5, 'bluetenbaum', 'gelb')]): teil(f'baum{i}', f, (x, y, 0), h=h, seed=i + 1, von_anfang=True, **({'material': m} if m else {}))
for i, (x, y, r) in enumerate([(12.6, 6.6, 1.1), (-11.5, 9.6, 1.2), (4.8, 9.8, 1.), (-6.5, 10, 1.1), (16, 4, 1.), (-16.5, 3.5, 1.1), (9.6, 10, .9)]): teil(f'busch{i}', 'busch', (x, y, -.1), r=r, seed=i, von_anfang=True)
rng = np.random.default_rng(6); O = []
while len(O) < 150:
    x, y = rng.uniform(-24, 24), rng.uniform(-5.2, 10.8)
    if abs(x - SX) > 2.1 and math.hypot(x - BX, y - BY) > 3.7 and math.hypot(x - AX, y - AY) > 3.9 and not (-8 < x < 3 and y < -1) and math.hypot(x + 4.6, y - .6) > 1.2: O.append([round(float(x), 2), round(float(y), 2)])
teil('blumen_oben', 'blumenwiese', orte=O, von_anfang=True)
for i, (x, z_, art, g, w) in enumerate([(3.4, -14.6, 'schaedel', 1.15, -4), (-7.2, -13.6, 'knochen', .7, 24), (-3.4, -16.9, 'ammonit', 1.5, 0), (-8.8, -18.4, 'kiste', 1.3, -8), (6.8, -19.2, 'ammonit', 1.0, 40), (1.6, -20.4, 'knochen', .9, -30), (-14.5, -15., 'ammonit', 1.6, 0), (15.5, -12.5, 'knochen', .9, 60), (-13, -6.5, 'knochen', .6, -20), (13.8, -5.6, 'ammonit', .9, 0)]): teil(f'fund{i}', 'fossil', (x, -6.52, z_), art=art, g=g, dreh=[0, w, 0], **be)
# ---------------------------------------------------------------- Wunschmodell und Plan
teil('modell', 'inselchen', (0, 0, 0), 'modellg', r=1.05)
rund = lambda x0, x1, z0, z1, e: [[x0, z0 + e], [x0, z1 - e], [x0 + e, z1], [x1 - e, z1], [x1, z1 - e], [x1, z0 + e], [x1 - e, z0], [x0 + e, z0], [x0, z0 + e]]
blume_ = lambda x, h: [[[x, B + .5], [x, B + h]]] + [[[x + .55 * math.cos(w), B + h + .55 + .55 * math.sin(w)] for w in np.linspace(0, 2 * math.pi, 13)]]
teil('plan', 'gartenplan', (0, -6.75, 0), linien=[rund(-9.6, 9.6, B + .2, D - .3, 1.3), *blume_(-6.4, 1.5), *blume_(6.4, 1.8), [[-.3, B + .4], [-.3, B + 2.4]], [[-.3 + 1.7 * math.cos(w), B + 4.0 + 1.6 * math.sin(w)] for w in np.linspace(-math.pi / 2, 1.5 * math.pi, 21)]], r=.10)
teil('schaufelerde', 'busch', (-6.0, -4.9, -.35), r=.01)
T.pop()
# ---------------------------------------------------------------- Höhle
teil('leiter', 'leiter', (SX, SY + 1.0, B), h=11.0, b=1.0)
teil('rahmen1', 'rahmen', (0, 6.3, B), b=20.6, h=7.75, dicke=.5); teil('rahmen2', 'rahmen', (0, -6.0, B), b=21.2, h=7.75, dicke=.55); teil('traeger', 'kiste', (-8.4, .2, D - .42), b=.4, t=12.4, h=.4, material='holz_hell', reihe=dict(n=2, schritt=[11.9, 0, 0]))
teil('rasen', 'rollrasen', (0, 0, B), x0=-10.6, x1=10.6, y0=-6.5, y1=6.9, bahnen=10, frei=[[TX, TY, 2.75]])
U = []
while len(U) < 120:
    x, y = rng.uniform(-10, 10), rng.uniform(-5.6, 6.2)
    if math.hypot(x - TX, y - TY) > 3.5 and math.hypot(x - BX, y - BY) > 3.3 and math.hypot(x - AX, y - AY) > 1.9 and not (abs(x - SX) < 1 and y < -3.5) and not (1.2 < x < 5 and y < -3) and not (x > 7 and y < -3) and not (abs(x) < 2.6 and y < 1.5): U.append([round(float(x), 2), round(float(y), 2)])
teil('blumen1', 'blumenwiese', (0, 0, B + .05), orte=U[:40], seed=2); teil('blumen2', 'blumenwiese', (0, 0, B + .05), orte=U[40:80], seed=5); teil('blumen3', 'blumenwiese', (0, 0, B + .05), orte=U[80:], seed=7)
for i, (x, y, m, h) in enumerate([(-8.8, 3.6, 'rosa', 2.3), (-6.7, 4.7, 'gelb', 2.0), (3.6, 5.2, 'rot', 2.2), (9.2, 3.6, 'gelb', 2.3), (-4.4, 5.3, 'orange', 1.9), (7.0, 5.2, 'rosa', 2.1)]): teil(f'grossblume{i}', 'blume', (x, y, B + .05), h=h, r=.75, material=m, seed=i)
teil('knochen', 'knochenhecke', (5.3, 3.6, B), l=2.8, r=.5)
teil('pfuetze', 'wasser_rund', (0, 0, 0), 'pfuetzeg', r=2.7)
RI = [[4.1, -1.9, D - .75], [1.5, -1.9, D - 1.0], [-1.5, -1.9, D - 1.25], [-4.3, -1.9, D - 1.5]]
teil('rinne', 'rinne', punkte=RI, r=.36, decke=D + .2); teil('rinnwasser', 'wasserband', punkte=[[x, y, z + .13] for x, y, z in RI], b=.52, dick=.02)
teil('wasserfall', 'wasserband', punkte=[[-4.25, -1.9, D - 1.38], [-4.75, -1.95, D - 1.55], [-5.05, -2.0, D - 2.6], [-5.2, -2.05, -8], [-5.25, -2.1, B - .35]], b=.75, dick=.14)
teil('ufer', 'steinring', (TX, TY, B), r=2.85, n=24); teil('teich', 'wasser_rund', (TX, TY, B - .28), r=2.75)
teil('kuppel', 'kuppel', (BX, BY, 0), r=2.95, felder=12, ringe=4, material='weiss', rahmen=.07); teil('strahl', 'lichtkegel', a=[BX - .9, BY - .7, 0], b=[BX + 2.0, BY + 1.7, B + .1], r1=2.0, r2=2.7)
# ---------------------------------------------------------------- Baum, Baumhaus, Rutsche
HUB = 5.6
teil('apfelbaum', 'apfelbaum', (0, 0, 0), 'baumg', h=14.2, r=4.6)
teil('deck', 'baumhausdeck', (AX, AY, HUB - .1), b=5.2, t=4.6, luecke=[.1, 1.9]); teil('lichter', 'lichterkette', (AX, AY, HUB), a=[-2.6, -2.3, 2.9], b=[2.6, -2.3, 2.9], durchhang=.5, lampen=9)
teil('mast', 'zylinder', (AX - 2.6, AY - 2.3, HUB), r=.06, h=3.0, material='gelb', reihe=dict(n=2, schritt=[5.2, 0, 0]))
z = lambda w, r, h: [AX + r * math.cos(math.radians(w)), AY + r * math.sin(math.radians(w)), h]
R1 = [[1.0, .2, HUB + .1], [1.0, -1.6, HUB - .35], [-.2, -3.5, HUB - 1.3], [-2.6, -3.3, HUB - 2.3], [-3.7, -.6, HUB - 3.2], [-2.9, 2.6, 1.55], [-.6, 4.6, .75], z(35, 2.3, -.05)]
R2 = [z(35, 2.3, -.05), z(-15, 2.0, -.95), z(-80, 2.0, -1.95), z(-145, 2.05, -2.95), z(-210, 2.05, -3.95), z(-275, 2.05, -4.95), z(-335, 2.1, -5.95), z(-395, 2.2, -6.9), z(-440, 2.6, -7.8), [-1.9, -1.2, -8.7], [-3.4, -2.2, -9.45]]
P = glaetten(R1 + R2[1:], 14); k = int(np.argmin(np.linalg.norm(P - np.array(R2[0]), axis=1)))
teil('rutsche1', 'rutsche', punkte=rl(P[:k + 1:6]), r=.72, material='gelb'); teil('rutsche2', 'rutsche', punkte=rl(P[k::6]), r=.72, material='gelb')
TT = np.gradient(P, axis=0); TT /= np.linalg.norm(TT, axis=1)[:, None]; SS = np.cross(TT, [0, 0, 1.]); SS /= np.linalg.norm(SS, axis=1)[:, None]; OO = np.cross(SS, TT)
FL = [P[-1] + np.array([-.42 * i, -.1 * i, .10 * i - .055 * i * i]) for i in range(1, 6)]; SP = np.vstack([P + OO * .10, FL]); SO = np.vstack([OO, [[.2, 0, 1]] * 5])
# ---------------------------------------------------------------- Maulwurf
teil('maulwurf', 'maulwurf', (0, 0, 0), 'mole', h=2.15); teil('helm', 'helm', (0, -.08, 1.93), 'mole', r=.56); teil('brille', 'sonnenbrille', (0, -.80, 1.74), 'mole', g=1.05)
teil('liege', 'liegestuhl', (9.0, -5.0, B + .05), material='rot', dreh=[0, 0, 20], skala=1.5); teil('schirm', 'sonnenschirm', (10.0, -4.2, B), r=1.5, h=3.2, material='rosa')
dreck = lambda wort, p, **k: a('spritzer', wort, pos=[round(float(x), 2) for x in p], material='matsch', **{**dict(menge=60, staerke=5.5, breite=1.6, gross=.24, leben=1.0), **k})
hund = lambda pose, wort=None, **k: a('hund', wort, pose=pose, gross=G, **k)
du = lambda pose, wort=None, **k: a('person', wort, id='du', pose=pose, gross=M, **k)
mole = lambda wort=None, d=.01, v=0., **k: a('bewegen', wort, ids=['mole'], dauer=d, versatz=v, **k)
MX = lambda x, z=-10., y=-5.9: [round(x + 2.0, 2), round(y + 6.1, 2), round(z + 9.95, 2)]            # Gruppe steht bei (-2, -6.1, -9.95)

szene('Wunsch',
  shot('Dein Hund will einen Garten', 'Der Hund sitzt auf dem Rasen, über ihm schwebt ein kleiner Garten', cam((-2.3, -4.4, 1.7), -14, 7, 9.5, w2=2, d2=8.2),
    a('bewegen', ids=['baumg'], skala=.17, dauer=.01, versatz=-1), a('bewegen', ids=['pfuetzeg'], skala=[.15, .15, 1.], dauer=.01, versatz=-1),
    hund('sitzen', pos=[-3.0, -4.6, 0], blick=8), a('bauen', ids=['modell'], art='poppen', dauer=.45, versatz=.10), a('wackeln', ids=['modellg'], grad=9, tempo=1.1, dauer=3, achse='z', versatz=.2)),
  shot('unter deinem Garten.', 'Die Kamera fährt am Schnitt durch die Erde nach unten, ein leuchtender Plan zeigt den zweiten Garten', cam((-1.5, -5, 0), 10, 5, 19, ziel2=(0, -6, -4.6), w2=0, h2=1, d2=31),
    a('weg', ids=['modell'], art='schrumpfen', dauer=.3), a('bauen', ids=['plan'], art='poppen', dauer=.75, versatz=-.02)))
szene('Bau',
  shot('Also gräbst du einen tiefen Schacht in den Rasen', 'Im Schnitt sieht man den Schacht Meter für Meter tiefer werden', cam((-7.0, -6, -1.6), -10, 9, 17, ziel2=(-7.2, -6, -5.6), w2=2, h2=4, d2=19),
    a('weg', ids=['plan'], art='sofort'), a('erde', id='schacht', wert=1., dauer=1.9, kurve='linear', versatz=.05), du('gehen', weg=[[SX, SY + .1, 0.], [SX, SY + .1, B]], dauer=1.9, versatz=.05, danach='stehen', blick=0), hund('stehen', pos=[-6.2, -5.4, 0], blick=-60), *[dreck(None, (SX, SY, -.2 - 1.2 * i), versatz=.1 + .3 * i, menge=55, staerke=6.5) for i in range(6)]),
  shot('und stellst eine Leiter hinein.', 'Die gelbe Leiter rutscht in den Schacht', cam((-8.2, -5.8, -1.2), 26, 34, 14, ziel2=(-8.4, -5.9, -2.6), w2=38, d2=13), a('bauen', 'stellst', ids=['leiter'], art='schieben', aus=[0, 0, 9], dauer=.85, versatz=-.15), hund('sitzen', pos=[-6.4, -4.9, 0], blick=-60)))
szene('Problem',
  shot('Doch unten bricht ein Maulwurf durch die Wand', 'Neben dem Schacht bricht ein Maulwurf durch die Erde', cam((-5.6, -6, -8.2), 12, 3, 12.5, ziel2=(-6.6, -6, -8.4), w2=-4, d2=10.5, ruetteln=.8), du('stehen', pos=[SX, SY + .1, B], blick=70),
    a('bauen', ids=['maulwurf'], art='sofort', versatz=.05), mole(None, .01, -.05, pos=MX(-3.4)), a('erde', id='gang', wert=.42, dauer=.3, versatz=.0), a('erde', 'bricht', id='gang', wert=1., dauer=.85, versatz=0), mole('bricht', .85, .0, pos=MX(-6.0)), a('wackeln', 'bricht', ids=['mole'], grad=9, tempo=4, dauer=1.4, achse='y'),
    dreck(None, (-2.6, -6.3, -8.6), versatz=.1), dreck('Maulwurf', (-5.0, -6.3, -8.4), menge=90), dreck('Wand', (-7.0, -6.3, -8.4), menge=110, staerke=6.5)),
  shot('und schaufelt alles wieder zu.', 'Der Schacht füllt sich wieder, der Bauherr wird auf den Rasen geschleudert', cam((-6.6, -6, -4.4), -16, 6, 20, ziel2=(-6.2, -5.6, -2.2), w2=-4, d2=19),
    a('erde', id='schacht', wert=.13, dauer=1.0, kurve='linear', versatz=.02), a('wackeln', ids=['mole'], grad=14, tempo=5, dauer=1.3, achse='x'), du('gehen', weg=[[SX, SY + .1, -8.6], [SX, SY + .1, 1.6]], dauer=.72, versatz=.05, blick=0), du('gehen', weg=[[SX, SY + .1, 1.6], [-5.2, -4.6, .0]], bogen=1.5, dauer=.55, versatz=.77, danach='stehen', blick=60), hund('sitzen', pos=[-3.4, -4.9, 0], blick=-60),
    a('bewegen', ids=['leiter'], pos=[-1.9, 1.9, 9.8], dreh=[0, 0, 0], dauer=.8, versatz=.05), a('bewegen', ids=['leiter'], pos=[-3.4, 1.6, 10.2], dreh=[0, -80, 0], dauer=.5, versatz=.85, kurve='ein'), *[dreck(None, (SX, SY, -7 + 2.2 * i), versatz=.05 + .22 * i, menge=110, staerke=8) for i in range(4)]))
szene('Lösung',
  shot('Also bekommt er einen Helm', 'Nah: Der gelbe Bauhelm landet auf dem Kopf des Maulwurfs', cam((-5.9, -6.4, -8.5), -14, 4, 7.6, w2=8, d2=6.2), a('bauen', 'Helm', ids=['helm'], art='fallen', aus=[0, 0, 1.6], dauer=.45, versatz=-.32), a('wackeln', 'Helm', ids=['mole'], grad=6, tempo=3, dauer=.8, achse='y', versatz=.02)),
  shot('und gräbt für dich weiter,', 'Der Maulwurf mit Helm schaufelt sich durch die Erde, die Höhle wächst hinter ihm', cam((-5.2, -6, -7.8), 16, 5, 15, ziel2=(-2.6, -6, -7.0), w2=6, d2=18, ruetteln=.4),
    a('erde', id='hoehle', wert=.44, dauer=1.05, kurve='linear', versatz=0.), a('erde', id='schacht', wert=1., dauer=.8), mole(None, 1.05, 0., pos=MX(-2.4), dreh=[0, 0, 70]), a('wackeln', ids=['mole'], grad=8, tempo=5, dauer=3.6, achse='y'), *[dreck(None, (-5.4 + 1.7 * i, -5.6, -7.6), versatz=.02 + .24 * i, menge=100, staerke=7) for i in range(4)]),
  shot('bis die Höhle 20 Meter breit ist.', 'Im Schnitt: Die Höhle wird immer breiter, oben steht noch der ganze Garten', cam((-1.4, -4, -5.4), -9, 6, 27, ziel2=(0, -4, -5.6), w2=5, d2=31), a('erde', id='hoehle', wert=1., dauer=1.75, kurve='linear', versatz=-.02), mole(None, 1.75, -.02, pos=MX(9.2), dreh=[0, 0, 70]),
    a('bewegen', ids=['leiter'], pos=[0, 0, 0], dreh=[0, 0, 0], dauer=.6, versatz=.2), hund('gehen', weg=[[-3.4, -4.9, 0], [-6.4, -5.2, 0]], dauer=1.2, danach='sitzen', blick_danach=0), du('stehen', pos=[-5.2, -4.6, 0], blick=0), *[dreck(None, (.4 + 1.9 * i, -5.4, -7.2), versatz=.05 + .33 * i, menge=120, staerke=8) for i in range(5)]))
szene('Ausbau',
  shot('Du stützt die Decke mit Balken,', 'Dicke Balken stemmen sich unter die Decke', cam((-1, -2, -6.0), 24, 6, 20, w2=12, d2=18.5), a('licht', stimmung='garten_schatten', dauer=.01), mole(None, .01, 0, pos=MX(8.9, y=1.0), dreh=[0, 0, 20]), a('bauen', ids=['rahmen1'], art='schieben', aus=[0, 0, -7], dauer=.85, versatz=-.1), a('bauen', 'Decke', ids=['rahmen2', 'traeger'], art='schieben', aus=[0, 0, -7], dauer=.95, versatz=-.1), du('stehen', pos=[-3.6, -1.2, B], blick=150), hund('weg')),
  shot('legst Rasen aus', 'Rasenbahnen legen sich nacheinander auf den Höhlenboden', cam((1, -1, -9.0), -30, 24, 21, w2=-20, d2=20), a('bauen', ids=['rasen'], art='schieben', aus=[0, 0, 3.2], dauer=.85, versatz=-.1), du('stehen', pos=[-8.4, 1.4, B], blick=110)),
  shot('und pflanzt Blumen.', 'Blumen und eine Hecke in Knochenform schießen aus dem Rasen', cam((3.2, 1, -8.6), 18, 12, 16, w2=6, d2=14.5), hund('gehen', weg=[[-1.0, -1.0, B + .1], [2.2, -.6, B + .1]], dauer=1.1, danach='sitzen', blick_danach=20), a('bauen', ids=['blumen1', 'blumen2', 'blumen3'], art='wachsen', dauer=.6, versatz=-.1), a('bauen', 'pflanzt', ids=[f'grossblume{i}' for i in range(6)] + ['knochen'], art='wachsen', dauer=.8, versatz=-.05), du('weg')))
szene('Problem',
  shot('Dann geht oben der Rasensprenger an,', 'Oben dreht der Rasensprenger auf, der Gartenzwerg schaut zu', cam((-3.6, -.4, 1.5), 30, 11, 11.5, w2=16, d2=10.5), a('licht', stimmung='garten', dauer=.01), du('stehen', pos=[-6.9, 1.8, 0], blick=60), hund('sitzen', pos=[-2.2, -.9, 0], blick=-60), *[a('strahl', 'oben', pos=[-4.6, .6, .85], richtung=[4.6 * math.cos(w), 4.6 * math.sin(w), 5.4], r=.12, menge=60, gross=.16, dauer=5.5, leben=1.12, laut=.05, versatz=-.55) for w in np.radians([20, 80, 140, 200, 260, 320])]),
  shot('und unten regnet es durch die Decke.', 'Unten tropft es überall durch die Decke, der Hund steht im Regen, eine Pfütze wächst', cam((-2.2, -1.5, -7.2), -16, 6, 14, w2=-4, d2=12.5), a('licht', stimmung='garten_schatten', dauer=.01), hund('frieren', pos=[-1.2, -2.0, B + .1], blick=-10), a('tropfen', pos=[-1.5, -.5], b=15, t=10, z0=B, z1=D, menge=560, gross=.075, dauer=2.5, versatz=-.9), a('bauen', ids=['pfuetze'], art='sofort', versatz=-.2), a('bewegen', ids=['pfuetzeg'], skala=[1., 1., 1.], dauer=2.2, versatz=-.2), a('spritzer', 'regnet', pos=[TX, TY, B], menge=60, staerke=2.5, breite=4, gross=.10)))
szene('Lösung',
  shot('Deshalb fängst du das Wasser in einer Rinne auf', 'Unter der Decke wird Stück für Stück eine Kupferrinne eingehängt', cam((-.4, -1.9, -4.9), -24, -5, 11.5, ziel2=(-1.4, -1.9, -5.0), w2=-12, d2=11), a('bauen', ids=['rinne'], art='schieben', aus=[0, -2.5, -1.5], dauer=1.25, versatz=.0), a('bauen', 'Rinne', ids=['rinnwasser'], art='wachsen', dauer=.4), a('tropfen', pos=[-.3, -1.9], b=8, t=.5, z0=-3.3, z1=D, menge=120, gross=.08, dauer=2.4, versatz=.6), du('stehen', pos=[1.4, 1.0, B + .1], blick=-30), hund('sitzen', pos=[-1.2, -2.0, B + .1], blick=-60)),
  shot('und machst daraus einen Wasserfall mit Teich.', 'Der Teich senkt sich ab, Steine legen sich an den Rand, der Wasserfall rauscht hinein', cam((-4.4, -2.4, -6.9), -20, 11, 13.8, w2=-6, d2=12.6),
    a('weg', ids=['pfuetze'], art='sofort'), a('erde', id='teichloch', wert=1., dauer=.55), a('bauen', 'daraus', ids=['ufer'], art='fallen', aus=[0, 0, 3], dauer=.6, versatz=-.2), a('bauen', 'daraus', ids=['teich'], art='poppen', dauer=.5), a('bauen', 'Wasserfall', ids=['wasserfall'], art='wachsen', dauer=.35, versatz=-.15), a('strahl', 'Wasserfall', pos=[-5.2, -2.1, -9.9], richtung=[-.2, -.4, 2.6], r=.9, menge=70, gross=.16, dauer=3.0, leben=.5, laut=.05), hund('sitzen', pos=[-.9, -3.4, B + .1], blick=-70), du('weg')))
szene('Problem',
  shot('Jetzt entdeckt dein Hund die Möhren an der Decke.', 'Der Hund schaut hoch zu riesigen Möhren, die durch die Decke ragen', cam((5.2, -2.0, -6.6), -26, -4, 12.8, ziel2=(6.0, -1.9, -6.0), w2=-14, d2=11.2), hund('gehen', weg=[[1.6, -2.6, B + .1], [5.0, -2.8, B + .1]], dauer=1.1, danach='sitzen', blick_danach=60), a('wackeln', 'Möhren', ids=['beetg'], grad=.8, tempo=3, dauer=.8)),
  shot('Er zieht an der größten,', 'Der Hund springt hoch, hängt an der größten Möhre und zieht', cam((6.9, -2.4, -6.0), 20, 4, 9.5, w2=8, d2=8.6), hund('springen', weg=[[5.6, -3.0, B + .1], [BX - .16, -2.5, -5.95]], bogen=.5, dauer=.34, danach='springen', blick=90, neigung=-50), a('wackeln', 'zieht', ids=['beetg'], grad=2.2, tempo=5, dauer=1.2, versatz=.1), dreck('größten', (BX, -2.4, D - .1), menge=50, staerke=1., richtung=[0, 0, -2]), dreck('zieht', (BX, -2.4, D - .1), menge=30, staerke=1., versatz=.15)),
  shot('und das ganze Gemüsebeet kracht', 'Von oben: Das ganze Beet sackt samt Zwerg durch den Rasen', cam((6.4, -1.6, .2), -28, 33, 15, w2=-16, d2=13, ruetteln=.8), a('licht', stimmung='garten', dauer=.01), du('stehen', pos=[2.9, -3.6, 0], blick=70), hund('weg'), a('erde', 'Gemüsebeet', id='beetloch', wert=1., dauer=.35, versatz=.1), a('bewegen', 'Gemüsebeet', ids=['beetg'], pos=[0, 0, -1.2], dreh=[4, 0, 0], dauer=.4, versatz=.05), a('bewegen', 'kracht', ids=['beetg'], pos=[0, 0, -10.25], dreh=[0, 0, 0], dauer=.75, versatz=.0, kurve='ein'), dreck('Gemüsebeet', (BX, BY, 0), menge=130, staerke=6, breite=5, versatz=.1), dreck('kracht', (BX, BY, 0), menge=150, staerke=5, breite=5)),
  shot('samt Gartenzwerg nach unten.', 'Unten landet das Beet im Garten, der Zwerg steht noch drauf, der Hund kaut an der Möhre', cam((5.6, -2, -7.2), -22, 8, 13.5, w2=-10, d2=11.5, ruetteln=1.), a('licht', stimmung='garten_schatten', dauer=.01), hund('sitzen', pos=[2.9, -3.9, B + .1], blick=35), a('bauen', ids=['beute'], art='sofort'), dreck('samt', (BX, BY, B + .4), menge=170, staerke=7, breite=5, versatz=.0), a('wackeln', 'Gartenzwerg', ids=['beetg'], grad=2.5, tempo=3.5, dauer=.9)))
teil('beute', 'zylinder', (2.62, -4.72, B + 1.62), r=.24, r2=.03, h=1.1, material='orange', dreh=[0, 75, 0])
szene('Lösung',
  shot('Über das Loch baust du eine Kuppel aus Glas,', 'Glasscheiben setzen sich über dem Loch zu einer Kuppel zusammen', cam((6.9, -1.6, 1.0), 26, 22, 16, w2=8, d2=13.5), a('licht', stimmung='garten', dauer=.01), hund('weg'), du('stehen', pos=[2.9, -3.6, 0], blick=60), a('bauen', 'Loch', ids=['kuppel'], art='fallen', aus=[0, 0, 5], dauer=1.45, versatz=-.2)),
  shot('und zum ersten Mal scheint unten die Sonne.', 'Ein breiter Sonnenstrahl fällt durch die Kuppel, die ganze Höhle wird hell', cam((3.6, -1.5, -5.6), -26, 4, 19, w2=-12, d2=17.5), a('licht', stimmung='garten_schatten', dauer=.01), a('licht', 'scheint', stimmung='garten', dauer=.45, versatz=-.35), a('bauen', 'scheint', ids=['strahl'], art='wachsen', dauer=.4, versatz=-.35), hund('gehen', weg=[[-1.6, -3.6, B + .1], [2.0, -3.6, B + .1]], dauer=1.6, danach='sitzen', blick_danach=0), a('weg', ids=['beute'], art='sofort')))
szene('Ausbau',
  shot('In die Mitte pflanzt du einen kleinen Apfelbaum.', 'Der Bauherr setzt einen kleinen Apfelbaum in die Mitte', cam((.1, 1.2, -8.3), 14, 8, 10.5, w2=-2, d2=8.8), du('gehen', weg=[[4.6, .2, B + .1], [1.9, 1.6, B + .1]], dauer=1.0, danach='stehen', blick_danach=-70), hund('sitzen', pos=[-1.9, .4, B + .1], blick=40), a('bauen', 'pflanzt', ids=['apfelbaum'], art='fallen', aus=[0, 0, 2.6], dauer=.7, versatz=-.1), dreck('pflanzt', (AX, AY, B + .1), menge=40, staerke=3.5, versatz=.35)))
szene('Problem',
  shot('Der bekommt so viel Licht und Wasser,', 'Der kleine Baum wackelt und schießt in die Höhe, der Bauherr weicht zurück', cam((.4, 1.5, -7.0), -18, 4, 13.5, ziel2=(0, 1.5, -5.6), w2=-8, d2=17), a('wackeln', ids=['baumg'], grad=4, tempo=4, dauer=1.6, achse='y'), a('bewegen', 'viel', ids=['baumg'], skala=.42, dauer=1.0, kurve='ruck', versatz=-.2), du('gehen', weg=[[2.0, 1.4, B + .1], [5.0, -.6, B + .1]], dauer=1.0, versatz=.4, danach='stehen', blick_danach=-60), hund('stehen', pos=[-3.0, .8, B + .1], blick=60)),
  shot('dass er durch die Decke wächst', 'Im Schnitt: Die Krone bricht durch die Decke, Erde fliegt', cam((0, 0, -4.2), 12, 5, 27, ziel2=(0, 0, -1.6), w2=2, d2=30, ruetteln=.8), a('erde', 'durch', id='baumloch', wert=1., dauer=.4, versatz=.0), a('bewegen', 'er', ids=['baumg'], skala=.66, dauer=1.0, kurve='linear', versatz=-.1), dreck('durch', (AX, AY - 1, -.2), menge=190, staerke=8, breite=5), dreck('durch', (AX, AY - 1, D), menge=150, staerke=2, breite=5), a('wackeln', 'Decke', ids=['hausg'], grad=5, tempo=5, dauer=.6, achse='y')),
  shot('und dein Gartenhaus in die Luft hebt.', 'Oben steigt das orange Gartenhaus auf der Baumkrone in die Luft, der Bauherr schaut hinterher', cam((0, 1.4, 2.6), -24, 9, 19, ziel2=(0, 1.6, 5.2), w2=-10, d2=22), du('stehen', pos=[-4.9, -3.4, 0], blick=140), hund('sitzen', pos=[4.0, -4.6, 0], blick=-150), a('bewegen', ids=['baumg'], skala=1., dauer=1.45, kurve='linear', versatz=.05), a('bewegen', ids=['hausg'], pos=[0, 0, HUB + .12], dauer=1.45, kurve='linear', versatz=.05), a('wackeln', ids=['hausg'], grad=5, tempo=2.2, dauer=1.9, achse='y'), dreck(None, (AX, AY - 1, .2), menge=120, staerke=6, breite=5)))
szene('Lösung',
  shot('Also wird daraus ein Baumhaus,', 'Deck, Geländer und Lichterkette machen aus dem Gartenhaus ein Baumhaus', cam((0, 1.2, 6.2), 24, 7, 17, w2=10, d2=15), a('bauen', ids=['deck'], art='schieben', aus=[0, -4, 0], dauer=.8, versatz=-.05), a('bauen', 'Baumhaus', ids=['mast', 'lichter'], art='fallen', aus=[0, 0, 3], dauer=.55, versatz=-.1), hund('sitzen', pos=[-1.4, .3, HUB + .1], blick=0), du('stehen', pos=[2.0, .35, HUB + .1], blick=-20)),
  shot('und um den Stamm baust du eine Rutsche', 'Eine gelbe Rutsche windet sich vom Baumhaus zum Loch im Rasen', cam((-.4, -.5, 3.2), -34, 17, 21, w2=-14, d2=19), a('bauen', 'Stamm', ids=['rutsche1'], art='schieben', aus=[0, 0, 4], dauer=1.1, versatz=-.25)),
  shot('bis in den Teich.', 'Unten schraubt sich die Rutsche um den Stamm bis zum Teich', cam((-1.2, 0, -5.6), 14, 3, 17.5, ziel2=(-1.8, 0, -6.2), w2=2, d2=16), a('bauen', ids=['rutsche2'], art='schieben', aus=[0, -2, 3], dauer=.85, versatz=-.15)))
szene('Finale',
  shot('Das Ergebnis: oben dein Garten,', 'Oben: Baumhaus, Kuppel und Rutsche in deinem Garten', cam((1.0, 0, 3.0), 30, 20, 27, w2=14, d2=25), hund('sitzen', pos=[1.0, .5, HUB + .15], blick=0), du('stehen', pos=[3.4, -4.6, 0], blick=0), a('bauen', ids=['liege', 'schirm', 'brille'], art='sofort'), mole(None, .01, 0, pos=MX(8.0, y=-4.6), dreh=[0, 0, -14])),
  shot('unten sein Garten, dazwischen ein Baum.', 'Der ganze Schnitt: zwei Gärten übereinander, verbunden durch den Baum', cam((0, -2, -6.4), 0, 2, 25, ziel2=(0, -2, -1.6), w2=-7, h2=4, d2=39)),
  shot('Dein Hund startet im Baumhaus,', 'Der Hund springt in den Schwimmring aus Holz und rutscht los', cam((.6, -.6, HUB + .3), 24, 14, 10.5, w2=10, d2=9.5), a('fahrt', ids=['rider'], strecke='r', von=0., bis=.001, dauer=.01, versatz=-.05), a('fahrt', 'startet', ids=['rider'], strecke='r', von=0., bis=.10, dauer=1.05, kurve='ein'), hund('sitzen', pos=[0, .25, 0], blick=0, gruppe='rider')),
  shot('saust unter', 'Der Hund rutscht durch das Loch im Rasen', cam((.9, .8, .1), 16, 21, 11.5, ziel2=(.9, .6, -.5), w2=10, d2=9.5), du('stehen', pos=[-4.8, -3.0, 0], blick=60), a('fahrt', ids=['rider'], strecke='r', von=.36, bis=.53, dauer=.56)),
  shot('die Erde', 'Unter der Erde schraubt sich der Hund um den Stamm nach unten', cam((0, 0, .3), -12, -3, 10.5, w2=6, h2=2, d2=9.5, folgt='rider'), a('fahrt', ids=['rider'], strecke='r', von=.645, bis=.84, dauer=.56)),
  shot('und platscht in den Teich.', 'Der Hund schießt aus der Rutsche und landet im Teich, der Maulwurf liegt daneben', cam((-3.4, -2.4, -7.7), -16, 9, 12, w2=-4, d2=10.5), a('fahrt', ids=['rider'], strecke='r', von=.84, bis=1., dauer=.45), a('spritzer', 'platscht', pos=[TX - .3, TY, B], menge=260, staerke=7.5, breite=2., gross=.24, versatz=.24), hund('schwimmen', 'platscht', pos=[TX - .2, TY - .3, B - .95], blick=15, versatz=.2)),
  shot('Fertig ist sein Garten.', 'Der Hund schwimmt im Teich, der Maulwurf sonnt sich, darüber der ganze Baum', cam((-1.2, -3, -7.6), -8, 5, 15, ziel2=(0, -2, -2.2), w2=0, h2=3, d2=38.5)))

VERW = [t['id'] for t in T if not t.get('von_anfang') and t['id'] not in ('modell', 'plan', 'pfuetze', 'maulwurf', 'helm', 'brille', 'liege', 'schirm', 'beute')]
IDEEN = [('Ein Maulwurf bricht durch die Wand und schaufelt den Schacht zu', 'Er bekommt einen Helm und gräbt die Höhle', 'tier'), ('Der Rasensprenger oben lässt es unten regnen', 'Eine Rinne macht daraus einen Wasserfall mit Teich', 'wasser'), ('Der Hund zieht an einer Möhre, das Gemüsebeet kracht samt Zwerg herunter', 'Über das Loch kommt eine Glaskuppel, unten scheint die Sonne', 'hund'), ('Der Apfelbaum wächst durch die Decke und hebt das Gartenhaus hoch', 'Das Gartenhaus wird ein Baumhaus mit Rutsche nach unten', 'pflanze'),
         ('Blumen wachsen zum einzigen Licht quer durch den Schacht', 'Spiegel verteilen das Licht in der Höhle', 'pflanze'), ('Ameisen tragen die Blumen davon', 'Eine Zuckerspur lenkt sie zum Erdetragen um', 'tier'), ('Der Hund vergräbt alle Werkzeuge', 'Er bekommt einen eigenen Sandkasten mit Schatzkarte', 'hund'), ('Der Schlauch oben rutscht in den Schacht und wird zur Dusche', 'Du baust eine Hundedusche daraus', 'wasser'), ('Fledermäuse ziehen in die Höhle ein', 'Sie bekommen ein eigenes Hotel und jagen die Mücken am Teich', 'tier'), ('Der Nachbar findet einen Maulwurfshügel nach dem anderen', 'Die Hügel werden Blumenbeete am Zaun', 'nachbar')]
json.dump(dict(format='bau', titel='Dein Hund will einen Garten unter deinem Garten', idee='Schnitt durch die Erde: Jede Lösung löst das nächste Problem aus, bis zwei Gärten durch einen Baum mit Rutsche verbunden sind.',
    beschreibung='Ein Garten unter dem Garten, gebaut von einem Maulwurf mit Helm. 🐶🌳 #Garten #Hund #Maulwurf #Bauen #Animation', thema='Garten unter deinem Garten', wunsch='Garten unter deinem Garten', umgebung='garten', seed=6, freiflaeche=30, schnitt=dict(y=-6.5), hohlraeume=HOHL, hauptobjekt=VERW,
    problemideen=[dict(problem=p, loesung=l, art=k, gewaehlt=i < 4) for i, (p, l, k) in enumerate(IDEEN)], fakten=['Maulwürfe graben Gänge und mögen lockere Erde: belegt', 'Helm, Tempo und Größen sind erfunden'],
    strecken=dict(r=dict(punkte=rl(SP), oben=rl(SO))), personen=[dict(id='du', art='mann', palette=1)],
    gruppen=dict(modellg=dict(pos=[-1.7, -4.4, 3.5]), beetg=dict(pos=[BX, BY, 0]), hausg=dict(pos=[AX, AY, 0]), baumg=dict(pos=[AX, AY, B]), mole=dict(pos=[-2., -6.1, -9.95]), pfuetzeg=dict(pos=[TX, TY, B + .06]), rider={}), teile=T, szenen=SZ), open(pathlib.Path(__file__).parent / 'projekt.json', 'w'), ensure_ascii=False)
print(len(T), 'Teile', sum(len(s['einstellungen']) for s in SZ), 'Einstellungen', len(P), 'Rutsche', round(float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()), 1), 'm')
