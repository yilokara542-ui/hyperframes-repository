"""Materialien mit eingebautem Luftdunst. Alle Texturen sind prozedural, es werden keine Bilddateien benötigt."""
import bpy


class Netz:
    """Kleiner Helfer, um Shader-Knoten lesbar zu verdrahten."""

    def __init__(self, nt):
        self.nt = nt

    def k(self, typ, *ein, **props):
        n = self.nt.nodes.new(typ)
        io = props.pop('io', {})
        for a, b in props.items():
            setattr(n, a, b)
        for i, v in list(enumerate(ein)) + list(io.items()):
            if v is None:
                continue
            s = n.inputs[i]
            if hasattr(v, 'is_output'):
                self.nt.links.new(v, s)
            else:
                s.default_value = v
        return n

    def m(self, op, a, b=None, c=None, klemm=False):
        return self.k('ShaderNodeMath', a, b, c, operation=op, use_clamp=klemm).outputs[0]

    def mix(self, f, a, b):
        n = self.k('ShaderNodeMix', data_type='RGBA', io={0: f, 6: a, 7: b})
        return n.outputs[2]

    def stufe(self, x, a, b):
        return self.k('ShaderNodeMapRange', x, a, b, 0., 1., interpolation_type='SMOOTHSTEP').outputs[0]

    def rausch(self, vec, skala, detail=3., rau=.55):
        n = self.k('ShaderNodeTexNoise', io={'Vector': vec, 'Scale': skala, 'Detail': detail, 'Roughness': rau})
        return n.outputs[0]

    def zufall(self, vec):
        return self.k('ShaderNodeTexWhiteNoise', vec, noise_dimensions='3D').outputs[0]


def rgb(c):
    return (c[0], c[1], c[2], 1.)


class Materialien:
    def __init__(self, umg):
        self.u = umg
        self.lampen = []          # Knoten für Fensterlicht (Tageszeit)
        self._dunst_gruppe()
        self.alle()

    def _dunst_gruppe(self):
        """Luftperspektive: je weiter weg und je tiefer an der Wolkendecke, desto stärker der Dunst."""
        u = self.u
        g = bpy.data.node_groups.new('Dunst', 'ShaderNodeTree')
        g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader')
        g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
        n = Netz(g)
        ein, aus = g.nodes.new('NodeGroupInput'), g.nodes.new('NodeGroupOutput')
        d = n.k('ShaderNodeCameraData').outputs['View Distance']
        geo = n.k('ShaderNodeNewGeometry')
        z = n.k('ShaderNodeSeparateXYZ', geo.outputs['Position']).outputs[2]
        weit = n.m('SUBTRACT', 1., n.m('EXPONENT', n.m('DIVIDE', d, -u['dunst_weite'])))
        weit = n.m('MULTIPLY', weit, u.get('dunst_max', .93))
        tief = n.m('MULTIPLY', n.m('EXPONENT', n.m('DIVIDE', n.m('MAXIMUM', n.m('ADD', z, u.get('dunst_tiefer', 0.)), 0.), -max(u['boden_dunst'], .01))), u.get('boden_dunst_kraft', .75))
        tief = n.m('MULTIPLY', tief, n.stufe(d, 120., 900.))
        f = n.m('SUBTRACT', 1., n.m('MULTIPLY', n.m('SUBTRACT', 1., weit), n.m('SUBTRACT', 1., tief)))
        f = n.m('MULTIPLY', f, n.k('ShaderNodeLightPath').outputs['Is Camera Ray'])
        # Dunst leuchtet in Richtung Sonne wärmer
        s = u['sonne_richtung']
        dk = n.k('ShaderNodeVectorMath', geo.outputs['Incoming'], tuple(-x for x in s), operation='DOT_PRODUCT')
        self.sonnen_eingaenge = [(dk.inputs[1], -1)]
        dot = dk.outputs['Value']
        w = n.m('POWER', n.m('MAXIMUM', dot, 0.), 5.)
        em = n.k('ShaderNodeEmission', n.mix(w, rgb(u['dunst']), rgb(u['dunst_sonne'])), 1.)
        mx = n.k('ShaderNodeMixShader', f, ein.outputs[0], em.outputs[0])
        g.links.new(mx.outputs[0], aus.inputs[0])
        self.dunst = g

    def neu(self, name, dunst=True):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        n = Netz(nt)

        def fertig(shader):
            if dunst:
                g = nt.nodes.new('ShaderNodeGroup'); g.node_tree = self.dunst
                nt.links.new(shader, g.inputs[0]); shader = g.outputs[0]
            o = nt.nodes.new('ShaderNodeOutputMaterial')
            nt.links.new(shader, o.inputs[0])
            m.cycles.emission_sampling = 'NONE'     # Fenster und Lampen leuchten, zählen aber nicht als Lichtquellen (viel schneller)
            setattr(self, name, m)
            return m
        return n, fertig

    def glatt(self, name, farbe, rau=.5, metall=0., struktur=0., skala=1., leucht=0., **kw):
        n, fertig = self.neu(name)
        c = rgb(farbe)
        if struktur:
            pos = n.k('ShaderNodeNewGeometry').outputs['Position']
            r = n.rausch(pos, skala, 5.)
            c = n.mix(n.stufe(r, .3, .7), rgb([x * (1 - struktur) for x in farbe]), rgb([min(1, x * (1 + struktur * .6)) for x in farbe]))
        io = {'Base Color': c, 'Roughness': rau, 'Metallic': metall}
        if leucht:
            io.update({'Emission Color': rgb(farbe), 'Emission Strength': leucht})
        io.update(kw)
        fertig(n.k('ShaderNodeBsdfPrincipled', io=io).outputs[0])

    def alle(self):
        u = self.u
        nacht = u['fensterlicht']
        # --- Glasfassade: UV in Metern (u = Umfang, v = Höhe). Jedes Fenster bekommt eigene Tönung, Jalousien, Licht.
        for name, ton, ton2 in (('glas_a', (.070, .085, .085), (.20, .21, .19)), ('glas_b', (.13, .095, .060), (.34, .26, .17)),
                                ('glas_c', (.050, .075, .070), (.15, .20, .18))):
            n, fertig = self.neu(name)
            uv = n.k('ShaderNodeSeparateXYZ', n.k('ShaderNodeUVMap').outputs[0])
            info = n.k('ShaderNodeObjectInfo').outputs['Random']
            U, W = n.m('DIVIDE', uv.outputs[0], 1.8), n.m('DIVIDE', uv.outputs[1], 4.2)
            zelle = n.k('ShaderNodeCombineXYZ', n.m('FLOOR', U), n.m('FLOOR', W), info).outputs[0]
            zi = n.zufall(zelle)
            raum = n.zufall(n.k('ShaderNodeCombineXYZ', n.m('FLOOR', n.m('DIVIDE', U, 4.)), n.m('FLOOR', W), info).outputs[0])
            fu = n.m('FRACT', U)
            d = n.k('ShaderNodeCameraData').outputs['View Distance']
            nah = n.m('SUBTRACT', 1., n.stufe(d, 90., 330.))      # Fensterprofile: ab hier feiner als ein Pixel
            mittel = n.m('SUBTRACT', 1., n.stufe(d, 350., 1000.))  # einzelne Fenster
            pfosten = n.m('LESS_THAN', n.m('ABSOLUTE', n.m('SUBTRACT', fu, .5)), .455)
            pf = n.mix(nah, (.86, .86, .86, 1), pfosten)
            innen = n.mix(n.mix(mittel, (.42, .42, .42, 1), zi), rgb(ton), rgb(ton2))
            jal = n.m('MULTIPLY', n.m('GREATER_THAN', zi, .84), n.m('GREATER_THAN', n.m('FRACT', W), .45))
            innen = n.mix(n.m('MULTIPLY', n.m('MULTIPLY', jal, nah), .55), innen, (.42, .39, .34, 1))
            farbe = n.mix(pf, (.55, .54, .52, 1), innen)
            an = n.m('MULTIPLY', n.m('GREATER_THAN', n.m('ADD', n.m('MULTIPLY', raum, .35), n.m('MULTIPLY', zi, .65)), 1. - nacht['anteil'] * .8), pf)
            es = n.m('MULTIPLY', an, n.m('MULTIPLY', nacht['kraft'], n.m('ADD', .35, raum)))
            es = n.m('MULTIPLY', es, n.mix(nah, (.68, .68, .68, 1), n.m('LESS_THAN', n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', W), .52)), .34)))
            fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': farbe, 'Metallic': n.m('MULTIPLY', pf, .55), 'Roughness': n.m('ADD', .07, n.mix(mittel, (.10, .10, .10, 1), n.m('MULTIPLY', zi, .06))),
                       'Emission Color': (1., .55, .22, 1), 'Emission Strength': es}).outputs[0])
        # --- Helle Bauteile mit feiner Verwitterung
        n, fertig = self.neu('beton')
        pos = n.k('ShaderNodeNewGeometry').outputs['Position']
        r = n.rausch(n.k('ShaderNodeVectorMath', pos, (.35, .35, .05), operation='MULTIPLY').outputs[0], 1., 6., .65)
        fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': n.mix(n.stufe(r, .3, .72), (.50, .47, .43, 1), (.80, .775, .73, 1)), 'Roughness': .55}).outputs[0])
        # --- Deckenkanten: gleichen sich in der Ferne der Fassade an, sonst flimmern sie
        n, fertig = self.neu('kante')
        d = n.k('ShaderNodeCameraData').outputs['View Distance']
        fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': n.mix(n.stufe(d, 180., 950.), (.70, .675, .63, 1), (.30, .29, .265, 1)), 'Roughness': .5}).outputs[0])
        # --- Gehwegplatten
        n, fertig = self.neu('pflaster')
        pos = n.k('ShaderNodeNewGeometry').outputs['Position']
        t = n.k('ShaderNodeTexBrick', offset=.5, io={'Vector': pos, 'Color1': (.44, .415, .38, 1), 'Color2': (.55, .525, .485, 1), 'Mortar': (.21, .20, .19, 1), 'Scale': 1.,
                'Mortar Size': .012, 'Brick Width': 1.2, 'Row Height': .6})
        fl = n.rausch(pos, .35, 6., .65)
        c = n.mix(n.m('MULTIPLY', n.stufe(fl, .4, .75), .35), t.outputs[0], (.24, .23, .22, 1))
        bump = n.k('ShaderNodeBump', io={'Strength': .25, 'Distance': .01, 'Height': n.m('SUBTRACT', 1., t.outputs[1])})
        fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': c, 'Roughness': n.m('ADD', .34, n.m('MULTIPLY', fl, .4)), 'Normal': bump.outputs[0]}).outputs[0])
        # --- Einfache Oberflächen
        self.glatt('asphalt', (.075, .075, .078), .75, struktur=.35, skala=1.2)
        self.glatt('radweg', (.36, .135, .075), .7, struktur=.2, skala=1.)
        self.glatt('metall', (.55, .55, .54), .28, .9)
        self.glatt('dunkel', (.045, .046, .05), .4, .5)
        self.glatt('gold', (.78, .46, .16), .25, .95)
        self.glatt('holz', (.30, .15, .065), .55, struktur=.45, skala=3.)
        self.glatt('weiss', (.84, .83, .80), .22, 0., **{'Coat Weight': .6})
        self.glatt('orange', (.85, .25, .03), .35)
        self.glatt('stamm', (.14, .09, .055), .9, struktur=.4, skala=4.)
        self.glatt('erde', (.10, .065, .04), .95, struktur=.4, skala=2.)
        self.glatt('gruen', (.075, .17, .035), .9, struktur=.55, skala=.8)
        self.glatt('licht', (1., .74, .45), .5, leucht=u.get('lampen', 2.))
        self.glatt('scheibe', (.03, .035, .035), .04, .2)
        # --- Laub: durchscheinende Blätter
        n, fertig = self.neu('laub')
        zi = n.k('ShaderNodeObjectInfo').outputs['Random']
        gi = n.k('ShaderNodeNewGeometry').outputs['Random Per Island']
        c = n.mix(gi, (.035, .105, .016, 1), (.17, .29, .045, 1))
        c = n.mix(n.m('MULTIPLY', zi, .35), c, (.25, .25, .05, 1))
        fertig(n.k('ShaderNodeMixShader', .35, n.k('ShaderNodeBsdfPrincipled', io={'Base Color': c, 'Roughness': .5}).outputs[0],
                   n.k('ShaderNodeBsdfTranslucent', c).outputs[0]).outputs[0])
        # --- Klares Glas (Geländer, Bahnfenster): günstig ohne Brechung
        n, fertig = self.neu('klarglas')
        fr = n.k('ShaderNodeFresnel', 1.45).outputs[0]
        fertig(n.k('ShaderNodeMixShader', n.m('ADD', .06, n.m('MULTIPLY', fr, .8), klemm=True), n.k('ShaderNodeBsdfTransparent', (.90, .95, .93, 1)).outputs[0],
                   n.k('ShaderNodeBsdfGlossy', (.9, .95, .95, 1), .03).outputs[0]).outputs[0])
        # --- Wasser
        n, fertig = self.neu('wasser')
        pos = n.k('ShaderNodeNewGeometry').outputs['Position']
        self.wasser_zeit = n.k('ShaderNodeCombineXYZ', 0., 0., 0.)
        p2 = n.k('ShaderNodeVectorMath', pos, self.wasser_zeit.outputs[0]).outputs[0]
        w = u.get('wellen', 1.)
        h = n.m('ADD', n.rausch(p2, 1.1 / w, 3.), n.m('MULTIPLY', n.rausch(p2, 5. / w, 2.), .25))
        bump = n.k('ShaderNodeBump', io={'Strength': .35, 'Distance': .10 * w, 'Height': h})
        fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': rgb(u.get('wasser', (.02, .11, .11))), 'Roughness': .04, 'Normal': bump.outputs[0], 'Specular IOR Level': .7}).outputs[0])
        # --- Nebelnetz: feines Maschengewebe, aus der Ferne ein schimmernder Schleier
        n, fertig = self.neu('netz')
        uv = n.k('ShaderNodeSeparateXYZ', n.k('ShaderNodeUVMap').outputs[0])
        d = n.k('ShaderNodeCameraData').outputs['View Distance']
        fern = n.stufe(d, 14., 60.)
        a = n.m('MAXIMUM', n.m('GREATER_THAN', n.m('FRACT', n.m('MULTIPLY', uv.outputs[0], 7.)), .84), n.m('GREATER_THAN', n.m('FRACT', n.m('MULTIPLY', uv.outputs[1], 7.)), .84))
        band = n.m('GREATER_THAN', n.m('FRACT', n.m('DIVIDE', uv.outputs[1], 4.)), .965)
        a = n.m('MAXIMUM', n.mix(fern, a, (.52, .52, .52, 1)), band)
        fertig(n.k('ShaderNodeMixShader', a, n.k('ShaderNodeBsdfTransparent').outputs[0],
                   n.k('ShaderNodeMixShader', .45, n.k('ShaderNodeBsdfPrincipled', io={'Base Color': (.93, .87, .72, 1), 'Roughness': .4}).outputs[0],
                       n.k('ShaderNodeBsdfTranslucent', (.9, .85, .7, 1)).outputs[0]).outputs[0]).outputs[0])
        # --- Fallendes Wasser: laufende Schlieren
        n, fertig = self.neu('wasserfall')
        pos = n.k('ShaderNodeNewGeometry').outputs['Position']
        self.fall_zeit = n.k('ShaderNodeCombineXYZ', 0., 0., 0.)
        q = n.k('ShaderNodeVectorMath', n.k('ShaderNodeVectorMath', pos, self.fall_zeit.outputs[0]).outputs[0], (7., 7., .8), operation='MULTIPLY').outputs[0]
        fertig(n.k('ShaderNodeMixShader', n.stufe(n.rausch(q, 1., 3.), .42, .62), n.k('ShaderNodeBsdfTransparent').outputs[0],
                   n.k('ShaderNodeBsdfPrincipled', io={'Base Color': (.86, .94, .95, 1), 'Roughness': .15, 'Emission Color': (.8, .92, .95, 1), 'Emission Strength': .25}).outputs[0]).outputs[0])
        # --- Tropfen
        n, fertig = self.neu('tropfen', dunst=False)
        fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': (.95, 1, 1, 1), 'Roughness': .0, 'IOR': 1.33, 'Transmission Weight': 1.}).outputs[0])
        # --- Boden: Wolken, Sand, Marsgestein, Fels
        n, fertig = self.neu('wolke')
        # Wolken streuen Licht: weiche Schatten, helle Kuppen, ausfransende Ränder
        geo = n.k('ShaderNodeNewGeometry'); pos = geo.outputs['Position']
        r = n.rausch(pos, .06, 7., .66)
        bump = n.k('ShaderNodeBump', io={'Strength': .5, 'Distance': 6., 'Height': r})
        hoch = n.stufe(n.k('ShaderNodeSeparateXYZ', pos).outputs[2], -55., 25.)
        gl = n.k('ShaderNodeEmission', n.mix(hoch, rgb([x * .62 for x in u['dunst']]), rgb([min(1.1, x * .6 + y * .55) for x, y in zip(u['dunst'], u['dunst_sonne'])])), 1.).outputs[0]
        sh = n.k('ShaderNodeMixShader', .50, n.k('ShaderNodeBsdfDiffuse', io={'Color': (.95, .95, .95, 1), 'Normal': bump.outputs[0]}).outputs[0], gl).outputs[0]
        rand = n.k('ShaderNodeLayerWeight', .5).outputs['Facing']
        weg = n.m('MULTIPLY', n.stufe(n.m('ADD', rand, n.m('MULTIPLY', n.m('SUBTRACT', r, .5), .5)), .72, 1.0), .92)
        fertig(n.k('ShaderNodeMixShader', weg, sh, n.k('ShaderNodeBsdfTransparent').outputs[0]).outputs[0])
        for name, a, b in (('sand', (.36, .30, .20), (.52, .45, .32)), ('mars', (.30, .095, .035), (.52, .21, .09)), ('fels', (.13, .115, .10), (.30, .265, .23))):
            n, fertig = self.neu(name)
            pos = n.k('ShaderNodeNewGeometry').outputs['Position']
            r = n.rausch(pos, .03, 9., .65)
            bump = n.k('ShaderNodeBump', io={'Strength': .7, 'Distance': 4., 'Height': n.rausch(pos, .12, 9., .7)})
            fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': n.mix(n.stufe(r, .3, .7), rgb(a), rgb(b)), 'Roughness': .95, 'Normal': bump.outputs[0]}).outputs[0])
        # --- Haut und Kleidung der blauen Menschen. Leichtes Eigenleuchten, damit sie auch im Schatten blau bleiben.
        n, fertig = self.neu('mensch')
        c = n.k('ShaderNodeVertexColor', layer_name='blau').outputs[0]
        fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': c, 'Roughness': .58, 'Emission Color': c, 'Emission Strength': .16,
                   'Sheen Weight': .25, 'Sheen Tint': (.35, .6, 1, 1)}).outputs[0])
