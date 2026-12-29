"""Bauplan zu Video 005 „Achterbahn durch den Dschungel" (erzeugt projekt.json). Aufruf: python projekte/005.../bauplan.py im Systemordner."""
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
NACH = [('n0', -3.5, 5.6, 3.4), ('n1', -7.4, 5.0, 3.5), ('n2', -10.4, 2.8, 3.9)]
FLACH = [('f0', -11.2, .8, 3.9), ('f1', -11.3, -4.2, 3.9), ('f2', -11.3, -8.6, 3.9), ('f3', -10.9, -10.8, 3.7)]
HEIM = [('h0', -9.2, -12.4, 3.4), ('h1', -5.5, -13., 3.1), ('h2', 0, -12.3, 2.9), ('h3', 6, -11.6, 2.7), ('h4', 13, -11.2, 2.5), ('h5', 18, -12.0, 2.3), ('h6', 19.3, -14.2, 2.2), ('h7', 17, -15.9, 2.1), ('ziel', 13, -16, 2.1)]
def bau(C, kurve):
    ku = [kurve if n[0] in 'k' or n in ('n1', 'n2', 'n0') else (5. if n in ('h5', 'h6', 'h7', 'h0', 'h1', 's3') else 0.) for n, *_ in C]; lo = [(9. if n in ('l2', 'l3', 'l4', 'l5', 'l6') else 4. if n in ('l1', 'l7') else 0.) for n, *_ in C]
    P, O = gleis([c[1:] for c in C], kurve=ku, looping=lo); ix = {n: int(np.argmin(np.linalg.norm(P - np.array(q), axis=1) + (0 if n not in ('ziel',) else -np.arange(len(P)) * 1e-3))) for n, *q in C}; ix['start'], ix['ziel'] = 0, len(P) - 1; return P, O, ix
P2, O2, I2 = bau(VORN + LOOP + NACH + FLACH + HEIM, 7.5)
rl = lambda A: [[round(float(x), 3) for x in p] for p in A]
f2 = lambda n: (I2[n] if isinstance(n, str) else n) / (len(P2) - 1)
ix = lambda n: I2[n] if isinstance(n, str) else n
def bei_y(y, a, b):
    k = np.arange(ix(a), ix(b)); return int(k[np.argmin(abs(P2[k, 1] - y))])
def stueck(id, i, j, **k):
    X = slice(ix(i), ix(j) + 1); teil(id, k.pop('form', 'schiene'), punkte=rl(P2[X] - np.array(k.pop('weg', (0, 0, 0)))), oben=rl(O2[X]), **k)
def quer(k):
    t = P2[min(k + 1, len(P2) - 1)] - P2[max(0, k - 1)]; return math.atan2(t[1], t[0]) + math.pi / 2
def reihe(K, unter=.62, weg=(0, 0, 0)):
    return dict(spitzen=[[round(float(P2[k][0] - weg[0]), 2), round(float(P2[k][1] - weg[1]), 2), round(float(P2[k][2]) - unter, 2)] for k in K], winkel=[round(quer(k), 3) for k in K])
def beine(name, K, **k): teil('b_' + name, 'bahnbeine', material='holz_hell', tief=.5, **reihe(K), **k); teil('f_' + name, 'fundamente', **reihe(K)); teil('e_' + name, 'erdflecken', **reihe(K))

# Ufer: Dort stehen die Seiltürme, dazwischen trägt nur das Seil
U1, U2, U3, U4 = bei_y(-10.2, 'v3', 'auf2'), bei_y(2.1, 'auf1', 'auf3'), bei_y(2.3, 'n1', 'f1'), bei_y(-10.3, 'f1', 'h0')
stueck('gl_start', 'start', U1); stueck('gl_fluss1', U1, U2, stueck=5); stueck('gl_auf', U2, 'oben0'); stueck('gl_oben', 'oben0', 'ab0'); stueck('gl_ab', 'ab0', 'ab3')
KP = (12., 11., 0.); stueck('gl_kurve', 'ab3', 'k3', gruppe='kurveg', weg=KP)
stueck('gl_loop', 'k3', 'n0', material='gelb', stueck=6); stueck('gl_nach', 'n0', U3); stueck('gl_fluss2', U3, U4, stueck=5); stueck('gl_heim', U4, ix('ziel') - 6); stueck('gl_schluss', ix('ziel') - 6, 'ziel')
beine('start', range(3, U1 - 3, 10)); beine('auf', range(U2 + 6, ix('oben0'), 9)); beine('oben', range(ix('oben0') + 4, ix('ab1'), 10)); beine('ab', range(ix('ab1') + 1, ix('ab3') - 2, 9)); beine('nach', range(ix('n0') + 3, U3 - 2, 9)); beine('heim', range(U4 + 7, ix('ziel') - 3, 11))
KK = list(range(ix('ab3') + 3, ix('k3') - 1, 8)); teil('b_kurve', 'bahnbeine', gruppe='kurveg', material='holz_hell', tief=.5, **reihe(KK, weg=KP)); teil('f_kurve', 'fundamente', **reihe(KK)); teil('e_kurve', 'erdflecken', **reihe(KK))
# Verstärkung der Kurve: schräge Stützen außen, Querstreben dazwischen
AUS = []
for k in KK:
    c, d = math.cos(quer(k)), math.sin(quer(k)); s = 1 if (c * (P2[k][0] - 13) + d * (P2[k][1] - 11)) > 0 else -1; AUS.append((P2[k][0] + s * c * 3.4, P2[k][1] + s * d * 3.4))
ST = [(k, p) for k, p in zip(KK, AUS) if p[1] > 1.6]; teil('schraeg', 'stangen', r=.17, knoten=True, material='orange', paare=[[[round(float(x), 2), round(float(y), 2), .25], [round(float(P2[k][0]), 2), round(float(P2[k][1]), 2), round(float(P2[k][2]) - .75, 2)]] for k, (x, y) in ST]); teil('schraeg_f', 'sockel', orte=[[round(float(x), 2), round(float(y), 2)] for _, (x, y) in ST])
teil('quer', 'stangen', r=.11, knoten=True, material='orange', je=2, paare=[[[round(float(v), 2) for v in (*P2[i][:2], P2[i][2] - .9 if t else .7)], [round(float(v), 2) for v in (*P2[j][:2], .7 if t else P2[j][2] - .9)]] for i, j in zip(KK, KK[1:]) for t in (0, 1)])
teil('loop_stuetze', 'rohr', punkte=[[7.5, 11.5, -1], [4.2, 4.7, 13.3]], r=.2, material='weiss'); teil('loop_stuetze2', 'rohr', punkte=[[.5, 11.5, -1], [3.8, 4.7, 13.3]], r=.2, material='weiss')
def bruecke(nr, a, b, h1, h2):
    for t, (k, h) in enumerate(((a, h1), (b, h2))): teil(f'turm{nr}{t}', 'seilturm', (round(float(P2[k][0]), 2), round(float(P2[k][1]), 2), 0), h=h, quer=float(P2[k][2]) + 3.4, winkel=round(quer(k), 3))
    S = []
    for k, h in ((a, h1), (b, h2)):
        w = quer(k); n = 4 if k == a else 4
        for i in range(1, n + 1):
            j = int(k + (b - a) * (.12 * i + .02) * (1 if k == a else -1)); T = P2[min(j + 1, len(P2) - 1)] - P2[j - 1]; T /= np.linalg.norm(T); q = np.cross(T, O2[j])
            for s in (-1, 1):
                sp = np.array([P2[k][0] + s * 2.1 * math.cos(w), P2[k][1] + s * 2.1 * math.sin(w), h]); g = P2[j] + q * .66; g2 = P2[j] - q * .66; S.append([rl([sp])[0], rl([g if np.linalg.norm(g - sp) < np.linalg.norm(g2 - sp) else g2])[0]])
    teil(f'seile{nr}', 'stangen', paare=S, r=.085, material='stahl', je=2)
bruecke(1, U1, U2, 13.5, 19.5); bruecke(2, U3, U4, 12.5, 12.5)
M1 = (U1 + U2) // 2; W1 = P2[M1]; teil('flussbein', 'bahnbeine', (round(float(W1[0]), 2), round(float(W1[1]), 2), 0), spitzen=[[0, 0, round(float(W1[2]) - .6, 2)]], winkel=[round(quer(M1), 3)], tief=2.4, material='holz_hell')
stueck('kette', U1 - 8, 'oben0', form='kette'); stueck('plan', 'start', 'ab3', form='planlinie')
teil('wagen', 'wagen', gruppe='wagen')
# Dschungel
teil('fluss', 'flusswasser', (0, -4.2, -.8), 'welt', t=11.5, von_anfang=True); teil('buesche', 'busch', (-17.5, -21.2, -.1), 'welt', r=2.1, seed=2, von_anfang=True); teil('busch2', 'busch', (-20.3, -19.3, -.1), 'welt', r=1.7, seed=5, von_anfang=True)
RIESEN = [(-31, 9, 27), (-24, 27, 26), (6, 31, 27), (29, 20, 25), (38, 2, 26), (-32, -14, 25)]; _ = [(-31, 9, 27), (-24, 27, 26), (6, 31, 27), (29, 20, 25), (30, 1, 26), (-32, -14, 25)]
for i, (x, y, h) in enumerate(RIESEN): teil(f'riese{i}', 'urwaldbaum', (x, y, 0), 'welt', h=h, seed=i + 1, von_anfang=True)
for i, (x, y, h, f) in enumerate([(-9, 11, 8, 'palme'), (-3, 13.5, 9, 'palme'), (12, 11, 8, 'palme'), (5, 14, 7, 'baum'), (-12.5, 9, 7, 'palme'), (25, -9, 8, 'palme'), (-26, 1.5, 8, 'palme'), (14, 24, 9, 'palme'), (-6, 25, 9, 'baum')]): teil(f'baum{i}', f, (x, y, 0), 'welt', h=h, seed=i + 1, von_anfang=True)
for i, (x, y) in enumerate([(9, 9), (-7, 9.5), (16.5, 9.5), (-24, 6), (-23, -14), (22, -17), (-1.5, 15)]): teil(f'gebuesch{i}', 'busch', (x, y, -.1), 'welt', r=1.2, seed=i, von_anfang=True)
rng = np.random.default_rng(8); FREI = []
while len(FREI) < 330:
    x, y = rng.uniform(-36, 36), rng.uniform(-31, 33)
    if math.hypot(x, y) < 37 and not (-10.6 < y < 2.2) and np.hypot(P2[:, 0] - x, P2[:, 1] - y).min() > 2.3 and not (-14 < x < 13.5 and -22.6 < y < -12): FREI.append([round(float(x), 2), round(float(y), 2)])
teil('blumen', 'blumenwiese', gruppe='welt', orte=FREI, von_anfang=True); teil('blumen2', 'blumenwiese', gruppe='welt', seed=9, von_anfang=True, orte=[[round(float(rng.uniform(-13, 13)), 2), round(float(rng.uniform(-28, -23)), 2)] for _ in range(60)] + [[-9.6, -13.2], [9.8, -18.9], [-6.2, -21.4], [2.4, -22.2], [11, -21.8], [-2.5, -14], [1.2, -13.8], [7.8, -14.2]])
for i, (x, y, m) in enumerate([(-27, -24, 'rosa'), (21, 27, 'orange'), (-20, 21, 'rosa'), (33, 9, 'gelb'), (17, -27, 'rosa'), (-34, 17, 'orange')]): teil(f'blueten{i}', 'bluetenbaum', (x, y, 0), 'welt', h=8.5, seed=i + 2, material=m, von_anfang=True)
w = np.linspace(-.35, 2 * math.pi + .35, 60); W = np.stack([-1.05 * np.sin(w) - np.where(w < 0, w * 0, 0), .30 * (w / 6.28 - .5), 1.05 * (1 - np.cos(w))], 1); WO = np.array([0, 0, 1.05]) - W; WO[:, 1] = 0; WO /= np.linalg.norm(WO, axis=1)[:, None]
teil('wunsch', 'schiene', gruppe='wunschg', punkte=rl(W * 2.4), oben=rl(WO), material='rot')
MO = np.array([1.35, -15.2, 2.35]); MW = W[8:-7] * 2.4 * .42; teil('mini', 'wagen', gruppe='minig', skala=.40)
teil('holz', 'kiste', (4.5, -12.8, 0), 'welt', b=3.6, t=.5, h=.5, material='holz_hell', reihe=dict(n=3, schritt=[0, .6, 0])); teil('holz2', 'kiste', (4.5, -12.5, .5), 'welt', b=3.6, t=.5, h=.5, material='holz_hell', reihe=dict(n=2, schritt=[0, .6, 0])); teil('betonklotz', 'kiste', (.6, -12.6, 0), 'welt', b=1.5, t=1.2, h=1.1, material='beton', reihe=dict(n=2, schritt=[-1.9, .1, 0]))
teil('bahnhof', 'bahnhof', (6, -18.9, 0), l=12, t=3.4, h=1.7); teil('treppe', 'treppe', (-2.7, -18.9, 0), b=1.8, h=1.65, l=2.7, dreh=[0, 0, -90])
sitzt = dict(pose='sitzen', pos=[0, .30, .38], blick=0, gross=G, gruppe='wagen')
def rausflug():
    i = I2['k0'] + 9; q = P2[max(0, i - 45):i + 1]; o = O2[max(0, i - 45):i + 1]; v = q[-1] - q[-2]; v = v / np.linalg.norm(v); L = [q[-1] + v * .4 * k + np.array([0, 0, .055 * k - .0042 * k * k]) for k in range(1, 48)]; L = [p for p in L if p[2] > .7]; e = np.linspace(0, 1, len(L))[:, None]; z = o[-1] * (1 - e) + np.array([.75, 0, .66]) * e; return np.vstack([q, L]), np.vstack([o, z / np.linalg.norm(z, axis=1)[:, None]]), len(q)
RP, RO, RN = rausflug(); RE = RP[-1]; fr = RN / len(RP)
for i, (x, y, r) in enumerate([(1.6, -1.2, 1.7), (2.4, 1.2, 1.4), (.4, 2.6, 1.2)]): teil(f'ziel{i}', 'busch', (round(float(RE[0]) + x, 2), round(float(RE[1]) + y, 2), -.1), 'welt', r=r, seed=i + 3, von_anfang=True)
funken = lambda wort, p, **k: a('spritzer', wort, pos=[round(float(x), 2) for x in p], material='licht', menge=26, staerke=4, breite=.3, gross=.09, leben=.7, **k)
erde = lambda wort, x, y, **k: a('spritzer', wort, pos=[round(float(x), 2), round(float(y), 2), .3], material='matsch', menge=36, staerke=4.5, breite=1.6, gross=.2, leben=.9, **k)
steht = lambda n: a('fahrt', ids=['wagen'], strecke='v', von=f2(n), bis=f2(n) + 1e-4, dauer=.1)
ALLE = lambda *n: [x + '_' + y for y in n for x in ('f', 'b')]

szene('Wunsch',
  shot('Dein Hund will eine Achterbahn', 'Der Hund schaut auf ein kleines Looping-Modell, durch das ein Wagen saust', cam((.45, -15, 2.2), -16, 7, 7.4, w2=2, d2=6.4),
    a('bewegen', ids=['wunschg'], skala=[.42, .42, .42], dauer=.01, versatz=-.5), a('hund', pose='sitzen', pos=[-.8, -15.2, 0], blick=-8, gross=G), a('bauen', ids=['wunsch'], art='schieben', aus=[0, 0, 5], dauer=.42, versatz=.03), a('bauen', ids=['mini'], art='sofort', versatz=.45), a('fahrt', ids=['minig'], strecke='mini', von=0, bis=1, dauer=1.0, kurve='linear', versatz=.45)),
  shot('mitten im Dschungel.', 'Eine leuchtende Linie zeichnet den geplanten Weg über Fluss und Bäume', cam((-6, 0, 7), 34, 17, 37, w2=20, d2=33), a('weg', ids=['mini'], art='sofort'), a('bauen', ids=['plan'], art='poppen', dauer=.85, versatz=-.05)),
  shot('Also baust du ihm eine.', 'Der blaue Bauherr kommt, Holz und Betonklötze landen auf der Wiese', cam((2.6, -14.6, 1.5), 12, 13, 13, w2=2, d2=11.5),
    a('weg', ids=['wunsch', 'plan'], art='sofort'), a('person', id='du', pose='gehen', weg=[[6.8, -18.2, 0], [3.0, -15.9, 0]], dauer=1.6, danach='stehen', gross=M), a('bauen', ids=['holz', 'holz2', 'betonklotz'], art='fallen', dauer=.95, aus=[0, 0, 8], versatz=-.05)))
szene('Bau',
  shot('Zuerst setzt du schwere Fundamente aus Beton', 'Betonsockel fallen nacheinander in den Boden, Erde spritzt', cam((8.5, -16, .8), -40, 20, 11, ziel2=(-3, -16, .8), w2=-28, d2=12),
    a('weg', ids=['betonklotz'], art='sofort'), a('person', id='du', pose='stehen', pos=[5.2, -10.6, 0], blick=20, gross=M), a('hund', pose='stehen', pos=[-1.5, -11.4, 0], blick=20, gross=G), a('bauen', 'setzt', ids=['e_start'], art='poppen', dauer=2.1, versatz=-0.05), a('bauen', 'setzt', ids=['f_start'], art='fallen', dauer=2.1, aus=[0, 0, 7], versatz=-.4), *[erde('setzt', *P2[k][:2], versatz=-.05 + .22 * i) for i, k in enumerate(range(3, U1 - 3, 10))]),
  shot('in den weichen Dschungelboden.', 'Nah: Ein Sockel sinkt schwer in die weiche Erde', cam((*P2[53][:2], .5), 28, 13, 5.8, w2=14, d2=4.9), a('bewegen', ids=['f_start'], pos=[0, 0, .55], dauer=.01, versatz=-.02), a('bewegen', ids=['f_start'], pos=[0, 0, 0], dauer=1.15, kurve='aus', versatz=.12), erde(None, *P2[53][:2], versatz=.12), a('hund', pose='weg')),
  shot('Darauf montierst du die ersten Stützen', 'Holzstützen senken sich passgenau auf die Sockel', cam((1.0, -16, 1.6), 20, 9, 11.8, w2=33, d2=10.5), a('bauen', 'montierst', ids=['b_start'], art='schieben', aus=[0, 0, 7], dauer=1.7, versatz=-.2), a('hund', pose='sitzen', pos=[2.6, -12.8, 0], blick=-20, gross=G)),
  shot('und verbindest sie mit roten Schienen.', 'Kamera fährt an der Bahn entlang, Schienen rasten Stück für Stück ein', cam((8, -16, 2.2), -48, 17, 11.5, ziel2=(-8, -15.6, 2.3), w2=-40, d2=12.5), a('bauen', ids=['gl_start'], art='schieben', aus=[0, 0, 4], dauer=1.9), *[funken(None, P2[k], versatz=.36 + .2 * i) for i, k in enumerate(range(8, 72, 8))]))
szene('Problem',
  shot('Doch nach 30 Metern kommt der Fluss,', 'Das Gleis endet am Ufer, davor rauscht der breite Fluss', cam((-15, -10, 3), 58, 15, 17, ziel2=(-17.5, -5.5, 3.2), w2=42, d2=18), a('hund', pose='gehen', weg=[[-11, -14.2, 0], [-13.4, -10.8, 0]], dauer=1.3, danach='stehen', gross=G), a('person', id='du', pose='weg'), a('weg', ids=['holz', 'holz2'], art='sofort')),
  shot('und die Strömung reißt die nächste Stütze um.', 'Eine Stütze steht im Wasser, kippt und treibt davon', cam((-18.4, -4.4, 2.6), -26, 11, 15, w2=-38, d2=14.5, ruetteln=.5), a('bauen', ids=['flussbein'], art='schieben', aus=[0, 0, 6], dauer=.4, versatz=-.05), a('spritzer', pos=[-17.9, -4.4, -.5], menge=110, staerke=6, breite=2, gross=.2, versatz=.3), a('strahl', pos=[-15.6, -4.3, -.5], richtung=[-3.5, 0, 2.6], r=1.7, menge=80, gross=.2, dauer=4, leben=.7, laut=.05),
    a('bewegen', 'reißt', ids=['flussbein'], dreh=[0, -84, 0], pos=[-1.5, 0, -.9], dauer=.75, kurve='ein', versatz=-.1), a('bewegen', 'nächste', ids=['flussbein'], dreh=[0, -96, 14], pos=[-17, 1.2, -2.2], dauer=1.6, kurve='weich', versatz=.2), a('spritzer', 'nächste', pos=[-21.5, -4.4, -.4], menge=170, staerke=7, breite=3.4, gross=.22, versatz=.08)))
szene('Lösung',
  shot('Also baust du an beiden Ufern einen Turm', 'Zwei weiße Türme wachsen links und rechts vom Fluss Stück für Stück hoch', cam((-17.5, -4, 7), 66, 11, 31, w2=54, d2=29), a('weg', ids=['flussbein'], art='sofort'), a('person', id='du', pose='stehen', pos=[-12.6, -12.0, 0], blick=-130, gross=M), a('bauen', 'baust', ids=['turm10', 'turm11'], art='schieben', aus=[0, 0, 6], dauer=1.9, versatz=-.25)),
  shot('und hängst die Schienen', 'Schienenstücke schweben über den Fluss und schließen die Lücke', cam((-17.6, -4, 6.5), 30, 24, 20, w2=18, d2=19), a('bauen', 'hängst', ids=['gl_fluss1'], art='schieben', aus=[0, 0, 7], dauer=.95, versatz=-.2)),
  shot('an dicke Stahlseile.', 'Von unten: Seile spannen sich vom Turm zum Gleis', cam((-17.6, -6.2, 9.0), -40, -8, 14.5, w2=-30, d2=15.5), a('bauen', ids=['seile1'], art='poppen', dauer=.8, versatz=-.05), a('wackeln', 'Stahlseile', ids=['seile1'], grad=.35, tempo=5, dauer=.6)))
szene('Ausbau',
  shot('Auf der anderen Seite werden die Stützen immer höher,', 'Hinter dem Fluss wächst eine Stütze höher als die andere', cam((-17.5, 9, 6), 74, 4, 27, ziel2=(-16.5, 11, 9), w2=62, d2=31), a('hund', pose='sitzen', pos=[-13.6, 6.2, 0], blick=-120, gross=G), a('person', id='du', pose='weg'), a('bauen', ids=['e_auf', 'e_oben'], art='poppen', dauer=0.8, versatz=0.2), a('bauen', ids=['f_auf', 'f_oben'], art='fallen', aus=[0, 0, 5], dauer=.8, versatz=-.1), a('bauen', 'Seite', ids=['b_auf', 'b_oben'], art='wachsen', dauer=2.0, versatz=-.1)),
  shot('bis die Strecke 20 Meter über dem Boden liegt.', 'Schienen klettern Stück für Stück bis über die Baumkronen', cam((-17, 8, 10), -82, 7, 37, ziel2=(-15, 11, 13), w2=-66, d2=38), a('hund', pose='weg'), a('bauen', ids=['gl_auf', 'gl_oben'], art='schieben', aus=[0, 0, 6], dauer=2.2, versatz=.05)),
  shot('Eine Kette zwischen den Schienen', 'Nah: Kettenglieder legen sich zwischen die Schienen, der gelbe Wagen setzt auf', cam((*P2[U1 - 2][:2], 4.2), -44, 30, 9.5, w2=-34, d2=8.8), steht(U1 - 6), a('bauen', ids=['kette'], art='schieben', aus=[0, 0, 2.5], dauer=2.2, versatz=-.1), a('bauen', 'zwischen', ids=['wagen'], art='fallen', aus=[0, 0, 6], dauer=.55, versatz=-.1)),
  shot('zieht den Wagen nach oben.', 'Die Kette zieht den leeren Wagen über den Fluss bergauf', cam((0, 0, 1.0), -72, 6, 13.5, w2=-58, d2=12.5, folgt='wagen'), a('fahrt', ids=['wagen'], strecke='v', von=f2(U1 + 6), bis=f2(U2 + 2), dauer=1.6)),
  shot('Dahinter baust du die steile Abfahrt', 'Steile Schienen fallen hinter dem Gipfel ab', cam((0, 19, 10), -36, 10, 34, ziel2=(3, 19, 9), w2=-24, d2=32), a('bauen', ids=['e_ab'], art='poppen', dauer=0.7, versatz=-0.05), a('bauen', ids=['f_ab', 'b_ab'], art='schieben', aus=[0, 0, 5], dauer=.7, versatz=-.2), a('bauen', ids=['gl_ab'], art='schieben', aus=[0, 0, 5], dauer=1.25, versatz=.2)),
  shot('und eine große Kurve.', 'Von schräg oben: Die schräg liegende Kurve setzt sich zusammen', cam((16.5, 11, 3), 26, 40, 27, w2=12, d2=25), a('hund', pose='sitzen', pos=[13.4, 9.8, 0], blick=70, gross=G), a('bauen', ids=['e_kurve'], art='poppen', dauer=0.6, versatz=0.1), a('bauen', ids=['f_kurve', 'b_kurve'], art='schieben', aus=[0, 0, 5], dauer=.6, versatz=-.1), a('bauen', ids=['gl_kurve'], art='schieben', aus=[2, 0, 4], dauer=1.05, versatz=.1)))
szene('Problem',
  shot('Beim ersten Test ist der Wagen so schnell,', 'Mitfahrt: Der leere Wagen stürzt die Abfahrt hinunter', mit((0, 4.4, 2.6), (0, -7, .1), brennweite=19), a('hund', pose='weg'), a('fahrt', ids=['wagen'], strecke='v', von=f2('oben1') + .008, bis=f2('ab3') - .004, dauer=2.1, kurve='ein')),
  shot('dass er die Kurve nach außen drückt', 'Die Kurve kippt unter der Wucht nach außen, Sockel hinten heben ab', cam((18, 10, 3), 12, 9, 19, w2=2, d2=17.5, ruetteln=.8), a('fahrt', ids=['wagen'], strecke='raus', von=0, bis=fr - .03, dauer=1.55, kurve='linear'), a('bewegen', 'nach', ids=['kurveg'], dreh=[0, 13, 0], dauer=.8, kurve='ein', versatz=-.1), a('wackeln', 'nach', ids=['kurveg'], grad=1.2, tempo=7, dauer=1.4, achse='x'), *[erde('außen', *P2[k][:2], versatz=.08 * i) for i, k in enumerate(KK[1:5])]),
  shot('und rausfliegt.', 'Der Wagen fliegt aus der Kurve ins Gebüsch', cam((float(RE[0]) - 5, float(RE[1]) + 1.5, 2.6), 32, 10, 19, w2=24, d2=18, ruetteln=.4), a('fahrt', ids=['wagen'], strecke='raus', von=fr - .05, bis=1., dauer=.95), a('spritzer', pos=[float(RE[0]) + 1, float(RE[1]), 1.2], material='gruen', menge=150, staerke=8, breite=3, gross=.25, leben=1.6, versatz=.82)))
szene('Lösung',
  shot('Deshalb stellst du schräge Stützen dagegen', 'Die Kurve richtet sich auf, orange Stützen stemmen sich von außen dagegen', cam((18.8, 9.6, 2.4), 64, 14, 16, w2=50, d2=15), steht(6), a('person', id='du', pose='stehen', pos=[14.2, 7.4, 0], blick=60, gross=M), a('hund', pose='stehen', pos=[14.6, 10.4, 0], blick=70, gross=G), a('bewegen', ids=['kurveg'], dreh=[0, 0, 0], dauer=.7, kurve='weich', versatz=.02), a('bauen', 'stellst', ids=['schraeg_f'], art='fallen', aus=[0, 0, 4], dauer=.8), a('bauen', 'schräge', ids=['schraeg'], art='schieben', aus=[2.5, 0, 3], dauer=1.2, versatz=-.05)),
  shot('und verschraubst alles mit Querstreben.', 'Nah: Querstreben rasten zwischen den Stützen ein, Funken sprühen', cam((20, 10.6, 1.9), 96, 9, 11.5, ziel2=(20, 8.6, 1.9), w2=84, d2=11), a('bauen', 'verschraubst', ids=['quer'], art='poppen', dauer=1.35, versatz=-.15), *[funken('verschraubst', (*P2[k][:2], .8), versatz=.12 + .2 * i) for i, k in enumerate(KK[1:7])]),
  shot('Beim zweiten Test hält die Kurve.', 'Der Wagen rast durch die verstärkte Kurve und bleibt auf der Bahn', cam((17.5, 10.5, 3), -30, 16, 21, w2=-8, d2=19), a('person', id='du', pose='weg'), a('hund', pose='sitzen', pos=[13.2, 9.6, 0], blick=60, gross=G), a('fahrt', ids=['wagen'], strecke='v', von=f2('ab2') + .01, bis=f2('k2') + .008, dauer=1.95, kurve='linear')))
szene('Ausbau',
  shot('Danach schraubst du einen', 'Nah: Das erste gelbe Bogenstück wird angesetzt', cam((8.5, 3.4, 4.0), -34, 8, 11, w2=-24, d2=12), steht(6), a('hund', pose='weg'), a('bauen', ids=['loop_stuetze', 'loop_stuetze2'], art='wachsen', dauer=.7), a('bauen', ids=['gl_loop'], art='schieben', aus=[0, -3, 2], dauer=2.7, versatz=.05), funken('schraubst', P2[ix('k3') + 6], versatz=.1)),
  shot('10 Meter hohen Looping zusammen.', 'Der große gelbe Ring schließt sich Stück für Stück', cam((4, 4, 7.6), 16, 5, 28, w2=2, d2=26.5), a('hund', pose='sitzen', pos=[-3.6, 1.9, 0], blick=-150, gross=G), a('person', id='du', pose='stehen', pos=[-1.4, 2.0, 0], blick=-170, gross=M)),
  shot('Das letzte Stück hängst du wieder an Seile', 'Zwei weitere Türme entstehen am Fluss, die Schienen schweben dazwischen', cam((-10.5, -3.5, 6), 44, 15, 28, w2=32, d2=26), a('hund', pose='weg'), a('person', id='du', pose='weg'), a('bauen', ids=['e_nach'], art='poppen', dauer=0.7, versatz=0.0), a('bauen', ids=['f_nach', 'b_nach', 'gl_nach'], art='schieben', aus=[0, 0, 5], dauer=.7, versatz=-.1), a('bauen', ids=['turm20', 'turm21'], art='schieben', aus=[0, 0, 5], dauer=1.0, versatz=.05), a('bauen', 'hängst', ids=['gl_fluss2'], art='schieben', aus=[0, 0, 5], dauer=.95, versatz=.0)),
  shot('über den Fluss', 'Von oben: Die Seile spannen sich von den Türmen zu den Schienen über dem Wasser', cam((-11.2, -4.4, 3.6), 78, 46, 18, w2=90, d2=17), a('bauen', ids=['seile2'], art='poppen', dauer=.62, versatz=-.2)),
  shot('und verbindest es mit dem Start.', 'Das letzte rote Schienenstück rastet am Anfang ein, die Runde ist geschlossen', cam((10, -14.5, 2.0), -14, 19, 21, ziel2=(12.5, -15.8, 2.2), w2=-26, d2=9.5), a('hund', pose='stehen', pos=[10.8, -18.3, 0], blick=150, gross=G), steht('v2'), a('bauen', ids=['e_heim'], art='poppen', dauer=0.95, versatz=-0.05), a('bauen', ids=['f_heim', 'b_heim', 'gl_heim'], art='schieben', aus=[0, 0, 4], dauer=.95, versatz=-.15), a('bauen', 'Start', ids=['gl_schluss'], art='schieben', aus=[0, 0, 3.5], dauer=.4, versatz=-.12), funken('Start', P2[-1], versatz=.24), funken('Start', P2[-6], versatz=.28)),
  shot('Dazu kommt ein Bahnhof mit gestreiftem Dach.', 'Bahnsteig, Pfosten und rot-weißes Dach setzen sich zusammen', cam((5, -18.2, 3), 24, 14, 22, w2=10, d2=19), a('hund', pose='gehen', weg=[[-1.5, -22.4, 0], [1.6, -21.8, 0]], dauer=1.3, danach='sitzen', blick_danach=40, gross=G), a('bauen', ids=['treppe', 'bahnhof'], art='fallen', aus=[0, 0, 6], dauer=1.7, versatz=.05)))
szene('Finale',
  shot('Das Ergebnis: 240 Meter Achterbahn,', 'Zum ersten Mal die ganze Bahn von oben, mitten im grünen Dschungel', cam((-2, -4, 6), -34, 17, 44, ziel2=(0, 2, 6), w2=-18, h2=27, d2=57), steht('v2'), a('hund', pose='sitzen', pos=[-4.8, -19.6, 0], blick=40, gross=G)),
  shot('quer durch den Dschungel.', 'Tief am Fluss: Seilbrücken, Berg und Looping hintereinander', cam((-7, 1, 7.5), 72, 6, 39, w2=60, d2=37)),
  shot('Dein Hund steigt ein,', 'Der Hund springt vom Bahnsteig in den gelben Wagen', cam((2.4, -16.3, 3.1), 170, 17, 10, w2=158, d2=8.8), steht(27), a('hund', pose='springen', weg=[[4.6, -18.2, 1.7], [float(P2[27][0]), -16, 2.5]], bogen=1.3, dauer=.62, danach='sitzen', gross=G, blick_danach=-90, versatz=.05), a('hund', **sitzt, versatz=.70)),
  shot('fährt über die Baumkronen,', 'Mitfahrt über den Gipfel, der Dschungel liegt tief unten', mit((1.5, 4.6, 2.9), (-.2, -6, .8), brennweite=19), a('hund', **sitzt), a('fahrt', ids=['wagen'], strecke='v', von=f2('oben0') - .02, bis=f2('ab0') - .012, dauer=1.6)),
  shot('rast in die Tiefe,', 'Von vorn: Der Hund stürzt mit wehenden Ohren die Abfahrt hinunter', mit((-1.0, -4.6, 2.2), (0, .9, 1.35), brennweite=20), a('fahrt', ids=['wagen'], strecke='v', von=f2('ab0') - .012, bis=f2('ab3'), dauer=1.4, kurve='ein')),
  shot('durch die Kurve', 'Der Wagen schießt durch die verstärkte Kurve', cam((0, 0, .6), 70, 9, 10.5, w2=44, d2=9.5, folgt='wagen'), a('fahrt', ids=['wagen'], strecke='v', von=f2('k0') - .012, bis=f2('k2') + .004, dauer=.95)),
  shot('und kopfüber durch den Looping.', 'Wagen und Hund stehen im gelben Looping auf dem Kopf', cam((4, 4.2, 8.0), -24, 3, 21.5, w2=-8, d2=19.5), a('fahrt', ids=['wagen'], strecke='v', von=f2('l0') - .01, bis=f2('l8') + .004, dauer=1.75)),
  shot('Fertig ist seine Achterbahn.', 'Der Wagen kommt über die Seilbrücke zurück, dahinter die ganze Bahn', cam((-10, -9, 4), 24, 10, 17, ziel2=(0, 0, 7), w2=10, h2=17, d2=52), a('fahrt', ids=['wagen'], strecke='v', von=f2('n2'), bis=f2('h1'), dauer=3.9, kurve='aus')))

VERW = [t['id'] for t in T if t.get('gruppe') in ('bahn', 'kurveg') and t['id'] not in ('flussbein', 'plan')]
json.dump(dict(format='bau', titel='Dein Hund will eine Achterbahn mitten im Dschungel', idee='Fluss und Fliehkraft: zwei echte Bauprobleme, bis die Achterbahn einmal quer durch den Dschungel führt.',
    beschreibung='240 Meter Achterbahn mitten im Dschungel, vom ersten Fundament bis zum Looping. 🎢🐶 #Achterbahn #Hund #Dschungel #Bauen #Animation', thema='Achterbahn mitten im Dschungel', wunsch='Achterbahn mitten im Dschungel', umgebung='dschungel', seed=4, nachlauf=2.6, farben=dict(rot=[.88, .025, .02], orange=[1., .22, .0], gelb=[1., .62, .0], holz_hell=[.82, .46, .16], beton=[.62, .61, .58], stahl=[.86, .88, .90]), freiflaeche=33, fluss=dict(y=-4.2, breite=7.0, tief=1.9), hauptobjekt=VERW,
    fakten=['Fundamente, Kettenlift, geneigte Kurven und Querstreben gibt es bei echten Achterbahnen: belegt', 'Maße und Bauzeit sind erfunden'],
    strecken=dict(v=dict(punkte=rl(P2), oben=rl(O2)), raus=dict(punkte=rl(RP), oben=rl(RO)), mini=dict(punkte=rl(MW + MO), oben=rl(WO[8:-7]))),
    personen=[dict(id='du', art='mann', palette=1)],
    gruppen=dict(bahn={}, kurveg=dict({'in': 'bahn'}, pos=list(KP)), wagen={'in': 'bahn'}, minig={}, wunschg=dict(pos=MO.tolist())), teile=T, szenen=SZ), open(pathlib.Path(__file__).parent / 'projekt.json', 'w'), ensure_ascii=False)
print(len(T), 'Teile', sum(len(s['einstellungen']) for s in SZ), 'Einstellungen', 'Strecke', round(len(P2) * .4), 'm', 'Ufer', [P2[k].round(1).tolist() for k in (U1, U2, U3, U4)], 'Ende Flug', RE.round(1))
