"""Bauplan zu Video 002 (erzeugt projekt.json). Höhe der Eisfläche: 8 m."""
import json, pathlib
H = 8.0
T, SZ = [], []
def teil(id, form, pos=(0, 0, 0), gruppe='berg', **k): T.append(dict(id=id, form=form, pos=list(pos), gruppe=gruppe, **k))
def szene(rolle, *E): SZ.append(dict(nr=len(SZ) + 1, rolle=rolle, einstellungen=list(E)))
def shot(text, bild, kamera, *A): return dict(text=text, bild=bild, kamera=dict(dict(folgt='berg'), **kamera), aktionen=list(A))
def a(aktion, wort=None, **k): return dict(aktion=aktion, **({'wort': wort} if wort else {}), **k)
B = dict(gruppe='berg')
G = 1.9        # Größe des Hundes
M = 1.5        # Größe der Menschen

teil('insel', 'massiv', gruppe='inselg', r=11, h=1.4, tief=3, loch_r=2, seed=5, material='sandinsel'); teil('palmen', 'palme', (0, 2, 1.3), 'inselg', h=9, seed=1, reihe=dict(n=3, schritt=[4.2, -1.5, 0])); teil('palme2', 'palme', (-5, -2, 1.3), 'inselg', h=7, seed=2)
teil('eis', 'massiv', gruppe='eisg', r=12, h=H, tief=9, loch_r=3, loch_tief=1.3, loch_tief2=6.5, seed=3, von_anfang=True)
teil('wunsch', 'wanne', (0, 0, 0), 'wunschg', r=.95, h=.6); teil('wunsch_w', 'wasser_rund', (0, 0, .48), 'wunschg', r=.80); teil('wunsch_p', 'kugel', (-.95, 0, -.75), 'wunschg', r=.10); teil('wunsch_q', 'kugel', (-.72, 0, -.42), 'wunschg', r=.17)
teil('fraese', 'fraese', (0, 0, H + .4), r=2.7)
teil('wasser1', 'wasser_rund', (0, 0, H - 1.25), r=2.93)
teil('tunnel', 'oeffnung', (0, -13.6, 2.3), 'eisg', r=1.25)
teil('stelzen', 'zylinder', (0, 0, H - .1), r=.13, h=2.3, material='dunkel', kreis=dict(n=8, r=3.75, start=22.5))
teil('wanne', 'wanne', (0, 0, H + 2.2), r=4.0, h=1.35); teil('wasser2', 'wasser_rund', (0, 0, H + 2.45), r=3.8)
teil('ausleger', 'fachwerk', (0, 0, H + .75), a=[0, 0, 0], b=[0, -17.6, 0], dicke=.9, material='gelb', kreis=dict(n=4, r=4.4, start=45))
teil('beine', 'zylinder', (0, 0, .7), r=.22, h=H - .2, material='gelb', kreis=dict(n=4, r=21.6, start=45))
teil('schwimmer', 'schwimmer', (0, 0, .25), r=1.25, l=4.6, kreis=dict(n=4, r=21.6, start=45), dreh=[0, 0, 0])
teil('pumpe', 'waermepumpe', (-3.3, -5.3, H + .05), b=2.6, h=1.8)
teil('rohr_kalt', 'rohr', punkte=[[-4.2, -5.3, H + .5], [-5.6, -5.4, H + .5], [-6.2, -5.2, H - .1], [-6.2, -5.2, H - 2.5]], r=.16, material='tuerkis')
teil('rohr_warm', 'rohr', punkte=[[-3.0, -4.8, H + 1.6], [-2.9, -4.4, H + 3.0], [-2.7, -3.9, H + 3.9], [-2.4, -3.3, H + 3.95], [-2.2, -3.0, H + 3.4]], r=.16, material='rot')
teil('windraeder', 'windrad', (0, 0, 1.4), h=13.5, r=4.6, kreis=dict(n=4, r=21.6, start=45, ausrichten=False))
teil('terrasse', 'runddeck', (0, 0, H + 2.15), r=6.3, innen=4.02, teile=16); teil('kuppel', 'kuppel', (0, 0, H + 2.4), r=5.75, felder=14, ringe=4)
teil('wendeltreppe', 'wendeltreppe', (2.6, -6.9, H - .05), r=1.25, h=2.45, windungen=.85)
teil('sauna', 'fasssauna', (-7.4, -3.6, H), r=1.45, l=3.4, dreh=[0, 0, -38])
RU = [[5.4, -2.6, H + 2.5], [9.8, -5.4, H + 1.9], [14.6, -5.6, H + .5], [18.2, -1, 5.6], [18.6, 4.4, 2.9], [17.8, 9.4, .35]]
teil('rutsche', 'rutsche', punkte=RU, r=.95)
teil('beschlag', 'beschlag', (0, 0, H + 2.45), r=5.3); teil('ventilator', 'ventilator', (0, 0, H + 8.05), r=1.35)
teil('rettring', 'ring', gruppe='rettg', r=1.05, dicke=.24, material='orange'); teil('rettseil', 'seil', gruppe='rettg', a=[0, 0, .3], b=[0, 0, 45], r=.07)
teil('schiff', 'frachter', gruppe='schiffg', material='rot')
PR = [(x, y) for x in (-15.3, 15.3) for y in (-15.3, 15.3)]
for i, (x, y) in enumerate(PR):
    teil(f'propeller{i}', 'propeller', (x - 3.0, y, .55), dreh=[0, 90, 0], r=1.9, tempo=2.2); teil(f'motor{i}', 'kiste', (x - 1.9, y, .1), b=2.1, t=1.0, h=.9, material='dunkel')
PROP = [f'{n}{i}' for i in range(4) for n in ('motor', 'propeller')]
teil('laternen', 'laterne', (0, 0, H - .1), h=2.2, kreis=dict(n=7, r=9.4, start=12))
teil('ketten', 'lichterkette', (0, 0, H + 9.35), a=[0, 0, 0], b=[0, -15.7, -.2], durchhang=1.7, lampen=12, kreis=dict(n=4, r=.2, start=45))
teil('liegen', 'liegestuhl', (6.4, -5.6, H), dreh=[0, 0, 35], reihe=dict(n=1, schritt=[1, 0, 0]))

szene('Wunsch',
  shot('Dein Hund will einen Whirlpool', 'Zitternder Hund auf blankem Eis, über ihm erscheint sein Wunsch: ein Whirlpool', dict(ziel=[.5, -6, H + 2.0], winkel=-22, winkel_ende=-12, hoehe=9, abstand=8.6, abstand_ende=7.6), a('bewegen', ids=['wunschg'], dreh=[32, 0, 0], dauer=.01),
    a('hund', pose='frieren', pos=[0, -6, H], blick=-14, gross=G, **B), a('bauen', ids=['wunsch_p', 'wunsch_q', 'wunsch', 'wunsch_w'], art='poppen', dauer=.7, versatz=.2)),
  shot('auf einem Eisberg.', 'Weit: Der Hund steht allein auf einem leeren Eisberg im Polarmeer', dict(ziel=[0, -2, H - 1.5], winkel=-20, winkel_ende=-12, hoehe=13, hoehe_ende=16, abstand=27, abstand_ende=35)),
  shot('Also baust du ihn.', 'Der blaue Bauherr marschiert los, ein riesiger Fräskopf kommt von oben', dict(ziel=[0, -1.5, H + 1.6], winkel=20, winkel_ende=12, hoehe=17, abstand=19, abstand_ende=17),
    a('weg', ids=['wunsch_p', 'wunsch_q', 'wunsch', 'wunsch_w'], art='sofort'), a('person', id='du', pose='gehen', weg=[[-3.9, -7.4, H], [-2.9, -5.0, H]], dauer=1.9, blick_danach=150, danach='stehen', gross=M, **B), a('hund', pose='sitzen', pos=[4.4, -5.6, H], blick=20, gross=G, **B), a('bauen', 'baust', ids=['fraese'], art='fallen', dauer=.75, aus=[0, 0, 12], versatz=-.2)))
szene('Bau',
  shot('Du machst ein Loch ins Eis,', 'Ein riesiger Bohrer dreht sich ins Eis, Eisstücke fliegen', dict(ziel=[0, 0, H + .3], winkel=-18, winkel_ende=-6, hoehe=34, abstand=16, abstand_ende=13, ruetteln=1),
    a('bewegen', 'machst', ids=['fraese'], pos=[0, 0, -1.7], dauer=.95, kurve='linear'), a('form', 'machst', ids=['eis'], form='loch', dauer=.95, kurve='linear'), a('spritzer', 'machst', pos=[0, 0, H + .2], material='schnee', menge=120, staerke=8, breite=4.5, gross=.2, **B), a('spritzer', 'Loch', pos=[0, 0, H], material='schnee', menge=110, staerke=8, breite=4.5, gross=.2, **B)),
  shot('lässt heißes Wasser rein,', 'Dampfendes Wasser füllt das Loch', dict(ziel=[0, 0, H + .1], winkel=14, winkel_ende=8, hoehe=38, abstand=15, abstand_ende=13),
    a('bewegen', ids=['fraese'], pos=[0, 0, 26], dauer=.6, kurve='ein', versatz=-.15), a('bauen', 'lässt', ids=['wasser1'], art='poppen', dauer=.4), a('bewegen', 'lässt', ids=['wasser1'], pos=[0, 0, .95], dauer=.9), a('dampf', 'heißes', pos=[0, 0, H], r=2.3, menge=26, gross=.6, dauer=7, **B)),
  shot('und dein Hund springt sofort hinterher.', 'Der Hund springt mit Anlauf ins heiße Wasser', dict(ziel=[1.6, -2.2, H + .8], ziel_ende=[.4, -.6, H + .2], winkel=-26, winkel_ende=-14, hoehe=20, abstand=14, abstand_ende=11),
    a('weg', ids=['fraese'], art='sofort'), a('person', id='du', pose='weg'), a('hund', pose='gehen', weg=[[6.6, -5.0, H], [3.0, -2.4, H]], dauer=.62, gross=G, **B), a('hund', 'springt', pose='springen', weg=[[3.0, -2.4, H], [.4, -.4, H - 1.25]], bogen=1.9, dauer=.6, danach='schwimmen', gross=G, blick_danach=-15, **B), a('spritzer', 'sofort', pos=[.4, -.4, H - .3], menge=190, staerke=8, breite=1.4, gross=.18, versatz=.2, **B)))
szene('Problem',
  shot('Blöd nur, dass heißes Wasser Eis schmilzt:', 'Der Hund planscht zufrieden, das Wasser frisst sich in die Wand', dict(ziel=[.2, -.3, H - .4], ziel_ende=[.3, -.3, H - 1.0], winkel=18, winkel_ende=6, hoehe=33, hoehe_ende=44, abstand=9.5, abstand_ende=11),
    a('person', id='du', pose='stehen', pos=[-2.9, -5.0, H], blick=150, gross=M, **B), a('hund', pose='schwimmen', pos=[.4, -.4, H - 1.25], blick=10, gross=G, **B), a('form', 'Wasser', ids=['eis'], form='loch_tief', wert=.16, dauer=1.2), a('bewegen', 'Wasser', ids=['wasser1'], pos=[0, 0, .2], dauer=1.2), a('hund', 'Wasser', pose='schwimmen', weg=[[.4, -.4, H - 1.25], [.4, -.4, H - 2.0]], dauer=1.2, blick=10, danach='schwimmen', gross=G, **B)),
  shot('Das Loch wird immer tiefer,', 'Das Loch wird rasend schnell tiefer, der Hund sinkt mit', dict(ziel=[0, 0, H - .5], ziel_ende=[0, 0, H - 3], winkel=16, winkel_ende=4, hoehe=54, hoehe_ende=68, abstand=14, abstand_ende=13),
    a('form', 'Das', ids=['eis'], form='loch_tief', dauer=1.35, kurve='ein'), a('form', 'Das', ids=['eis'], form='loch', wert=0, dauer=1.35, kurve='ein'), a('bewegen', 'Das', ids=['wasser1'], pos=[0, 0, -4.9], dauer=1.35, kurve='ein'), a('hund', 'Das', pose='schwimmen', weg=[[.4, -.4, H - 2.0], [.4, -.4, H - 7.1]], dauer=1.35, kurve='ein', blick=20, danach='schwimmen', gross=G, **B)),
  shot('und dein Hund fliegt unten aus dem Berg raus,', 'Die Bergwand bricht auf, der Hund schießt mit dem Wasser heraus', dict(ziel=[0, -14.5, 3.8], ziel_ende=[0, -17.5, 3.6], winkel=58, winkel_ende=46, hoehe=8, hoehe_ende=11, abstand=20, abstand_ende=16.5, ruetteln=.6),
    a('person', id='du', pose='weg'), a('weg', ids=['wasser1'], art='sofort'), a('bauen', 'Hund', ids=['tunnel'], art='poppen', dauer=.25), a('spritzer', 'Hund', pos=[0, -14.4, 2.5], material='schnee', menge=200, staerke=6, breite=2, gross=.18, richtung=[0, -7, 0], **B), a('strahl', 'Hund', pos=[0, -13.8, 2.3], richtung=[0, -9, 2.2], r=1.1, menge=420, gross=.17, dauer=1.7, leben=1.0, **B),
    a('hund', 'fliegt', pose='springen', weg=[[0, -13.6, 1.9], [0, -23.5, -.8]], bogen=4.4, salto=-360, dauer=2.0, danach='schwimmen', blick=0, gross=G)),
  shot('mitten ins Meer.', 'Platsch: Der Hund taucht im kalten Meer auf', dict(ziel=[0, -22.8, 1.0], winkel=16, winkel_ende=6, hoehe=11, abstand=12.5, abstand_ende=10.5),
    a('spritzer', pos=[0, -23.2, .2], menge=460, staerke=11, breite=2.2, gross=.15, versatz=.38)))
szene('Lösung',
  shot('Also ziehst du ihn wieder hoch', 'Ein Rettungsring am Seil hebt den nassen Hund aus dem Wasser', dict(ziel=[0, -21.5, 1.5], ziel_ende=[0, -18.5, 7.5], winkel=40, winkel_ende=30, hoehe=6, hoehe_ende=3, abstand=17, abstand_ende=18),
    a('weg', ids=['tunnel'], art='sofort'), a('bauen', ids=['rettring', 'rettseil'], art='sofort', dauer=.1), a('hund', pose='schwimmen', pos=[0, 0, -.75], blick=15, gross=G, gruppe='rettg'), a('bewegen', 'ziehst', ids=['rettg'], pos=[0, 5.5, 10.5], dauer=1.15, versatz=-.2), a('spritzer', 'ziehst', pos=[0, -23, .2], menge=120, staerke=5, breite=1.6, gross=.15)),
  shot('und stellst einen Pool aus Stahl auf acht Beine,', 'Acht Beine wachsen aus dem Eis, ein Stahlpool senkt sich darauf', dict(ziel=[0, 0, H + 1.6], winkel=-34, winkel_ende=-16, hoehe=18, abstand=21, abstand_ende=18),
    a('weg', ids=['rettring', 'rettseil'], art='sofort'), a('hund', pose='sitzen', pos=[4.9, -5.2, H], blick=-50, gross=G, **B), a('person', id='du', pose='stehen', pos=[-5.4, -4.6, H], blick=125, gross=M, **B), a('bauen', 'stellst', ids=['stelzen'], art='wachsen', dauer=.8), a('bauen', 'Pool', ids=['wanne'], art='fallen', dauer=.95, aus=[0, 0, 13], versatz=.1), a('staub', 'acht', pos=[0, 0, H + .1], r=4, material='dampf', **B)),
  shot('mit kalter Luft darunter.', 'Blick unter den Pool: kalte Luft strömt zwischen den Beinen hindurch, oben dampft es', dict(ziel=[0, 0, H + 1.9], winkel=8, winkel_ende=20, hoehe=4, abstand=14.5, abstand_ende=13),
    *[a('fluss', punkte=[[-10, y, H + .8], [-3, y * .8, H + 1.0], [4, y * .9, H + 1.1], [11, y, H + 1.0]], material='kalt', gross=.13, menge=18, tempo=11, dauer=1.7, **B) for y in (-1.8, 0, 1.8)], a('bauen', ids=['wasser2'], art='poppen', dauer=.3), a('bewegen', ids=['wasser2'], pos=[0, 0, .82], dauer=.9), a('dampf', pos=[0, 0, H + 3.4], r=3, menge=26, gross=.65, dauer=9.5, **B)))
szene('Problem',
  shot('Das Eis hält,', 'Hund und Bauherr stehen zufrieden vor dem dampfenden Pool', dict(ziel=[.8, -5, H + 1.7], winkel=-10, winkel_ende=-4, hoehe=9, abstand=13, abstand_ende=11.5),
    a('person', id='du', pose='stehen', pos=[-2.2, -6.2, H], blick=-15, gross=M, **B), a('hund', pose='sitzen', pos=[2.4, -6.4, H], blick=5, gross=G, **B)),
  shot('aber jetzt ist der Berg oben zu schwer', 'Der ganze Eisberg schwankt unter der Last, Eis bröckelt', dict(ziel=[0, 0, H - 2.5], winkel=-20, winkel_ende=-4, hoehe=9, abstand=26, abstand_ende=33),
    a('person', id='du', pose='weg'), a('hund', pose='stehen', pos=[4.6, -5.8, H], blick=0, gross=G, **B), a('wackeln', 'aber', ids=['berg'], grad=10, tempo=1.0, dauer=2.6, achse='y'), *[a('spritzer', w, pos=[x, -10.5, 5], material='schnee', menge=50, staerke=3, breite=2.5, gross=.22, **B) for w, x in (('jetzt', 5), ('Berg', -5), ('oben', 7), ('schwer', -3))], *[a('spritzer', w, pos=[x, -2, H + 3.6], menge=60, staerke=4, breite=1.2, gross=.16, **B) for w, x in (('jetzt', 3.8), ('oben', -3.8), ('schwer', 3.8))]),
  shot('und kippt zur Seite.', 'Der Berg kippt, Wasser schwappt aus der Wanne, der Hund rutscht über das Eis', dict(ziel=[2, 0, H - 2.5], winkel=2, hoehe=7, abstand=33, abstand_ende=36, ruetteln=1),
    a('bewegen', 'kippt', ids=['berg'], dreh=[0, 17, 0], dauer=.8, kurve='ruck', versatz=-.1), a('hund', 'kippt', pose='liegen', weg=[[4.6, -5.8, H + .1], [9.3, -5.2, H + .1]], dauer=.9, blick=-60, danach='liegen', gross=G, versatz=.1, **B), a('spritzer', 'zur', pos=[4, 0, H + 3.5], menge=230, staerke=5, breite=2.6, gross=.26, richtung=[7, 0, -1], **B)))
szene('Lösung',
  shot('Also baust du vier lange Arme übers Wasser', 'Vier gelbe Stahlarme fahren Stück für Stück über das Wasser aus', dict(ziel=[0, -2, H - 1.5], winkel=24, winkel_ende=8, hoehe=30, hoehe_ende=34, abstand=48, abstand_ende=54),
    a('bauen', 'baust', ids=['ausleger'], art='poppen', dauer=1.6, versatz=-.15), a('hund', pose='liegen', pos=[9.3, -5.2, H + .1], blick=-60, gross=G, **B)),
  shot('und hängst dicke Schwimmer dran.', 'Orange Auftriebskörper klinken sich ein und richten den Berg wieder auf', dict(ziel=[9, -11, 3], ziel_ende=[6, -8, 5], winkel=30, winkel_ende=20, hoehe=10, abstand=34, abstand_ende=40),
    a('bauen', ids=['beine'], art='wachsen', dauer=.45), a('bauen', 'hängst', ids=['schwimmer'], art='fallen', dauer=.75, aus=[0, 0, 7], versatz=-.2), a('bewegen', 'Schwimmer', ids=['berg'], dreh=[0, 0, 0], dauer=1.3, kurve='feder', versatz=.05), *[a('spritzer', 'Schwimmer', pos=[x, y, .3], menge=90, staerke=7.5, breite=2.5, gross=.22, versatz=.05) for x in (15.3, -15.3) for y in (15.3, -15.3)]))
szene('Problem',
  shot('Der Berg steht wieder gerade,', 'Der Berg liegt ruhig zwischen seinen Schwimmern, der Hund schüttelt sich', dict(ziel=[2, -3, H + .5], winkel=-20, winkel_ende=-12, hoehe=15, abstand=27, abstand_ende=24),
    a('hund', pose='stehen', pos=[4.8, -6, H], blick=10, gross=G, **B)),
  shot('aber das Meer zieht ihn in die Wärme,', 'Der Eisberg treibt an einer Palmeninsel vorbei, das Licht wird sommerlich', dict(ziel=[0, 0, 4.5], winkel=-16, winkel_ende=-4, hoehe=12, abstand=52, abstand_ende=47),
    a('bewegen', 'Meer', ids=['berg'], pos=[0, -13, 0], dauer=2.2, versatz=-.3), a('bauen', ids=['insel', 'palmen', 'palme2'], art='sofort', dauer=.1), a('bewegen', ids=['inselg'], pos=[66, 0, 0], dauer=2.6, kurve='linear'), a('licht', 'Meer', stimmung='mittag', dauer=1.2)),
  shot('und in der Sonne wird er immer kleiner.', 'In der Sonne schmilzt der Eisberg sichtbar unter dem Bauwerk weg', dict(ziel=[0, 0, 5.5], winkel=-8, winkel_ende=4, hoehe=12, abstand=41),
    a('bewegen', ids=['eisg'], skala=[.62, .62, 1], dauer=1.85, kurve='linear'), a('hund', pose='stehen', weg=[[4.8, -6, H], [2.6, -4.7, H]], dauer=1.1, danach='stehen', blick=20, gross=G, **B), *[a('spritzer', 'Sonne', pos=[x, y, 4], menge=70, staerke=1.5, breite=5, gross=.22, versatz=v, **B) for x, y, v in ((-6, -8, .1), (5, -8.5, .4), (0, -9, .8))]))
szene('Lösung',
  shot('Also baust du eine Maschine,', 'Eine Maschine landet neben dem Pool, Rohre verbinden sie mit Eis und Wanne', dict(ziel=[-2.8, -4, H + 1.6], winkel=-24, winkel_ende=-34, hoehe=16, abstand=15, abstand_ende=12.5),
    a('person', id='du', pose='stehen', pos=[-.6, -6.3, H], blick=-60, gross=M, **B), a('bauen', 'baust', ids=['pumpe'], art='fallen', dauer=.6, aus=[0, 0, 9], versatz=-.15), a('bauen', 'Maschine', ids=['rohr_kalt', 'rohr_warm'], art='poppen', dauer=.5, versatz=0)),
  shot('die dem Eis die Wärme klaut', 'Leuchtende Wärme wandert aus dem Eis in die Pumpe', dict(ziel=[-5.0, -5.2, H - .1], winkel=-30, winkel_ende=-22, hoehe=9, abstand=13, abstand_ende=11.5),
    a('fluss', punkte=[[-6.2, -7.6, H - 3.5], [-6.2, -6.4, H - .6], [-6.0, -5.9, H + .65], [-4.4, -5.9, H + .8]], material='glut', menge=16, gross=.17, tempo=5, dauer=3.1, versatz=-.2, **B), a('fluss', punkte=[[-9.5, -4.2, H - 3], [-7.4, -4.9, H - .3], [-6.1, -5.9, H + .7], [-4.4, -5.9, H + .8]], material='glut', menge=16, gross=.17, tempo=5, dauer=3.1, versatz=-.2, **B)),
  shot('und sie in den Pool pumpt.', 'Die Wärme fließt durch das rote Rohr in die Wanne, es brodelt', dict(ziel=[-1.8, -2.4, H + 3.2], winkel=-26, winkel_ende=-10, hoehe=27, abstand=14.5, abstand_ende=13),
    a('fluss', punkte=[[-3.4, -5.4, H + 1.5], [-3.2, -4.9, H + 3.2], [-2.8, -4.1, H + 4.25], [-2.3, -3.2, H + 4.2], [-1.6, -2.2, H + 3.4]], material='glut', menge=14, gross=.18, tempo=5.5, dauer=1.6, versatz=-.1, **B), a('dampf', 'sie', pos=[0, 0, H + 3.5], r=3.2, menge=34, gross=.8, dauer=7.2, hoehe=4, **B), a('spritzer', 'Pool', pos=[-1.4, -1.9, H + 3.4], menge=70, staerke=3.5, breite=1.5, gross=.14, **B)),
  shot('Je heißer das Wasser, desto kälter der Berg.', 'Der Eisberg friert wieder zu und wächst', dict(ziel=[0, 0, 5], winkel=6, winkel_ende=18, hoehe=14, abstand=36, abstand_ende=41),
    a('person', id='du', pose='weg'), a('hund', pose='sitzen', pos=[3.6, -5.8, H], blick=-10, gross=G, **B), a('weg', ids=['insel', 'palmen', 'palme2'], art='sofort'), a('licht', stimmung='tag', dauer=1.6), a('bewegen', 'desto', ids=['eisg'], skala=[1.04, 1.04, 1], dauer=1.0, kurve='ruck', versatz=-.3), a('schnee', 'heißer', pos=[0, -13, 12], dauer=2.6)),
  shot('Den Strom machen vier Windräder.', 'Auf den vier Schwimmern wachsen Windräder in die Höhe', dict(ziel=[0, 0, 8.5], winkel=28, winkel_ende=36, hoehe=7, abstand=60, abstand_ende=56),
    a('bauen', 'Strom', ids=['windraeder'], art='wachsen', dauer=1.35, versatz=-.15)))
szene('Problem',
  shot('Der Wind macht aber auch Wellen,', 'Der Himmel verdunkelt sich, Sturm und Regen ziehen auf', dict(ziel=[0, 0, 7], winkel=36, winkel_ende=30, hoehe=8, abstand=50, abstand_ende=45),
    a('licht', 'macht', stimmung='sturm', dauer=.8), a('sturm', 'macht', staerke=1, dauer=.8), a('blitz', 'Wellen'), a('hund', pose='frieren', pos=[3.6, -5.8, H], blick=-30, gross=G, **B)),
  shot('und die erste spült den Pool leer.', 'Eine haushohe Welle bricht über den Eisberg und reißt das Wasser aus der Wanne', dict(ziel=[0, 0, H], winkel=16, winkel_ende=8, hoehe=16, abstand=37, abstand_ende=33, ruetteln=1.4),
    a('welle', 'spült', um='berg', hoehe=14.5, richtung=8, breite=8, tempo=17, versatz=.05), *[a('spritzer', 'spült', pos=[x, y, H + 2], menge=200, staerke=10, breite=6, gross=.36, richtung=[8, 0, 0], versatz=v, **B) for x, y, v in ((-9, -4, -.35), (-5, 3, -.2), (-3, -2, -.05), (0, 0, .1))], a('strahl', 'Pool', pos=[2, 0, H + 3.5], richtung=[9, -1, 3], r=3, menge=300, gross=.3, dauer=.5, versatz=-.35, **B), a('bewegen', 'spült', ids=['wasser2'], pos=[0, 0, -.6], dauer=.9), a('weg', 'leer', ids=['wasser2'], art='sofort'), a('wackeln', 'spült', ids=['berg'], grad=5, tempo=.9, dauer=2, achse='y'), a('blitz', 'leer')))
szene('Lösung',
  shot('Also setzt du eine Kuppel aus Glas darüber,', 'Rund um die Wanne entsteht eine Holzterrasse, die ersten Glasscheiben fliegen ein', dict(ziel=[0, 0, H + 3.6], winkel=-20, winkel_ende=-4, hoehe=22, abstand=25, abstand_ende=22),
    a('bauen', ids=['terrasse'], art='schieben', aus=[0, 0, -2.2], dauer=.8), a('bauen', 'eine', ids=['kuppel'], art='schieben', aus=[0, 0, 7], dauer=2.5), a('hund', pose='sitzen', pos=[4.6, -7.6, H], blick=30, gross=G, **B), a('sturm', 'darüber', staerke=0, dauer=1.6)),
  shot('Scheibe für Scheibe.', 'Die letzten Scheiben schließen die Kuppel, das Wasser ist wieder heiß', dict(ziel=[0, 0, H + 4.4], winkel=10, winkel_ende=24, hoehe=34, hoehe_ende=30, abstand=19, abstand_ende=17.5),
    a('bauen', ids=['wasser3'], art='poppen', dauer=.5), a('licht', stimmung='tag', dauer=1.0)))
teil('wasser3', 'wasser_rund', (0, 0, H + 3.27), r=3.8)
szene('Problem',
  shot('Aber jetzt ist innen alles voller Dampf,', 'Die Glaskuppel beschlägt von innen, man sieht nichts mehr', dict(ziel=[0, 0, H + 4.6], winkel=-14, winkel_ende=-4, hoehe=17, abstand=20, abstand_ende=17),
    a('hund', pose='schwimmen', pos=[.2, -1.2, H + 2.3], blick=0, gross=G, **B), a('bauen', 'innen', ids=['beschlag'], art='poppen', dauer=.9, versatz=-.2), a('dampf', pos=[0, 0, H + 3.5], r=3.2, menge=30, gross=.8, dauer=3.6, hoehe=3, wind=0, **B)),
  shot('und dein Hund sieht das Meer nicht mehr.', 'Im Pool: Der Hund schwimmt ratlos im Nebel', dict(ziel=[.2, -.9, H + 3.9], winkel=-16, winkel_ende=10, hoehe=11, abstand=3.7, abstand_ende=3.5, brennweite=17),
    a('hund', pose='schwimmen', pos=[.1, -.2, H + 2.3], blick=-10, gross=G, **B)))
szene('Lösung',
  shot('Also baust du oben einen Ventilator drauf,', 'Ein gelber Ventilator landet genau auf der Kuppelspitze', dict(ziel=[0, 0, H + 7.2], winkel=24, winkel_ende=14, hoehe=26, abstand=17, abstand_ende=14.5),
    a('bauen', 'baust', ids=['ventilator'], art='fallen', dauer=.85, aus=[0, 0, 9])),
  shot('und der pustet den Dampf einfach raus.', 'Der Ventilator zieht den Dampf nach oben, die Kuppel wird klar', dict(ziel=[0, 0, H + 7], winkel=-22, winkel_ende=-10, hoehe=8, abstand=27, abstand_ende=24),
    a('dampf', 'pustet', pos=[0, 0, H + 9.3], r=1.1, menge=46, gross=1.0, dauer=4.2, hoehe=8, wind=2.5, versatz=-.2, **B), a('bewegen', 'pustet', ids=['beschlag'], pos=[0, 0, 6.6], skala=[.02, .02, .02], dauer=1.0, kurve='ein'), a('weg', 'raus', ids=['beschlag'], art='sofort', versatz=.2)))
szene('Problem',
  shot('Endlich kann er wieder was sehen,', 'Der Hund schaut durch das klare Glas', dict(ziel=[.2, -1.2, H + 3.9], winkel=14, winkel_ende=4, hoehe=9, abstand=10.5, abstand_ende=8.6),
    a('hund', pose='schwimmen', pos=[.2, -1.6, H + 2.3], blick=8, gross=G, **B)),
  shot('und zwar ein riesiges Schiff,', 'Hinter dem Eisberg taucht ein riesiges Containerschiff auf', dict(folgt='welt', ziel=[-3, 10, 11], winkel=-16, winkel_ende=-11, hoehe=7, abstand=150, abstand_ende=138, brennweite=62),
    a('bauen', ids=['schiff'], art='sofort', dauer=.1), a('bewegen', ids=['schiffg'], pos=[0, -48, 0], dauer=6.4, kurve='linear'), *[a('strahl', pos=[x * 4.4, -27, .3], richtung=[x * 5, -1, 3], r=1.2, menge=170, gross=.34, dauer=13, leben=.9, gruppe='schiffg', laut=.07) for x in (-1, 1)]),
  shot('das genau auf euch zufährt.', 'Der rote Bug kommt direkt auf uns zu', dict(folgt='schiffg', ziel=[0, -26, 6.5], winkel=26, winkel_ende=14, hoehe=3, abstand=40, abstand_ende=31, ruetteln=.5)),
  shot('Ein Eisberg kann aber nicht lenken,', 'Von oben: Das Schiff hält genau auf den kleinen Eisberg zu', dict(folgt='welt', ziel=[0, 34, 0], ziel_ende=[0, 29, 0], winkel=-12, winkel_ende=-4, hoehe=42, abstand=138, abstand_ende=122),
    a('hund', pose='frieren', pos=[3.2, -6.6, H], blick=0, gross=G, **B)))
szene('Lösung',
  shot('also schraubst du Propeller an die Schwimmer', 'Große orange Propeller klinken sich an die Schwimmer', dict(ziel=[-16.8, -15.3, 1.4], winkel=-46, winkel_ende=-34, hoehe=14, abstand=15, abstand_ende=13),
    a('bauen', 'schraubst', ids=PROP, art='poppen', dauer=1.1)),
  shot('und fährst ihn einfach zur Seite.', 'Die Propeller schäumen, der ganze Eisberg fährt aus dem Weg', dict(folgt='welt', ziel=[8, 12, 5], ziel_ende=[14, 6, 5], winkel=-24, winkel_ende=-14, hoehe=24, abstand=104, abstand_ende=96),
    a('bewegen', ids=['schiffg'], pos=[0, -205, 0], dauer=5.6, kurve='linear'), a('bewegen', ids=['berg'], pos=[27, -13, 0], dauer=1.9, versatz=-.15), a('wackeln', ids=['berg'], grad=4, tempo=.7, dauer=3, achse='y'), *[a('strahl', pos=[x - 3.4, y, .3], richtung=[-12, 0, 3.4], r=1.3, menge=170, gross=.32, dauer=2.6, leben=.9, versatz=-.2, laut=.12, **B) for x, y in PR]),
  shot('Das Schiff fährt ganz knapp vorbei.', 'Das Schiff rauscht nur wenige Meter neben dem Eisberg vorbei', dict(ziel=[-13, 2, 7], ziel_ende=[-11, -4, 7], winkel=34, winkel_ende=22, hoehe=13, abstand=56, abstand_ende=50, ruetteln=.4),
    a('hund', pose='sitzen', pos=[2.6, -6.8, H], blick=-60, gross=G, **B)))
szene('Ausbau',
  shot('Jetzt fehlt nur noch der Spaß:', 'Die Sonne geht unter, der Hund wartet schon', dict(ziel=[1.0, -3, H + 2.6], winkel=-24, winkel_ende=-14, hoehe=10, abstand=22, abstand_ende=19),
    a('weg', ids=['schiff'], art='sofort'), a('licht', stimmung='abend', dauer=.5, versatz=-.2), a('hund', pose='sitzen', pos=[2.6, -7.6, H], blick=-5, gross=G, **B), a('person', id='du', pose='stehen', pos=[-1.4, -7.4, H], blick=10, gross=M, **B)),
  shot('eine Treppe,', 'Stufe für Stufe dreht sich eine Treppe zur Terrasse hinauf', dict(ziel=[2.4, -6.3, H + 1.5], winkel=22, winkel_ende=6, hoehe=11, abstand=13, abstand_ende=11.5),
    a('bauen', ids=['wendeltreppe'], art='poppen', dauer=.6), a('hund', pose='weg'), a('person', id='du', pose='stehen', pos=[5.4, -7.6, H], blick=60, gross=G, **B)),
  shot('eine Sauna', 'Ein Saunafass landet im Schnee', dict(ziel=[-7.4, -3.8, H + 1.3], winkel=-34, winkel_ende=-28, hoehe=12, abstand=13.5, abstand_ende=12),
    a('bauen', ids=['sauna'], art='fallen', dauer=.55, aus=[0, 0, 6]), a('staub', 'Sauna', pos=[-7.4, -3.6, H + .1], r=2, material='dampf', versatz=.0, **B), a('dampf', 'Sauna', pos=[-6.9, -2.9, H + 4.1], r=.3, menge=9, gross=.4, dauer=30, **B)),
  shot('und eine Rutsche direkt ins Meer.', 'Eine orange Rutsche windet sich um den Berg, der Hund saust hinunter ins Wasser', dict(ziel=[10, -3.5, 8], ziel_ende=[16.5, 5.5, 3], winkel=44, winkel_ende=62, hoehe=19, abstand=25, abstand_ende=22),
    a('person', id='du', pose='weg'), a('bauen', ids=['rutsche'], art='poppen', dauer=.75), a('hund', 'Rutsche', pose='liegen', weg=[[x, y, z + .18] for x, y, z in RU], dauer=1.35, danach='schwimmen', kurve='linear', gross=G, versatz=.15, **B), a('spritzer', 'Meer', pos=[18, 10, .4], menge=200, staerke=9, breite=2, gross=.26, versatz=.05, **B)))
szene('Finale',
  shot('Das ist der einzige Eisberg', 'Das fertige Bauwerk unter dem Polarlicht, alle Lichter an', dict(ziel=[0, 0, 9.0], winkel=-46, winkel_ende=-18, hoehe=10, hoehe_ende=14, abstand=56, abstand_ende=47),
    a('licht', stimmung='nacht', dauer=.5, versatz=-.25), a('bauen', ids=['laternen', 'ketten', 'liegen'], art='poppen', dauer=.9, versatz=-.3), a('hund', pose='weg'), a('person', id='gast', pose='stehen', pos=[1.4, -1.6, H + 2.6], blick=20, **B), a('person', id='gast2', pose='stehen', pos=[-1.1, -2.0, H + 2.6], blick=-30, **B), a('dampf', pos=[0, 0, H + 3.4], r=2.6, menge=14, gross=.4, dauer=30, hoehe=1.7, wind=.2, **B)),
  shot('mit Heizung, Motor und Blick aufs Meer.', 'Blick von schräg oben durch die Glaskuppel in den leuchtenden Pool', dict(ziel=[0, 0, H + 3.4], winkel=-16, winkel_ende=10, hoehe=31, abstand=27, abstand_ende=21)),
  shot('Und dein Hund?', 'Im dampfenden Pool baden zwei blaue Gäste, vom Hund keine Spur', dict(ziel=[.1, -1.5, H + 3.7], winkel=6, winkel_ende=12, hoehe=15, abstand=8.6, abstand_ende=7.9)),
  shot('Der liegt daneben im Schnee.', 'Der Hund schläft zufrieden im Schnee, die Kamera gibt den Blick auf das ganze Bauwerk frei', dict(ziel=[3.4, -8.6, H + .7], ziel_ende=[2.8, -7.4, H + 1.5], winkel=10, winkel_ende=15, hoehe=9, hoehe_ende=11, abstand=7.5, abstand_ende=13),
    a('hund', pose='schlafen', pos=[3.4, -8.8, H], blick=-40, gross=G, **B), a('schnee', pos=[27, -13, 13], dauer=9)),
  shot('Fertig ist sein Whirlpool.', 'Schlussbild: Das ganze Bauwerk leuchtet unter dem Polarlicht, vorn schläft der Hund', dict(ziel=[1.0, -3.0, H + 3.4], ziel_ende=[0, 0, H + 1.2], winkel=20, winkel_ende=30, hoehe=12, hoehe_ende=13, abstand=24, abstand_ende=47)))

json.dump(dict(format='bau', titel='Dein Hund will einen Whirlpool auf einem Eisberg', idee='Heißes Wasser auf Eis: Jede Lösung schafft das nächste Problem, bis der Eisberg Heizung, Motor und Glaskuppel hat.',
    beschreibung='Je heißer der Pool, desto kälter der Berg. 🧊🐶 #Architektur #Hund #Eisberg #Bauen #Animation', thema='Whirlpool auf einem Eisberg', wunsch='Whirlpool auf einem Eisberg', umgebung='polarmeer', seed=1, hauptobjekt=['wanne', 'kuppel', 'terrasse', 'ventilator', *PROP, 'windraeder', 'rutsche', 'sauna'],
    fakten=['Eine Wärmepumpe entzieht einem kalten Körper Wärme und gibt sie auf höherem Niveau ab: belegtes Prinzip', 'Eisberge können kippen, wenn sich ihr Schwerpunkt verschiebt: belegt', 'Die Konstruktion selbst ist erfunden'],
    personen=[dict(id='du', art='mann', palette=1), dict(id='gast', art='frau2', palette=2), dict(id='gast2', art='mann', palette=3)], gruppen=dict(berg=dict(schwimmt=1), eisg={'in': 'berg', 'ufer': 13.4}, rettg=dict(pos=[0, -23.4, .1]), schiffg=dict(pos=[0, 128, 0]), inselg=dict(pos=[-44, 34, 0]), wunschg={'in': 'berg', 'pos': [1.25, -6, H + 3.2]}), teile=T, szenen=SZ), open(pathlib.Path(__file__).parent / 'projekt.json', 'w'), ensure_ascii=False, indent=1)
print(len(T), 'Teile', sum(len(s['einstellungen']) for s in SZ), 'Einstellungen')
