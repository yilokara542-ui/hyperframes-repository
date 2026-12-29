"""Welt der Serie THE CRAZY NEIGHBORHOOD: die Bauwelt (eine Zeitachse, an Wörter gebundene Ereignisse) plus Cartoon-Figuren, feinere Materialien und filmische Kamera."""
import json
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector
from . import bauwelt, cartoon
from .bauwelt import GRAD, KURVEN, Bauwelt, bogenlaenge
from .material import Netz
from .stadt import Bau
from .teile import glaetten

ANKER = ('hr', 'hl', 'hra', 'hla', 'kopf', 'brust')
bauwelt.UMGEBUNGEN['siedlung'] = dict(boden='wiese', licht='sommer')
bauwelt.LICHT.update({
    'sommer': dict(hoehe=46, azimut=-46, sonne=(1., .90, .74), kraft=4.3, oben=(.13, .34, .70), unten=(.66, .80, .90), um=1.20, lampen=0., weite=1500),
    'zimmer': dict(hoehe=46, azimut=-46, sonne=(1., .90, .74), kraft=4.3, oben=(.13, .34, .70), unten=(.66, .80, .90), um=1.35, lampen=.5, weite=1500),
    'abendrot': dict(hoehe=14, azimut=-58, sonne=(1., .60, .30), kraft=4.4, oben=(.16, .22, .50), unten=(.95, .60, .38), um=1.15, lampen=.6, weite=1300),
    'mondnacht': dict(hoehe=42, azimut=-35, sonne=(.58, .72, 1.), kraft=1.15, oben=(.018, .040, .13), unten=(.060, .11, .24), um=1.25, lampen=1., weite=1100),
})


class Cartoonwelt(Bauwelt):
    def __init__(self, assets, d, zeitplan):
        self.assets = assets; self.lib = json.loads(open(f'{assets}/serie/figuren.json').read()); super().__init__(assets, d, zeitplan)

    # ---------------------------------------------------------------- Materialien
    def _himmel(self):
        self._cm(); super()._himmel(); self.stimmung = dict(bauwelt.LICHT); self.licht = {k: bauwelt.Spur(v) for k, v in self.stimmung[self.d.get('licht', self.umg['licht'])].items()}; self.sonne.data.angle = GRAD * 3.2

    def _cm(self):
        M = self.M; self.CM = C = {}
        def neu(name, bau):
            n, fertig = M.neu('c_' + name); fertig(bau(n)); C[name] = bpy.data.materials['c_' + name]
        farbe = lambda n: n.k('ShaderNodeVertexColor', layer_name='farbe').outputs[0]; ruhe = lambda n: n.k('ShaderNodeAttribute', attribute_name='ruhe').outputs['Vector']; bump = lambda n, h, s, d=.004: n.k('ShaderNodeBump', io={'Strength': s, 'Distance': d, 'Height': h}).outputs[0]; mal = lambda n, c, f: n.k('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY', io={0: 1., 6: c, 7: n.k('ShaderNodeCombineColor', f, f, f).outputs[0]}).outputs[2]
        for name, dicht in (('gischt', .62), ('wasserstrahl', .60)):   # Tropfen und Strahlen: durchsichtig mit hellem Rand
            n, fertig = M.neu(name); lw = n.k('ShaderNodeLayerWeight', .42).outputs[1]; st = n.rausch(n.k('ShaderNodeVectorMath', n.k('ShaderNodeNewGeometry').outputs['Position'], M.t2.outputs[0]).outputs[0], 3.2, 3.) if name == 'wasserstrahl' else None; f = n.m('ADD', dicht * .45, n.m('MULTIPLY', lw, .75), klemm=True); f = n.m('ADD', f, n.m('MULTIPLY', n.stufe(st, .48, .66), .5), klemm=True) if st is not None else f; fertig(n.k('ShaderNodeMixShader', f, n.k('ShaderNodeBsdfTransparent', (.80, .95, .96, 1)).outputs[0], n.k('ShaderNodeBsdfPrincipled', io={'Base Color': (.72, .90, .93, 1), 'Roughness': .12, 'Emission Color': (.60, .84, .90, 1), 'Emission Strength': .16}).outputs[0]).outputs[0]); getattr(M, name).cycles.emission_sampling = 'NONE'
        neu('haut', lambda n: (lambda c: n.k('ShaderNodeBsdfPrincipled', io={'Base Color': c, 'Roughness': .52, 'Specular IOR Level': .32, 'Emission Color': c, 'Emission Strength': .05, 'Sheen Weight': .12, 'Normal': bump(n, n.rausch(ruhe(n), 60., 2.), .05)}).outputs[0])(farbe(n)))
        def stoff(n):
            r = ruhe(n); w = n.rausch(r, 170., 2.); falten = n.rausch(r, 7., 3.); c = mal(n, farbe(n), n.m('ADD', .84, n.m('MULTIPLY', falten, .32))); return n.k('ShaderNodeBsdfPrincipled', io={'Base Color': c, 'Roughness': .92, 'Specular IOR Level': .15, 'Sheen Weight': .22, 'Normal': bump(n, n.m('ADD', n.m('MULTIPLY', w, .10), n.m('MULTIPLY', falten, 1.3)), .5, .02)}).outputs[0]
        neu('stoff', stoff); neu('leder', lambda n: n.k('ShaderNodeBsdfPrincipled', io={'Base Color': farbe(n), 'Roughness': .48, 'Normal': bump(n, n.rausch(ruhe(n), 70., 2.), .12)}).outputs[0]); neu('perle', lambda n: n.k('ShaderNodeBsdfPrincipled', io={'Base Color': farbe(n), 'Roughness': .22}).outputs[0])
        neu('haar', lambda n: n.k('ShaderNodeBsdfPrincipled', io={'Base Color': mal(n, farbe(n), n.m('ADD', .70, n.m('MULTIPLY', n.rausch(n.k('ShaderNodeVectorMath', ruhe(n), (1., 1., .22), operation='MULTIPLY').outputs[0], 55., 3.), .62))), 'Roughness': .50, 'Specular IOR Level': .35, 'Normal': bump(n, n.rausch(n.k('ShaderNodeVectorMath', ruhe(n), (1., 1., .22), operation='MULTIPLY').outputs[0], 60., 2.), .45, .006)}).outputs[0])
        neu('auge', lambda n: (lambda c: n.k('ShaderNodeBsdfPrincipled', io={'Base Color': c, 'Roughness': .10, 'Emission Color': c, 'Emission Strength': .08}).outputs[0])(farbe(n))); neu('glanz', lambda n: n.k('ShaderNodeEmission', (1, 1, 1, 1), 1.6).outputs[0])
        from .siedlung import materialien
        materialien(self)
        for name, c, r in (('mund', (.055, .010, .012), .6), ('zahn', (.80, .78, .72), .35), ('zunge', (.46, .115, .115), .5)):
            C[name] = self.stoff_farbe(c, r)

    def stoff_farbe(self, c, r=.6, metall=0.):
        self._sf = getattr(self, '_sf', {}); k = (*[round(float(x), 4) for x in c[:3]], r, metall)
        if k not in self._sf:
            n, fertig = self.M.neu(f'f_{len(self._sf)}'); fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': (*k[:3], 1), 'Roughness': r, 'Metallic': metall}).outputs[0]); self._sf[k] = bpy.data.materials[f'f_{len(self._sf)}']
        return self._sf[k]

    # ---------------------------------------------------------------- Figuren
    def _gruppen(self):
        super()._gruppen()
        for i in self.d.get('schauspieler', []):
            for a in ANKER:
                e = self.obj(f'G_{i}_{a}', None); self.G[f'{i}_{a}'] = dict(e=e, pos=np.zeros(3), schwimmt=0., ufer=0, weg=bauwelt.Spur([0., 0, 0]), dreh=bauwelt.Spur([0., 0, 0]), skala=bauwelt.Spur([1., 1, 1]), wack=[], fahrt=[], anker=True)

    def _wesen(self):
        super()._wesen(); self.Sp = {}
        for i in self.d.get('schauspieler', []):
            a = cartoon.Schauspieler(self, self.lib[i], f'{self.assets}/serie/netze'); self.Sp[i] = dict(a=a, K=[dict(t=-9., weg_=True)]); self._zubehoer(a)

    def _zubehoer(self, a):
        """Brille, Schutzbrille, Kappe: fest am Kopf."""
        c = a.c; k = c['kopf']; m = np.array([0, 0, k['hoehe'] * .5]); rx, ry, rz = k['schaedel']; ax, az, r = k.get('auge_x', .073), a.az, a.ar; q = Bau(); yv = float(a.tiefe(ax, az)) - r * .42
        def bogen(P, R, mat, n=8):
            from .hafen import schlauch
            schlauch(q, P if len(P) > 4 else glaetten(P, 8), R, mat, n)
        if a.id == 'norbert':
            for s in (-1, 1):
                w = np.linspace(0, 2 * np.pi, 33); R = r * 1.12; bogen(np.stack([s * ax * 1.04 + np.cos(w) * R, np.full(33, yv - .006) + np.abs(np.cos(w)) * .004, az + np.sin(w) * R], 1), .0055, 'dunkel'); bogen([(s * (ax * 1.04 + R), yv, az), (s * (rx + .010), -.02, az + .004), (s * (rx + .012), .035, az - .01)], .005, 'dunkel')
        if a.id == 'elli':                                            # Schutzbrille auf der Stirn
            z = az + .112
            for s in (-1, 1):
                y = float(a.tiefe(s * .058, z)) - .012; q.rohr((s * .058, y + .02, z), (s * .060, y - .026, z + .012), .046, 'kupfer', 26, .044); q.rohr((s * .060, y - .024, z + .0118), (s * .060, y - .029, z + .0135), .036, 'fassade_c', 26)
            w = np.linspace(-1.05, np.pi + 1.05, 34); bogen(np.stack([np.cos(w) * (rx + .020), np.sin(w) * (ry + .020) + .010, z - .004 - .030 * np.clip(np.sin(w), 0, 1)], 1), .011, 'leder_d', 8)
        if a.id == 'postbote':
            from .teile import _drehkoerper
            b = Bau(); _drehkoerper(b, [(rx * 1.05, 0), (rx * 1.10, .05), (rx * 1.18, .085), (rx * .9, .115), (0, .125)], 'post_d', 32); _drehkoerper(b, [(rx * 1.055, .004), (rx * 1.105, .034)], 'gelb', 32); b.roh([(math.sin(t) * rx * 1.05 * f, -math.cos(t) * rx * 1.05 * f - .01 * (f > 1), .006 - .030 * (f > 1)) for f in (1., 1.42) for t in np.linspace(-1.0, 1.0, 15)], [[i, i + 1, i + 16, i + 15] for i in range(14)], 'dunkel'); o = self.obj('Zubehoer', b.netz('Kappe', self.M, glatt=('post_d', 'gelb')), a.kopf); o.location = (0, .008, m[2] + .088); o.rotation_euler = (-.10, 0, 0); a.obj.append(o)
            for s in (-1, 1):
                z = m[2] + k['nase']['z'] - .040; q.rohr((s * .006, float(a.tiefe(0, z)) - .004, z), (s * .055, float(a.tiefe(s * .05, z)) - .003, z + .006), .006, 'haar_d', 8, .003)
        if q.V:
            o = self.obj('Zubehoer', q.netz('Zubehoer', self.M, glatt=('dunkel', 'kupfer', 'leder_d', 'haar_d')), a.kopf); a.obj.append(o)

    def _boden(self):
        super()._boden(); self._ferne()

    def _ferne(self):
        """Hintergrund der Siedlung: weitere Häuserzeilen und Bäume, wenige Netze vielfach verwendet."""
        from .teile import FORMEN
        r = np.random.default_rng(12); N = [FORMEN['laubbaum'][0](dict(h=8.5, seed=k + 20, dicht=300))[0]['b'].netz('Fernbaum', self.M) for k in range(4)]; H = [FORMEN['haus_c'][0](dict(wand=w, dach=d, tuer=t, etagen=e))[0]['b'].netz('Fernhaus', self.M) for w, d, t, e in (('w_creme', 'd_rot', 't_blau', 2), ('w_weiss', 'd_dunkel', 't_rot', 2), ('w_gruen', 'd_braun', 't_holz', 1), ('w_rosa', 'd_rot', 't_gruen', 2))]; k = 0
        for y, dr in ((62, 0), (98, 180), (-62, 180), (-98, 0)):
            for x in range(-120, 121, 24):
                o = self.obj('Fernhaus', H[k % 4]); k += 1; X, Y = x + r.uniform(-3, 3), y + r.uniform(-3, 3); o.location = (X, Y, self.hoehe_boden(X, Y) - .1); o.rotation_euler[2] = dr * GRAD
        for x in (-92, 92, -124, 124):
            for y in (-17, 17):
                o = self.obj('Fernhaus', H[k % 4]); k += 1; o.location = (x, y, self.hoehe_boden(x, y) - .1); o.rotation_euler[2] = 0 if y > 0 else math.pi
        n = 0
        while n < 190:
            x, y = r.uniform(-190, 190), r.uniform(-170, 170)
            if abs(y) < 38 and abs(x) < 80 or abs(y) < 14 or min(abs(abs(y) - q) for q in (62, 98)) < 9 and abs((x + 12) % 24 - 12) < 8:
                continue
            o = self.obj('Fernbaum', N[n % 4]); n += 1; s = r.uniform(.7, 1.35); o.location = (x, y, self.hoehe_boden(x, y) - .15); o.scale = (s,) * 3; o.rotation_euler[2] = r.uniform(0, 6.28)

    def _a_ton(self, t, a):                                           # nur für die Tonspur
        pass

    def _a_strahl(self, t, a):                                        # feinere, dichtere Tropfen
        super()._a_strahl(t, dict(a, menge=a.get('menge', 240) * 1.5, gross=a.get('gross', .2) * .62))

    def _a_spritzer(self, t, a):
        m = a.get('material', 'gischt'); super()._a_spritzer(t, dict(a, menge=a.get('menge', 90) * (1.7 if m == 'gischt' else 1.2), gross=a.get('gross', .15) * (.62 if m == 'gischt' else .75)))

    def _a_spiel(self, t, a):
        """Regie für eine Figur: id, pos | weg+dauer, blick, pose, mimik, schaut (Figur | kamera | [x,y,z]), spricht. Fehlendes bleibt wie zuvor."""
        self.Sp[a['id']]['K'].append(dict(a, t=t))

    def _ereignisse(self):
        super()._ereignisse()
        for p in self.partikel:                                        # Tropfen enden mit dem Schnitt, nichts fliegt in die nächste Einstellung
            p['t1'] = min(p['t1'], self.S[self.shot_bei(max(0., p['t0'] + .03))]['ende'] - .002)
        for s in self.Sp.values():
            s['K'].sort(key=lambda x: x['t']); alt = {}; L = []
            for k in s['K']:
                n = {**{x: y for x, y in alt.items() if x not in ('weg', 'dauer', 'danach', 'kurve', 'bogen', 'ueber')}, **{x: y for x, y in k.items() if x not in ('aktion', 'wort', 'versatz')}}
                if 'weg' in k:
                    n['pos'] = k['weg'][-1]
                if k.get('raus'):
                    n['weg_'] = True
                elif 'pos' in k or 'weg' in k:
                    n['weg_'] = False
                if 'weg' in k and 'blick' not in k:
                    n.pop('blick', None)
                if 'spricht' not in k:
                    n['spricht'] = False
                n.pop('raus', None); L.append(n); alt = {**n}
                if 'weg' in k:                                          # nach dem Laufen: Blickrichtung merken
                    P = np.array(k['weg'], float); v = P[-1] - P[-2]; alt['blick'] = k.get('blick_danach', math.degrees(math.atan2(v[1], v[0])) + 90); alt['pose'] = k.get('danach', 'stehen')
            s['K'] = L

    def setze(self, t):
        super().setze(t); j = self.shot_bei(t); self.cam.location = self.kamera(j, t)[0]
        for i, s in self.Sp.items():
            self._setze_figur(i, s, t)
        bpy.context.view_layer.update()

    def _zustand(self, k, t):
        """Lage und Pose eines Regie-Eintrags zur Zeit t."""
        z = t - k['t']; pose = k.get('pose', 'stehen'); blick = k.get('blick', 0.) * GRAD
        if k.get('weg'):
            P = glaetten(k['weg'], 10) if len(k['weg']) > 2 else np.array(k['weg'], float); l = bogenlaenge(P); u = min(1., z / k.get('dauer', 1.5)); f = KURVEN[k.get('kurve', 'linear')](u); q = f * l[-1]; p = np.array([np.interp(q, l, P[:, j]) for j in range(3)]); p[2] += k.get('bogen', 0.) * 4 * u * (1 - u)
            if 'blick' not in k:
                v = np.array([np.interp(min(l[-1], q + .15), l, P[:, j]) - np.interp(max(0, q - .15), l, P[:, j]) for j in range(3)]); blick = math.atan2(v[1], v[0]) + math.pi / 2
            if u >= 1:
                pose = k.get('danach', 'stehen'); blick = k['blick_danach'] * GRAD if 'blick_danach' in k else blick
        else:
            p = np.array(k.get('pos', [0, 0, 0]), float)
        return p, blick, pose

    def _setze_figur(self, i, s, t):
        a = s['a']; L = [k for k in s['K'] if k['t'] <= t]; k = L[-1]
        if k.get('weg_'):
            return a.zeige(False)
        a.zeige(True, k.get('ohne_haar', False)); p, blick, pose = self._zustand(k, t); z = t - k['t']; po = cartoon.POSEN[pose](t); mi = cartoon.MIMIK[k.get('mimik', 'neutral')]; v = L[-2] if len(L) > 1 and not L[-2].get('weg_') else None
        if k.get('weg') and z >= k.get('dauer', 1.5):                  # vom Laufen ins Stehen
            u = min(1, (z - k.get('dauer', 1.5)) / .22); po = cartoon.mische(cartoon.POSEN[k.get('pose', 'gehen')](t), po, u * u * (3 - 2 * u))
        elif v and not k.get('hart'):
            d = k.get('ueber', .24); u = min(1., z / d)
            if u < 1:
                e = KURVEN['weich'](u); _, b0, p0 = self._zustand(v, t); po = cartoon.mische(cartoon.POSEN[p0](t), po, e) if p0 != pose else po
                if not k.get('weg') and np.linalg.norm(np.array(v.get('pos', p)) - p) < .4 and not v.get('weg'):
                    blick = b0 + ((blick - b0 + math.pi) % (2 * math.pi) - math.pi) * e
        if v and z < .16 and not k.get('hart'):
            mi = cartoon.mische(cartoon.MIMIK[v.get('mimik', 'neutral')], mi, KURVEN['weich'](z / .16))
        g = self.G[k.get('gruppe', 'welt')]['e'].matrix_world if k.get('gruppe') else None; kipp = None
        if g is not None:
            p = np.array(g @ Vector(p)); r = g.to_3x3() @ Vector((0, -1, 0)); blick += math.atan2(r[1], r[0]) + math.pi / 2
        sch = k.get('schaut'); ziel = None
        if sch == 'kamera':
            ziel = np.array(self.cam.location)
        elif isinstance(sch, str) and sch in self.Sp:
            q = self.Sp[sch]['a']; ziel = np.array((q.anker['kopf'] @ np.array([0, 0, .2, 1]))[:3]) if hasattr(q, 'anker') else None
        elif isinstance(sch, str) and sch in self.G:
            ziel = np.array(self.G[sch]['e'].matrix_world.translation)
        elif sch:
            ziel = np.array(sch, float)
        h = hash_(i); T = 2.7 + h % 5 * .31; q = (t + h % 7 * .53) % T; bl = max(0., 1 - abs(q - .08) / .08) if q < .16 else 0.; red = 0.
        if k.get('spricht'):
            red = max(0., .45 * math.sin(t * 21 + h) + .35 * math.sin(t * 13.3) + .30)
        a.setze(p, blick, po, mi, ziel, bl if mi['lo'] < 1.1 else 0., red, k.get('gross', 1.))
        for n in ANKER:
            self.G[f'{i}_{n}']['e'].matrix_world = Matrix(a.anker[n])

    # ---------------------------------------------------------------- Kamera
    def kamera(self, i, t):
        """Wie Bauwelt, dazu: figur (Ziel folgt dem Kopf), leichte Handkamera, volle Fahrten."""
        k = self.E[i]['kamera']
        if not k.get('figur'):
            alt = bauwelt.RUHE; bauwelt.RUHE = 1.
            try:
                p, z, f = super().kamera(i, t)
            finally:
                bauwelt.RUHE = alt
        else:
            s = self.S[i]; u = (t - s['start']) / max(.01, s['ende'] - s['start']); u = .5 * u + .5 * KURVEN['weich'](min(1, max(0, u))); g = lambda n, d: k.get(n, d) + (k.get(n + '_ende', k.get(n, d)) - k.get(n, d)) * u; q = self.Sp[k['figur']]; self.oben = None
            if not hasattr(self, '_kz'):
                self._kz = {}
            t1 = s['start'] + k.get('bei', .5) * (s['ende'] - s['start']); gr = [x for x in q['K'] if x['t'] <= t1][-1].get('gruppe', 'welt'); lage = lambda x: self.G[gr]['pos'] + self.G[gr]['weg'](x)
            if i not in self._kz:                                      # Kopfhöhe einmal je Einstellung bestimmen: ruhiges Bild, Gruppe (Boot, Flamingo) wird weich verfolgt
                self._setze_figur(k['figur'], q, t1 if gr == 'welt' else t); self._kz[i] = np.array((q['a'].anker['kopf'] @ np.array([0, 0, .20, 1]))[:3]) - lage(t); self._setze_figur(k['figur'], q, t)
            z = self._kz[i] + lage(t)
            z = z + np.array(k.get('versatz', [0, 0, 0]), float) + (np.array(k.get('versatz_ende', k.get('versatz', [0, 0, 0])), float) - np.array(k.get('versatz', [0, 0, 0]), float)) * u; h, w, d = g('hoehe', 5) * GRAD, g('winkel', 0) * GRAD, g('abstand', 2.4); p = z + d * np.array([math.cos(h) * math.sin(w), -math.cos(h) * math.cos(w), math.sin(h)]); f = g('brennweite', 40)
        if k.get('ruetteln') and k.get('figur'):
            p = p + k['ruetteln'] * .01 * np.array([math.sin(t * 23) + math.sin(t * 37 + 1), 0, math.sin(t * 29 + 2) + math.sin(t * 41)])
        d = np.linalg.norm(p - z); h_ = .0022 * d * k.get('hand', 1.); return p + h_ * np.array([math.sin(t * 1.1 + i), math.sin(t * .9 + 2 * i), math.sin(t * 1.4 + 3 * i)]), z, f


def hash_(s):
    return sum(ord(c) * (i + 3) for i, c in enumerate(s))
