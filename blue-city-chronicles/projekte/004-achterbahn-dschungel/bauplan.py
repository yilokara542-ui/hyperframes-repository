"""Bauplan zu Video 004 „Achterbahn durch den Dschungel" (erzeugt projekt.json). Aufruf: python projekte/004.../bauplan.py im Systemordner."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import numpy as np
from bcc.blender.bahn import gleis
G, M = 1.7, 1.5                       # Größe Hund, Menschen
T, SZ = [], []
def teil(id, form, pos=(0, 0, 0), gruppe='bahn', **k): T.append(dict(id=id, form=form, pos=list(pos), gruppe=gruppe, **k))
def szene(rolle, *E): SZ.append(dict(nr=len(SZ) + 1, rolle=rolle, einstellungen=list(E)))
def shot(text, bild, kamera, *A): return dict(text=text, bild=bild, kamera=kamera, aktionen=list(A))
def a(aktion, wort=None, **k): return dict(aktion=aktion, **({'wort': wort} if wort else {}), **k)
def cam(ziel, w, h, d, ziel2=None, w2=None, h2=None, d2=None, **k):
    r = dict(ziel=list(ziel), winkel=w, hoehe=h, abstand=d, **k)
    for n, v in (('ziel_ende', ziel2 and list(ziel2)), ('winkel_ende', w2), ('hoehe_ende', h2), ('abstand_ende', d2)):
        if v is not None: r[n] = v
    return r
def mit(ort, ziel, **k): return dict(an='wagen', ort=list(ort), ziel=list(ziel), **k)

# ---------------------------------------------------------------- Strecke
VORN = [('start', 13, -16, 2.1), ('v1', 6, -16, 2.1), ('v2', -2, -16, 2.1), ('v3', -9, -15.6, 2.1), ('auf0', -15.5, -12.5, 2.6), ('auf1', -18, -6.5, 5.5), ('auf2', -18.5, 1, 11.5), ('auf3', -18.5, 8.5, 17.5), ('oben0', -17, 14.5, 20.6), ('oben1', -12, 18.5, 21), ('ab0', -6, 19.5, 20), ('ab1', 0, 19.5, 14), ('ab2', 5.5, 19.3, 7), ('ab3', 11, 18.5, 3.6),
        ('k0', 17.5, 15.5, 3.4), ('k1', 21, 9.5, 3.6), ('k2', 18.5, 4.2, 3.6), ('k3', 12.5, 3.2, 3.4)]
R = 5.2; LOOP = [(f'l{i}', 4 - R * math.sin(w), 3.2 + 2.4 * i / 8, 3.4 + R * (1 - math.cos(w))) for i, w in enumerate(np.linspace(0, 2 * math.pi, 9))]
GERADE = [('g0', 8, 3.3, 3.4), ('g1', 4, 3.9, 3.4), ('g2', 0, 4.8, 3.4)]
NACH = [('n0', -3.5, 5.6, 3.4), ('n1', -7.4, 5.0, 3.5), ('n2', -10.4, 2.8, 3.9)]
FLACH = [('f0', -11.2, .8, 3.9), ('f1', -11.3, -4.2, 3.9), ('f2', -11.3, -8.6, 3.9), ('f3', -10.9, -10.8, 3.7)]
SPRUNG = [('s0', -11.2, .7, 5.0), ('s1', -11.3, -1.4, 6.3), ('sm', -11.3, -4.8, 7.4), ('s2', -11.3, -8.4, 6.0), ('s3', -11.0, -10.6, 4.5)]
HEIM = [('h0', -9.2, -12.4, 3.4), ('h1', -5.5, -13., 3.1), ('h2', 0, -12.3, 2.9), ('h3', 6, -11.6, 2.7), ('h4', 13, -11.2, 2.5), ('h5', 18, -12.0, 2.3), ('h6', 19.3, -14.2, 2.2), ('h7', 17, -15.9, 2.1), ('ziel', 13, -16, 2.1)]
def bau(C, kurve):
    ku = [kurve if n[0] in 'k' or n in ('n1', 'n2', 'n0') else (5. if n in ('h5', 'h6', 'h7', 'h0', 'h1', 's3') else 0.) for n, *_ in C]; lo = [(9. if n in ('l2', 'l3', 'l4', 'l5', 'l6') else 4. if n in ('l1', 'l7') else 0.) for n, *_ in C]
    P, O = gleis([c[1:] for c in C], kurve=ku, looping=lo); ix = {n: int(np.argmin(np.linalg.norm(P - np.array(q), axis=1) + (0 if n not in ('ziel',) else -np.arange(len(P)) * 1e-3))) for n, *q in C}; ix['start'], ix['ziel'] = 0, len(P) - 1; return P, O, ix
P1, O1, I1 = bau(VORN + GERADE + NACH + FLACH + HEIM, 0.)
P2, O2, I2 = bau(VORN + LOOP + NACH + SPRUNG + HEIM, 7.5)
rl = lambda A: [[round(float(x), 3) for x in p] for p in A]
def stueck(id, V, i, j, **k):
    P, O, I = V; X = slice(I[i], I[j] + 1); teil(id, k.pop('form', 'schiene'), punkte=rl(P[X]), oben=rl(O[X]), **k)
V1, V2 = (P1, O1, I1), (P2, O2, I2)
f1 = lambda n: I1[n] / (len(P1) - 1); f2 = lambda n: I2[n] / (len(P2) - 1)
def spitzen(V, i, j, jede=11, unter=.62):
    P, O, I = V; S, W = [], []
    for k in range(I[i] + 3, I[j], jede):
        t = P[min(k + 1, len(P) - 1)] - P[k - 1]; S.append([round(float(P[k][0]), 2), round(float(P[k][1]), 2), round(float(P[k][2]) - unter, 2)]); W.append(round(math.atan2(t[1], t[0]) + math.pi / 2, 3))
    return dict(spitzen=S, winkel=W)

stueck('gl_start', V1, 'start', 'v3'); teil('gl_gerade', 'schiene', punkte=[[-9 - .4 * i, -16 + .02 * i, 2.1] for i in range(9)], oben=[[0, 0, 1]] * 9)
stueck('gl_auf', V1, 'v3', 'oben0'); stueck('gl_oben', V1, 'oben0', 'ab0'); stueck('gl_ab', V1, 'ab0', 'ab3'); stueck('gl_kurve_alt', V1, 'ab3', 'k3'); stueck('gl_ger_alt', V1, 'k3', 'n0'); stueck('gl_a', V1, 'n0', 'f0'); stueck('gl_stueck', V1, 'f0', 'f2'); stueck('gl_b', V1, 'f2', 'h0'); stueck('gl_heim', V1, 'h0', 'ziel')
stueck('gl_kurve', V2, 'ab3', 'k3', material='orange'); stueck('gl_loop', V2, 'k3', 'n0', material='gelb', stueck=6); stueck('gl_rampe', V2, 'n0', 's1', material='orange'); stueck('gl_landung', V2, 's2', 'h0', material='orange')
teil('b_start', 'bahnbeine', **spitzen(V1, 'start', 'v3', 9)); teil('b_auf', 'bahnbeine', tief=2.4, **spitzen(V1, 'v3', 'oben0', 10)); teil('b_oben', 'bahnbeine', **spitzen(V1, 'oben0', 'ab3', 11)); teil('b_unten', 'bahnbeine', **spitzen(V1, 'ab3', 'n0', 12)); teil('b_a', 'bahnbeine', **spitzen(V1, 'n0', 'f0', 10)); teil('b_heim', 'bahnbeine', **spitzen(V1, 'h0', 'ziel', 12))
teil('b_rampe', 'bahnbeine', spitzen=[[-11.25, -.2, 4.7], [-11.25, 1.4, 4.0]], winkel=[0, 0], tief=2.4); teil('b_landung', 'bahnbeine', spitzen=[[-11.3, -9.3, 4.9], [-10.6, -11.2, 3.6]], winkel=[0, .4], tief=2.0)
teil('loop_stuetze', 'rohr', punkte=[[7.5, 11.5, -1], [4.2, 4.7, 13.3]], r=.2, material='weiss'); teil('loop_stuetze2', 'rohr', punkte=[[.5, 11.5, -1], [3.8, 4.7, 13.3]], r=.2, material='weiss')
stueck('kette', V1, 'auf0', 'oben0', form='kette')
teil('wagen', 'wagen', gruppe='wagen'); teil('unterraeder', 'unterraeder', gruppe='wagen')
RAD = (-22.6, -4.2, 1.5); teil('rad', 'wasserrad', RAD, r=3.4, b=1.7, tief=3.6); teil('riemen', 'seil', a=[-22.6, -2.9, 1.7], b=[-18.3, -5.6, 5.5], r=.12); teil('riemen2', 'seil', a=[-22.6, -2.9, 1.2], b=[-18.2, -6.4, 4.7], r=.12)
# Dschungel
teil('fluss', 'flusswasser', (0, -4.2, -.8), 'welt', t=11.5, von_anfang=True)
teil('dickbaum', 'urwaldbaum', (-14.0, -16.6, 0), 'welt', h=14, seed=4, von_anfang=True); teil('buesche', 'busch', (-17.5, -21.2, -.1), 'welt', r=2.1, seed=2, von_anfang=True); teil('busch2', 'busch', (-20.3, -19.3, -.1), 'welt', r=1.7, seed=5, von_anfang=True)
RIESEN = [(-31, 9, 27), (-24, 27, 26), (6, 31, 27), (29, 20, 25), (30, 1, 26), (-32, -14, 25)]
for i, (x, y, h) in enumerate(RIESEN): teil(f'riese{i}', 'urwaldbaum', (x, y, 0), 'welt', h=h, seed=i + 1, von_anfang=True)
for i, (x, y, h, f) in enumerate([(-9, 11, 8, 'palme'), (-3, 13.5, 9, 'palme'), (12, 11, 8, 'palme'), (5, 14, 7, 'baum'), (-12.5, 9, 7, 'palme'), (24, 13, 8, 'baum'), (25, -9, 8, 'palme'), (-26, 1.5, 8, 'palme'), (14, 24, 9, 'palme'), (-6, 25, 9, 'baum')]): teil(f'baum{i}', f, (x, y, 0), 'welt', h=h, seed=i + 1, von_anfang=True)
for i, (x, y) in enumerate([(9, 9), (-7, 9.5), (16.5, 9.5), (23.5, 4), (-24, 6), (-23, -14), (22, -17), (-1.5, 15)]): teil(f'gebuesch{i}', 'busch', (x, y, -.1), 'welt', r=1.2, seed=i, von_anfang=True)
rng = np.random.default_rng(8); FREI = []
while len(FREI) < 330:
    x, y = rng.uniform(-36, 36), rng.uniform(-31, 33)
    if math.hypot(x, y) < 37 and not (-10.6 < y < 2.2) and min(np.hypot(P2[:, 0] - x, P2[:, 1] - y).min(), np.hypot(P1[:, 0] - x, P1[:, 1] - y).min()) > 1.5 and not (-14 < x < 13.5 and -22.6 < y < -12) and math.hypot(x + 14, y + 16.6) > 2.6: FREI.append([round(float(x), 2), round(float(y), 2)])
teil('blumen', 'blumenwiese', gruppe='welt', orte=FREI, von_anfang=True); teil('blumen2', 'blumenwiese', gruppe='welt', seed=9, von_anfang=True, orte=[[round(float(rng.uniform(-13, 13)), 2), round(float(rng.uniform(-28, -23)), 2)] for _ in range(60)] + [[-9.6, -13.2], [9.8, -18.9], [-6.2, -21.4], [2.4, -22.2], [11, -21.8], [-2.5, -14], [1.2, -13.8], [7.8, -14.2]])
for i, (x, y, m) in enumerate([(-27, -24, 'rosa'), (21, 27, 'orange'), (-20, 21, 'rosa'), (33, 9, 'gelb'), (17, -27, 'rosa'), (-34, 17, 'orange')]): teil(f'blueten{i}', 'bluetenbaum', (x, y, 0), 'welt', h=8.5, seed=i + 2, material=m, von_anfang=True)
# Wunsch: kleiner Looping
w = np.linspace(-.35, 2 * math.pi + .35, 60); W = np.stack([-1.05 * np.sin(w) - np.where(w < 0, w * 0, 0), .30 * (w / 6.28 - .5), 1.05 * (1 - np.cos(w))], 1); WO = np.array([0, 0, 1.05]) - W; WO[:, 1] = 0; WO /= np.linalg.norm(WO, axis=1)[:, None]
teil('wunsch', 'schiene', gruppe='wunschg', punkte=rl(W * 2.4), oben=rl(WO), material='rot')
teil('holz', 'kiste', (4.5, -12.8, 0), 'welt', b=3.6, t=.5, h=.5, material='holz', reihe=dict(n=3, schritt=[0, .6, 0])); teil('holz2', 'kiste', (4.5, -12.5, .5), 'welt', b=3.6, t=.5, h=.5, material='holz2', reihe=dict(n=2, schritt=[0, .6, 0]))
teil('matsch', 'pfuetzen', gruppe='welt', orte=[[-5, -20, 2.6], [3, -21, 2.0], [-18, -11.5, 2.4], [9, -14, 1.8], [-3, 9, 2.8], [10, 14, 2.6], [17, 9, 2.4], [-13, 13, 2.8], [-1, -10.7, 1.4], [18, -9, 2.4], [-9, 15.5, 2.2], [2, 16.6, 2.0], [-16, 4.5, 2.2], [13, -20, 2.4]])
SEILE = [('auf3', 0), ('oben1', 1), ('ab1', 2), ('k0', 3), ('k1', 4), ('auf1', 5), ('oben0', 0), ('ab0', 1)]
for i, (n, r) in enumerate(SEILE):
    p = P1[I1[n]]; x, y, h = RIESEN[r]; d = np.array([x, y]) - p[:2]; d /= np.linalg.norm(d); teil(f'tau{i}', 'seil', gruppe='welt', a=[round(float(p[0]), 2), round(float(p[1]), 2), round(float(p[2]) - .5, 2)], b=[round(float(x - d[0] * .9), 2), round(float(y - d[1] * .9), 2), round(h * .55 + i % 3, 2)], r=.22, durchhang=.35, material='stoff')
TAUE = [f'tau{i}' for i in range(len(SEILE))]
stueck('lichter1', V2, 'start', 's1', form='lichter'); stueck('lichter2', V2, 's2', 'ziel', form='lichter')
teil('bahnhof', 'bahnhof', (6, -18.9, 0), l=12, t=3.4, h=1.7); teil('treppe', 'treppe', (-2.7, -18.9, 0), b=1.8, h=1.65, l=2.7, dreh=[0, 0, -90]); stueck('tunnel', V2, 'h1', 'h4', form='tunnel', r=2.7)
teil('ketten', 'lichterkette', gruppe='welt', a=[-1, -21.3, 5.6], b=[13, -21.3, 5.6], durchhang=.35, lampen=14); teil('laternen', 'laterne', (-2.2, -21, 0), 'welt', h=2.6, reihe=dict(n=3, schritt=[-4.2, .2, 0]))
ALT = ['gl_kurve_alt', 'gl_ger_alt', 'gl_a', 'gl_stueck', 'gl_b', 'gl_heim']
W_ = dict(gruppe='wagen')
sitzt = dict(pose='sitzen', pos=[0, .30, .38], blick=0, gross=G, **W_)
def rausflug():
    i = I1['k0'] + 9; q = P1[max(0, i - 45):i + 1]; v = q[-1] - q[-2]; v = v / np.linalg.norm(v); L = [q[-1] + v * .4 * k + np.array([0, 0, .055 * k - .0042 * k * k]) for k in range(1, 48)]; L = [p for p in L if p[2] > .5]; return np.vstack([q, L]), len(q)
RP, RN = rausflug(); RO = np.array([[0, 0, 1.]] * len(RP)); RO[RN:, 0] = np.linspace(0, .9, len(RP) - RN); RO /= np.linalg.norm(RO, axis=1)[:, None]
SP = np.array([[13 - .4 * i, -16, 2.1] for i in range(60)])

szene('Wunsch',
  shot('Dein Hund will eine Achterbahn', 'Der Hund sitzt auf der leeren Lichtung, über ihm schwebt ein kleiner Looping', cam((.45, -15, 2.2), -14, 8, 7.6, w2=-6, d2=7.0),
    a('bewegen', ids=['wunschg'], skala=[.42, .42, .42], dauer=.01, versatz=-.5), a('hund', pose='sitzen', pos=[-.8, -15.2, 0], blick=-8, gross=G), a('bauen', ids=['wunsch'], art='schieben', aus=[0, 0, 9], dauer=.7, versatz=.1)),
  shot('durch den Dschungel.', 'Weit: eine leere Lichtung mit Fluss mitten im dichten Dschungel', cam((0, -4, 3.5), -20, 17, 50, w2=-12, h2=20, d2=58)),
  shot('Also baust du ihm eine.', 'Der blaue Bauherr kommt, ein Stapel Holz landet auf der Wiese', cam((2.6, -14.8, 1.7), 12, 12, 14.5, w2=4, d2=13),
    a('weg', ids=['wunsch'], art='sofort'), a('person', id='du', pose='gehen', weg=[[6.8, -18.5, 0], [3.2, -16.0, 0]], dauer=2.0, danach='stehen', gross=M), a('bauen', 'baust', ids=['holz', 'holz2'], art='fallen', dauer=.8, aus=[0, 0, 8], versatz=-.25)))
szene('Bau',
  shot('Du stellst Stützen aus Holz auf,', 'Holzstützen wachsen nacheinander aus dem Boden', cam((.5, -16, 1.2), -34, 14, 17, w2=-20, d2=15),
    a('hund', pose='stehen', pos=[-3.5, -13.2, 0], blick=30, gross=G), a('person', id='du', pose='stehen', pos=[8.8, -18.6, 0], blick=-70, gross=M), a('bauen', 'stellst', ids=['b_start'], art='wachsen', dauer=1.4, versatz=-.1)),
  shot('legst Schienen darauf', 'Rote Schienen setzen sich Stück für Stück auf die Stützen', cam((-1, -16, 2.2), 30, 24, 17, ziel2=(-4, -16, 2.2), w2=22, d2=16), a('bauen', 'legst', ids=['gl_start', 'gl_gerade'], art='fallen', dauer=1.0, aus=[0, 0, 5], versatz=-.1), a('hund', pose='weg'), a('person', id='du', pose='weg')),
  shot('und setzt einen Wagen aufs Gleis.', 'Ein gelber Wagen landet auf den Schienen, der Hund springt hinein', cam((2, -16, 3), -24, 12, 12.5, w2=-14, d2=10.5),
    a('fahrt', ids=['wagen'], strecke='probe', von=.46, bis=.4601, dauer=.1, versatz=-.2), a('bauen', ids=['wagen'], art='fallen', dauer=.55, aus=[0, 0, 7], versatz=-.05), a('hund', pose='gehen', weg=[[6.5, -19.6, 0], [4.4, -18.8, 0]], dauer=.62, gross=G), a('hund', 'Wagen', pose='springen', weg=[[4.4, -18.8, 0], [2.1, -16, 2.45]], bogen=1.7, dauer=.62, danach='sitzen', gross=G, blick_danach=-90, versatz=-.05), a('hund', 'Wagen', **sitzt, versatz=.60)))
szene('Problem',
  shot('Aber die Strecke führt direkt in den Wald:', 'Mitfahrt: Der Wagen rollt los, vorn steht ein dicker Baum mitten im Weg', mit((1.0, 4.6, 3.0), (-.1, -7, .9), brennweite=20, behalte=['dickbaum', 'buesche', 'busch2']), a('hund', **sitzt), a('fahrt', ids=['wagen'], strecke='probe', von=.46, bis=.80, dauer=2.6, kurve='ein', versatz=-.1)),
  shot('Der Wagen prallt gegen einen Baum,', 'Der Wagen prallt gegen den Stamm, Blätter regnen herab', cam((-12.0, -16.3, 2.6), 24, 9, 13.5, w2=14, d2=12.5, ruetteln=.6, behalte=['dickbaum', 'buesche', 'busch2']),
    a('fahrt', ids=['wagen'], strecke='probe', von=.62, bis=.982, dauer=.55, kurve='ein', versatz=-.06), a('wackeln', 'prallt', ids=['dickbaum'], grad=5, tempo=3, dauer=1.3, achse='y'), *[a('spritzer', 'prallt', pos=[-14, -16.6, z], material='hellgruen', menge=60, staerke=3, breite=5, gross=.22, leben=2.) for z in (7, 9)], a('spritzer', 'prallt', pos=[-12.8, -16.2, 2.6], material='holz_hell', menge=60, staerke=5, breite=.6, gross=.14),
    a('hund', 'prallt', pose='springen', weg=[[-10.6, -16, 2.6], [-17.6, -21.0, 1.7]], bogen=4.6, salto=-540, dauer=2.35, danach='weg', gross=G, versatz=.02)),
  shot('und dein Hund landet im Busch.', 'Der Hund segelt kopfüber in einen großen Busch, dann schaut nur noch der Kopf heraus', cam((-16.5, -20.2, 3.2), 12, 9, 14, ziel2=(-17.4, -21, 2.0), w2=4, d2=9.5, behalte=['dickbaum', 'buesche', 'busch2']),
    a('spritzer', 'Busch', pos=[-17.6, -21.2, 1.8], material='gruen', menge=90, staerke=5, breite=1.6, gross=.2, leben=1.8, versatz=-.35), a('wackeln', 'Busch', ids=['buesche'], grad=7, tempo=2.4, dauer=1, versatz=-.35), a('hund', 'Busch', pose='sitzen', pos=[-17.4, -21.8, .75], blick=8, gross=G, versatz=.05)))
szene('Lösung',
  shot('Deshalb verlängerst du die Stützen auf 20 Meter', 'Riesige Holzstützen schießen in die Höhe', cam((-14, 2, 7), -36, 7, 44, ziel2=(-12, 6, 10), w2=-28, d2=48),
    a('hund', pose='stehen', pos=[-7, -19.5, 0], blick=-140, gross=G), a('weg', ids=['gl_gerade', 'holz', 'holz2'], art='sofort'), a('fahrt', ids=['wagen'], strecke='v1', von=f1('v1'), bis=f1('v1') + 1e-4, dauer=.1), a('bauen', 'verlängerst', ids=['b_auf', 'b_oben'], art='wachsen', dauer=1.6, versatz=-.25)),
  shot('und legst die Bahn über die Baumkronen.', 'Die Schienen wachsen als große Runde hoch über die Baumkronen', cam((0, 3, 8), 24, 32, 62, w2=10, d2=66),
    a('bauen', ids=['gl_auf', 'gl_oben', 'gl_ab'], art='fallen', aus=[0, 0, 6], dauer=1.4), a('bauen', ids=['b_unten', 'b_a', 'b_heim'], art='wachsen', dauer=1.1), a('bauen', 'Bahn', ids=ALT, art='fallen', aus=[0, 0, 5], dauer=1.45)))
szene('Problem',
  shot('Für diese Höhe fehlt dem Wagen der Schwung,', 'Der Wagen quält sich den Berg hoch und wird immer langsamer', cam((-18.3, -2, 9), -66, 10, 17, ziel2=(-18.4, 1, 11.4), w2=-56, d2=15),
    a('hund', **sitzt), a('fahrt', ids=['wagen'], strecke='v1', von=f1('auf0'), bis=f1('auf2') + .012, dauer=2.0, kurve='aus')),
  shot('er rollt rückwärts runter.', 'Von vorn am Wagen: Der Hund rast rückwärts den Berg hinunter', mit((.7, -5.0, 2.3), (0, 1.0, 1.3), brennweite=21), a('fahrt', ids=['wagen'], strecke='v1', von=f1('auf2') + .012, bis=f1('v3'), dauer=1.8, kurve='ein')))
szene('Lösung',
  shot('Also baust du eine Kette zwischen die Schienen,', 'Eine schwere Kette legt sich Glied für Glied zwischen die Schienen', cam((-17.2, -8.5, 5), -40, 26, 13, ziel2=(-18.2, -4, 8), w2=-32, d2=14), a('fahrt', ids=['wagen'], strecke='v1', von=f1('v2'), bis=f1('v2') + 1e-4, dauer=.1), a('bauen', 'baust', ids=['kette'], art='fallen', aus=[0, 0, 3], dauer=1.4, versatz=-.15)),
  shot('die den Wagen hochzieht.', 'Die Kette zieht Wagen und Hund ruhig den Berg hinauf', mit((1.7, 4.8, 2.7), (-.1, -5, 1.4), brennweite=20), a('fahrt', ids=['wagen'], strecke='v1', von=f1('auf1') - .01, bis=f1('auf3'), dauer=1.9)),
  shot('Den Antrieb übernimmt ein Wasserrad', 'Ein großes hölzernes Wasserrad senkt sich in den Fluss', cam((-22, -4, 2.2), -30, 9, 16.5, w2=-22, d2=15), a('bauen', 'Antrieb', ids=['rad'], art='fallen', aus=[0, 0, 9], dauer=.95, versatz=-.1), a('spritzer', 'Antrieb', pos=[-22.6, -4.2, -.5], menge=170, staerke=7, breite=3, gross=.2, versatz=.55), a('bauen', 'Wasserrad', ids=['riemen', 'riemen2'], art='poppen', dauer=.5)),
  shot('im Fluss.', 'Nah am Rad: Das Wasser schiebt die Schaufeln an', cam((-22.6, -4.4, 1.3), 28, 7, 10.5, w2=18, d2=9.2), a('strahl', pos=[-19.6, -4.2, -.3], richtung=[-1.5, 0, 2.6], r=1.2, menge=70, gross=.18, dauer=3, leben=.8, laut=.05)))
szene('Problem',
  shot('Dahinter geht es steil bergab,', 'Mitfahrt: Der Wagen kippt über die Kante in die Tiefe', mit((0, 4.2, 2.9), (0, -7, .2), brennweite=19), a('fahrt', ids=['wagen'], strecke='v1', von=f1('oben1') + .012, bis=f1('ab2') - .008, dauer=1.65, kurve='ein')),
  shot('und bei dem Tempo', 'Der Hund mit flatternden Ohren, die Welt saust vorbei', mit((-2.9, -3.6, 1.9), (.1, .5, 1.5), brennweite=22), a('fahrt', ids=['wagen'], strecke='v1', von=f1('ab2') - .008, bis=f1('k0') - .012, dauer=1.35)),
  shot('fliegt der Wagen aus der Kurve.', 'Der Wagen verpasst die flache Kurve und fliegt samt Hund in den Dschungel', cam((19, 14.5, 3.6), 30, 17, 27, ziel2=(22, 14.5, 3.4), w2=20, d2=26, ruetteln=.4), a('fahrt', ids=['wagen'], strecke='raus', von=.12, bis=1., dauer=1.5), a('spritzer', 'Kurve', pos=[30, 11, 1], gruppe='welt', material='gruen', menge=150, staerke=8, breite=4, gross=.25, leben=1.8, versatz=.1)))
szene('Lösung',
  shot('Deshalb legst du die Kurve schräg', 'Die alte Kurve verschwindet, eine schräge orange Kurve setzt sich ein', cam((18.5, 10, 3.6), 14, 27, 23, w2=2, d2=21), a('fahrt', ids=['wagen'], strecke='v2', von=f2('v2'), bis=f2('v2') + 1e-4, dauer=.1), a('hund', pose='sitzen', pos=[12.6, 8.4, 0], blick=60, gross=G), a('weg', ids=['gl_kurve_alt'], art='sofort'), a('bauen', ids=['gl_kurve'], art='schieben', aus=[3, 0, 4], dauer=1.15)),
  shot('und setzt zusätzliche Räder unter die Schiene,', 'Nah: Orange Räder klappen von unten an die Schiene', dict(an='wagen', ort=[2.9, -3.3, -.1], ziel=[.55, -.4, .1], ort_ende=[2.5, -2.6, .1], brennweite=30), a('hund', **sitzt), a('bauen', 'unter', ids=['unterraeder'], art='schieben', aus=[0, 0, -1.6], dauer=.55, versatz=-.1)),
  shot('die ihn festhalten.', 'Der Wagen liegt sicher in der steilen Kurve', cam((19, 10, 3.6), 40, 14, 20, w2=26, d2=18), a('fahrt', ids=['wagen'], strecke='v2', von=f2('ab3') - .02, bis=f2('k2'), dauer=1.75)))
szene('Ausbau',
  shot('Damit hält er sogar kopfüber,', 'Der Hund strahlt im Wagen', mit((-.9, -4.2, 2.2), (0, .8, 1.5), brennweite=25), a('fahrt', ids=['wagen'], strecke='v2', von=f2('n0'), bis=f2('n2'), dauer=1.6)),
  shot('also baust du einen 10 Meter hohen Looping ein.', 'Ein großer gelber Looping schraubt sich Stück für Stück zusammen', cam((4, 4, 7), -14, 7, 32, w2=-2, d2=29), a('fahrt', ids=['wagen'], strecke='v2', von=f2('v2'), bis=f2('v2') + 1e-4, dauer=.1), a('hund', pose='sitzen', pos=[-3.6, 2.3, 0], blick=-150, gross=G), a('person', id='du', pose='stehen', pos=[-1.4, 2.5, 0], blick=-170, gross=M), a('weg', ids=['gl_ger_alt'], art='sofort'), a('bauen', ids=['loop_stuetze', 'loop_stuetze2'], art='wachsen', dauer=.8), a('bauen', 'baust', ids=['gl_loop'], art='poppen', dauer=1.65, versatz=-.1)))
szene('Problem',
  shot('Dann weicht starker Regen', 'Dunkle Wolken, schwerer Regen prasselt auf die Bahn', cam((0, 4, 9), -26, 12, 58, w2=-20, d2=53), a('person', id='du', pose='weg'), a('hund', pose='frieren', pos=[-5, -19.5, 0], blick=-15, gross=G), a('licht', stimmung='sturm', dauer=.7), a('sturm', staerke=1, dauer=.6), a('blitz', 'Regen')),
  shot('den Boden auf,', 'Der Hund steht im Regen, überall entstehen Matschpfützen', cam((-4.2, -19.6, 1.2), 14, 14, 9.5, w2=4, d2=8.5), a('bauen', ids=['matsch'], art='poppen', dauer=1.0)),
  shot('und die ganze Bahn sinkt ab.', 'Die Stützen sacken in den Matsch, die ganze Bahn wird schief', cam((-6, 6, 8), 20, 9, 47, w2=12, d2=43, ruetteln=1), a('bewegen', 'ganze', ids=['bahn'], pos=[0, 0, -2.6], dreh=[3, -7.5, 0], dauer=1.5, kurve='weich', versatz=-.35), a('blitz', 'sinkt')))
szene('Lösung',
  shot('Also spannst du dicke Seile', 'Dicke Seile spannen sich von der Bahn in den Dschungel', cam((-18, 14, 17), -48, 14, 30, w2=-38, d2=33), a('bauen', 'spannst', ids=TAUE, art='poppen', dauer=1.3, versatz=-.2)),
  shot('zu den größten Bäumen', 'Die Seile straffen sich an den Stämmen der Dschungelriesen', cam((-22.5, 25.5, 15.5), -62, 6, 19, w2=-50, d2=17)),
  shot('und ziehst die Strecke gerade.', 'Die Seile an den Dschungelriesen ziehen die Bahn wieder gerade', cam((0, 7, 10), -8, 20, 64, w2=2, d2=60), a('bewegen', 'ziehst', ids=['bahn'], pos=[0, 0, 0], dreh=[0, 0, 0], dauer=1.2, kurve='feder', versatz=-.2)))
szene('Problem',
  shot('Gleichzeitig steigt der Fluss', 'Der Fluss steigt braun und schnell bis an die Schienen', cam((-12, -4, 2), -30, 13, 25, w2=-22, d2=22), a('hund', pose='weg'), a('bewegen', ids=['fluss'], pos=[0, 0, 1.0], dauer=2.2), *[a('strahl', pos=[x, -4.2, .2], richtung=[-4, 0, 3], r=2.4, menge=90, gross=.24, dauer=5, leben=.8, laut=.05) for x in (-4, -10)]),
  shot('und reißt ein Stück Schiene weg.', 'Das Wasser reißt ein ganzes Stück Schiene mit sich', cam((-11.3, -4.2, 3), 52, 13, 17, w2=42, d2=16, ruetteln=1.2), a('bewegen', 'reißt', ids=['gl_stueck'], pos=[-8, 1.5, -3.0], dreh=[0, 0, 0], dauer=1.7, kurve='weich'), a('weg', 'weg', ids=['gl_stueck'], art='sofort', versatz=.25), *[a('spritzer', 'reißt', pos=[-10.0, y, .2], menge=60, staerke=7, breite=2, gross=.22, richtung=[-5, 0, 1]) for y in (-2, -6)], a('blitz', 'Stück')))
szene('Lösung',
  shot('Statt die Lücke zu schließen, baust du eine Rampe davor:', 'Vor dem Loch wächst eine steile Rampe, drüben eine Landebahn', cam((-10.5, -3.6, 4.4), -34, 15, 27, w2=-26, d2=25), a('sturm', staerke=0, dauer=1.), a('licht', stimmung='tag', dauer=1.2), a('bewegen', ids=['fluss'], pos=[0, 0, .25], dauer=2), a('weg', 'baust', ids=['gl_a', 'gl_b', 'b_a'], art='sofort', versatz=-.35), a('bauen', 'baust', ids=['b_rampe', 'b_landung'], art='wachsen', dauer=.7, versatz=-.35), a('bauen', 'baust', ids=['gl_rampe', 'gl_landung'], art='schieben', aus=[0, 0, 5], dauer=1.15, versatz=-.2)),
  shot('Der Wagen springt', 'Mitfahrt: Die Rampe kommt rasend schnell näher', mit((0, 4.3, 2.7), (0, -7, 1.0), brennweite=19), a('hund', **sitzt), a('fahrt', ids=['wagen'], strecke='v2', von=f2('n0') - .02, bis=f2('s1') - .004, dauer=1.0)),
  shot('über den Fluss', 'Zeitlupe: Der Wagen fliegt in hohem Bogen über den Fluss', cam((-11.3, -4.4, 6.0), 82, 3, 16, w2=68, d2=15), a('fahrt', ids=['wagen'], strecke='v2', von=f2('s1') - .006, bis=f2('sm') + .004, dauer=.66)),
  shot('und landet auf der anderen Seite.', 'Der Wagen landet sicher und saust weiter', cam((0, 0, 1.0), -24, 13, 13, w2=8, d2=12, folgt='wagen'), a('fahrt', ids=['wagen'], strecke='v2', von=f2('sm') + .004, bis=f2('h1') + .02, dauer=1.75, kurve='aus'), a('staub', 'landet', pos=[-11.2, -9.6, 5.2], r=1.2, material='dampf', versatz=.1)))
szene('Ausbau',
  shot('Zum Schluss montierst du', 'Abendlicht über der fertigen Strecke, Hund und Bauherr schauen zu', cam((-2, -17.5, 2.6), -24, 7, 15, w2=-14, d2=13.5), a('licht', stimmung='abend', dauer=.5, versatz=-.2), a('fahrt', ids=['wagen'], strecke='v2', von=f2('v1'), bis=f2('v1') + 1e-4, dauer=.1), a('hund', pose='sitzen', pos=[-3.4, -19.6, 0], blick=-10, gross=G), a('person', id='du', pose='stehen', pos=[-.8, -19.4, 0], blick=10, gross=M)),
  shot('bunte Lichter,', 'Entlang der ganzen Bahn gehen bunte Lichter an', cam((1, 5, 8.5), -14, 14, 50, w2=-8, d2=47), a('person', id='du', pose='weg'), a('hund', pose='weg'), a('bauen', ids=['lichter1', 'lichter2'], art='poppen', dauer=.75)),
  shot('einen Bahnhof', 'Ein kleiner Bahnhof mit gestreiftem Dach setzt sich an die Strecke', cam((5, -18, 3), -22, 13, 23, w2=-14, d2=20), a('bauen', ids=['bahnhof', 'treppe'], art='fallen', aus=[0, 0, 6], dauer=.75), a('bauen', 'Bahnhof', ids=['ketten', 'laternen'], art='poppen', dauer=.5)),
  shot('und einen Tunnel.', 'Mitfahrt durch einen dunklen Tunnel voller leuchtender Punkte', mit((.5, 3.6, 2.2), (0, -8, 1.3), brennweite=18), a('bauen', ids=['tunnel'], art='sofort', dauer=.1), a('hund', **sitzt), a('fahrt', ids=['wagen'], strecke='v2', von=f2('h1') - .012, bis=f2('h4') + .012, dauer=1.35)))
szene('Finale',
  shot('Das Ergebnis: 240 Meter Strecke', 'Nacht: Die ganze Bahn leuchtet bunt im Dschungel, vorn dreht sich das Wasserrad', cam((-19, -3.5, 6), -30, 9, 34, ziel2=(-6, 2, 8), w2=-20, h2=14, d2=52), a('licht', stimmung='nacht', dauer=.4, versatz=-.2), a('fahrt', ids=['wagen'], strecke='v2', von=f2('auf0'), bis=f2('oben1'), dauer=2.4)),
  shot('mit Kette, Looping', 'Mitten im Looping: Wagen und Hund stehen auf dem Kopf', cam((4, 4.2, 8.2), -22, 4, 22, w2=-12, d2=20.5), a('fahrt', ids=['wagen'], strecke='v2', von=f2('l1'), bis=f2('l7'), dauer=.85, versatz=-.1)),
  shot('und Sprung über den Fluss.', 'Der leuchtende Wagen springt über den nächtlichen Fluss', cam((-11.3, -4.4, 6.2), 98, 3, 16.5, w2=88, d2=15.5), a('fahrt', ids=['wagen'], strecke='v2', von=f2('s0') - .012, bis=f2('s2') + .012, dauer=1.6)),
  shot('Dein Hund stellt sich direkt noch mal an.', 'Der Hund wartet brav in der Schlange zwischen blauen Gästen', cam((-7.4, -19.4, 1.7), 14, 8, 12.5, w2=6, d2=11), a('hund', pose='gehen', weg=[[-10.6, -20.6, 0], [-7.6, -19.6, 0]], dauer=1.0, danach='sitzen', blick_danach=60, gross=G), a('fahrt', ids=['wagen'], strecke='v2', von=.002, bis=f2('v1') + .006, dauer=1.4, kurve='aus'), *[a('person', id=f'g{i}', pose='stehen', pos=[x, -19.2 - .2 * (i % 2), 0], blick=80 + 8 * (i % 3), gross=M) for i, x in enumerate((-3.2, -4.6, -6.0, -1.9))]),
  shot('Fertig ist seine Achterbahn.', 'Schlussbild: die ganze leuchtende Achterbahn im nächtlichen Dschungel', cam((-5, -14, 4), 8, 11, 26, ziel2=(0, 1, 7.5), w2=16, h2=19, d2=56), a('fahrt', ids=['wagen'], strecke='v2', von=f2('auf3'), bis=f2('k3'), dauer=3.6)))

VERW = ['b_start', 'b_auf', 'b_oben', 'gl_auf', 'gl_oben', 'gl_ab', 'gl_kurve', 'gl_loop', 'gl_rampe', 'gl_landung', 'gl_heim', 'rad', 'kette', 'bahnhof', 'tunnel', 'lichter1', 'lichter2', *TAUE]
json.dump(dict(format='bau', titel='Dein Hund will eine Achterbahn durch den Dschungel', idee='Bäume, Berg, Kurve, Regen und Fluss: Jedes Hindernis macht die Achterbahn besser, bis aus dem Loch im Gleis ein Sprung wird.',
    beschreibung='Aus dem Loch in der Strecke wird ein Sprung über den Fluss. 🎢🐶 #Achterbahn #Hund #Dschungel #Bauen #Animation', thema='Achterbahn durch den Dschungel', wunsch='Achterbahn durch den Dschungel', umgebung='dschungel', seed=4, nachlauf=3.2, farben=dict(rot=[.88, .025, .02], orange=[1., .22, .0], gelb=[1., .62, .0]), freiflaeche=33, fluss=dict(y=-4.2, breite=7.0, tief=1.9), hauptobjekt=VERW,
    fakten=['Ketten, schräge Kurven und Räder unter der Schiene gibt es bei echten Achterbahnen: belegt', 'Ein Sprung über ein Loch in der Strecke ist erfunden'],
    strecken=dict(v1=dict(punkte=rl(P1), oben=rl(O1)), v2=dict(punkte=rl(P2), oben=rl(O2)), raus=dict(punkte=rl(RP), oben=rl(RO)), probe=dict(punkte=rl(SP), oben=[[0, 0, 1]] * len(SP))),
    personen=[dict(id='du', art='mann', palette=1), dict(id='g0', art='frau', palette=2), dict(id='g1', art='mann', palette=3), dict(id='g2', art='frau2', palette=1), dict(id='g3', art='kind', palette=2)],
    gruppen=dict(bahn={}, wagen={'in': 'bahn'}, wunschg=dict(pos=[1.35, -15.2, 2.35])), teile=T, szenen=SZ), open(pathlib.Path(__file__).parent / 'projekt.json', 'w'), ensure_ascii=False)
print(len(T), 'Teile', sum(len(s['einstellungen']) for s in SZ), 'Einstellungen', 'Strecke', round(len(P2) * .4), 'm')
