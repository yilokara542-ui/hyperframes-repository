"""Bauwelt: eine durchgehende 3D-Szene mit einer einzigen Zeitachse für das ganze Video.

Jedes Bauteil existiert genau einmal. Ereignisse (bauen, bewegen, zerstören, Welle, Hund ...) hängen an gesprochenen
Wörtern. Für jede Zeit t lässt sich der komplette Zustand berechnen, darum passen alle Einstellungen logisch zusammen.
"""
import math
import re
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from . import figuren, hund
from .farbwelten import farbwelt
from .teile import FORMEN, Palette, _blob, glaetten
from .stadt import Bau
from .material import Netz, rgb

GRAD = math.pi / 180
# Lichtstimmungen: Sonne (Höhe, Azimut, Farbe, Kraft), Himmel oben, Horizont/Dunst, Umgebungslicht, Anteil Lampen, Dunstweite
RUHE = .25                                                    # Anteil von Drehung und Zoom, der in normalen Einstellungen übrig bleibt
LICHT = {
    'tag':    dict(hoehe=48, azimut=-52, sonne=(1., .92, .79), kraft=4.1, oben=(.045, .27, .86), unten=(.46, .78, 1.0), um=1.30, lampen=0., weite=1900),
    'mittag': dict(hoehe=60, azimut=-32, sonne=(1., .86, .58), kraft=4.6, oben=(.03, .33, .84), unten=(.72, .90, .94), um=1.25, lampen=0., weite=1700),
    'sturm':  dict(hoehe=50, azimut=-60, sonne=(.80, .90, 1.), kraft=1.9, oben=(.05, .15, .32), unten=(.22, .44, .60), um=1.45, lampen=.5, weite=620),
    'abend':  dict(hoehe=11, azimut=-62, sonne=(1., .46, .14), kraft=5.2, oben=(.13, .13, .55), unten=(1.0, .46, .24), um=1.35, lampen=.9, weite=1500),
    'abend_ruhig': dict(hoehe=17, azimut=-52, sonne=(1., .66, .40), kraft=3.7, oben=(.15, .21, .37), unten=(.70, .50, .38), um=1.35, lampen=.75, weite=1500),      # Abend ohne Lila, natürlich und gedämpft
    'nacht':  dict(hoehe=40, azimut=-40, sonne=(.55, .68, 1.), kraft=1.7, oben=(.016, .045, .24), unten=(.075, .19, .46), um=1.9, lampen=1., weite=1300),
    'tiefe':  dict(hoehe=68, azimut=-40, sonne=(.62, 1., .92), kraft=2.6, oben=(.02, .52, .72), unten=(.0, .26, .46), um=1.05, lampen=.6, weite=95),
    'tiefe_nacht': dict(hoehe=68, azimut=-40, sonne=(.40, .85, .95), kraft=.75, oben=(.015, .15, .19), unten=(.006, .070, .095), um=1., lampen=1., weite=70),
    'weltall': dict(hoehe=30, azimut=-55, sonne=(1., .97, .92), kraft=4.6, oben=(.002, .003, .007), unten=(.004, .005, .010), um=1., lampen=.8, weite=99999),
    'garten': dict(hoehe=38, azimut=-36, sonne=(1., .92, .79), kraft=4.1, oben=(.045, .27, .86), unten=(.46, .78, 1.0), um=1.40, lampen=0., weite=1900, fuell=1.35),
    'garten_schatten': dict(hoehe=46, azimut=-40, sonne=(.95, .95, 1.), kraft=2.6, oben=(.045, .27, .86), unten=(.46, .78, 1.0), um=1.25, lampen=.9, weite=1900, fuell=.95),
    'vulkan': dict(hoehe=38, azimut=-50, sonne=(1., .62, .40), kraft=2.1, oben=(.10, .065, .070), unten=(.42, .19, .11), um=.85, lampen=.8, weite=420),
}
# Umgebung: Boden, Standardlicht, Schwerkraftrichtung für Kleinteile, Bewuchs
UMGEBUNGEN = {
    'meer': dict(boden='meer', licht='tag'), 'polarmeer': dict(boden='meer', licht='tag', schollen=26), 'wolken': dict(boden='wolken', licht='tag'), 'unterwasser': dict(boden='meeresgrund', licht='tiefe', streu=('koralle', 'koralle', 'fels'), dicht=1.8),
    'hafen': dict(boden='meer', licht='tag'),                                                  # Kai, Schiffe, Stadt am Wasser: alles als Teile (blender/hafen.py)
    'dorf': dict(boden='wiese', licht='tag', streu=('baum', 'busch', 'baum'), dicht=.8),        # Siedlung, Weide, Bauernhof: Straßen und Häuser als Teile (blender/ort.py)
    'wiese': dict(boden='wiese', licht='tag', streu=('baum', 'busch', 'baum')), 'wald': dict(boden='wiese', licht='tag', streu=('tanne', 'tanne', 'baum'), dicht=3), 'dschungel': dict(boden='wiese', licht='tag', streu=('palme', 'baum', 'busch', 'palme', 'blume', 'busch', 'baum'), dicht=3.4, voegel=True),
    'garten': dict(boden='wiese', licht='garten', streu=('baum', 'busch', 'blume', 'bluetenbaum', 'blume', 'busch'), dicht=1.5), 'wueste': dict(boden='duene', licht='mittag', streu=('fels',), dicht=.4), 'schnee': dict(boden='schneefeld', licht='tag', streu=('tanne_schnee', 'fels')), 'mond': dict(boden='mondboden', licht='weltall', streu=('fels',), dicht=.6),
    'vulkan': dict(boden='lava', licht='vulkan', streu=('fels',)), 'stadt': dict(boden='asphalt', licht='tag', bloecke=True),
}
KURVEN = {
    'linear': lambda x: x, 'weich': lambda x: x * x * (3 - 2 * x), 'aus': lambda x: 1 - (1 - x) ** 3, 'ein': lambda x: x ** 2.4,
    'ruck': lambda x: 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2, 'feder': lambda x: 1 - math.exp(-5.5 * x) * math.cos(13 * x) * (1 - x),
    'hin_her': lambda x: math.sin(math.pi * x ** .85) ** .9,
    'aufprall': lambda x: min(1., (x / .62) ** 2.2) if x < .62 else 1 - .10 * math.sin((x - .62) / .38 * math.pi) * (1 - (x - .62) / .38 * .4),
}
norm = lambda w: re.sub(r'[^\wäöüß]', '', w.lower())


class Spur:
    """Animierte Größe: folgt nacheinander gesetzten Zielwerten."""

    def __init__(self, start):
        self.start, self.k = np.array(start, float), []

    def ziel(self, t0, dauer, wert, kurve='weich'):
        self.k.append((t0, max(dauer, 1e-3), KURVEN[kurve], np.array(wert, float))); self.k.sort(key=lambda a: a[0])

    def __call__(self, t):
        v = self.start
        for t0, d, f, w in self.k:
            if t <= t0:
                break
            v = v + (w - v) * f(min(1., (t - t0) / d))
        return v


def bogenlaenge(P):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return s


class Bauwelt:
    def __init__(self, assets, d, zeitplan):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.s = bpy.context.scene; self.d = d; self.S = zeitplan['shots']; self.W = zeitplan['woerter']; self.dauer = zeitplan['dauer']; self.farben = farbwelt(d); self.M = Palette(self.farben); self.sam = self.s.collection
        figuren.backe(f'{assets}/figuren'); hund.backe(f'{assets}/figuren'); self.fig = figuren.Figuren(f'{assets}/figuren', self.M.mensch); self.hnetz = hund.Hund(f'{assets}/figuren', self.M.hund)
        self.E = [e for sz in d['szenen'] for e in sz['einstellungen']]; self.umg = UMGEBUNGEN[d['umgebung']]; self.rng = np.random.default_rng(d.get('seed', 1))
        c = bpy.data.cameras.new('Kamera'); self.cam = bpy.data.objects.new('Kamera', c); self.sam.objects.link(self.cam); self.s.camera = self.cam; c.clip_start = .05; c.clip_end = 9000; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36
        self.pflanzen, self.schneisen = [], {}; self.takt, self.wellen, self.blitze = [], [], []; self.sturm = Spur(0.); self.seegang = Spur(d.get('seegang', .35)); self._himmel(); self._boden(); self._gruppen(); self._teile(); self._lampen(); self._wesen(); self._ereignisse()

    def obj(self, name, me, eltern=None):
        o = bpy.data.objects.new(name, me); self.sam.objects.link(o); o.parent = eltern; return o

    # ---------------------------------------------------------------- Umgebung
    def _himmel(self):
        w = bpy.data.worlds.new('Himmel'); self.s.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); n = Netz(nt); d = n.k('ShaderNodeTexCoord').outputs['Generated']; z = n.k('ShaderNodeSeparateXYZ', d).outputs[2]
        self.h_oben, self.h_unten = n.k('ShaderNodeRGB'), n.k('ShaderNodeRGB'); c = n.mix(n.m('POWER', n.m('SUBTRACT', 1., n.m('MAXIMUM', z, 0.)), 5.), self.h_oben.outputs[0], self.h_unten.outputs[0])
        if self.umg['licht'] == 'weltall':
            st = n.m('GREATER_THAN', n.k('ShaderNodeTexNoise', io={'Vector': d, 'Scale': 260., 'Detail': 0.}).outputs[0], .80); c = n.mix(st, c, (1.4, 1.4, 1.5, 1))
        elif self.d['umgebung'] == 'polarmeer':                      # Polarlicht, nur nachts und abends sichtbar
            self.polar = n.k('ShaderNodeValue'); a = n.k('ShaderNodeVectorMath', d, (3.2, 1.2, .55), operation='MULTIPLY').outputs[0]; self.polar_t = n.k('ShaderNodeCombineXYZ', 0., 0., 0.); a = n.k('ShaderNodeVectorMath', a, self.polar_t.outputs[0]).outputs[0]
            r = n.rausch(a, 1.5, 2.); bd = n.m('POWER', n.m('SUBTRACT', 1., n.m('ABSOLUTE', n.m('SUBTRACT', n.m('MULTIPLY', r, 2.), 1.))), 14.); bd = n.m('MULTIPLY', n.m('MULTIPLY', bd, n.stufe(z, .06, .30)), self.polar.outputs[0])
            c = n.k('ShaderNodeMix', data_type='RGBA', blend_type='ADD', io={0: bd, 6: c, 7: n.mix(n.stufe(z, .15, .6), (.10, .85, .42, 1), (.35, .18, .75, 1))}).outputs[2]
        self.h_kraft = n.k('ShaderNodeValue'); lp = n.k('ShaderNodeLightPath').outputs['Is Camera Ray']; k = n.k('ShaderNodeMix', data_type='FLOAT', io={0: lp, 2: self.h_kraft.outputs[0], 3: 1.}).outputs[0]
        if self.umg['licht'] in ('tag', 'garten', 'mittag'):            # Himmelslicht fast neutral, sonst werden Grau und Gras bläulich
            c = n.mix(n.m('MULTIPLY', n.m('SUBTRACT', 1., lp), .75), c, (.66, .66, .64, 1))
        o = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(n.k('ShaderNodeBackground', c, k).outputs[0], o.inputs[0]); w.cycles.sampling_method = 'NONE'
        L = bpy.data.lights.new('Sonne', 'SUN'); L.angle = GRAD * 5.; self.sonne = self.obj('Sonne', L)
        if self.umg['licht'] == 'garten':                             # schattenloses Fülllicht von vorn, damit Höhlen nicht absaufen
            F2 = bpy.data.lights.new('Fuell', 'SUN'); F2.use_shadow = False; F2.color = (1., .95, .86); self.fuell = self.obj('Fuell', F2); self.fuell.rotation_euler = Vector((-.15, -.92, .30)).to_track_quat('Z', 'Y').to_euler()
        tag = LICHT['tag']; self.stimmung = {k: {**v, 'oben': self.farben['himmel'][0], 'unten': self.farben['himmel'][1]} if k in ('tag', 'garten', 'garten_schatten') else v for k, v in LICHT.items()}; self.licht = {k: Spur(v) for k, v in self.stimmung[self.d.get('licht', self.umg['licht'])].items()}

    def _setze_licht(self, t):
        L = {k: v(t) for k, v in self.licht.items()}; blitz = max([math.exp(-(t - b) * 9) * (1 if (t - b) % .16 < .10 else .35) for b in self.blitze if 0 <= t - b < .5] or [0.]); h, a = L['hoehe'] * GRAD, L['azimut'] * GRAD
        s = Vector((math.cos(h) * math.sin(a), -math.cos(h) * math.cos(a), math.sin(h))); self.sonne.rotation_euler = s.to_track_quat('Z', 'Y').to_euler(); self.sonne.data.energy = float(L['kraft']) + 4 * blitz; self.sonne.data.color = L['sonne']
        if hasattr(self, 'fuell'):
            self.fuell.data.energy = float(L['fuell'])
        o, u = L['oben'] + blitz * .35, L['unten'] + blitz * .4; self.h_oben.outputs[0].default_value = rgb(o); self.h_unten.outputs[0].default_value = rgb(u); self.h_kraft.outputs[0].default_value = float(L['um']); self.M.dunst_em.inputs[0].default_value = rgb(u); self.M.weite.outputs[0].default_value = float(L['weite'])
        for e, a0, a1 in self.M.leuchter:
            e.default_value = float(a0 + (a1 - a0) * L['lampen'])
        self.M.spiegel_e.inputs[1].default_value = float(np.clip(L['kraft'] / 2.6, .12, 1.))
        if hasattr(self, 'polar'):
            self.polar.outputs[0].default_value = float(np.clip((L['lampen'] - .92) * 12.5, 0, 1)) * (1 - float(self.sturm(t))) * 1.1; self.polar_t.inputs[0].default_value = t * .05
        self.M.dampf_s.outputs[0].default_value = self.M.staub_s.outputs[0].default_value = float(np.clip(.25 + .24 * L['kraft'], .32, .95))

    def _boden(self):
        b = self.umg['boden']; r = self.rng
        if b == 'meer':
            n = 210; u = np.linspace(-1, 1, n); g = np.sign(u) * (np.abs(u) * 60 + np.abs(u) ** 5 * 3500); X, Y = np.meshgrid(g, g, indexing='ij'); self.mx, self.my = X.ravel(), Y.ravel(); V = np.stack([self.mx, self.my, self.mx * 0], 1); i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([i, i + n, i + n + 1, i + 1], 1)
            me = bpy.data.meshes.new('Meer'); me.from_pydata(V, [], F.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); self.schaum = me.color_attributes.new('schaum', 'FLOAT_COLOR', 'POINT'); me.materials.append(self.M.meer); self.meer = self.obj('Meer', me)
            self.naeh = Spur([0.]); w = r.uniform(-.7, .7, 7); self.wk = [(math.cos(a), math.sin(a), l, h, r.uniform(0, 6.3)) for a, l, h in zip(w + 1.1, (47, 31, 22, 15, 10.5, 7.5, 5.2), (.30, .26, .22, .16, .11, .075, .05))]
        elif b == 'wolken':
            from .stadt import _wolkenhoehe, flaeche
            H = _wolkenhoehe(420, 900., 5) * .42; me = flaeche('Wolkenmeer', H, 900., 'wolke', self.M)
            ob = [self.obj('Wolkenmeer', me) for _ in range(9)]
            for k, o in enumerate(ob):
                o.location = ((k % 3 - 1) * 900, (k // 3 - 1) * 900, -34)
            self.takt.append(lambda t: [setattr(o, 'location', ((k % 3 - 1) * 900 + 1.6 * t, (k // 3 - 1) * 900, -34)) for k, o in enumerate(ob)])
        else:
            from .stadt import _relief, flaeche
            n = 240 if not (self.d.get('fluss') or self.d.get('hang') or self.d.get('gruben')) else 520; gr = 520.; H = _relief(n, 0, self.d.get('seed', 1) + 3, 2.6); g = np.arange(n) * gr / n - gr / 2; X, Y = np.meshgrid(g, g, indexing='ij'); d = np.hypot(X, Y); f = np.clip((d - self.d.get('flach_r', 26)) / 60, 0, 1) ** 1.5; hub = dict(wiese=5, duene=7, schneefeld=8, mondboden=4, meeresgrund=5, lava=8, asphalt=0)[b]; H = (H - H.min()) * hub * f * .5
            if b == 'mondboden':
                for _ in range(26):
                    x, y, q = r.uniform(-200, 200), r.uniform(-200, 200), r.uniform(5, 20)
                    if math.hypot(x, y) > 30 + q:
                        e = np.hypot(X - x, Y - y) / q; H += np.where(e < 1, (e ** 2 - 1) * q * .22, 0) + np.exp(-((e - 1.05) / .16) ** 2) * q * .07
            for g_ in self.d.get('gruben', []):                   # echte Löcher im Boden
                H = np.where(np.hypot(X - g_['pos'][0], Y - g_['pos'][1]) < g_['r'], -g_['tief'], H)
            if self.d.get('hang'):                                # Berghang entlang x
                from .strasse import hang_hoehe
                H = H * np.clip((np.hypot(X, Y) - 150) / 90, 0, 1) * 2.2 + hang_hoehe(self.d['hang'], X, Y)
            if self.d.get('fluss'):                               # Flussbett entlang x, sanfte Ufer
                from .bahn import _maeander
                fl = self.d['fluss']; q = np.abs(Y - fl['y'] - _maeander(X)) - fl['breite'] / 2; H = H * np.clip((q + 1) / 14, 0, 1) - fl.get('tief', 1.9) * np.clip(1 - q / 1.8, 0, 1) ** 1.4 * np.where(q > 0, 1, 1)
                H = np.maximum(H, -fl.get('tief', 1.9))
            H = np.where(np.maximum(abs(X), abs(Y)) > gr / 2 - 4, 0, H) if not self.d.get('hang') else H; self.H, self.Hg = H, gr
            if self.d.get('schnitt'):
                from . import erdreich
                self.spur = Spur; erdreich.gelaende(self, H, b); self.erde = erdreich.Erdreich(self, self.d); self._streuen(); return
            me = flaeche('Gelaende', H, gr, b, self.M); self.obj('Gelaende', me); fern = Bau()
            for x, y, u, v in ((-4000, -4000, 8000, 3741), (-4000, 259, 8000, 3741), (-4000, -260, 3741, 520), (259, -260, 3741, 520)):
                fern.tafel((x, y, -.05), (u, 0, 0), (0, v, 0), b)
            self.obj('Ferne', fern.netz('Ferne', self.M))
        self._streuen()

    def hoehe_boden(self, x, y):
        n = self.H.shape[0]; i, j = (int(np.clip((v / self.Hg + .5) * n, 0, n - 1)) for v in (x, y)); return float(self.H[i, j])

    def _streuen(self):
        r = self.rng; u = self.umg; V = {}
        def netz(name, k):
            if (name, k) not in V:
                p = dict(seed=k + 1, h=dict(baum=7.5, tanne=9., tanne_schnee=9., palme=8., koralle=1.7).get(name, 6), r=dict(busch=1.1, fels=1.5).get(name, 1), schnee=name == 'tanne_schnee')
                if name in ('koralle', 'blume', 'bluetenbaum'):
                    p['material'] = (('rosa', 'orange', 'gelb', 'rot') if name != 'bluetenbaum' else ('rosa', 'orange', 'rosa', 'gelb'))[k % 4]
                if name in ('blume', 'bluetenbaum'):
                    p['h'] = 1.2 if name == 'blume' else 7.; p['r'] = .5
                q = FORMEN[name.split('_')[0]][0](p)[0]; V[name, k] = q['b'].netz(name, self.M); V[name, k].polygons.foreach_set('use_smooth', np.full(len(V[name, k].polygons), bool(q.get('glatt'))))
            return V[name, k]
        if u.get('streu'):
            frei_r = self.d.get('freiflaeche', 24)
            for k in range(int(260 * u.get('dicht', 1.))):
                q = frei_r + 210 * r.uniform() ** 1.3; a = r.uniform(0, 6.283); x, y = q * math.cos(a), q * math.sin(a)
                if any(a0 < x < a1 and b0 < y < b1 for a0, a1, b0, b1 in self.d.get('streu_aus', [])) or self.hoehe_boden(x, y) < -.15 or (self.d.get('schnitt') and y < 10):
                    continue
                o = self.obj('Streu', netz(u['streu'][k % len(u['streu'])], int(r.integers(4)))); o.location = (x, y, self.hoehe_boden(x, y) - .1); s = r.uniform(.65, 1.35); o.scale = (s,) * 3; o.rotation_euler[2] = r.uniform(0, 6.28); n_ = u['streu'][k % len(u['streu'])].split('_')[0]
                if n_ in ('baum', 'palme', 'tanne', 'busch', 'bluetenbaum'):
                    h = dict(baum=7.5, palme=8., tanne=9., busch=1.8, bluetenbaum=7.)[n_] * s; self.pflanzen.append((o, x, y, o.location.z, h, h * (.42 if n_ != 'busch' else .9), h * (.42 if n_ != 'busch' else 0), .5))
        if u.get('voegel'):                                            # bunte Papageien ziehen Kreise
            for k in range(9):
                N = []
                for f in (.55, -.25):
                    q = Bau(); m, m2 = (('rot', 'gelb'), ('tuerkis', 'orange'), ('gelb', 'rot'))[k % 3]; q.kugel((0, 0, 0), .34, m, 10, (.55, 1.25, .55)); q.kugel((0, -.5, .10), .20, m, 8); q.rohr((0, -.66, .08), (0, -.84, .02), .07, 'dunkel', 6, .01); q.roh([[-.10, .35, 0], [.10, .35, 0], [.16, 1.35, -.05], [-.16, 1.35, -.05]], [[0, 1, 2, 3]], m2)
                    for s in (-1, 1):
                        q.roh([[s * .12, -.28, .05], [s * .12, .28, .05], [s * .75, .26, .05 + f * .6], [s * .75, -.14, .05 + f * .6]], [[0, 1, 2, 3]], m); q.roh([[s * .75, -.14, .05 + f * .6], [s * .75, .26, .05 + f * .6], [s * 1.35, .34, .05 + f]], [[0, 1, 2, 2]], m2)
                    N.append(q.netz('Papagei', self.M))
                o = self.obj('Papagei', N[0]); ra, h, v, ph = r.uniform(14, 44), r.uniform(9, 26), r.uniform(.12, .24) * (1 if k % 2 else -1), r.uniform(0, 6.28); o.scale = (1.35,) * 3
                def flug(t, o=o, ra=ra, h=h, v=v, ph=ph, N=N):
                    a = ph + v * t; o.data = N[int(t * 7 + ph) % 2]; o.location = (ra * math.cos(a), ra * math.sin(a) + 4, h + 1.2 * math.sin(t * .9 + ph)); o.hide_render = float(self.sturm(t)) > .3; o.rotation_euler = (0, .25 * (1 if v > 0 else -1), a + (math.pi if v > 0 else 0))
                self.takt.append(flug)
        if u.get('bloecke'):
            for x in range(-9, 10):
                for y in range(-9, 10):
                    if max(abs(x), abs(y)) < 2:
                        continue
                    h = r.uniform(12, 60); q = Bau(); q.kiste((0, 0, h / 2), (24, 24, h), ('beton', 'grau', 'weiss')[int(r.integers(3))])
                    for z in np.arange(3, h - 1, 3.6):
                        q.kiste((0, 0, z), (24.2, 24.2, 1.7), 'scheibe')
                    o = self.obj('Block', q.netz('Block', self.M)); o.location = (x * 36, y * 36, 0)
        if u.get('schollen'):
            for k in range(u['schollen']):
                a = r.uniform(0, 6.283); q = self.d.get('schollen_ab', 48) + 260 * r.uniform() ** 1.2; g = r.uniform(1.6, 6); me = FORMEN['massiv'][0](dict(r=g, h=r.uniform(.35, .8) * (1 if k % 5 else 9), tief=1.5, loch_r=g * .2, seed=k))[0]['b'].netz('Scholle', self.M); o = self.obj('Scholle', me); p = (q * math.cos(a), q * math.sin(a))
                self.takt.append(lambda t, o=o, p=p, k=k: setattr(o, 'location', (p[0], p[1], float(self.wasserhoehe(np.array([p[0]]), np.array([p[1]]), t)[0][0]) * .7)))
        if u['licht'] in ('tag', 'mittag', 'garten') and u['boden'] != 'meeresgrund':               # Schönwetterwolken
            N = []
            for k in range(4):
                q = FORMEN['wolke'][0](dict(r=16, seed=k + 3))[0]; me = q['b'].netz('Wolke', self.M); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); N.append(me)
            for k in range(16):
                a = k * 2.399 + .4; q = r.uniform(330, 620); o = self.obj('Wolke', N[k % 4]); p = (q * math.cos(a), q * math.sin(a), r.uniform(70, 190)); s = r.uniform(.8, 1.9); o.scale = (s * 1.3, s, s * .7); o.rotation_euler[2] = r.uniform(0, 6)
                self.takt.append(lambda t, o=o, p=p: setattr(o, 'location', (p[0] + 1.2 * t, p[1], p[2])))
        if u['licht'] == 'tiefe':
            self._partikel_blasen = True

    # ---------------------------------------------------------------- Wasser
    def wasserhoehe(self, x, y, t):
        """Höhe und Schaum an Punkten (x, y)."""
        k = float(self.seegang(t)) * (1 + 3.2 * float(self.sturm(t))); z = np.zeros_like(x); d = np.hypot(x, y)
        for a, b, l, h, p in self.wk:
            f = 2 * math.pi / l; ph = f * (x * a + y * b) + p - math.sqrt(9.81 * f) * t * .8; z = z + k * h * 1.6 * (np.exp(np.sin(ph)) - 1.27) * np.clip(1.4 - d / (l * 28), 0, 1)
        s = np.clip((z - 1.1) / 1.3, 0, 1) * min(1., float(self.sturm(t)) + .1)
        for w in self.wellen:
            r = w['richtung'] * GRAD; q = (x - w['ort'][0]) * math.cos(r) + (y - w['ort'][1]) * math.sin(r) - w['tempo'] * (t - w['t']); L = w['breite']; f = 1 / np.cosh(np.clip(q / L * np.where(q > 0, 1.7, .8), -30, 30)) ** 2; quer = np.exp(-((-x * math.sin(r) + y * math.cos(r)) / 75) ** 4); v = w['hoehe'] * f * quer * np.clip((t - w['t'] + 2.5) / 1.4, 0, 1) * np.clip((w['t'] + 4.5 - t) / 2, 0, 1); z = z + v; s = np.maximum(s, np.clip((v / w['hoehe'] - .62) / .3, 0, 1) * (q > -L * .8))
        return z, s

    def _setze_meer(self, t):
        z, s = self.wasserhoehe(self.mx, self.my, t); me = self.meer.data; V = np.stack([self.mx, self.my, z], 1); me.vertices.foreach_set('co', V.ravel()); c = np.ones((len(z), 4), np.float32); c[:, 0] = s; c[:, 1] = 0
        for g in self.G.values():                          # helles Flachwasser und Schaumkante um Schwimmendes
            if g.get('ufer'):
                q = np.hypot(self.mx - g['e'].matrix_world.translation.x, self.my - g['e'].matrix_world.translation.y); u = g['ufer'] * float(g['skala'](t)[0]); c[:, 1] = np.maximum(c[:, 1], np.clip(1 - (q - u) / 7, 0, 1)); c[:, 0] = np.maximum(c[:, 0], np.clip(1 - np.abs(q - u * 1.02) / 1.0, 0, 1) * (.5 + .3 * np.sin(q * 3 - t * 2)))
        c[:, 2] = 0; self.schaum.data.foreach_set('color', c.ravel()); me.update(); v = self.M.t2.inputs; v[0].default_value, v[1].default_value, v[2].default_value = t * .25, t * .12, t * .22

    # ---------------------------------------------------------------- Gruppen, Teile, Wesen
    def _gruppen(self):
        self.G = {}
        for k, g in {'welt': {}, **self.d.get('gruppen', {})}.items():
            e = self.obj('G_' + k, None); self.G[k] = dict(e=e, pos=np.array(g.get('pos', [0, 0, 0]), float), schwimmt=g.get('schwimmt', 0) * 1., ufer=g.get('ufer', 0), weg=Spur([0., 0, 0]), dreh=Spur([0., 0, 0]), skala=Spur([1., 1, 1]), wack=[], fahrt=[])
        for k, g in self.d.get('gruppen', {}).items():
            self.G[k]['e'].parent = self.G[g.get('in', 'welt')]['e']

    def _teile(self):
        self.T = {}
        for p in self.d['teile']:
            if p['form'] not in FORMEN:
                raise ValueError(f'Unbekannte Form {p["form"]}')
            S = FORMEN[p['form']][0](p); orte = [((0, 0, 0), 0.)]
            if p.get('reihe'):
                q = np.array(p['reihe']['schritt'], float); orte = [(tuple(q * i), 0.) for i in range(p['reihe']['n'])]
            if p.get('kreis'):
                c = p['kreis']; orte = [((c['r'] * math.cos(a), c['r'] * math.sin(a), 0), a + math.pi / 2 if c.get('ausrichten', True) else 0.) for a in ((c.get('start', 0) + i * 360 / c['n']) * GRAD for i in range(c['n']))]
            L = []; N = []
            for s in S:
                me = s['b'].netz(p['id'], self.M)
                if isinstance(s.get('glatt'), tuple):                 # nur bestimmte Materialien weich schattieren
                    m_ = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', m_); me.polygons.foreach_set('use_smooth', np.isin(m_, [s['b'].mats.index(g) for g in s['glatt'] if g in s['b'].mats]))
                elif s.get('glatt'):
                    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
                N.append(me)
            basis = Matrix.LocRotScale(Vector(p.get('pos', [0, 0, 0])), Euler([g * GRAD for g in p.get('dreh', [0, 0, 0])]), Vector([p.get('skala', 1.)] * 3))
            for o_, w_ in orte:
                for s, me in zip(S, N):
                    o = self.obj(p['id'], me, self.G[p.get('gruppe', 'welt')]['e'])
                    if s.get('formen'):
                        o.data = me = me.copy(); o.shape_key_add(name='Basis'); B = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', B)
                        for nm, dv in s['formen'].items():
                            o.shape_key_add(name=nm).data.foreach_set('co', B + dv.ravel())
                    ort = Matrix.Translation(Vector(o_)) @ Euler((0, 0, w_)).to_matrix().to_4x4() if p.get('kreis') and p['kreis'].get('ausrichten', True) else Matrix.Translation(Vector(o_))
                    L.append(dict(o=o, m=basis @ ort @ Matrix.LocRotScale(Vector(s['pos']), Euler([g * GRAD for g in s['dreh']]), None), spin=s.get('spin'), bau=None, weg=None, g=p.get('gruppe', 'welt')))
            if p['form'] in ('urwaldbaum', 'bluetenbaum', 'baum', 'palme', 'tanne', 'busch') and p.get('von_anfang') and p.get('weicht', True):
                h = p.get('h', 1.8); q = p['form'] == 'urwaldbaum'; b_ = p['form'] == 'busch'
                for l in L:
                    c = (Matrix.Translation(Vector(self.G[p.get('gruppe', 'welt')]['pos'])) @ l['m']).translation; self.pflanzen.append((l['o'], c.x, c.y, c.z, h * (1.12 if q else 1.), h * (.40 if q else .42) if not b_ else p.get('r', 1) * 1.3, h * (.72 if q else .42) if not b_ else 0, h * .05 + .3))
            self.T[p['id']] = dict(p=p, L=L, von_anfang=p.get('von_anfang', False), pos=Spur([0., 0, 0]), dreh=Spur([0., 0, 0]), skala=Spur([1., 1, 1]), form={}, wack=[])

    def _lampen(self):
        """Innenraumlicht: lampen [{pos, gruppe, kraft (Watt), ab (Einstellung)}], z. B. in einem geschlossenen Saal."""
        for p in self.d.get('lampen', []):
            L = bpy.data.lights.new('Lampe', 'POINT'); L.energy = p.get('kraft', 3000); L.color = p.get('farbe', (1., .93, .82)); L.shadow_soft_size = p.get('r', 2.); o = self.obj('Lampe', L, self.G[p.get('gruppe', 'welt')]['e']); o.location = p['pos']; t0 = self.S[p.get('ab', 1) - 1]['start']
            t1 = self.S[p['bis'] - 1]['ende'] if p.get('bis') else 1e9; self.takt.append(lambda t, o=o, t0=t0, t1=t1: setattr(o, 'hide_render', not t0 <= t < t1))

    def _wesen(self):
        self.Hd = [dict(t=-9, pose='weg')]; self.ho = self.obj('Hund', self.hnetz.netz('stehen', 0)); self.P = {}
        for p in self.d.get('personen', []):
            self.P[p['id']] = dict(o=self.obj('Mensch_' + p['id'], self.fig.netz(p.get('art', 'mann'), 'stehen', 0, p.get('palette', 0))), p=p, K=[dict(t=-9, pose='weg')])

    # ---------------------------------------------------------------- Ereignisse
    def zeitpunkt(self, i, a):
        """Zeit einer Aktion: Beginn des genannten Wortes in Einstellung i, sonst Beginn der Einstellung; plus versatz."""
        t = self.S[i]['start']
        if a.get('wort'):
            w = [x for x in self.W if x['shot'] == i and norm(x['text']).startswith(norm(a['wort']))]
            if not w:
                raise ValueError(f'Einstellung {i + 1}: Wort „{a["wort"]}“ kommt im Text nicht vor')
            t = w[min(a.get('nr', 1), len(w)) - 1]['start']
        return t + a.get('versatz', 0.)

    def _ereignisse(self):
        self.partikel = []; self.strecken = {}
        for k, q in self.d.get('strecken', {}).items():
            P, O = np.array(q['punkte'], float), np.array(q['oben'], float); self.strecken[k] = (P, O, bogenlaenge(P))
        for i, e in enumerate(self.E):
            for a in e.get('aktionen', []):
                getattr(self, '_a_' + a['aktion'])(self.zeitpunkt(i, a), a)
        for k in ('Hd',):
            self.Hd.sort(key=lambda x: x['t'])
        for p in self.P.values():
            p['K'].sort(key=lambda x: x['t'])
        if self.sturm.k:                                              # Regen gehört zum Sturm
            self._regen()
        if self.umg['licht'] == 'tiefe':                              # Wasserspiegel von unten, aufsteigende Bläschen
            q = Bau(); q.tafel((-400, -400, 0), (800, 0, 0), (0, 800, 0), 'spiegel'); o = self.obj('Wolken_Wasserspiegel', q.netz('Wasserspiegel', self.M)); o.location.z = self.d.get('wassertiefe', 36); o.visible_shadow = o.visible_diffuse = False
            r = self.rng; p = np.stack([r.uniform(-30, 30, 160), r.uniform(-30, 30, 160), r.uniform(0, 30, 160)], 1); self._wolke('gischt', 160, lambda t: (np.stack([p[:, 0] + .3 * np.sin(t + p[:, 1]), p[:, 1], (p[:, 2] + 1.3 * t) % 30], 1), np.full(160, .05)), -9, 9999, 'welt')

    def _ids(self, a):
        L = a['ids'] if 'ids' in a else [a['id']]
        for x in L:
            if x not in self.T and x not in self.G:
                raise ValueError(f'Unbekanntes Teil „{x}“')
        return L

    def _a_bauen(self, t, a):
        """Teile montieren: art fallen | wachsen | schieben | poppen, nacheinander über dauer Sekunden."""
        n = sum(len(self.T[x]['L']) for x in self._ids(a)); k = 0; D = a.get('dauer', 1.2); einzel = max(.38, min(.7, D / max(1, n) * 2.5)) if n > 1 else D
        if a.get('art') == 'sofort':
            einzel = D = .01
        for x in self._ids(a):
            for l in self.T[x]['L']:
                l['bau'] = (a.get('art', 'fallen'), t + (D - einzel) * k / max(1, n - 1), einzel, a.get('aus', [0, 0, 6])); k += 1

    def _a_weg(self, t, a):
        """Teile verschwinden: art schrumpfen | sinken | fliegen | sofort."""
        L = [l for x in self._ids(a) for l in self.T[x]['L']]
        for k, l in enumerate(L):
            r = np.random.default_rng(k + 5); l['weg'] = (a.get('art', 'sinken'), t + r.uniform(0, .3) * (len(L) > 1 and a.get('art') != 'sofort'), a.get('dauer', 1.5), np.array(a.get('richtung', [6, 0, 5]), float) * r.uniform(.6, 1.3, 3) + r.uniform(-1.5, 1.5, 3), r.uniform(-5, 5, 3))

    def _a_bewegen(self, t, a):
        """Teil oder Gruppe auf neue Lage: pos (Verschiebung), dreh (Grad), skala; jeweils relativ zur Ausgangslage."""
        for x in self._ids(a):
            z = self.G[x] if x in self.G else self.T[x]
            for k, w in (('pos', 'weg' if x in self.G else 'pos'), ('dreh', 'dreh'), ('skala', 'skala')):
                if k in a:
                    z[w].ziel(t, a.get('dauer', 1.), a[k] if isinstance(a[k], list) else [a[k]] * 3, a.get('kurve', 'weich'))

    def _a_fahrt(self, t, a):
        """Gruppe fährt eine Strecke ab: strecke, von und bis (Anteil 0..1), dauer, kurve. Fahrtrichtung -y, z zeigt nach oben."""
        for x in self._ids(a):
            q = self.strecken[a['strecke']]; self.G[x]['fahrt'].append((t, a.get('dauer', 2.), KURVEN[a.get('kurve', 'linear')], q, a.get('von', 0.), a.get('bis', 1.))); self.G[x]['fahrt'].sort(key=lambda z: z[0])

    def _fahrt_matrix(self, F, t):
        k = [f for f in F if f[0] <= t]
        if not k:
            return None
        t0, d, kv, (P, O, s), a, b = k[-1]; l = s[-1] * (a + (b - a) * kv(min(1., (t - t0) / d))); g = lambda A, x: np.array([np.interp(x, s, A[:, i]) for i in range(3)]); p = g(P, l); T = g(P, min(s[-1], l + .6)) - g(P, max(0., l - .6)); T /= np.linalg.norm(T); o = g(O, l); o -= (o @ T) * T; o /= np.linalg.norm(o); y = -T; x = np.cross(y, o); return Matrix([[x[i], y[i], o[i], p[i]] for i in range(3)] + [[0, 0, 0, 1]])

    def _a_wackeln(self, t, a):
        for x in self._ids(a):
            (self.G[x] if x in self.G else self.T[x])['wack'].append((t, a.get('dauer', 1.5), a.get('grad', 4.), a.get('tempo', 1.6), a.get('achse', 'x')))

    def _a_form(self, t, a):
        """Formänderung eines Naturkörpers: form 'loch' oder 'loch_tief', wert 0..1."""
        for x in self._ids(a):
            f = self.T[x]['form'].setdefault(a['form'], Spur(0.)); f.ziel(t, a.get('dauer', 1.2), a.get('wert', 1.), a.get('kurve', 'weich'))

    def _a_erde(self, t, a):
        """Hohlraum im Erdreich ausheben oder zuschütten: id, wert 0..1."""
        self.erde.spur[a['id']].ziel(t, a.get('dauer', 1.2), a.get('wert', 1.), a.get('kurve', 'weich'))

    def _a_tropfen(self, t, a):
        """Regen von einer Decke: pos (Mitte), b, t (Fläche), z0 (Boden), z1 (Decke), menge, dauer."""
        r = np.random.default_rng(int(t * 10)); n = int(a.get('menge', 420)); p = np.array(a['pos'], float); x = p[0] + r.uniform(-.5, .5, n) * a.get('b', 10); y = p[1] + r.uniform(-.5, .5, n) * a.get('t', 8); ph = r.uniform(0, 1, n); z0, z1 = a.get('z0', 0.), a.get('z1', 8.); D = a.get('dauer', 3.); T = math.sqrt((z1 - z0) / 4.9); g = a.get('gross', .07) * r.uniform(.7, 1.3, n)

        def f(z):
            u = (z / T * .8 + ph) % 1; geb = z - u * T / .8; return np.stack([x, y, z1 - (z1 - z0) * u ** 1.7], 1), g * ((geb > -.01) & (geb < D))
        self._wolke('gischt', n, f, t, t + D + T * 1.3, 'welt', 6)

    def _a_ton(self, t, a):
        """Nur ein Geräusch (bcc/ton.py), kein Bild: art, dauer."""

    def _a_licht(self, t, a):
        for k, v in self.stimmung[a['stimmung']].items():
            self.licht[k].ziel(t, a.get('dauer', 1.5), v)

    def _a_sturm(self, t, a):
        self.sturm.ziel(t, a.get('dauer', 1.), a.get('staerke', 1.))

    def _a_blitz(self, t, a):
        self.blitze.append(t)

    def _a_welle(self, t, a):
        """Große Einzelwelle; ihr Kamm erreicht den Ursprung genau zum Zeitpunkt t."""
        self.wellen.append(dict(t=t, hoehe=a.get('hoehe', 6.), richtung=a.get('richtung', 90), breite=a.get('breite', 7.), tempo=a.get('tempo', 13.), ort=self.G[a.get('um', 'welt')]['weg'](t)))

    def _a_hund(self, t, a):
        self.Hd.append(dict(a, t=t))

    def _a_person(self, t, a):
        self.P[a['id']]['K'].append(dict(a, t=t))

    # --- Partikel: ein Netz aus vielen kleinen Kugeln, dessen Punkte je Bild gesetzt werden
    def _wolke(self, mat, n, f, t0, t1, gruppe, ecken=8):
        b = Bau(); b.kugel((0, 0, 0), 1., mat, ecken); K = b.V[0]; F = b.F[0]; m = len(K); V = np.tile(K, (n, 1)); FF = np.vstack([F + i * m for i in range(n)]); q = Bau(); q.roh(V, FF, mat); me = q.netz('P_' + mat, self.M, glatt=(mat,)); o = self.obj('P_' + mat, me, self.G[gruppe]['e']); o.visible_shadow = mat not in ('dampf', 'staub', 'gischt'); o.visible_diffuse = o.visible_glossy = mat not in ('dampf', 'staub'); self.partikel.append(dict(o=o, f=f, t0=t0, t1=t1, K=K, m=m))

    def _a_dampf(self, t, a):
        """Aufsteigender Dampf oder Rauch, bis: Dauer in Sekunden."""
        r = np.random.default_rng(int(t * 10)); n = int(a.get('menge', 16) * 1.8); p = np.array(a['pos'], float); R = a.get('r', 1.5); g = a.get('gross', .5); ph = r.uniform(0, 1, n); x = r.normal(size=(n, 2)) * R * .5; D = a.get('dauer', 999); leb = 2.6; g = g * .72; h = a.get('hoehe', 3.)

        def f(z):
            u = (z / leb + ph) % 1; an = np.clip(z / .8, 0, 1) * np.clip((D - z) / 1., 0, 1); return np.stack([p[0] + x[:, 0] * (1 + u) + u * a.get('wind', .8), p[1] + x[:, 1] * (1 + u), p[2] + u * h], 1), g * np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** .7 * (.5 + u) * an
        self._wolke('dampf', n, f, t, t + D, a.get('gruppe', 'welt'), 12)

    def _a_staub(self, t, a):
        r = np.random.default_rng(int(t * 10)); n = a.get('menge', 18); p = np.array(a['pos'], float); R = a.get('r', 2.); w = r.uniform(0, 6.283, n); q = r.uniform(.5, 1.2, n)
        self._wolke(a.get('material', 'staub'), n, lambda z: (np.stack([p[0] + np.cos(w) * R * q * (1 - math.exp(-3 * z)) * 1.4, p[1] + np.sin(w) * R * q * (1 - math.exp(-3 * z)) * 1.4, p[2] + .25 * R * q * z ** .5], 1), R * .26 * q * math.sin(math.pi * min(1, (z + .08) / 1.3))), t, t + 1.2, a.get('gruppe', 'welt'), 12)

    def _a_spritzer(self, t, a):
        """Wasser- oder Splitterfontäne."""
        r = np.random.default_rng(int(t * 10)); n = int(a.get('menge', 90) * 2.6); p = np.array(a['pos'], float); s = a.get('staerke', 7.); b = a.get('breite', 1.); v = np.stack([r.normal(size=n) * s * .28, r.normal(size=n) * s * .28, r.uniform(.35, 1., n) * s], 1) + np.array(a.get('richtung', [0, 0, 0]), float); x = r.normal(size=(n, 3)) * [b * .5, b * .5, .1]; g = a.get('gross', .15) * r.uniform(.25, .80, n) ** 1.3
        self._wolke(a.get('material', 'gischt'), n, lambda z: (p + x + v * z - np.array([0, 0, 4.9]) * z * z, g * np.clip(1.15 - z / a.get('leben', 1.5), 0, 1)), t, t + a.get('leben', 1.5) * 1.15, a.get('gruppe', 'welt'))

    def _a_strahl(self, t, a):
        """Dauerhafter Wasserstrahl von pos mit Geschwindigkeit richtung."""
        r = np.random.default_rng(int(t * 10)); n = int(a.get('menge', 240) * 2.6); p = np.array(a['pos'], float); v0 = np.array(a['richtung'], float); L = a.get('leben', 1.1); ph = r.uniform(0, 1, n); x = r.normal(size=(n, 3)) * a.get('r', .5) * .42; v = v0 + r.normal(size=(n, 3)) * .06 * np.linalg.norm(v0); g = a.get('gross', .20) * r.uniform(.16, .62, n); D = a.get('dauer', 1.5)

        def f(z):
            u = ((z / L + ph) % 1) * L; geb = z - u; return p + x + v * u[:, None] - np.array([0, 0, 4.9]) * (u ** 2)[:, None], g * ((geb > 0) & (geb < D))
        self._wolke('gischt', n, f, t, t + D + L, a.get('gruppe', 'welt'))

    def _a_fluss(self, t, a):
        """Leuchtende Perlen fließen einen Weg entlang (zeigt Wärme, Strom, Luft)."""
        P = glaetten(a['punkte'], 10); s = bogenlaenge(P); n = a.get('menge', 14); D = a.get('dauer', 3.); v = a.get('tempo', 5.)

        def f(z):
            u = (np.arange(n) / n + z * v / s[-1]) % 1 * s[-1]; an = min(1, z / .3) * min(1, max(0, (D - z) / .3)); return np.stack([np.interp(u, s, P[:, i]) for i in range(3)], 1), np.full(n, a.get('gross', .16)) * an
        self._wolke(a.get('material', 'licht'), n, f, t, t + D, a.get('gruppe', 'welt'), 10)

    def _a_schnee(self, t, a):
        r = np.random.default_rng(9); n = 420; p = r.uniform(-1, 1, (n, 3)) * [26, 26, 11]; D = a.get('dauer', 99); m = np.array(a.get('pos', [0, 0, 14]), float); self._wolke('schnee', n, lambda z: (np.stack([p[:, 0] + np.sin(z + p[:, 1]) * .6, p[:, 1], (p[:, 2] - 1.8 * z + 11) % 22 - 11], 1) + m, np.full(n, .055) * min(1, z / .6)), t, t + D, 'welt', 6)

    def _regen(self):
        r = np.random.default_rng(4); n = 1500; self.rp = r.uniform(-1, 1, (n, 3)) * [22, 22, 13]; q = Bau(); d = np.array([.16, 0, -1.]) * .75; V, F = [], []
        for i in range(n):
            k = 4 * i; V += [[0, 0, 0]] * 4; F.append([k, k + 1, k + 2, k + 3])
        q.roh(V, F, 'regen'); self.regen = self.obj('Regen', q.netz('Regen', self.M)); self.regen.visible_shadow = self.regen.visible_diffuse = self.regen.visible_glossy = False; self.rd = d

    def _setze_regen(self, t):
        k = float(self.sturm(t)); self.regen.hide_render = k < .25
        if k < .25:
            return
        c = np.array(self.cam.location); p = self.rp + np.array([3.4, 0, -21.]) * t; p = (p - c + [22, 22, 13]) % [44, 44, 26] - [22, 22, 13] + c; s = np.array(self.cam.matrix_world.to_3x3().col[0]) * .011; V = np.stack([p - s, p + s, p + s + self.rd, p - s + self.rd], 1); d = np.linalg.norm(p - c, axis=1); V[(d < 3) | (np.arange(len(p)) > k * 1500)] = 0; self.regen.data.vertices.foreach_set('co', V.ravel()); self.regen.data.update()

    # ---------------------------------------------------------------- Zustand zur Zeit t
    @staticmethod
    def _wack(L, t):
        r = np.zeros(3)
        for t0, d, g, f, ax in L:
            if 0 < t - t0 < d:
                r['xyz'.index(ax)] += g * math.sin(2 * math.pi * f * (t - t0)) * (1 - (t - t0) / d) ** 1.3
        return r

    def setze(self, t):
        self.t = t; self._setze_licht(t); self.M.t1.inputs[0].default_value = t * .5; self.M.t1.inputs[2].default_value = t * .6
        if hasattr(self, 'erde'):
            self.erde.setze(t)
        for f in self.takt:
            f(t)
        for k, g in self.G.items():
            p = g['pos'] + g['weg'](t); r = g['dreh'](t) + self._wack(g['wack'], t)
            if g['schwimmt']:
                q = g['schwimmt']; x, y = np.array([p[0], p[0] + 7, p[0] - 7, p[0], p[0]]), np.array([p[1], p[1], p[1], p[1] + 7, p[1] - 7]); z, _ = self.wasserhoehe(x, y, t); p = p + [0, 0, float(z.mean()) * .32 * q]; r = r + np.array([math.degrees(math.atan((z[3] - z[4]) / 14)), -math.degrees(math.atan((z[1] - z[2]) / 14)), 0]) * .28 * q
            fm = self._fahrt_matrix(g['fahrt'], t) if g['fahrt'] else None
            if fm is not None:
                g['e'].matrix_basis = Matrix.Translation(Vector(p - g['pos'])) @ fm @ Euler([a * GRAD for a in r]).to_matrix().to_4x4(); continue
            g['e'].location = p; g['e'].rotation_euler = [a * GRAD for a in r]; g['e'].scale = g['skala'](t)
        bpy.context.view_layer.update()
        for x in self.T.values():
            pp, dd, ss = x['pos'](t), x['dreh'](t) + self._wack(x['wack'], t), x['skala'](t); mp = x['p'].get('pos', [0, 0, 0]); lokal = Matrix.Translation(Vector(mp) + Vector(pp)) @ Euler([a * GRAD for a in dd]).to_matrix().to_4x4() @ Matrix.Diagonal((*[max(1e-3, s) for s in ss], 1)) @ Matrix.Translation(-Vector(mp))
            for nm, sp in x['form'].items():
                for l in x['L']:
                    if l['o'].data.shape_keys:
                        l['o'].data.shape_keys.key_blocks[nm].value = float(sp(t))
            for l in x['L']:
                m = lokal @ l['m']; da = x['von_anfang'] or (l['bau'] is not None and t >= l['bau'][1])
                if l['spin'] and da:
                    ax, v = l['spin']; w = (t * v * 2 * math.pi * (1 + 1.6 * float(self.sturm(t)))) % (2 * math.pi); m = m @ Matrix.Rotation(w, 4, ax.upper())
                if da and l['bau'] and not x['von_anfang']:
                    art, t0, d, aus = l['bau']; u = min(1., (t - t0) / d)
                    if u < 1:
                        if art == 'fallen':
                            m = Matrix.Translation(Vector((0, 0, aus[2] * (1 - KURVEN['aufprall'](u))))) @ m @ Matrix.Scale(min(1, .4 + u * 3), 4)
                        elif art == 'schieben':
                            m = Matrix.Translation(Vector(aus) * (1 - KURVEN['aus'](u))) @ m @ Matrix.Scale(min(1, .3 + u * 3), 4)
                        elif art == 'wachsen':
                            m = m @ Matrix.Diagonal((1, 1, max(.01, KURVEN['aus'](u)), 1))
                        else:
                            m = m @ Matrix.Scale(max(.01, KURVEN['ruck'](u)), 4)
                if da and l['weg'] and t >= l['weg'][1]:
                    art, t0, d, v, w = l['weg']; z = t - t0; u = z / d
                    if u >= 1:
                        da = False
                    elif art == 'sinken':
                        m = Matrix.Translation(Vector((0, 0, -7 * u ** 1.8))) @ m @ Euler([a * .12 * u for a in w]).to_matrix().to_4x4()
                    elif art == 'fliegen':
                        m = Matrix.Translation(Vector(v * z - np.array([0, 0, 4.9]) * z * z)) @ m @ Euler([a * z * .5 for a in w]).to_matrix().to_4x4()
                    elif art == 'schrumpfen':
                        m = m @ Matrix.Scale(max(.01, 1 - KURVEN['weich'](u)), 4)
                    else:
                        da = False
                l['o'].hide_render = l['o'].hide_viewport = not da
                if da:
                    l['o'].matrix_basis = m
        if self.umg['boden'] != 'meer':
            v = self.M.t2.inputs; v[0].default_value = -t * (2.2 + 5 * float(self.sturm(t))); v[2].default_value = t * .25
        for p in self.partikel:
            an = p['t0'] <= t <= p['t1']; p['o'].hide_render = not an
            if an:
                c, g = p['f'](t - p['t0']); V = np.repeat(c, p['m'], 0) + np.tile(p['K'], (len(c), 1)) * np.repeat(np.broadcast_to(g, len(c)), p['m'])[:, None]; p['o'].data.vertices.foreach_set('co', V.ravel()); p['o'].data.update()
        self._setze_wesen(self.ho, self.Hd, t, None)
        for p in self.P.values():
            self._setze_wesen(p['o'], p['K'], t, p['p'])
        if self.umg['boden'] == 'meer':
            self._setze_meer(t)

    def _setze_wesen(self, o, K, t, mensch):
        k = [x for x in K if x['t'] <= t][-1]; pose = k['pose']
        o.hide_render = pose == 'weg'
        if pose == 'weg':
            return
        o.parent = self.G[k.get('gruppe', 'welt')]['e']; z = t - k['t']; s = k.get('gross', 1.); blick = k.get('blick', 0.) * GRAD; dreh = k.get('neigung', 0.) * GRAD
        if k.get('weg'):
            P = glaetten(k['weg'], 10); l = bogenlaenge(P); D = k.get('dauer', 1.5); u = min(1., z / D); f = KURVEN[k.get('kurve', 'linear')](u); q = f * l[-1]; p = np.array([np.interp(q, l, P[:, i]) for i in range(3)]); p[2] += k.get('bogen', 0.) * 4 * u * (1 - u)
            v = np.array([np.interp(min(l[-1], q + .1), l, P[:, i]) for i in range(3)]) - np.array([np.interp(max(0, q - .1), l, P[:, i]) for i in range(3)])
            if 'blick' not in k and np.hypot(v[0], v[1]) > .02:
                blick = math.atan2(v[1], v[0]) + math.pi / 2
            dreh += k.get('salto', 0.) * GRAD * u
            if u >= 1:
                pose = k.get('danach', 'stehen'); blick = k['blick_danach'] * GRAD if 'blick_danach' in k else blick
        else:
            p = np.array(k['pos'], float)
        if pose == 'weg':
            o.hide_render = True; return
        if pose == 'schwimmen' and self.umg['boden'] == 'meer' and k.get('gruppe', 'welt') == 'welt':
            p = p.copy(); p[2] = float(self.wasserhoehe(p[:1], p[1:2], t)[0][0]) - .52 * s
        if mensch is None:
            o.data = self.hnetz.phase(pose, t)
        else:
            a = mensch.get('art', 'mann'); o.data = self.fig.netz(a, 'gehen', int(z / figuren.ZYKLUS_S * figuren.PHASEN * k.get('tempo', 1.)) % figuren.PHASEN, mensch.get('palette', 0)) if pose == 'gehen' else self.fig.netz(a, 'stehen', 0, mensch.get('palette', 0))
        o.matrix_basis = Matrix.LocRotScale(Vector(p), Euler((dreh, 0, blick), 'XYZ'), Vector((s, s, s)))

    # ---------------------------------------------------------------- Kamera
    def shot_bei(self, t):
        return next((i for i, s in enumerate(self.S) if t < s['ende'] - 1e-6), len(self.S) - 1)

    def kamera(self, i, t):
        """Kamera auf einer Kugel um das Ziel: winkel (0 = von vorn, -y), hoehe in Grad, abstand; *_ende für die Fahrt."""
        k = self.E[i]['kamera']; s = self.S[i]
        if k.get('an'):                                              # Mitfahrkamera: fest an einer Gruppe, Koordinaten in deren System
            u = (t - s['start']) / max(.01, s['ende'] - s['start']); m = self.G[k['an']]['e'].matrix_world; f = lambda n: m @ Vector(np.array(k[n], float) + (np.array(k.get(n + '_ende', k[n]), float) - np.array(k[n], float)) * u); self.oben = (m.to_3x3() @ Vector((0, 0, 1))).normalized() if k.get('kippt', True) else None; return np.array(f('ort')), np.array(f('ziel')), k.get('brennweite', 22)
        self.oben = None; u = (t - s['start']) / max(.01, s['ende'] - s['start']); u = u if k.get('kurve') == 'linear' else .65 * u + .35 * KURVEN['weich'](min(1, max(0, u))); g = lambda n, d: k.get(n, d) + (k.get(n + '_ende', k.get(n, d)) - k.get(n, d)) * (u if k.get('bewegt') or i == len(self.S) - 1 else .5 + (u - .5) * RUHE)   # ruhige Kamera: Drehung und Zoom nur mit "bewegt": true voll
        z = np.array(k.get('ziel', [0, 0, 5]), float); z = z + (np.array(k.get('ziel_ende', z), float) - z) * u; h, w, d = g('hoehe', 20) * GRAD, g('winkel', 0) * GRAD, g('abstand', 30)
        if k.get('folgt') == 'hund' and not self.ho.hide_render:
            z = z + np.array(self.ho.matrix_world.translation)
        elif k.get('folgt') in self.G:
            z = z + np.array(self.G[k['folgt']]['e'].matrix_world.translation)
        p = z + d * np.array([math.cos(h) * math.sin(w), -math.cos(h) * math.cos(w), math.sin(h)]); r = k.get('ruetteln', 0.) + .25 * float(self.sturm(t))
        if r:
            p = p + r * d * .006 * np.array([math.sin(t * 23) + math.sin(t * 37 + 1), 0, math.sin(t * 29 + 2) + math.sin(t * 41)]); 
        return p, z, g('brennweite', 28)

    def _blick(self, p, z):
        r = (Vector(z) - Vector(p)).normalized()
        if self.oben is None:
            return r.to_track_quat('-Z', 'Y').to_euler()
        x = r.cross(self.oben).normalized(); y = x.cross(r); return Matrix([[x[i], y[i], -r[i]] for i in range(3)]).to_euler()

    def _schneise(self, i):
        """Pflanzen, die in Einstellung i zwischen Kamera und Motiv stehen, werden für diese Einstellung ausgeblendet."""
        if i in self.schneisen:
            return self.schneisen[i]
        s = self.S[i]; W = []; L = []
        for u in (0., .25, .5, .75, 1.):
            p, z, _ = self.kamera(i, s['start'] + (s['ende'] - s['start']) * u); d = np.linalg.norm(z - p); W += [(p + (z - p) * q, d * q * (.29 if q < .6 else .17)) for q in np.linspace(0, .86 if d > 6 else .5, 16)] + [(p, 1.5)]
        P = np.array([w[0] for w in W]); B = np.array([w[1] for w in W])
        beh = self.E[i]['kamera'].get('behalte', [])
        for o, x, y, z0, h, rk, zk, rs in self.pflanzen:
            if o.name.split('.')[0] in beh:
                continue                                                      # Krone: Radius rk ab Höhe zk, Stamm: Radius rs
            d = np.hypot(P[:, 0] - x, P[:, 1] - y); hz = P[:, 2] - z0
            if (((d < rk + B) & (hz > zk - B - 1.) & (hz < h + B + .5)) | ((d < rs + B * .7) & (hz < zk + 1) & (hz > -2))).any():
                L.append(o)
        self.schneisen[i] = L; return L

    def bild(self, t, i=None):
        t += 1e-3; self.setze(t); bpy.context.view_layer.update(); i = self.shot_bei(t) if i is None else i
        if self.pflanzen:
            weg = set(map(id, self._schneise(i))); [setattr(q[0], 'hide_render', id(q[0]) in weg) for q in self.pflanzen]; [setattr(q[0], 'hide_viewport', q[0].hide_render) for q in self.pflanzen]
            self.setze(t) if self.E[i]['kamera'].get('an') else None; bpy.context.view_layer.update()
        p, z, f = self.kamera(i, t)
        if self.umg['boden'] == 'meer':
            p[2] = max(p[2], float(self.wasserhoehe(p[:1], p[1:2], t)[0][0]) + .5)
        for o in self.s.objects:                                        # Vögel nie direkt vor der Kamera
            if o.name.startswith('Papagei') and np.linalg.norm(np.array(o.location) - p) < 24:
                o.hide_render = True
        self.cam.location = p; self.cam.data.lens = f; self.cam.rotation_euler = self._blick(p, z); bpy.context.view_layer.update()
        if hasattr(self, 'regen'):
            self._setze_regen(t)


def einstellungen(s, breite, hoehe, proben, threads=0):
    from .szene import einstellungen as alt
    alt(s, breite, hoehe, proben, threads); c = s.cycles; c.max_bounces = 4; c.transparent_max_bounces = 14; c.min_transparent_bounces = 14; c.transmission_bounces = 2; c.sample_clamp_indirect = 4.
    s.world.light_settings.ao_factor = .85; s.world.light_settings.distance = 14
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.view_settings.exposure = 0.
