"""Bauplan zu Video 010 „Hotel für Einbrecher" (erzeugt projekt.json). Aufruf im Systemordner: python projekte/010.../bauplan.py"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import numpy as np
from bcc.blender.teile import glaetten
G, M, HE, W, Y0 = 1.7, 1.3, 3.3, 3.5, 3.5                 # Hund, Menschen, Etagenhöhe, Zimmerbreite, Hausfront
T, SZ = [], []
def teil(id, form, pos=(0, 0, 0), gruppe='welt', **k): T.append(dict(id=id, form=form, pos=[round(float(x), 3) for x in pos], gruppe=gruppe, **k))
def szene(rolle, *E): SZ.append(dict(nr=len(SZ) + 1, rolle=rolle, einstellungen=list(E)))
def shot(text, bild, kamera, *A):
    flach = lambda x: [z for y in x for z in flach(y)] if isinstance(x, (list, tuple)) else [x]
    return dict(text=text, bild=bild, kamera=kamera, aktionen=flach(A))
def a(aktion, wort=None, **k): return dict(aktion=aktion, **({'wort': wort} if wort else {}), **k)
def cam(ziel, w, h, d, ziel2=None, w2=None, h2=None, d2=None, **k):
    r = dict(ziel=[round(float(x), 2) for x in ziel], winkel=w, hoehe=h, abstand=d, **k)
    for n, v in (('ziel_ende', ziel2 and [round(float(x), 2) for x in ziel2]), ('winkel_ende', w2), ('hoehe_ende', h2), ('abstand_ende', d2)):
        if v is not None: r[n] = v
    return r
rl = lambda A: [[round(float(x), 3) for x in p] for p in A]
fest = dict(von_anfang=True, bestand=True)
X = [(i - 2) * W for i in range(5)]
def bau(ids, wort=None, d=.9, v=-.1, art='fallen', aus=(0, 0, 6), **k): return a('bauen', wort, ids=ids, art=art, aus=list(aus), dauer=d, versatz=v, **k)
def ton(art, wort=None, d=.6, v=0.): return a('ton', wort, art=art, dauer=d, versatz=v)

# ---------------------------------------------------------------- Einbrecher: 20 Gruppen mit Figur, Mütze, Maske und Sack
N = 20; WEG = [0., 0., -60.]; MITSACK = [0, 1, 2, 3, 4, 5, 6, 7]
for n in MITSACK: teil(f'sack{n}', 'sack', (.36, .30, 1.42), f'g{n}', r=.40, **fest)
teil('knochenrest', 'hundeknochen', (.36, .30, 2.36), 'g1', l=.75, r=.075, dreh=[0, 72, 90], **fest)      # Hinweis für aufmerksame Zuschauer: Im Sack steckt ein Knochen
def setz(n, pos, rot=0., lean=0., wort=None, v=-.05): return a('bewegen', wort, ids=[f'g{n}'], pos=[round(float(x), 3) for x in pos], dreh=[lean, 0, rot], dauer=.001, versatz=v)
def pose(n, p, wort=None, v=-.05, tempo=1.): return a('person', wort, id=f'e{n}', pose=p, pos=[0, 0, 0], gruppe=f'g{n}', gross=M, tempo=tempo, versatz=v)
def weg(L): return [setz(n, WEG, v=-.06) for n in L]
def geh(n, p0, p1, d, v=0., tempo=1.3, wort=None):
    r = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])) + 90
    return [setz(n, p0, r, 0, wort, v - .05), pose(n, 'gehen', wort, v - .04, tempo), a('bewegen', wort, ids=[f'g{n}'], pos=[round(float(x), 3) for x in p1], dauer=d, kurve='linear', versatz=v)]
def steh(n, pos, rot=0., wort=None, v=-.05): return [setz(n, pos, rot, 0, wort, v), pose(n, 'stehen', wort, v)]
def sackda(L, an): return a('bewegen', ids=[f'sack{n}' for n in L] + (['knochenrest'] if 1 in L else []), skala=1. if an else .001, dauer=.001, versatz=-.05)
def zitter(L, wort=None, d=1.6, grad=7, tempo=2.4, v=0., achse='y'): return [a('wackeln', wort, ids=[f'g{n}'], grad=grad * (1 if n % 2 else -1), tempo=tempo + .13 * (n % 5), dauer=d, achse=achse, versatz=v) for n in L]

# ---------------------------------------------------------------- Hotel
PL = [[(-3.4, 4, .2), (-3.4, 4, 3.), (-3.4, 4, 6.2), (0, 4, 6.2), (3.4, 4, 6.2), (3.4, 4, 3.), (3.4, 4, .2)]] + [[(-3.4, 4, z), (0, 4, z), (3.4, 4, z)] for z in (1.7, 3.2, 4.7)]
PLAN = [f'plan{i}' for i in range(4)]
for i, P in enumerate(PL): teil(PLAN[i], 'planlinie', punkte=rl(np.array([np.array(p) + (np.array(q) - np.array(p)) * u for p, q in zip(P, P[1:]) for u in np.linspace(0, 1, 9)[:-1]] + [P[-1]])), r=.05, material='lampe_s')
teil('tueren', 'hoteltuer', (0, Y0, .2))
for k in range(4):
    teil(f'etage{k}', 'etage', (0, Y0, k * HE), gang=k > 0)
    if k: teil(f'tueren{k}', 'hoteltuer', (0, Y0, k * HE + .2))
    teil(f'scheiben{k}', 'zimmerglas', (0, Y0 - .02, k * HE + .2))
    teil(f'seile{k}', 'bettseile', (0, 0, (k + 1) * HE - .02), orte=[[x + .5, Y0 + 1.6] for x in X], l=1.0)
    for i, x in enumerate(X):
        teil(f'altbett{k * 5 + i}', 'bett', (x + .5, Y0 + 1.6, k * HE + .22), material=('orange', 'gruen', 'gelb')[(k + i) % 3]); teil(f'bett{k * 5 + i}', 'bett', (x + .5, Y0 + 1.6, k * HE + .22), material=('rot', 'gelb', 'tuerkis')[(k * 2 + i) % 3])
teil('dach', 'flachdach', (0, Y0, 4 * HE)); DZ = 4 * HE + .35; teil('schild', 'hotelschild', (-1.2, Y0 + 4.3, DZ), g=.70)
teil('treppe', 'aussentreppe', (-10.75, Y0, 0), 'treppeg')
EX, EY = 5.0, -2.2
teil('empfang', 'empfang', (EX, EY, 0)); teil('klingel', 'tischklingel', (EX - .55, EY - .12, 1.11), skala=1.25)
ALT = [f'altbett{i}' for i in range(20)]; NEU = [f'bett{i}' for i in range(20)]; SEILE = [f'seile{k}' for k in range(4)]; SCH = [f'scheiben{k}' for k in range(4)]
def bettpos(i, dz=0.): return (X[i % 5] + .5, Y0 + 1.6 - 1.15, (i // 5) * HE + .22 + .66 + .16 + dz)
# ---------------------------------------------------------------- Rutsche: gemeinsamer Anfang, alte Kurve zur Straße, neue Kurve zur Polizei
J = (14.6, -.8, 10.6); VOR = [(6.2, 5.2, DZ + .35), (8.9, 5.2, DZ - .1), (12.2, 4.4, 12.4), (14.4, 2., 11.5), J]
ALTK = [J, (16.8, -2.9, 9.4), (20.3, -2.6, 7.8), (22.6, .6, 6.2), (21.2, 4.2, 4.7), (17.6, 4.6, 3.3), (15.4, 2., 2.0), (15.0, -1.4, .95), (15.0, -4.4, .55)]
ZX, ZY = 15., -20.; NEUK = [J, (14.2, -4.4, 9.5), (13.3, -8.4, 7.9), (13.6, -12., 6.), (14.9, -15., 4.), (15., -17.6, 2.3), (15., -19.4, 1.25)]
def kurve(A, B, n=22): P = glaetten(A + B[1:], n); return P
PA, PN = kurve(VOR, ALTK), kurve(VOR, NEUK); nj = 22 * (len(VOR) - 1)
bl = lambda P: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); SA, SN = bl(PA), bl(PN)
fa = lambda i: round(float(SA[i] / SA[-1]), 4); fn = lambda i: round(float(SN[i] / SN[-1]), 4)
aus = lambda P, i, j, n: rl(P[i:j + 1][np.unique(np.linspace(0, j - i, n).round().astype(int))])
teil('rutsche1', 'rutsche', punkte=aus(PA, 0, nj, 9), r=.85, material='orange'); teil('rutsche2', 'rutsche', punkte=aus(PA, nj, len(PA) - 1, 17), r=.85, material='orange')
m1 = nj + 22 * 2; teil('neu1', 'rutsche', punkte=aus(PN, nj, m1, 5), r=.85, material='gelb'); teil('neu2', 'rutsche', punkte=aus(PN, m1, len(PN) - 1, 9), r=.85, material='gelb')
hoch = lambda P, i: [round(float(P[i][0]), 2), round(float(P[i][1]), 2), round(float(P[i][2]) - .04, 2)]
teil('stuetzen1', 'rutschstuetzen', orte=[hoch(PA, 22 * 2 + 8), hoch(PA, nj + 22 * 3), hoch(PA, nj + 22 * 4 + 12)]); teil('stuetzen2', 'rutschstuetzen', orte=[hoch(PN, nj + 22 * 1 - 4), hoch(PN, nj + 22 * 3 + 6)])
teil('weiche', 'weiche', (12.9, -.2, 10.6), skala=1.5); teil('klappe', 'kiste', (15.75, -1.9, 10.1), b=1.7, t=.16, h=1.5, material='rot', dreh=[0, 0, 48]); teil('weichenfuss', 'rutschstuetzen', orte=[[12.9, -.2, 10.6]])
teil('kletterseil', 'seil', a=[-8.95, 1.5, 0.2], b=[-8.95, 1.5, DZ + .3], r=.06, material='holz_hell')
teil('zelle', 'zelle', (ZX, ZY, 0), b=9, t=7.4, h=4.2)
teil('beutesack', 'sack', (0, 0, 0), 'beuteg', r=.62); teil('knochen', 'hundeknochen', (0, 0, 1.5), 'beuteg', l=1.15, r=.12); HX, HY = 6.6, -14.4
teil('knochen2', 'hundeknochen', (HX, HY - .60 * G, 1.47), l=1.05, r=.095)
for n in range(6): teil(f'raub{n}', 'bett', (0, .1, 2.42), f'g{n}', material=('orange', 'gruen', 'gelb')[n % 3])
for i, (x, y, z) in enumerate([(-6.4, 1.2, 2.2), (-2.9, 1.2, 5.4), (.6, 1.2, 8.7), (4.1, 1.2, 2.2), (7.6, 1.2, 12.0), (-6.4, 1.2, 8.7), (4.1, 1.2, 8.7)]): teil(f'zzz{i}', 'schlafz', (x, y, z), g=1.0)

# ---------------------------------------------------------------- Ort: Marktplatz einer kleinen Altstadt, Baulücke zwischen den Häusern, Polizei schräg gegenüber
nb = [0]
def boden(x0, x1, y0, y1, m, dz=.04, **k): nb[0] += 1; teil(f'boden{nb[0]}', 'bodenflaeche', x0=x0, x1=x1, y0=y0, y1=y1, material=m, dz=dz, **fest, **k)
boden(-130, 130, -12.2, -4.2, 'strasse', .03); boden(-130, 130, -8.35, -8.15, 'strasse', .05, streifen=['weiss', 2.6], quer='x'); boden(-130, 130, -5, -3.2, 'beton', .10); boden(-130, 130, -13.4, -11.5, 'beton', .10)
boden(-14.4, 25.6, -3.2, 30, 'kies', .05); boden(-130, -14.4, -3.2, 30, 'pflaster', .06); boden(25.6, 130, -3.2, 30, 'pflaster', .06); boden(-70, 130, -62, -13.4, 'pflaster', .06)
H = [(-19.2, 4.2, 0, 'putz', 11., 'ziegel', 'gruen', 9.4), (-28.8, 4.2, 0, 'weiss', 9.6, 'grau', 'rot', 9.4), (-38.4, 4.2, 0, 'stoff', 12., 'ziegel', 'gelb', 9.4), (-48., 4.2, 0, 'klinker', 10., 'grau', 'gruen', 9.4), (-57.6, 4.2, 0, 'putz', 11.4, 'ziegel', 'rot', 9.4),
     (30.6, 4.2, 0, 'stoff', 11.6, 'ziegel', 'rot', 9.4), (40.2, 4.2, 0, 'putz', 10., 'grau', 'gruen', 9.4), (49.8, 4.2, 0, 'weiss', 12., 'ziegel', 'gelb', 9.4), (59.4, 4.2, 0, 'klinker', 10.6, 'grau', 'gruen', 9.4), (69., 4.2, 0, 'putz', 11.4, 'ziegel', 'rot', 9.4),
     (40.5, -18.4, 180, 'weiss', 10.4, 'ziegel', 'gelb', 9.4), (50.1, -18.4, 180, 'putz', 11.8, 'grau', 'rot', 9.4), (59.7, -18.4, 180, 'stoff', 10., 'ziegel', 'gruen', 9.4)]
for i, x in enumerate(np.arange(-46, 40, 9.7)): H.append((x, -58, 180, ('putz', 'weiss', 'stoff', 'klinker')[i % 4], (10.4, 11.8, 9.8, 12.2)[i % 4], ('ziegel', 'grau')[i % 2], ('rot', 'gruen', 'gelb')[i % 3], 9.5))
for i, y in enumerate((-22, -31.7, -41.4)): H.append((-60, y, 90, ('stoff', 'putz', 'weiss')[i], (11., 12., 10.2)[i], ('grau', 'ziegel')[i % 2], ('gelb', 'rot', 'gruen')[i], 9.4))
for i, x in enumerate(np.arange(-52, 62, 10.4)): H.append((x, 36, 180, ('weiss', 'putz', 'klinker', 'stoff')[i % 4], (11.4, 9.8, 12., 10.6)[i % 4], ('ziegel', 'grau')[i % 2], 'gruen', 10.))
for i, (x, y, w, m, h, dm, la, b) in enumerate(H): teil(f'altstadt{i}', 'stadthaus', (x, y, 0), dreh=[0, 0, w], b=b, h=h, material=m, dach_material=dm, laden=la, **fest)
teil('polizei', 'polizeiwache', (26.4, -21.4, 0), dreh=[0, 0, -90], b=15, t=9, h=8.4, **fest)
teil('brunnen', 'brunnen', (-13, -27, 0), r=2.6, **fest); teil('briefkasten', 'gartendinge', (-13.6, -2.6, 0), art='briefkasten', **fest); teil('tonnen', 'gartendinge', (24, 7, 0), art='tonnen', **fest)
for i, (x, y) in enumerate([(-25, -4.0), (30, -4.0), (-36, -12.4), (38, -12.4)]): teil(f'laterne{i}', 'laterne', (x, y, .1), h=5.2, **fest)
for i, (x, y, h) in enumerate([(-22, -20, 7.5), (-22, -34, 8), (-6, -36, 7.5), (5, -37, 8), (-34, -28, 8.5), (-44, -18, 7.5), (-10, 17, 8), (4, 19, 9), (17, 17, 8), (23, 12, 6.5)]): teil(f'baum{i}', 'baum', (x, y, 0), h=h, seed=i + 1, von_anfang=True)
for i, (x, y) in enumerate([(-16.8, -21.5), (-9, -21.8), (-18.4, -30)]): teil(f'bank{i}', 'deck', (x, y, .42), b=2.2, t=.6, h=.1, **fest)
AUTO = [(-34, -6.1, 'rot'), (-27.5, -6.1, 'weiss'), (-21, -6.1, 'gruen'), (-29, -10.4, 'gelb'), (-22.5, -10.4, 'grau')]; LACK = dict(rot='l_rot', weiss='plastik', gruen='l_gruen', gelb='l_gelb', grau='metall_c')
for i, (x, y, m) in enumerate(AUTO): teil(f'wagen{i}', 'pkw', (0, 0, 0), f'c{i}', lack=LACK[m], **fest)
CD = [(-6.6, Y0 + 2.0, DZ + .02), (-4.2, Y0 + 2.0, DZ + .02), (-1.8, Y0 + 2.0, DZ + .02), (.6, Y0 + 2.0, DZ + .02), (-3.0, Y0 + 2.0, DZ + 1.52)]

# ---------------------------------------------------------------- Szenen
hund = lambda pose, pos, blick=0, wort=None, v=-.05, **k: a('hund', wort, pose=pose, pos=list(pos), blick=blick, gross=G, versatz=v, **k)
anfang = [pose(n, 'stehen', v=-1) for n in range(N)] + [setz(n, WEG, v=-1) for n in range(N)] + [a('bewegen', ids=NEU, pos=[0, 0, 1.72], dauer=.001, versatz=-1)]
du = lambda pos, blick, wort=None, v=-.05, **k: a('person', wort, id='du', pose='stehen', pos=list(pos), blick=blick, gross=M, versatz=v, **k)
du_weg = a('person', id='du', pose='weg', versatz=-.05)

szene('Wunsch',
  shot('Dein Hund will ein Hotel für Einbrecher.', 'Der Hund sitzt auf dem leeren Platz, hinter ihm schleichen drei Einbrecher mit Säcken vorbei, eine Leuchtlinie zeigt das geplante Hotel', cam((-.3, 0, 1.55), -12, 8, 10.2, w2=-3, d2=9.4), anfang, hund('sitzen', (-1.1, -1.4, .06), 14, v=-1),
       geh(0, (-1.2, 1.0, .06), (-4.2, 1.0, .06), 1.9), geh(1, (1.6, 1.1, .06), (-1.4, 1.1, .06), 1.9), geh(2, (4.2, .9, .06), (1.2, .9, .06), 1.9), bau(PLAN, 'Hotel', .7, -.1, 'poppen')),
  shot('Also stellst du fünf Türen ohne Schloss auf den leeren Platz.', 'Fünf rote Türen fallen eine nach der anderen auf den leeren Platz, daneben der blaue Bauherr', cam((0, 2.6, 1.6), 14, 11, 23, w2=5, d2=21.5), weg([0, 1, 2]), bau(['tueren'], 'stellst', 1.7, .1), hund('sitzen', (3.4, -.9, .06), 20), du((-4.6, .2, .06), 165)))
szene('Bau',
  shot('Warum er das will, verrät er nicht.', 'Der Hund groß im Bild, hinter ihm schleicht ein Einbrecher durch eine der Türen', cam((3.3, -.6, 1.2), -22, 7, 5.9, w2=-14, d2=5.4), hund('sitzen', (3.4, -.9, .06), -10), geh(1, (5.4, 1.7, .06), (2.3, 2.3, .06), 1.5), du_weg, a('weg', ids=PLAN, art='sofort')),
  shot('Dahinter baust du vier Etagen mit 20 Zimmern,', 'Vier Etagen mit offenen Zimmern fallen nacheinander aufeinander', cam((0, 5, 6.1), -26, 9, 34, w2=-14, d2=36), weg([1]), bau(['etage0'], 'baust', .55, -.25), bau(['etage1', 'tueren1'], 'vier', .6, -.1), bau(['etage2', 'tueren2'], 'Etagen', .6, 0), bau(['etage3', 'tueren3'], '20', .6, -.05), hund('stehen', (-3.6, -2.2, .06), 160)),
  shot('in jedes Zimmer kommt ein weiches Bett,', 'In jedes Zimmer schiebt sich ein buntes Bett', cam((-.4, 4, 4.3), 15, 6, 14.5, w2=5, d2=14), bau(ALT, 'jedes', 1.5, -.05, 'schieben', (0, -5, .8))),
  shot('und außen führt eine Treppe nach oben.', 'Außen wächst eine gelbe Zickzacktreppe bis zum Dach', cam((-9.2, 3.5, 5.4), -20, 8, 26, w2=-12, d2=26), bau(['treppe'], 'außen', 1.2, -.1, 'wachsen'), du((-13.4, .2, .06), 150)),
  shot('Aufs Dach stellst du ein riesiges Schild.', 'Das Dach fällt auf das Haus, darauf das riesige Schild HOTEL', cam((-.8, 5, 14.6), 14, 6, 27, w2=5, d2=26), du_weg, bau(['dach'], 'Dach', .55, -.2), bau(['schild'], 'riesiges', .7, -.1)),
  shot('Am Abend ist jedes Zimmer voll.', 'Abendlicht, in jedem Zimmer steht ein Einbrecher, der Hund sitzt vor dem Hotel', cam((0, 3, 5.6), -10, 7, 22, w2=-2, d2=21), a('licht', stimmung='abend_ruhig', dauer=.01, versatz=-.05), [steh(i, (X[i % 5] + .55, Y0 - .55, (i // 5) * HE + .22 if i > 4 else .06), (i * 37) % 50 - 25) for i in range(20)], sackda(MITSACK, False), zitter(range(20), d=1.8, grad=5, tempo=1.1), hund('sitzen', (1.2, -2.6, .06), 10)))
szene('Problem',
  shot('Doch am Morgen sind alle Betten weg,', 'Morgens verschwindet ein Bett nach dem anderen, die Zimmer sind leer', cam((-.4, 4, 4.4), 20, 8, 18, w2=10, d2=17), a('licht', stimmung='tag', dauer=.01, versatz=-.05), weg(range(20)), [a('weg', 'sind', ids=ALT[k * 5:k * 5 + 5], art='schrumpfen', dauer=.3, versatz=-.1 + .17 * (3 - k)) for k in range(4)], hund('stehen', (-2.6, -1.6, .06), 170)),
  shot('denn die Gäste haben sie mitgenommen.', 'Sechs Einbrecher marschieren mit den Betten auf dem Kopf die Straße entlang', cam((-2.8, -7.6, 1.3), -58, 9, 11.5, ziel2=(-4.8, -7.6, 1.3), w2=-50, d2=11), [geh(n, (1.4 + 2.9 * n - 3.4, -7.6 + .5 * (n % 2), .05), (1.4 + 2.9 * n - 6.6, -7.6 + .5 * (n % 2), .05), 1.8, tempo=1.5) for n in range(6)], bau([f'raub{n}' for n in range(6)], None, .01, -.05, 'sofort')))
szene('Lösung',
  shot('Also hängst du neue Betten an die Decke,', 'Neue Betten werden an goldenen Seilen unter die Zimmerdecke gehängt', cam((.4, 4, 4.6), -16, 2, 13, w2=-7, d2=12.5), weg(range(6)), a('weg', ids=[f'raub{n}' for n in range(6)], art='sofort'), bau(SEILE, 'hängst', .5, 0, 'wachsen'), bau(NEU, 'neue', 1.1, -.1, 'schieben', (0, -5, 0))),
  shot('und nur zum Schlafen fahren sie nach unten.', 'Die Betten fahren mit den schlafenden Einbrechern an den Seilen nach unten', cam((.4, 4, 7.6), 14, 11, 12, w2=6, d2=11.5), a('licht', stimmung='abend_ruhig', dauer=.01, versatz=-.05), [[setz(i, bettpos(i, 1.72), 0, -90), pose(i, 'stehen')] for i in range(20)],
       a('bewegen', 'fahren', ids=NEU, pos=[0, 0, 0], dauer=.8, versatz=-.25), a('bewegen', 'fahren', ids=SEILE, skala=[1, 1, 2.72], dauer=.8, versatz=-.25), [a('bewegen', 'fahren', ids=[f'g{i}'], pos=[round(float(x), 3) for x in bettpos(i)], dauer=.8, versatz=-.25) for i in range(20)]))
ZZ = [f'zzz{i}' for i in range(7)]
HAEUSER = ['altstadt0', 'altstadt1', 'altstadt2']
szene('Problem',
  shot('Doch 20 Einbrecher schnarchen so laut,', 'Alle liegen in den Betten, große Z steigen auf, der Hund kann nicht schlafen', cam((0, 1.5, 3.6), -16, 7, 16, w2=-8, d2=15), bau(ZZ, 'Einbrecher', .8, -.1, 'poppen'), [a('wackeln', ids=[z], grad=12, tempo=1.1, dauer=5, achse='y') for z in ZZ], ton('schnarchen', None, 2.0, .1), hund('stehen', (.6, -2.4, .06), 200)),
  shot('dass die ganze Straße wackelt.', 'Häuser, Laternen und Autos der ganzen Straße wackeln', cam((-20, -2, 4.6), 24, 13, 27, w2=14, d2=26, ruetteln=1.1), [a('wackeln', ids=[h], grad=4.2 * (1 if i % 2 else -1), tempo=3.1 + .3 * i, dauer=2.6, achse='y') for i, h in enumerate(HAEUSER)], a('wackeln', ids=['laterne0'], grad=9, tempo=3.4, dauer=2.4, achse='y'), [a('wackeln', ids=[f'c{i}'], grad=5, tempo=3.6 + .3 * i, dauer=2.4, achse='y') for i in range(5)], ton('schnarchen', None, 1.6, .0)))
szene('Lösung',
  shot('Darum setzt du vor jedes Zimmer eine dicke Scheibe,', 'Dicke Glasscheiben schieben sich Etage für Etage vor die Zimmer', cam((-1, 3, 4.8), -34, 6, 17, w2=-24, d2=16), a('weg', 'Zimmer', ids=ZZ, art='schrumpfen', dauer=.4), [bau([s], 'setzt', .6, .1 + .35 * i, 'schieben', (7, -1.5, 0)) for i, s in enumerate(SCH)], hund('stehen', (-4.6, -1.8, .06), 150)),
  shot('und draußen ist es still.', 'Der Hund liegt vor dem Hotel und schläft', cam((1.2, -1.6, .6), 20, 10, 8.2, w2=12, d2=7.8), hund('schlafen', (1.2, -2.2, .06), 70)))
szene('Problem',
  shot('Dann bellt dein Hund die Gäste an,', 'Der Hund springt auf vier Einbrecher zu, sie zucken zurück', cam((1.6, -1.2, 1.1), -28, 9, 10.4, w2=-20, d2=9.8), a('licht', stimmung='tag', dauer=.01, versatz=-.05), weg(range(20)), hund('stehen', (-1.6, -1.9, .06), 90), a('hund', 'bellt', pose='springen', weg=[[-1.6, -1.9, .06], [-.6, -1.9, .06]], bogen=.35, blick=90, dauer=.35, gross=G, versatz=0, danach='stehen'),
       [steh(n, (1.7 + 1.15 * k, (-2.2, -.9, -1.9, -.8)[k], .06), -90) for k, n in enumerate((8, 9, 10, 11))], [a('bewegen', 'bellt', ids=[f'g{n}'], pos=[2.7 + 1.2 * k, (-2.2, -.9, -1.9, -.8)[k], .06], dauer=.35, kurve='ruck', versatz=.08) for k, n in enumerate((8, 9, 10, 11))], zitter((8, 9, 10, 11), 'bellt', 1.4, 9, 3.2, .1, 'x'), ton('bellen', 'bellt', .9)),
  shot('und alle rennen vor Angst aufs Dach.', 'Alle 20 Einbrecher rennen auf dem Dach zusammen, unten steht klein der Hund', cam((-1.0, 2.5, 14.6), -14, 20, 23, w2=-6, d2=22), hund('stehen', (-2, -5.4, .1), 180), [geh(n, (-11.5 - .7 * (n % 10), Y0 - .7 + 1.7 * (n // 10), DZ), (-7.4 + 1.42 * (n % 10), Y0 - .7 + 1.7 * (n // 10), DZ), 1.25, 0, 2.2) for n in range(20)]))
QU = (12, 13, 14, 15)
szene('Lösung',
  shot('Deshalb baust du ihm einen Empfang mit Klingel,', 'Vor dem Hotel entsteht ein Empfangstresen mit Dach und goldener Klingel, der Hund sitzt dahinter', cam((EX, EY, 1.4), -24, 9, 10.5, w2=-14, d2=9.8), weg(range(20)), bau(['empfang'], 'baust', .7, -.15), bau(['klingel'], 'Klingel', .4, -.1, 'fallen', (0, 0, 2.5)), hund('sitzen', (EX, EY + 1.05, .57), 0, 'Empfang', 0), hund('stehen', (EX - 3.4, EY + .6, .06), 60)),
  shot('und jetzt gibt er jedem Gast die Pfote.', 'Einbrecher stehen Schlange, der Hund hebt am Tresen die Pfote', cam((EX + .1, EY - .6, 1.35), -48, 9, 6.6, w2=-38, d2=6.2), hund('pfote', (EX, EY + .95, .57), 0), steh(QU[0], (EX - .1, EY - 1.15, .10), 180), [geh(n, (EX + .2 + 1.5 * k, EY - 1.3, .1), (EX - .1 + 1.25 * k, EY - 1.3, .1), .9, 0, .8) for k, n in enumerate(QU) if k], [steh(n, (EX - .1 + 1.25 * k, EY - 1.3, .1), 90, None, .92) for k, n in enumerate(QU) if k], zitter(QU[:1], 'Pfote', 1.0, 6, 2.2, -.5, 'x')))
TR = [(-11.9, 2.4), (-9.6, 2.4), (-11.9, 8.4), (-9.6, 8.4)]
szene('Problem',
  shot('In der Nacht klauen vier Gäste die Treppe,', 'Vier Einbrecher tragen die ganze Treppe über dem Kopf weg', cam((-10.8, .5, 5.2), -30, 9, 25, ziel2=(-11.2, -2.4, 5.2), w2=-20, d2=24), a('licht', stimmung='abend_ruhig', dauer=.01, versatz=-.05), weg(QU), hund('schlafen', (EX, EY + .95, .57), 90),
       a('bewegen', ids=['treppeg'], pos=[0, 0, 2.42], dauer=.35, versatz=0.), a('wackeln', ids=['treppeg'], grad=1.6, tempo=2.2, dauer=4, achse='y', versatz=.3), a('bewegen', ids=['treppeg'], pos=[-.6, -5.6, 2.42], dauer=2.0, kurve='linear', versatz=.4),
       [steh(16 + k, (x, y, .06), 0) for k, (x, y) in enumerate(TR)], [geh(16 + k, (x, y, .06), (x - .6, y - 5.6, .06), 2.0, .4, 1.6) for k, (x, y) in enumerate(TR)]),
  shot('und oben kommt keiner mehr herunter.', 'Vom Dach schauen die Einbrecher ratlos in die Tiefe, die Treppe ist weg', cam((-6.4, 2.4, 13.0), -56, 30, 15, w2=-46, d2=14), weg(range(16, 20)), a('weg', ids=['treppe'], art='sofort'), [steh(n, (-8.3 + .9 * (k // 6), 2.0 + 1.05 * (k % 6), DZ), -90 if k < 6 else -70) for k, n in enumerate(range(12))], zitter(range(12), None, 2.0, 11, 1.4, .1, 'x')))
szene('Lösung',
  shot('Dafür baust du eine lange Rutsche', 'Am Dach entsteht Stück für Stück eine orange Rutsche', cam((9, 2, 7.6), 8, 10, 36, w2=-2, d2=37), a('licht', stimmung='tag', dauer=.01, versatz=-.05), weg(range(12)), bau(['stuetzen1', 'kletterseil'], None, .7, .05, 'wachsen'), bau(['rutsche1'], 'baust', .7, 0, 'fallen', (0, 0, 7)), bau(['rutsche2'], 'lange', .9, 0, 'fallen', (0, 0, 7)), hund('sitzen', (10.6, -3.6, .1), 20)),
  shot('vom Dach bis auf die Straße.', 'Vier Einbrecher sausen die Rutsche hinunter, der Hund sitzt daneben', cam((16.6, -1.6, 2.8), 10, 13, 16.5, w2=2, d2=15.5), hund('sitzen', (12.4, -4.3, .1), 60), [[pose(n, 'stehen'), setz(n, (0, 0, .30), 0, -68), a('fahrt', ids=[f'g{n}'], strecke='alt', von=fa(nj + 22 * 3 - 14 * k), bis=fa(len(PA) - 6 - 12 * k), dauer=1.7, versatz=-.03)] for k, n in enumerate((8, 9, 10, 11))]))
szene('Problem',
  shot('Damit sind die Einbrecher noch schneller,', 'Mit vollen Säcken rasen sie die Kurve hinunter', cam((18.8, 0, 6.2), -34, 17, 17, w2=-24, d2=16), sackda(MITSACK, True), [[pose(n, 'stehen'), setz(n, (0, 0, .30), 0, -62), a('fahrt', ids=[f'g{n}'], strecke='alt', von=fa(nj - 10 - 16 * k), bis=fa(len(PA) - 8 - 16 * k), dauer=1.7, versatz=-.03)] for k, n in enumerate(range(6))], [setz(n, WEG, 0, 0) for n in (8, 9, 10, 11)]),
  shot('und morgens stehen alle Autos der Straße auf dem Dach.', 'Ein Auto nach dem anderen landet auf dem Hoteldach', cam((-1.6, 3.5, 14.6), -24, 22, 21, w2=-14, d2=22), [setz(n, WEG, 0, 0) for n in range(6)],
       [[a('bewegen', 'morgens', ids=[f'c{i}'], pos=[round(CD[i][0] - x, 3), round(CD[i][1] - y, 3), CD[i][2] + 8], dreh=[0, 0, 0 if i < 4 else 90], dauer=.001, versatz=-.2 + .3 * i), a('bewegen', 'morgens', ids=[f'c{i}'], pos=[round(CD[i][0] - x, 3), round(CD[i][1] - y, 3), round(CD[i][2], 3)], dauer=.6, kurve='aufprall', versatz=-.19 + .3 * i), ton('plumps', 'morgens', .3, .1 + .3 * i)] for i, (x, y, _) in enumerate(AUTO)],
       [steh(n, (3.6 + 1.1 * k, Y0 - .6 + .5 * (k % 2), DZ), 70) for k, n in enumerate((12, 13, 14))]))
szene('Lösung',
  shot('Also baust du an die Rutsche eine Weiche,', 'An der Rutsche entsteht eine Weiche mit rotem Riegel und gelbem Hebel', cam((14.3, -2.4, 10.4), 42, 24, 14.5, w2=32, d2=14), weg((12, 13, 14)), bau(['neu1'], 'baust', .8, 0, 'schieben', (-3, -5, 3)), bau(['weichenfuss'], None, .5, 0, 'wachsen'), bau(['weiche'], 'Rutsche', .4, 0, 'poppen'), bau(['klappe'], 'Weiche', .4, -.1, 'fallen', (0, 0, 3)), a('bewegen', 'Weiche', ids=['weiche'], dreh=[0, -32, 0], dauer=.4, kurve='ruck', versatz=.1)),
  shot('und die neue Kurve führt über die Straße', 'Die gelbe Kurve wächst hoch über die Straße', cam((13.6, -7, 6.6), -64, 12, 29, w2=-54, d2=30), bau(['stuetzen2'], None, .6, 0, 'wachsen'), bau(['neu2'], 'neue', 1.1, 0, 'fallen', (0, 0, 7)), hund('sitzen', (3.6, -4.0, .1), -60)),
  shot('bis in die Zelle der Polizei.', 'Vor der Polizeiwache wächst eine Gitterzelle genau um das Ende der Rutsche', cam((17.2, -19.6, 3.6), -76, 16, 22, w2=-66, d2=21), bau(['zelle'], 'Zelle', .9, -.45, 'fallen', (0, 0, 6)), hund('stehen', (6.6, -15.6, .1), 90)))
RI = (0, 1, 2, 3, 4, 5, 8, 9, 10, 11); STEH = (6, 7, 12, 13, 14, 15, 16, 17, 18, 19)
ZP = [(ZX - 3.6 + 1.05 * (k % 7), ZY - 2.9 + 1.0 * (k // 7), .21) for k in range(7)] + [(ZX - 3.9 + .85 * (k % 2), ZY - 1.8 + 1.0 * (k // 2), .21) for k in range(6)] + [(ZX + 3.1 + .85 * (k % 2), ZY - 1.8 + 1.0 * (k // 2), .21) for k in range(8)]
def aufrecht(r):
    """Drehung, die am Rutschenende trotz Gefälle wieder senkrecht stehen lässt (Euler XYZ in Grad)."""
    T_ = PN[len(PN) - 4] - PN[len(PN) - 6]; t = -math.atan2(-T_[2], math.hypot(T_[0], T_[1])); r = math.radians(r); c, q = math.cos, math.sin
    M_ = np.array([[1, 0, 0], [0, c(t), -q(t)], [0, q(t), c(t)]]) @ np.array([[c(r), -q(r), 0], [q(r), c(r), 0], [0, 0, 1]]); return [round(math.degrees(x), 2) for x in (math.atan2(M_[2, 1], M_[2, 2]), -math.asin(M_[2, 0]), math.atan2(M_[1, 0], M_[0, 0]))]


def rutsch_ein(v=9.6):
    """Zehn Einbrecher rutschen mit festem Abstand, jeder springt am Ende auf seinen Platz in der Zelle."""
    L, e = [], len(PN) - 4; ende = SN[e]
    for k, n in enumerate(RI):
        d = (2.2 + 2.0 * k) / v; z = [round(float(q - p), 3) for q, p in zip(ZP[10 + k], PN[e])]
        L += [pose(n, 'stehen'), setz(n, (0, 0, .30), 0, -68), a('fahrt', ids=[f'g{n}'], strecke='neu', von=round(float((ende - d * v) / SN[-1]), 4), bis=round(float(ende / SN[-1]), 4), dauer=round(d, 3), versatz=-.03), a('bewegen', ids=[f'g{n}'], pos=z, dreh=aufrecht(25 - 17 * (k % 4)), dauer=.22, versatz=round(d - .02, 3))]
    return L


szene('Finale',
  shot('Dein Hund drückt auf die Klingel und bellt,', 'Der Hund sitzt am Empfang und haut mit der Pfote auf die goldene Klingel', cam((EX - .1, EY, 1.5), 20, 9, 6.2, w2=12, d2=5.8), hund('pfote', (EX - .35, EY + .95, .57), 0), a('wackeln', 'Klingel', ids=['klingel'], grad=14, tempo=6, dauer=.8, achse='y'), ton('klingel', 'Klingel', .9), ton('bellen', 'bellt', .7)),
  shot('alle rennen zur Rutsche,', 'Auf dem Dach rennen alle vor den Autos entlang zur Rutsche', cam((3.0, 3.2, 14.2), 26, 12, 15, w2=18, d2=14), sackda(MITSACK, False), [geh(n, (-7.6 + 1.25 * k, Y0 - .55 + .5 * (k % 2), DZ), (-3.4 + 1.25 * k, Y0 - .55 + .5 * (k % 2), DZ), 1.05, 0, 2.4) for k, n in enumerate((6, 7, 12, 13, 14, 15, 16, 17, 18))]),
  shot('und 20 Einbrecher landen hinter Gittern.', 'Einer nach dem anderen saust über die Straße mitten in die Zelle', cam((14.4, -17.0, 2.9), -62, 19, 20, w2=-52, d2=19), weg((12, 13, 14, 15, 16, 17, 18)), [steh(n, ZP[k], 90 - 25 * (k % 3 - 1)) for k, n in enumerate((6, 7, 12, 13, 14, 15, 16, 17, 18, 19))], rutsch_ein(), hund('stehen', (6.8, -17.4, .1), 80)),
  shot('Nur ein Sack bleibt liegen,', 'Ein großer Sack fällt vor der Zelle auf den Gehweg, der Hund läuft hin', cam((7.9, -14.9, .8), -30, 10, 9.4, w2=-22, d2=8.8), bau(['beutesack'], 'Sack', .45, -.25, 'fallen', (0, 0, 5)), a('hund', pose='gehen', weg=[[4.0, -14.6, .1], [6.9, -14.8, .1]], dauer=1.0, gross=G, versatz=0, danach='stehen')),
  shot('und darin steckt sein geklauter Knochen.', 'Aus dem Sack springt ein großer Knochen, der Hund sitzt davor', cam((8.0, -14.9, .9), -4, 9, 6.8, w2=4, d2=6.2), hund('sitzen', (7.0, -14.8, .1), 58), bau(['knochen'], 'geklauter', .4, -.05, 'poppen'), a('bewegen', 'geklauter', ids=['knochen'], pos=[0, 0, .35], dreh=[0, 0, 200], dauer=1.0, versatz=0), a('wackeln', 'steckt', ids=['beutesack'], grad=10, tempo=4, dauer=.7, achse='y', versatz=-.2)),
  shot('Fertig ist sein Hotel.', 'Der Hund sitzt mit dem Knochen im Maul vor dem fertigen Hotel, die Kamera fährt langsam zurück', cam((HX + .3, HY, 1.3), 14, 7, 7.5, ziel2=(8.2, -6, 5.6), w2=10, h2=13, d2=44), a('weg', ids=['knochen'], art='sofort', versatz=-.05), hund('sitzen', (HX, HY, .1), 0), bau(['knochen2'], None, .01, -.05, 'sofort'), zitter(range(20), None, 7, 9, 1.0, .1, 'y')))

HAUPT = ['tueren', *[f'etage{k}' for k in range(4)], 'tueren1', 'tueren2', 'tueren3', 'dach', 'schild', *NEU, *SCH, 'empfang', 'klingel', 'rutsche1', 'rutsche2', 'neu1', 'neu2', 'weiche', 'zelle']
IDEEN = [('Am Morgen haben die Gäste alle Betten mitgenommen', 'Neue Betten hängen an Seilen unter der Decke und fahren nur zum Schlafen herunter', 'diebe'), ('20 Einbrecher schnarchen so laut, dass die Häuser der Straße wackeln', 'Dicke Glasscheiben vor jedem Zimmer', 'laerm'), ('Der Hund bellt die Gäste an und alle fliehen auf das Dach', 'Der Hund bekommt einen eigenen Empfang mit Klingel', 'hund'),
         ('Vier Gäste klauen die ganze Außentreppe', 'Eine lange Rutsche führt vom Dach zur Straße', 'treppe'), ('Durch die Rutsche sind die Diebe schneller, alle Autos stehen auf dem Dach', 'Eine Weiche lenkt die Rutsche über die Straße in die Zelle der Polizei', 'polizei'),
         ('Die Gäste klauen sich gegenseitig die Koffer', 'Alle Koffer hängen an einer Wäscheleine im Kreis', 'koffer'), ('Tauben klauen das Frühstück vom Dach', 'Die Tauben werden Kellner', 'tier'), ('Ein Gast gräbt einen Tunnel zur Bank', 'Der Tunnel endet im Schwimmbad', 'tunnel'), ('Nachts will keiner das Licht anmachen', 'Teppich mit leuchtenden Pfoten', 'licht')]
json.dump(dict(format='bau', titel='Dein Hund will ein Hotel für Einbrecher', idee='Der Hund lädt Einbrecher in ein Hotel ohne Schlösser ein. Jede Lösung löst das nächste Problem aus, bis die Rutsche direkt in der Zelle der Polizei endet. Erst ganz am Schluss zeigt sich der Grund: Einer hat seinen Knochen geklaut.',
    beschreibung='Warum lädt er ausgerechnet Einbrecher ein? Schau bis zum Ende. 🐶🏨 #Hund #Hotel #Einbrecher #Polizei #Animation', thema='Hotel für Einbrecher', wunsch='Hotel', umgebung='dorf', seed=11, freiflaeche=92, flach_r=140, hauptobjekt=HAUPT, nachlauf=5.4,
    umgebungsplan=dict(warum='Einbrecher treiben sich dort herum, wo viele Häuser, Läden und Autos dicht zusammenstehen. Das Hotel entsteht deshalb in einer Baulücke am Marktplatz einer kleinen Altstadt. Die Polizeiwache liegt schräg gegenüber, darum kann die Rutsche am Ende über die Straße genau dorthin führen.',
        orte={'Baulücke am Marktplatz': ['Kiesplatz zwischen zwei Stadthäusern', 'Gehweg mit Briefkasten und Mülltonnen', 'Bäume im Hinterhof', 'Laternen'], 'Altstadtstraße': ['Stadthäuser mit Läden und Markisen', 'geparkte Autos', 'Straße mit Mittelstreifen', 'Gehwege und Laternen'], 'Polizeiwache gegenüber': ['Wache mit grünem Schriftband', 'Gitterfenster', 'gepflasterter Vorplatz', 'Marktplatz mit Brunnen, Bänken und Bäumen']},
        szenen={str(i): 'Baulücke am Marktplatz' for i in range(1, 15)} | {'3': 'Baulücke am Marktplatz + Altstadtstraße', '5': 'Baulücke am Marktplatz + Altstadtstraße', '11': 'Baulücke am Marktplatz + Altstadtstraße', '12': 'Altstadtstraße + Polizeiwache gegenüber', '13': 'Polizeiwache gegenüber + Baulücke am Marktplatz'}),
    streu_aus=[[-140, 140, -66, 46]], problemideen=[dict(problem=p, loesung=l, art=k, gewaehlt=i < 5) for i, (p, l, k) in enumerate(IDEEN)], fakten=['Alles erfunden: Hotel, Rutsche und Einbrecher sind reine Fantasie'],
    strecken=dict(alt=dict(punkte=rl(PA), oben=[[0, 0, 1]] * len(PA)), neu=dict(punkte=rl(PN), oben=[[0, 0, 1]] * len(PN))), personen=[dict(id='du', art='mann', palette=2)] + [dict(id=f'e{n}', art='dieb', palette=(0, 1, 3)[n % 3]) for n in range(N)],
    gruppen={**{f'g{n}': dict(pos=[0, 0, 0]) for n in range(N)}, **{f'c{i}': dict(pos=[x, y, .05]) for i, (x, y, _) in enumerate(AUTO)}, 'treppeg': dict(pos=[0, 0, 0]), 'beuteg': dict(pos=[8.6, -14.9, .1])}, teile=T, szenen=SZ), open(pathlib.Path(__file__).parent / 'projekt.json', 'w'), ensure_ascii=False)
E_ = [e for s in SZ for e in s['einstellungen']]; print(len(T), 'Teile', len(E_), 'Einstellungen', sum(len(e['text'].split()) for e in E_), 'Wörter')
