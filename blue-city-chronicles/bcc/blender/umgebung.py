"""Umgebungen und Tageszeiten. Neue Welten lassen sich hier als Eintrag ergänzen."""
import math

# boden: Material/Geländeart, dunst_weite: Sichtweite in m, boden_dunst: Höhe der Bodennebelschicht in m
UMGEBUNGEN = {
    'wolken':      dict(boden='wolke', dunst_weite=5200, boden_dunst=16, boden_dunst_kraft=.36, dunst_tiefer=24),
    'megastadt':   dict(boden='stadt', dunst_weite=3600, boden_dunst=60, boden_dunst_kraft=.30),
    'meer':        dict(boden='wasser', dunst_weite=3000, boden_dunst=10, boden_dunst_kraft=.25, wellen=9., wasser=(.012, .075, .085)),
    'unterwasser': dict(boden='sand', dunst_weite=520, boden_dunst=40, boden_dunst_kraft=.35, dunst_max=.97, fest='tiefsee'),
    'mars':        dict(boden='mars', dunst_weite=1900, boden_dunst=45, boden_dunst_kraft=.45, fest='mars'),
    'untergrund':  dict(boden='fels', dunst_weite=2100, boden_dunst=50, boden_dunst_kraft=.35, fest='hoehle', decke=True),
}

# hoehe/azimut der Sonne in Grad, Farben linear
ZEITEN = {
    'morgen':  dict(hoehe=22, azimut=246, sonne=(1., .80, .58), kraft=6.2, zenit=(.075, .21, .52), horizont=(.72, .68, .62), dunst=(.56, .62, .70), dunst_sonne=(1.1, .78, .48), fensterlicht=dict(anteil=.025, kraft=.25), himmel=.85, lampen=1.5),
    'mittag':  dict(hoehe=40, azimut=215, sonne=(1., .93, .83), kraft=5.0, zenit=(.09, .24, .58), horizont=(.64, .74, .84), dunst=(.60, .71, .83), dunst_sonne=(.92, .88, .80), fensterlicht=dict(anteil=.02, kraft=.2), himmel=.85, lampen=1.),
    'abend':   dict(dunst_faktor=1.5, hoehe=9, azimut=292, sonne=(1., .50, .22), kraft=6.5, zenit=(.13, .18, .40), horizont=(.98, .56, .33), dunst=(.50, .40, .43), dunst_sonne=(1.25, .62, .30), fensterlicht=dict(anteil=.34, kraft=.95), himmel=.75, lampen=6.),
    'nacht':   dict(hoehe=32, azimut=140, sonne=(.55, .68, 1.), kraft=.55, zenit=(.008, .014, .040), horizont=(.05, .065, .12), dunst=(.045, .058, .10), dunst_sonne=(.08, .10, .16), fensterlicht=dict(anteil=.42, kraft=1.5), himmel=.9, lampen=12.),
    'tiefsee': dict(hoehe=70, azimut=215, sonne=(.55, .95, .90), kraft=2.4, zenit=(.05, .34, .36), horizont=(.012, .12, .14), dunst=(.012, .125, .145), dunst_sonne=(.03, .22, .23), fensterlicht=dict(anteil=.30, kraft=1.5), himmel=.8, lampen=10.),
    'mars':    dict(hoehe=24, azimut=235, sonne=(1., .86, .70), kraft=3.9, zenit=(.36, .21, .12), horizont=(.74, .47, .29), dunst=(.62, .37, .22), dunst_sonne=(.88, .66, .48), fensterlicht=dict(anteil=.12, kraft=1.), himmel=.8, lampen=3.),
    'hoehle':  dict(hoehe=62, azimut=215, sonne=(1., .84, .62), kraft=2.6, zenit=(.10, .075, .05), horizont=(.16, .12, .085), dunst=(.055, .046, .042), dunst_sonne=(.13, .095, .065), fensterlicht=dict(anteil=.32, kraft=1.5), himmel=.9, lampen=10.),
}


def hole(name, zeit='morgen'):
    if name not in UMGEBUNGEN:
        raise ValueError(f'Unbekannte Umgebung "{name}". Möglich: {", ".join(UMGEBUNGEN)}')
    u = dict(UMGEBUNGEN[name])
    z = ZEITEN[u.get('fest') or zeit]
    u = {**z, **u, 'name': name}
    u['dunst_weite'] *= z.get('dunst_faktor', 1.)
    h, a = math.radians(u['hoehe']), math.radians(u['azimut'])
    u['sonne_richtung'] = (math.cos(h) * math.sin(a), math.cos(h) * math.cos(a), math.sin(h))   # zeigt ZUR Sonne
    return u
