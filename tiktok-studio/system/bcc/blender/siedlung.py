"""Umgebungen der Serie THE CRAZY NEIGHBORHOOD: detaillierte Cartoon-Häuser, Gärten, Fahrzeuge, Innenräume, Requisiten und Maschinen."""
import math
import random
import bpy
import numpy as np
from . import cartoon as K
from .hafen import schlauch
from .stadt import Bau
from .teile import _drehkoerper, glaetten

# Name: (Farbe linear, Rauheit, Farbschwankung, Größe der Schwankung, Relief, Metall)
STOFFE = {
    'w_gelb': ((.70, .47, .17), .8, .12, 1.2, .10), 'w_weiss': ((.76, .735, .68), .8, .07, .8, .10), 'w_blau': ((.20, .325, .40), .8, .14, 1.2, .10), 'w_grau': ((.40, .42, .40), .8, .12, 1.2, .10), 'w_gruen': ((.33, .42, .27), .8, .12, 1.2, .1), 'w_rosa': ((.62, .37, .29), .8, .12, 1.2, .1), 'w_creme': ((.70, .62, .47), .85, .10, 1., .1),
    'd_rot': ((.36, .115, .070), .8, .35, 2.4, .35), 'd_dunkel': ((.115, .115, .125), .8, .30, 2.4, .35), 'd_gruen': ((.13, .215, .175), .8, .3, 2.4, .35), 'd_braun': ((.21, .125, .080), .8, .3, 2.4, .35),
    'rahmen': ((.80, .785, .74), .55, .05, 2., .05), 't_rot': ((.42, .060, .045), .45, .10, 2., .05), 't_blau': ((.07, .19, .28), .45, .10, 2., .05), 't_gruen': ((.07, .20, .13), .45, .1, 2., .05), 't_beere': ((.30, .045, .11), .4, .1, 2., .05), 't_holz': ((.27, .13, .055), .55, .35, 6., .25),
    'holz_c': ((.42, .245, .125), .75, .40, 5., .35), 'holz_d': ((.20, .11, .055), .75, .40, 5., .35), 'holz_h': ((.60, .42, .245), .75, .30, 5., .3), 'stein': ((.42, .39, .345), .9, .35, 2.5, .8), 'gehweg': ((.47, .455, .42), .92, .18, 1.6, .35), 'bord': ((.52, .51, .48), .9, .2, 2., .4), 'asphalt_c': ((.150, .148, .150), .94, .30, 3., .6), 'strich': ((.72, .70, .64), .9, .25, 6., .3),
    'erde_c': ((.185, .105, .058), .98, .55, 3.5, 1.6), 'schlamm': ((.115, .070, .042), .45, .4, 3., 1.), 'laub_a': ((.110, .200, .040), .8, .45, 1.3, .0), 'laub_b': ((.165, .260, .055), .8, .45, 1.3, .0), 'laub_c': ((.080, .150, .040), .8, .4, 1.3, .0), 'rinde': ((.17, .105, .065), .95, .5, 5., 1.4), 'halm_a': ((.130, .240, .042), .85, .5, .35, 0.), 'halm_b': ((.215, .310, .070), .85, .5, .35, 0.), 'heu': ((.42, .35, .14), .9, .4, .5, 0.),
    'metall_c': ((.52, .53, .54), .34, .1, 4., .05, .85), 'chrom': ((.70, .70, .70), .16, .0, 1., .0, 1.), 'gummi': ((.030, .030, .032), .85, .1, 4., .1), 'plastik': ((.78, .76, .71), .45, .03, 2., .0), 'l_rot': ((.44, .050, .038), .28, .03, 2., 0.), 'l_blau': ((.075, .20, .32), .28, .03, 2., 0.), 'l_gelb': ((.68, .42, .045), .32, .06, 2., .05), 'l_gruen': ((.12, .27, .16), .28, .03, 2., 0.), 'l_creme': ((.72, .66, .52), .28, .03, 2., 0.), 'l_beere': ((.34, .05, .13), .28, .03, 2., 0.), 'l_tuerkis': ((.14, .38, .38), .35, .03, 2., 0.),
    'flamingo': ((.80, .30, .32), .38, .06, 2., .02), 'flamingo_d': ((.68, .19, .22), .38, .06, 2., .02), 'papier': ((.80, .77, .69), .95, .08, 3., .05), 'tinte': ((.045, .045, .06), .8, 0., 1., 0.), 'tuch_a': ((.74, .72, .67), .98, .08, 8., .4), 'tuch_b': ((.60, .20, .15), .98, .08, 8., .4), 'tuch_c': ((.20, .40, .42), .98, .08, 8., .4), 'schaum_c': ((.86, .87, .88), .7, .04, 3., .3), 'tapete': ((.42, .46, .35), .95, .06, 2., .05), 'polster': ((.36, .15, .085), .95, .18, 6., .5), 'teppich': ((.40, .16, .12), .98, .2, 8., .5), 'parkett': ((.38, .215, .11), .45, .35, 3., .12), 'ton': ((.50, .225, .12), .85, .15, 4., .2), 'messing': ((.60, .42, .16), .3, .1, 4., .05, .8), 'schwarz': ((.02, .02, .022), .5, .05, 3., .05), 'tee': ((.25, .10, .03), .1, 0., 1., 0.),
}


def materialien(w):
    """Alle Stoffe mit Farbschwankung und Relief, dazu Backstein, Fliesen, Wasser, Glas."""
    M = w.M
    for name, v in STOFFE.items():
        c, r, sw, gr, re = v[:5]; me = v[5] if len(v) > 5 else 0.; n, fertig = M.neu(name); pos = n.k('ShaderNodeTexCoord').outputs['Object']
        if name.startswith(('holz', 't_holz', 'parkett')):
            pos = n.k('ShaderNodeVectorMath', pos, (1., 1., .16) if name != 'parkett' else (.16, 1., 1.), operation='MULTIPLY').outputs[0]
        h = n.rausch(pos, gr, 4.); f = n.m('ADD', 1 - sw, n.m('MULTIPLY', h, sw * 2)); col = n.k('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY', io={0: 1., 6: (*c, 1), 7: n.k('ShaderNodeCombineColor', f, f, f).outputs[0]}).outputs[2]; io = {'Base Color': col, 'Roughness': r, 'Metallic': me}
        if re:
            io['Normal'] = n.k('ShaderNodeBump', io={'Strength': min(1., re), 'Distance': .02, 'Height': n.rausch(pos, gr * 9, 3.)}).outputs[0]
        if name.startswith(('laub', 'halm')):
            io.update({'Emission Color': col, 'Emission Strength': .10})
        fertig(n.k('ShaderNodeBsdfPrincipled', io=io).outputs[0])
    def ziegel(name, a, b, fuge, sk, br, ho, rau, fu=.012):
        n, fertig = M.neu(name); s = n.k('ShaderNodeSeparateXYZ', n.k('ShaderNodeTexCoord').outputs['Object']); g = n.k('ShaderNodeNewGeometry').outputs['Normal']; nz = n.m('ABSOLUTE', n.k('ShaderNodeSeparateXYZ', g).outputs[2]); oben = n.m('GREATER_THAN', nz, .7); u = n.m('ADD', s.outputs[0], n.m('MULTIPLY', s.outputs[1], n.m('SUBTRACT', 1., oben))); v = n.m('ADD', n.m('MULTIPLY', s.outputs[2], n.m('SUBTRACT', 1., oben)), n.m('MULTIPLY', s.outputs[1], oben)); t = n.k('ShaderNodeTexBrick', io={'Vector': n.k('ShaderNodeCombineXYZ', u, v, 0.).outputs[0], 'Color1': (*a, 1), 'Color2': (*b, 1), 'Mortar': (*fuge, 1), 'Scale': sk, 'Mortar Size': fu, 'Brick Width': br, 'Row Height': ho}); 
        if name.startswith('fliese'):
            t.offset = 0.
        fertig(n.k('ShaderNodeBsdfPrincipled', io={'Base Color': t.outputs[0], 'Roughness': rau, 'Normal': n.k('ShaderNodeBump', io={'Strength': .5, 'Distance': .02, 'Height': n.m('SUBTRACT', 1., t.outputs[1])}).outputs[0]}).outputs[0])
    ziegel('backstein', (.38, .155, .095), (.27, .100, .065), (.50, .46, .40), 1., .46, .16, .9); ziegel('fliese_w', (.76, .77, .75), (.70, .73, .72), (.40, .42, .42), 1., .30, .30, .18, .010); ziegel('fliese_t', (.16, .40, .40), (.22, .47, .46), (.68, .70, .67), 1., .25, .25, .2, .012); ziegel('platten', (.46, .445, .41), (.40, .39, .36), (.24, .23, .21), 1., 1.15, 1.15, .92, .022)
    # Wasser: klar, leicht türkis, Wellen und helle Lichtlinien
    for name, tief, hell, al, sk in (('wasser_c', (.035, .30, .34), (.42, .78, .76), .72, 1.5), ('flut_c', (.060, .165, .170), (.42, .58, .56), .80, .8)):
        n, fertig = M.neu(name); p = n.k('ShaderNodeVectorMath', n.k('ShaderNodeNewGeometry').outputs['Position'], M.t1.outputs[0]).outputs[0]; h = n.rausch(p, sk, 3.); h2 = n.rausch(p, sk * 2.7, 2.); li = n.m('POWER', n.m('SUBTRACT', 1., n.m('ABSOLUTE', n.m('SUBTRACT', n.m('MULTIPLY', h, 2.), 1.))), 11.); c = n.mix(n.m('MULTIPLY', li, .55), (*tief, 1), (*hell, 1)); q = n.k('ShaderNodeBsdfPrincipled', io={'Base Color': c, 'Roughness': .07, 'Emission Color': c, 'Emission Strength': .06, 'Normal': n.k('ShaderNodeBump', io={'Strength': .35, 'Distance': .16, 'Height': n.m('ADD', h, n.m('MULTIPLY', h2, .4))}).outputs[0]}).outputs[0]; fr = n.m('ADD', al, n.m('MULTIPLY', n.k('ShaderNodeLayerWeight', .3).outputs[1], .3), klemm=True); fertig(n.k('ShaderNodeMixShader', fr, n.k('ShaderNodeBsdfTransparent', (.70, .93, .92, 1)).outputs[0], q).outputs[0])
    n, fertig = M.neu('fenster_c'); fertig(n.k('ShaderNodeMixShader', n.m('ADD', .22, n.m('MULTIPLY', n.k('ShaderNodeLayerWeight', .35).outputs[1], .5)), n.k('ShaderNodeBsdfTransparent', (.62, .70, .70, 1)).outputs[0], n.k('ShaderNodeBsdfGlossy', (.9, .95, 1, 1), .06).outputs[0]).outputs[0]); n, fertig = M.neu('raum'); q = n.k('ShaderNodeBsdfPrincipled', io={'Base Color': (.10, .085, .07, 1), 'Roughness': .9, 'Emission Color': (1., .62, .28, 1), 'Emission Strength': 0.}); fertig(q.outputs[0]); M.leuchter.append((q.inputs['Emission Strength'], .02, 1.1))
    n, fertig = M.neu('lampe_c'); q = n.k('ShaderNodeEmission', (1., .82, .55, 1), 1.); fertig(q.outputs[0]); M.leuchter.append((q.inputs[1], .9, 5.))


def _st(b, pos=(0, 0, 0), dreh=(0, 0, 0), **k):
    return dict(b=b, pos=tuple(map(float, pos)), dreh=dreh, **k)


def fk(q, m, g, mat, rot=0., r=None):
    """Quader mit gefasten Kanten: fängt Licht wie echtes Material."""
    x, y, z = (a / 2 for a in g); r = min(r if r is not None else .03, x * .45, y * .45, z * .45); V = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                V += [(sx * x, sy * (y - r), sz * (z - r)), (sx * (x - r), sy * y, sz * (z - r)), (sx * (x - r), sy * (y - r), sz * z)]
    i = lambda sx, sy, sz, k: ((sx > 0) * 4 + (sy > 0) * 2 + (sz > 0)) * 3 + k; F = []
    for s in (-1, 1):
        F += [[i(s, -1, -1, 0), i(s, 1, -1, 0), i(s, 1, 1, 0), i(s, -1, 1, 0)], [i(-1, s, -1, 1), i(1, s, -1, 1), i(1, s, 1, 1), i(-1, s, 1, 1)], [i(-1, -1, s, 2), i(1, -1, s, 2), i(1, 1, s, 2), i(-1, 1, s, 2)]]
        for t in (-1, 1):
            F += [[i(s, t, -1, 0), i(s, t, 1, 0), i(s, t, 1, 1), i(s, t, -1, 1)], [i(s, -1, t, 0), i(s, 1, t, 0), i(s, 1, t, 2), i(s, -1, t, 2)], [i(-1, s, t, 1), i(1, s, t, 1), i(1, s, t, 2), i(-1, s, t, 2)]]
            for u in (-1, 1):
                F.append([i(s, t, u, 0), i(s, t, u, 1), i(s, t, u, 2), i(s, t, u, 2)])
    V = np.array(V); c, s = math.cos(rot), math.sin(rot); q.roh(V @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + np.array(m), F, mat); return q


def aus_sdf(q, f, lo, hi, s, mats):
    """Netz aus Abstandsfeldern: f(P) -> {material: Feld}."""
    P = K._gitter(lo, hi, s); D = f(P); nam = list(D); X = np.stack([D[n] for n in nam], -1); V, F = K._netz(X.min(-1), lo, s); ix = tuple(np.clip(np.round((V[F].mean(1) - np.array(lo)) / s).astype(int), 0, np.array(P.shape[:3]) - 1).T); w = X[ix].argmin(-1)
    for i, n in enumerate(nam):
        T = F[w == i]
        if len(T):
            u, inv = np.unique(T, return_inverse=True); inv = inv.reshape(T.shape); q.roh(V[u], np.c_[inv, inv[:, 2]], mats.get(n, n))
    return q


def text_netz(q, text, m, h, mat, dreh=0., tief=.015, mitte=True, schraeg=0.):
    """Beschriftung als echtes Netz, Front nach -y."""
    from ..config import ASSETS
    c = bpy.data.curves.new('Text', 'FONT'); f = sorted((ASSETS / 'fonts').glob('*.ttf')); c.font = bpy.data.fonts.load(str(f[0]), check_existing=True) if f else c.font; c.body = text; c.size = h; c.align_x = 'CENTER' if mitte else 'LEFT'; c.align_y = 'CENTER'; c.extrude = tief; c.resolution_u = 3; o = bpy.data.objects.new('Text', c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); V = np.array([v.co for v in me.vertices]); me.calc_loop_triangles(); F = [list(t.vertices) + [t.vertices[2]] for t in me.loop_triangles]; bpy.data.objects.remove(o); a, b = math.cos(dreh), math.sin(dreh); W = np.stack([V[:, 0], -V[:, 2] + V[:, 1] * schraeg, V[:, 1]], 1); W = np.stack([W[:, 0] * a - W[:, 1] * b, W[:, 0] * b + W[:, 1] * a, W[:, 2]], 1); q.roh(W + np.array(m), F, mat); return q


# ---------------------------------------------------------------- Pflanzen
def _blaetter(q, Z, N, g, mats, r):
    """Viele kleine Blätter an Punkten Z mit Richtung N."""
    n = len(Z); a = r.normal(size=(n, 3)); T = np.cross(N, a); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.cross(N, T); B = B * .8 + N * .55; s = g * r.uniform(.65, 1.35, n)[:, None]; V = np.stack([Z - B * s, Z + T * s * .55, Z + B * s, Z - T * s * .55], 1).reshape(-1, 3); i = np.arange(n) * 4; F = np.stack([i, i + 1, i + 2, i + 3], 1); w = r.integers(0, len(mats), n)
    for k, m in enumerate(mats):
        j = np.flatnonzero(w == k)
        if len(j):
            VV = V.reshape(-1, 4, 3)[j].reshape(-1, 3); jj = np.arange(len(j)) * 4; q.roh(VV, np.stack([jj, jj + 1, jj + 2, jj + 3], 1), m)


def _kugelpunkte(r, m, R, n):
    N = r.normal(size=(n, 3)); N /= np.linalg.norm(N, axis=1)[:, None]; return m + N * R * r.uniform(.86, 1.05, n)[:, None], N


def laubbaum(p):
    h = p.get('h', 7.); r = np.random.default_rng(p.get('seed', 1)); q = Bau(); P = glaetten([(0, 0, -.2), (h * .02, 0, h * .22), (-h * .01, h * .01, h * .48)], 6); 
    for i, (a, b) in enumerate(zip(P, P[1:])):
        q.rohr(a, b, h * (.045 - .0017 * i), 'rinde', 14, h * (.045 - .0017 * (i + 1)))
    K_ = [(np.array([0, 0, h * .74]), h * .23)]
    for k in range(p.get('kronen', 6)):
        a = k * 2 * math.pi / p.get('kronen', 6) + r.uniform(-.3, .3); e = np.array([math.cos(a) * h * .20, math.sin(a) * h * .20, h * r.uniform(.56, .72)]); q.rohr(P[-1] - [0, 0, h * .08], e, h * .020, 'rinde', 8, h * .009); K_.append((e, h * r.uniform(.15, .20)))
    for m, R in K_:
        q.kugel(m, R * .84, 'laub_c', 14, (1, 1, .9)); Z, N = _kugelpunkte(r, m, np.array([R, R, R * .9]), p.get('dicht', 620)); _blaetter(q, Z, N, h * .021, ('laub_a', 'laub_b', 'laub_a', 'laub_c'), r)
    return [_st(q)]


def strauch(p):
    R = p.get('r', .8); r = np.random.default_rng(p.get('seed', 1)); q = Bau()
    for k in range(4):
        a = k * 1.9; m = np.array([math.cos(a) * R * .42, math.sin(a) * R * .42, R * (.50 + .12 * (k % 2))]); q.kugel(m, R * .52, 'laub_c', 12); Z, N = _kugelpunkte(r, m, R * .60, 420); j = Z[:, 2] > .02; _blaetter(q, Z[j], N[j], R * .085, ('laub_a', 'laub_b', 'laub_c'), r)
        if p.get('blueten'):
            Z, N = _kugelpunkte(r, m, R * .64, 16); [q.kugel(z, R * .06, p['blueten'], 7) for z, n in zip(Z, N) if n[2] > -.1]
    return [_st(q)]


def hecke_c(p):
    b, h, t = p.get('b', 8.), p.get('h', 1.3), p.get('t', .8); r = np.random.default_rng(p.get('seed', 1)); q = Bau(); q.kiste((0, 0, h / 2), (b * .98, t * .86, h * .95), 'laub_c'); n = int(b * (2 * h + t) * 230); L = []
    s = r.uniform(0, 2 * h + t, n); x = r.uniform(-b / 2, b / 2, n); y = np.where(s < h, -t / 2, np.where(s < h + t, s - h - t / 2, t / 2)); z = np.where(s < h, s, np.where(s < h + t, h, 2 * h + t - s)); N = np.stack([x * 0, np.where(s < h, -1., np.where(s < h + t, 0, 1.)), np.where((s >= h) & (s < h + t), 1., .15)], 1); _blaetter(q, np.stack([x, y, z], 1) + r.normal(size=(n, 3)) * .035, N, .060, ('laub_a', 'laub_b', 'laub_c'), r); return [_st(q)]


def rasenstueck(p):
    """Echte Halme auf b x t: h."""
    b, t, h = p.get('b', 4.), p.get('t', 4.), p.get('h', .09); r = np.random.default_rng(p.get('seed', 1)); n = int(b * t * p.get('dicht', 210)); x, y = r.uniform(-b / 2, b / 2, n), r.uniform(-t / 2, t / 2, n); a = r.uniform(0, 6.283, n); H = h * r.uniform(.55, 1.25, n); w = p.get('w', .011); c, s = np.cos(a), np.sin(a); l = H * r.uniform(.1, .6, n); V = np.stack([np.stack([x - s * w, y + c * w, x * 0], 1), np.stack([x + s * w, y - c * w, x * 0], 1), np.stack([x + c * l, y + s * l, H], 1)], 1).reshape(-1, 3); i = np.arange(n) * 3; k = r.random(n) < .45; q = Bau()
    for m, j in ((p.get('m1', 'halm_a'), k), (p.get('m2', 'halm_b'), ~k)):
        VV = V.reshape(-1, 3, 3)[j].reshape(-1, 3); jj = np.arange(j.sum()) * 3; q.roh(VV, np.stack([jj, jj + 1, jj + 2, jj + 2], 1), m)
    return [_st(q)]


def beet(p):
    """Blumenbeet: b, t."""
    b, t = p.get('b', 3.), p.get('t', .8); r = np.random.default_rng(p.get('seed', 1)); q = Bau(); fk(q, (0, 0, .06), (b, t, .14), 'erde_c', r=.05); F = p.get('farben', ['l_rot', 'l_gelb', 'plastik', 'flamingo'])
    for k in range(int(b * t * 9)):
        x, y, h = r.uniform(-b * .46, b * .46), r.uniform(-t * .42, t * .42), r.uniform(.25, .5); q.rohr((x, y, .1), (x + .02, y, h), .010, 'laub_a', 5); m = F[int(r.integers(len(F)))]
        for j in range(6):
            a = j * math.pi / 3; q.kugel((x + .02 + math.cos(a) * .045, y + math.sin(a) * .045, h), .034, m, 7, (1, 1, .55))
        q.kugel((x + .02, y, h + .012), .028, 'l_gelb' if m != 'l_gelb' else 't_holz', 7); Z = np.stack([x + r.normal(size=5) * .07, y + r.normal(size=5) * .07, r.uniform(.12, h * .7, 5)], 1); _blaetter(q, Z, np.tile([0, -.4, .9], (5, 1)) + r.normal(size=(5, 3)) * .4, .055, ('laub_a', 'laub_b'), r)
    return [_st(q)]


# ---------------------------------------------------------------- Häuser
def _fenster(q, x, y, z, b, h, seite=0, laden=None, kasten=None, vorhang='tuch_a', sp=(2, 2)):
    """Fenster mit Rahmen, Sprossen, Glas, Vorhang. seite 0: Front nach -y, 1: nach +x, -1: nach -x, 2: nach +y."""
    w = {0: 0., 1: math.pi / 2, -1: -math.pi / 2, 2: math.pi}[seite]; c, s = math.cos(w), math.sin(w)
    def o(u, v, d, g, m, r=.012):
        fk(q, (x + u * c - v * s, y + u * s + v * c, z + d), g, m, w, r)
    o(0, .16, 0, (b, .02, h), 'raum'); 
    for k in (-1, 1):
        o(k * (b / 2 - b * .13), .10, 0, (b * .26, .03, h * .98), vorhang); o(k * (b / 2 + .05), -.026, 0, (.12, .15, h + .01), 'rahmen'); o(0, -.03, k * (h / 2 + .05), (b + .22, .16, .12), 'rahmen')
    o(0, .03, 0, (b, .015, h), 'fenster_c', .001)
    for i in range(1, sp[0]):
        o(-b / 2 + b * i / sp[0], .0, 0, (.045, .06, h), 'rahmen')
    for i in range(1, sp[1]):
        o(0, .0, -h / 2 + h * i / sp[1], (b, .06, .045), 'rahmen')
    o(0, -.12, -h / 2 - .13, (b + .34, .30, .07), 'rahmen')
    if laden:
        for k in (-1, 1):
            o(k * (b / 2 + .11 + b * .20), -.03, 0, (b * .38, .06, h + .10), laden)
            for j in range(7):
                o(k * (b / 2 + .11 + b * .20), -.065, -h / 2 + h * (j + .5) / 7, (b * .30, .03, h * .07), laden)
    if kasten:
        o(0, -.24, -h / 2 - .02, (b + .1, .26, .22), 'holz_c'); r = np.random.default_rng(int(abs(x * 7 + z * 13)) + 3)
        for i in range(int(b * 9)):
            u = -b / 2 + b * (i + .5) / int(b * 9); X, Y = x + u * c + .24 * s, y + u * s - .24 * c; q.kugel((X, Y + r.uniform(-.05, .05), z - h / 2 + r.uniform(.14, .24)), .062, kasten if i % 3 else 'laub_b', 7)


def _satteldach(q, b, t, z, g, u, dm):
    """Dach mit einzelnen Ziegelreihen, First entlang x."""
    l = math.hypot(t / 2 + u, g * (t / 2 + u) / (t / 2)); w = math.atan2(g, t / 2); n = max(6, int(l / .34)); m = max(8, int((b + 2 * u) / .42)); r = random.Random(int(b * 10))
    for s in (-1, 1):
        V = []; F = []
        for i in range(n):
            for j in range(m):
                a0 = l * i / n - .05; a1 = l * (i + 1) / n + .03; x0 = -b / 2 - u + (b + 2 * u) * (j + (.5 if i % 2 else 0)) / m; x1 = x0 + (b + 2 * u) / m - .018; x1 = min(x1, b / 2 + u); 
                if x1 - x0 < .05:
                    continue
                e = r.uniform(0, .012); k = len(V)
                for a, d in ((a0, .055 + e), (a1, .012)):                # a läuft vom Traufrand zum First
                    yy = s * (t / 2 + u - a * math.cos(w)); zz = z - u * math.tan(w) + a * math.sin(w); V += [(x0, yy + s * math.sin(w) * d, zz + math.cos(w) * d), (x1, yy + s * math.sin(w) * d, zz + math.cos(w) * d), (x0, yy + s * math.sin(w) * (d - .06), zz + math.cos(w) * (d - .06)), (x1, yy + s * math.sin(w) * (d - .06), zz + math.cos(w) * (d - .06))]
                F += [[k, k + 1, k + 5, k + 4], [k, k + 2, k + 3, k + 1], [k, k + 4, k + 6, k + 2], [k + 1, k + 3, k + 7, k + 5]]
        q.roh(V, F, dm); q.roh([(-b / 2 - u, s * (t / 2 + u), z - u * math.tan(w) - .15), (b / 2 + u, s * (t / 2 + u), z - u * math.tan(w) - .15), (b / 2 + u, 0, z + g - .13), (-b / 2 - u, 0, z + g - .13)], [[0, 1, 2, 3]], 'rahmen'); fk(q, (0, s * (t / 2 + u + .02), z - u * math.tan(w) - .06), (b + 2 * u + .05, .10, .20), 'rahmen'); q.rohr((-b / 2 - u, s * (t / 2 + u + .12), z - u * math.tan(w) - .02), (b / 2 + u, s * (t / 2 + u + .12), z - u * math.tan(w) - .02), .075, 'metall_c', 10)
        for k in (-1, 1):                                               # Ortgang
            A, B = np.array([k * (b / 2 + u), s * (t / 2 + u), z - u * math.tan(w)]), np.array([k * (b / 2 + u), 0, z + g]); q.roh([A + [0, 0, -.16], B + [0, 0, -.16], B + [0, 0, .08], A + [0, 0, .08], A + [-k * .05, 0, -.16], B + [-k * .05, 0, -.16], B + [-k * .05, 0, .08], A + [-k * .05, 0, .08]], [[0, 1, 2, 3], [4, 5, 6, 7], [3, 2, 6, 7], [0, 1, 5, 4]], 'rahmen')
    q.rohr((-b / 2 - u, 0, z + g + .05), (b / 2 + u, 0, z + g + .05), .11, dm, 12)


def _tuer(q, x, y, z, m, b=1.15, h=2.25, schlitz=True):
    fk(q, (x, y - .02, z + h / 2 + .03), (b + .32, .16, h + .24), 'rahmen'); fk(q, (x, y - .09, z + h / 2), (b, .10, h), m)
    for i in (0, 1):
        for k in (-1, 1):
            fk(q, (x + k * b * .23, y - .145, z + h * (.24 + .47 * i)), (b * .34, .03, h * (.30 if i == 0 else .36)), m, 0, .014)
    q.kugel((x + b * .40, y - .19, z + h * .47), .055, 'messing', 12); q.rohr((x + b * .40, y - .12, z + h * .47), (x + b * .40, y - .19, z + h * .47), .025, 'messing', 8)
    if schlitz:
        fk(q, (x, y - .16, z + h * .47), (.38, .03, .13), 'messing'); fk(q, (x, y - .178, z + h * .47), (.30, .02, .055), 'schwarz')


def haus_c(p):
    """Cartoon-Wohnhaus, Front nach -y (y=0): b, t, h, wand, art (latten|stein|putz), dach, dachform (sattel|flach), tuer (Farbe), tuer_x, laden, kasten, veranda, etagen."""
    b, t = p.get('b', 9.), p.get('t', 8.); et = p.get('etagen', 2); h = p.get('h', 2.9 * et + .1); wm = p.get('wand', 'w_weiss'); q = Bau(); art = p.get('art', 'latten'); so = .45
    fk(q, (0, t / 2, so / 2 - .1), (b + .16, t + .16, so + .2), 'stein'); q.kiste((0, t / 2, so + h / 2), (b - .10, t - .10, h), wm)
    if art == 'latten':
        n = int(h / .23)
        for i in range(n):
            z = so + (i + .5) * h / n
            for A, B, w in (((0, 0), (b, .10), 0), ((0, t), (b, .10), 0), ((-b / 2, t / 2), (t, .10), math.pi / 2), ((b / 2, t / 2), (t, .10), math.pi / 2)):
                fk(q, (*A, z), (*B, h / n - .012), wm, w, .02)
        for x in (-b / 2, b / 2):
            for y in (0, t):
                fk(q, (x, y, so + h / 2), (.24, .24, h), 'rahmen')
    elif art == 'putz':
        fk(q, (0, t / 2, so + h / 2), (b, t, h), wm)
    z0 = so + h; ff = p.get('dachform', 'sattel')
    if ff == 'sattel':
        g = p.get('giebel', t * .42); _satteldach(q, b, t, z0, g, .55, p.get('dach', 'd_rot'))
        for s in (-1, 1):
            q.roh([(s * (b / 2 - .02), 0, z0), (s * (b / 2 - .02), t, z0), (s * (b / 2 - .02), t / 2, z0 + g)], [[0, 1, 2, 2]], wm); q.rohr((s * (b / 2 - .02), t / 2, z0 + g * .42), (s * (b / 2 + .06), t / 2, z0 + g * .42), .36, 'rahmen', 24); q.rohr((s * (b / 2 + .05), t / 2, z0 + g * .42), (s * (b / 2 + .075), t / 2, z0 + g * .42), .28, 'fenster_c', 24)
        V = [q]; Vv = q.V
        fk(q, (b * .27, t * .62, z0 + g * .95), (.85, .7, 1.9), 'backstein'); fk(q, (b * .27, t * .62, z0 + g * .95 + 1.0), (1.05, .9, .16), 'bord'); q.rohr((b * .27, t * .62, z0 + g * .95 + 1.05), (b * .27, t * .62, z0 + g * .95 + 1.4), .16, 'ton', 14)
    else:
        fk(q, (0, t / 2, z0 + .16), (b + .5, t + .5, .32), 'rahmen'); q.kiste((0, t / 2, z0 + .325), (b + .1, t + .1, .02), 'platten')
    # das Satteldach hat seinen Ursprung in der Hausmitte: Punkte verschieben
    tx = p.get('tuer_x', 0.); _tuer(q, tx, -.05, so, p.get('tuer', 't_rot')); lk = dict(laden=p.get('laden'), kasten=p.get('kasten')); X = p.get('fenster_x') or [x for x in (-b * .32, 0, b * .32)]
    for e in range(et):
        z = so + 1.55 + e * 2.95
        for x in X:
            if e == 0 and abs(x - tx) < 1.55:
                continue
            _fenster(q, x, -.06, z, p.get('fb', 1.35), p.get('fh', 1.45), 0, **lk, sp=p.get('sprossen', (2, 2)))
        for s in (-1, 1):
            for y in (t * .28, t * .72):
                _fenster(q, s * (b / 2 + .06), y, z, 1.1, 1.4, s)
        for x in (-b * .25, b * .25):
            _fenster(q, x, t + .06, z, 1.3, 1.4, 2)
    for i in range(2):                                                # Stufen
        fk(q, (tx, -.45 - .38 * i, so - .13 - .20 * i - .02), (1.9 + .3 * i, .42, .22), 'stein')
    fk(q, (tx - .95, -.13, so + 1.95), (.16, .16, .30), 'schwarz'); fk(q, (tx - .95, -.17, so + 1.93), (.11, .12, .20), 'lampe_c')
    if p.get('nummer'):
        text_netz(q, str(p['nummer']), (tx + .98, -.10, so + 1.75), .34, 'schwarz')
    if p.get('veranda'):
        T = 2.3; vb = p.get('veranda_b', b); fk(q, (0, -T / 2, so - .06), (vb, T, .14), 'holz_c'); [fk(q, (-vb / 2 + (i + .5) * vb / 26, -T / 2, so + .02), (vb / 26 - .02, T, .04), 'holz_c') for i in range(26)]; fk(q, (0, -T / 2, so + 2.72), (vb + .3, T + .3, .14), 'rahmen'); q.roh([(-vb / 2 - .25, -T - .28, so + 2.78), (vb / 2 + .25, -T - .28, so + 2.78), (vb / 2 + .25, .0, so + 3.35), (-vb / 2 - .25, .0, so + 3.35), (-vb / 2 - .25, -T - .28, so + 2.88), (vb / 2 + .25, -T - .28, so + 2.88), (vb / 2 + .25, .0, so + 3.45), (-vb / 2 - .25, .0, so + 3.45)], [[4, 5, 6, 7], [0, 1, 5, 4], [0, 4, 7, 3], [1, 2, 6, 5]], p.get('dach', 'd_rot')); n = 5
        for i in range(n):
            x = -vb / 2 + .14 + (vb - .28) * i / (n - 1); fk(q, (x, -T + .12, so + 1.35), (.16, .16, 2.6), 'rahmen')
            if i < n - 1 and abs(x + (vb - .28) / (n - 1) / 2 - tx) > .9:
                L = (vb - .28) / (n - 1); fk(q, (x + L / 2, -T + .12, so + .95), (L, .10, .09), 'rahmen'); [fk(q, (x + L * (j + .5) / 9, -T + .12, so + .48), (.06, .06, .86), 'rahmen') for j in range(9)]
        for i in range(2):
            fk(q, (tx, -T - .22 - .36 * i, so - .16 - .18 * i), (2., .42, .18), 'holz_c')
    if ff == 'sattel':                                                # Dachpunkte um t/2 nach hinten
        pass
    return [_st(q)]


_sd = _satteldach
def _satteldach(q, b, t, z, g, u, dm):                                # noqa: F811  Dach über der Hausmitte (y = t/2)
    k = len(q.V); _sd(q, b, t, z, g, u, dm)
    for i in range(k, len(q.V)):
        q.V[i] = q.V[i] + [0, t / 2, 0]


def garage_c(p):
    b, t, h = p.get('b', 4.4), p.get('t', 6.), 2.9; q = Bau(); wm = p.get('wand', 'backstein'); fk(q, (0, t / 2, h / 2), (b, t, h), wm); fk(q, (0, t / 2, h + .1), (b + .4, t + .4, .22), 'rahmen'); fk(q, (0, -.04, 1.2), (b * .80, .10, 2.35), 'rahmen')
    for i in range(6):
        fk(q, (0, -.10, .22 + i * .37), (b * .76, .06, .34), p.get('tor', 't_gruen'))
    if p.get('schild'):
        fk(q, (0, -.12, h - .18), (b * .86, .08, .52), 'holz_h'); text_netz(q, p['schild'], (0, -.18, h - .18), .30, 'tinte')
    return [_st(q)]


def zaun_c(p):
    """Lattenzaun entlang x in Einzelteilen: b, h, material."""
    b, h, m = p.get('b', 8.), p.get('h', .95), p.get('material', 'rahmen'); n = max(2, round(b / .21)); S = []; g = max(1, p.get('stuecke', 1))
    for s in range(g):
        q = Bau()
        for i in range(s * n // g, (s + 1) * n // g):
            x = -b / 2 + (i + .5) * b / n; fk(q, (x, 0, h * .46), (.125, .035, h * .86), m, 0, .012); q.roh([(x - .0625, -.0175, h * .885), (x + .0625, -.0175, h * .885), (x, -.0175, h), (x - .0625, .0175, h * .885), (x + .0625, .0175, h * .885), (x, .0175, h)], [[0, 1, 2, 2], [3, 5, 4, 4], [0, 2, 5, 3], [1, 4, 5, 2]], m)
        x0, x1 = -b / 2 + b * s / g, -b / 2 + b * (s + 1) / g; [fk(q, ((x0 + x1) / 2, .045, h * z), (x1 - x0, .05, .10), m) for z in (.26, .68)]; [fk(q, (x, .06, h * .48), (.11, .11, h * .98), m) for x in (x0 + .06,)]; S.append(_st(q))
    return S


def strasse_c(p):
    """Straßenstück entlang x: l, b (Fahrbahn), gehweg."""
    l, b, w = p.get('l', 160.), p.get('b', 8.), p.get('gehweg', 2.); q = Bau(); q.kiste((0, 0, -.03), (l, b, .10), 'asphalt_c')
    for i in range(int(l / 5)):
        q.kiste((-l / 2 + 5 * i + 1.2, 0, .021), (2.4, .14, .006), 'strich')
    for s in (-1, 1):
        fk(q, (0, s * (b / 2 + .09), .05), (l, .18, .22), 'bord'); q.kiste((0, s * (b / 2 + .18 + w / 2), .045), (l, w, .15), 'platten')
    for x in (-23., 9., 31.):
        q.rohr((x, 1.9, .015), (x, 1.9, .026), .42, 'schwarz', 28); q.rohr((x, 1.9, .02), (x, 1.9, .030), .34, 'metall_c', 28)
    return [_st(q)]


def weg_c(p):
    q = Bau(); b, t = p.get('b', 1.6), p.get('t', 8.); n = max(1, round(t / .8)); r = random.Random(3)
    for i in range(n):
        for j in range(2):
            fk(q, ((j - .5) * b / 2 + r.uniform(-.02, .02), -t / 2 + (i + .5) * t / n, .02), (b / 2 - .06, t / n - .06, .10), 'stein', r.uniform(-.03, .03), .03)
    return [_st(q)]


# ---------------------------------------------------------------- Fahrzeuge
def pkw(p):
    """Rundlicher Cartoon-Wagen, fährt nach -y, Räder auf z=0: lack, l."""
    l = p.get('l', 3.9); w = 1.72; q = Bau()
    def f(P):
        X = np.abs(P[..., 0]); y, z = P[..., 1], P[..., 2]; rb = lambda m, g, r: (lambda d: np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - r)(np.abs(P - np.array(m)) - np.array(g) + r)
        u = K._smin(rb((0, 0, .66), (w / 2, l / 2, .34), .26), rb((0, .05, .60), (w / 2 + .02, l / 2 * .80, .28), .24), .06); c = rb((0, .22, 1.08), (w / 2 * .84, l * .285, .46), .30); b = K._smin(u, c, .10)
        for yy in (-l * .315, l * .315):
            b = np.maximum(b, -(np.maximum(np.hypot(y - yy, z - .36) - .43, w / 2 - .34 - X)))
        fe = np.maximum(c - .012, -(z - .98)); fe = np.maximum(fe, z - 1.40); st = np.minimum(np.minimum(np.abs(X - w / 2 * .84) * 0 + 9, 9), 9); lu = np.abs(y - .30) - .045; si = np.where(X > w / 2 * .60, np.maximum(fe, -lu), fe); ec = np.where((np.abs(np.abs(y - .22) - l * .285 + .13) < .07) & (X > w / 2 * .60), 9., si); return {'lack': b, 'glas': ec}
    aus_sdf(q, f, (-1.05, -l / 2 - .15, .10), (1.05, l / 2 + .15, 1.70), .045, {'lack': p.get('lack', 'l_rot'), 'glas': 'fassade_b'})
    for s in (-1, 1):
        fk(q, (0, s * (l / 2 + .02), .50), (w * .92, .16, .17), 'chrom', 0, .06); fk(q, (0, s * (l / 2 + .11), .60), (.52, .03, .14), 'rahmen')
        for x in (-1, 1):
            m = (x * w * .33, s * (l / 2 - .03), .76); q.rohr((m[0], m[1] - s * .06, m[2]), (m[0], m[1] + s * .045, m[2]), .150, 'chrom', 22, .140); q.kugel((m[0], m[1] + s * .015, m[2]), .118, 'lampe_c' if s < 0 else 'l_rot', 14, (1, .55, 1)); y = s * l * .315
            q.rohr((x * (w / 2 - .26), y, .36), (x * (w / 2 - .02), y, .36), .36, 'gummi', 28); q.rohr((x * (w / 2 - .05), y, .36), (x * (w / 2 + .005), y, .36), .22, 'chrom', 20, .19); q.kugel((x * (w / 2 + .0), y, .36), .07, 'schwarz', 10)
    for x in (-1, 1):
        q.kugel((x * (w / 2 + .10), -l * .14, 1.06), .10, p.get('lack', 'l_rot'), 12, (.9, .6, .8)); fk(q, (x * (w / 2 + .01), .10, .86), (.03, .20, .045), 'chrom')
    for i in range(5):
        fk(q, (0, -l / 2 - .02, .62 + i * .045), (.62, .05, .022), 'schwarz', 0, .005)
    return [_st(q, glatt=(p.get('lack', 'l_rot'), 'fassade_b', 'gummi', 'chrom', 'lampe_c'))]


def bagger(p):
    """Minibagger: teil = wagen | arm. Arm zeigt nach -y, Drehpunkt im Ursprung."""
    q = Bau()
    if p.get('teil', 'wagen') == 'wagen':
        for x in (-.72, .72):
            aus_sdf(q, lambda P: {'gummi': K._kap(P, (x, -.95, .34), (x, .95, .34), .32, .32, (.55, 1, 1))}, (x - .4, -1.4, 0), (x + .4, 1.4, .75), .05, {}); [q.rohr((x - .22, y, .34), (x + .22, y, .34), .20, 'metall_c', 16) for y in (-.9, -.3, .3, .9)]
        fk(q, (0, 0, .75), (1.2, 1.5, .25), 'schwarz'); fk(q, (0, .45, 1.15), (1.65, 1.35, .75), 'l_gelb', 0, .12); fk(q, (.0, .92, 1.45), (1.5, .5, .75), 'l_gelb', 0, .14); fk(q, (-.35, -.35, .98), (.85, .9, .3), 'l_gelb', 0, .06); fk(q, (-.35, -.05, 1.35), (.6, .55, .16), 'schwarz'); fk(q, (-.35, .22, 1.7), (.6, .14, .7), 'schwarz')
        for x in (-.78, .08):
            for y in (-.72, .38):
                fk(q, (x, y, 2.0), (.07, .07, 1.7), 'schwarz')
        fk(q, (-.35, -.17, 2.88), (1.05, 1.3, .10), 'l_gelb', 0, .04); q.kugel((-.35, .3, 3.0), .10, 'l_rot', 12); fk(q, (.45, -.74, 1.30), (.24, .08, .20), 'lampe_c'); q.rohr((.55, .95, 1.8), (.55, .95, 2.4), .06, 'metall_c', 10)
        [q.rohr((x, -.55, 1.15), (x, -.62, 1.62), .025, 'schwarz', 8) for x in (-.55, -.15)]
    else:
        def balken(a, b, w0, w1):
            a, b = np.array(a, float), np.array(b, float); d = b - a; n = np.cross(d / np.linalg.norm(d), [1., 0, 0]); V = [a - n * w0 + [s * .11, 0, 0] for s in (-1, 1)] + [a + n * w0 + [s * .11, 0, 0] for s in (1, -1)] + [b - n * w1 + [s * .11, 0, 0] for s in (-1, 1)] + [b + n * w1 + [s * .11, 0, 0] for s in (1, -1)]; q.roh(V, [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], 'l_gelb')
        balken((0, 0, 0), (0, -1.15, 1.15), .16, .20); balken((0, -1.15, 1.15), (0, -2.3, .95), .20, .13); balken((0, -2.2, 1.15), (0, -2.75, -.45), .15, .09); [q.rohr((-.14, y, z), (.14, y, z), .09, 'metall_c', 14) for y, z in ((0, 0), (-2.25, 1.02), (-2.75, -.45))]; q.rohr((0, -.3, .1), (0, -1.2, .85), .05, 'chrom', 10); q.rohr((0, -1.3, 1.45), (0, -2.15, 1.32), .05, 'chrom', 10)
        P = [(-2.62, -.42), (-2.98, -.62), (-3.02, -1.02), (-2.72, -1.22), (-2.38, -1.05)]
        for s in (-1, 1):
            q.roh([(s * .38, y, z) for y, z in P], [[0, 1, 2, 3], [0, 3, 4, 4]], 'schwarz')
        q.roh([(s * .38, y, z) for y, z in P for s in (-1, 1)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(4)], 'metall_c'); [q.roh([(x - .05, -2.38, -1.05), (x + .05, -2.38, -1.05), (x, -2.20, -1.02)], [[0, 1, 2, 2]], 'metall_c') for x in (-.3, -.1, .1, .3)]
        if p.get('voll'):
            [q.kugel((x, -2.7, -.72 + .05 * k), .24, 'erde_c', 9) for k, x in enumerate((-.2, .05, .22))]
    return [_st(q, glatt=('gummi', 'chrom'))]


def rasenmaeher(p):
    q = Bau(); fk(q, (0, 0, .24), (.62, .85, .22), p.get('lack', 'l_rot'), 0, .08); q.rohr((0, .02, .34), (0, .02, .56), .20, 'schwarz', 22, .17); q.rohr((0, .02, .56), (0, .02, .62), .11, 'metall_c', 16); [(q.rohr((x - .05, y, .13), (x + .05, y, .13), .14, 'gummi', 20), q.rohr((x - .055, y, .13), (x + .055, y, .13), .075, 'l_creme', 14)) for x in (-.36, .36) for y in (-.32, .32)]
    for x in (-.24, .24):
        q.rohr((x, .38, .30), (x, 1.12, 1.02), .022, 'metall_c', 8)
    q.rohr((-.26, 1.12, 1.02), (.26, 1.12, 1.02), .028, 'schwarz', 10); fk(q, (0, .72, .46), (.52, .55, .42), 't_gruen', 0, .10); return [_st(q)]


# ---------------------------------------------------------------- Pool, Wasser, Spaß
def poolfeld(p):
    """Poolabschnitt mit Fliesenrand, Wasser knapp unter der Kante: b, t, h, links, rechts (Rand zeigen)."""
    b, t, h, w = p.get('b', 6.), p.get('t', 6.), p.get('h', .55), .34; q = Bau(); A = Bau()
    for y in (-t / 2 + w / 2, t / 2 - w / 2):
        fk(q, (0, y, h / 2 - .05), (b, w, h + .1), 'fliese_t', 0, .02); fk(q, (0, y, h + .02), (b + .02, w + .14, .10), 'stein', 0, .035)
    for s, an in ((-1, p.get('links', True)), (1, p.get('rechts', True))):
        if an:
            fk(q, (s * (b / 2 - w / 2 - .004), 0, h / 2 - .055), (w, t - 2 * w, h + .1), 'fliese_t', 0, .005); fk(q, (s * (b / 2 - w / 2), 0, h + .02), (w + .14, t - 2 * w - .14, .10), 'stein', 0, .02)
    q.kiste((0, 0, .03), (b, t - .1, .03), 'fliese_t'); A.tafel((-b / 2 + (.2 if p.get('links', True) else 0), -t / 2 + .2, h - .09), (b - .2 * (p.get('links', True) + p.get('rechts', True)), 0, 0), (0, t - .4, 0), 'wasser_c'); return [_st(q), _st(A)]


def wasserbogen(p):
    """Geschlossener Wasserstrahl entlang punkte: r, r2 (Ende), wellig."""
    P = glaetten(p['punkte'], 14); n = len(P); r0, r1 = p.get('r', .2), p.get('r2', p.get('r', .2)); m = 14; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; h = [1., 0, 0] if abs(T[:, 0]).mean() < .7 else [0, 1., 0]; A = np.cross(T, h); A /= np.linalg.norm(A, axis=1)[:, None]; B_ = np.cross(A, T); w = np.arange(m) * 2 * math.pi / m; z = np.random.default_rng(p.get('seed', 1)); ph = z.uniform(0, 6, 3); V = []
    for i in range(n):
        u = i / (n - 1); R = (r0 + (r1 - r0) * u) * (1 + .10 * np.sin(3 * w + 9 * u + ph[0]) + .10 * np.sin(2 * w - 14 * u + ph[1]) + .08 * math.sin(23 * u + ph[2])); f = p.get('flach', 1.); V += list(P[i] + np.outer(np.cos(w) * R, A[i]) * f + np.outer(np.sin(w) * R, B_[i]))
    q = Bau(); q.roh(V, [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)], 'wasserstrahl'); return [_st(q, glatt=True)]


def baugrube(p):
    """Tiefe Baugrube mit schrägen Erdwänden, Leiter und Wall: r, tief. Braucht gruben in projekt.json."""
    r, t = p.get('r', 2.6), p.get('tief', 2.6); q = Bau(); z = np.random.default_rng(4); _drehkoerper(q, [(0, -t), (r * .72, -t), (r * .80, -t * .8), (r * .92, -t * .35), (r * 1.04, .06), (r * 1.18, .30), (r * 1.36, .22), (r * 1.62, .0)], 'erde_c', 56); V = q.V[-1]; V += z.normal(size=V.shape) * [.07, .07, .05]
    for k in range(34):
        a = z.uniform(0, 6.28); d = r * z.uniform(1.12, 1.6); q.kugel((math.cos(a) * d, math.sin(a) * d, z.uniform(.08, .30)), z.uniform(.07, .22), 'erde_c' if k % 3 else 'stein', 8, (1, .9, .75))
    [q.rohr((-.9 + x, r * .70, -t), (-.9 + x, r * 1.0, .75), .035, 'holz_h', 8) for x in (-.22, .22)]; [q.rohr((-1.12, r * (.70 + .30 * u), -t + (t + .75) * u), (-.68, r * (.70 + .30 * u), -t + (t + .75) * u), .028, 'holz_h', 8) for u in np.linspace(.08, .95, 9)]; return [_st(q)]


def flut(p):
    q = Bau(); b, t = p.get('b', 160.), p.get('t', 70.); n = 24; V = [(-b / 2 + b * i / n, -t / 2 + t * j / n, 0) for j in range(n + 1) for i in range(n + 1)]; q.roh(V, [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(n) for i in range(n)], 'flut_c'); return [_st(q)]


def grube(p):
    """Erdloch mit Aushubwall: r. Dunkler Boden, Wall ringsum mit Lücke vorn."""
    r = p.get('r', 1.3); q = Bau(); z = np.random.default_rng(2); _drehkoerper(q, [(0, .03), (r * .8, .03), (r, .10), (r * 1.12, .30), (r * 1.34, .20), (r * 1.6, .0)], 'erde_c', 40); V = q.V[-1]; V += z.normal(size=V.shape) * [.05, .05, .035] * (np.hypot(V[:, 0], V[:, 1]) > r * .9)[:, None]
    for k in range(26):
        a = z.uniform(0, 6.28); d = r * z.uniform(1.1, 1.7); q.kugel((math.cos(a) * d, math.sin(a) * d, z.uniform(.05, .28)), z.uniform(.06, .17), 'erde_c' if k % 3 else 'stein', 7, (1, .9, .75))
    return [_st(q)]


def erdhaufen(p):
    r = p.get('r', 1.); q = Bau(); z = np.random.default_rng(p.get('seed', 1)); _drehkoerper(q, [(r * 1.1, 0), (r * .8, r * .32), (r * .42, r * .62), (0, r * .76)], 'erde_c', 24); V = q.V[-1]; V += z.normal(size=V.shape) * r * .045; [q.kugel((math.cos(a) * r * d, math.sin(a) * r * d, r * .75 * (1.05 - d)), r * z.uniform(.06, .16), 'erde_c', 7) for a, d in zip(z.uniform(0, 6.28, 22), z.uniform(.2, 1.05, 22))]; return [_st(q)]


def flamingo(p):
    """Aufblasbarer Flamingo-Schwimmring, schaut nach -y, schwimmt mit Wasserlinie z=0: r."""
    R = p.get('r', .72); q = Bau()
    def f(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; ring = np.hypot(np.hypot(x, y) - R, z - .08) - .235; N = glaetten([(0, -R, .18), (0, -R - .10, .55), (0, -R + .14, .92), (0, -R - .06, 1.22), (0, -R - .30, 1.18)], 7); h = np.min([K._kap(P, a, b, .115, .115) for a, b in zip(N, N[1:])], 0); h = K._smin(h, K._ell(P, (0, -R - .24, 1.20), (.145, .19, .145)), .05); r_ = K._smin(ring, h, .10); s = K._ell(P, (0, R + .16, .34), (.13, .24, .22)); r_ = K._smin(r_, s, .08); b = K._kap(P, (0, -R - .38, 1.17), (0, -R - .52, 1.05), .080, .035); return {'flamingo': r_, 'l_gelb': b}
    aus_sdf(q, f, (-1.15, -1.45, -.25), (1.15, 1.25, 1.50), .030, {}); [q.kugel((s_ * (R + .13), .05, .27), 1., 'flamingo_d', 26, (.115, .36, .19)) for s_ in (-1, 1)]; [(q.kugel((s_ * .125, -R - .27, 1.25), .042, 'plastik', 14), q.kugel((s_ * .148, -R - .285, 1.252), .026, 'schwarz', 12)) for s_ in (-1, 1)]; return [_st(q, glatt=True)]


def schlauchboot(p):
    l, b = p.get('l', 2.7), p.get('b', 1.35); q = Bau(); m = p.get('material', 'l_gelb')
    def f(P):
        x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; g = np.hypot(np.maximum(np.abs(y) - (l / 2 - b / 2), 0), x) - (b / 2 - .20); return {m: np.hypot(g, z - .16 - .10 * np.clip(-y / (l / 2), 0, 1) ** 2) - .20, 'schwarz': np.maximum(np.abs(z - .06) - .03, g)}
    aus_sdf(q, f, (-b / 2 - .15, -l / 2 - .15, -.12), (b / 2 + .15, l / 2 + .15, .60), .035, {}); fk(q, (0, .25, .32), (b * .7, .30, .07), 'holz_c'); return [_st(q, glatt=(m,))]


def rutsche_c(p):
    """Rutschbahn entlang punkte von oben nach unten mit Stützen: r, lack."""
    P = glaetten(p['punkte'], 12); r = p.get('r', .55); m = p.get('lack', 'l_rot'); S = []; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; X = np.cross(T, [0, 0, 1.]); X /= np.linalg.norm(X, axis=1)[:, None]; O = np.cross(X, T); n = 15; a = np.linspace(math.pi * 1.0, math.pi * 2., n); g = max(1, len(P) // 7)
    for s in range(0, len(P) - 1, g):
        q = Bau(); I = range(s, min(len(P), s + g + 1)); V = [P[i] + X[i] * math.cos(w) * R + O[i] * (math.sin(w) * R + r) for R in (r, r * .90) for i in I for w in a]; k = len(I); F = []
        for L in (0, 1):
            F += [[L * k * n + i * n + j, L * k * n + i * n + j + 1, L * k * n + (i + 1) * n + j + 1, L * k * n + (i + 1) * n + j] for i in range(k - 1) for j in range(n - 1)]
        q.roh(V, F, m)
        for j in (0, n - 1):
            schlauch(q, [V[i * n + j] for i in range(k)] if k > 2 else [V[j], (np.array(V[j]) + V[n + j]) / 2, V[n + j]], .055, m, 8)
        i = s + g // 2
        if i < len(P) and P[i][2] > 1.2 and p.get('stuetzen', True):
            q.rohr((*P[i][:2], 0), P[i], .07, 'metall_c', 10)
        S.append(_st(q, glatt=True))
    return S


# ---------------------------------------------------------------- Maschine, Requisiten
def _sauger(q, m, w, lack):
    """Ein Bodenstaubsauger, Schlauchansatz nach vorn."""
    c, s = math.cos(w), math.sin(w); o = lambda x, y, z: (m[0] + x * c - y * s, m[1] + x * s + y * c, m[2] + z); fk(q, o(0, 0, .16), (.34, .52, .24), lack, w, .09); fk(q, o(0, .06, .29), (.24, .30, .08), 'schwarz', w, .03); [q.rohr(o(x * .17, .16, .10), o(x * .215, .16, .10), .10, 'gummi', 14) for x in (-1, 1)]; q.kugel(o(0, -.26, .18), .065, 'metall_c', 10); return np.array(o(0, -.28, .18))


def saugmaschine(p):
    """Oma Ellis Riesenpumpe aus 30 Staubsaugern: Kessel, Etagen voller Sauger, Schläuche, Trichter nach -y."""
    q = Bau(); L = ('l_rot', 'l_blau', 'l_gelb', 'l_gruen', 'l_creme', 'l_tuerkis'); H = Bau(); q.rohr((0, 0, .35), (0, 0, 2.9), 1.0, 'metall_c', 40); q.kugel((0, 0, 2.9), 1.0, 'metall_c', 30, (1, 1, .5)); [q.rohr((0, 0, z), (0, 0, z + .09), 1.05, 'messing', 40) for z in (.4, 1.2, 2.0, 2.8)]; k = 0
    P_ = [_st(q, glatt=('metall_c',))]
    for e, (R, z, n) in enumerate(((1.75, .30, 12), (1.62, 1.18, 10), (1.50, 2.02, 8))):
        q = Bau()
        _drehkoerper(q, [(1.0, z - .06), (R + .42, z - .06), (R + .42, z + .02), (1.0, z + .02)], 'holz_c', 40)
        for i in range(n):
            a = 2 * math.pi * (i + .5 * e) / n; m = (math.cos(a) * R, math.sin(a) * R, z + .02); A = _sauger(q, m, a + math.pi / 2 + math.pi, L[k % 6]); k += 1; schlauch(q, glaetten([A, A + np.array([-math.cos(a) * .12, -math.sin(a) * .12, .28]), (math.cos(a + .1) * .98, math.sin(a + .1) * .98, z + .52)], 6), .045, 'schwarz', 8)
        P_.append(_st(q))
    q = Bau()
    for x, y in ((1.7, 1.7), (-1.7, 1.7), (1.7, -1.7), (-1.7, -1.7)):
        fk(q, (x * .9, y * .9, .12), (.35, .35, .30), 'holz_d'); 
    schlauch(H, glaetten([(0, -.9, 2.5), (0, -1.9, 3.0), (0, -3.0, 2.4), (0, -3.6, 1.5)], 12), .36, 'l_tuerkis', 20); [H.rohr(a, b, .385, 'schwarz', 20) for a, b in ((np.array(c) + d * .02, np.array(c) - d * .06) for c, d in (((0, -1.9, 3.0), np.array([0, -.95, -.05])), ((0, -3.0, 2.4), np.array([0, -.75, -.65]))))]; H.rohr((0, -3.6, 1.5), (0, -3.95, .95), .36, 'messing', 28, .85); fk(q, (0, -1.06, 1.62), (.8, .12, .55), 'holz_h'); q.rohr((-.2, -1.13, 1.68), (-.2, -1.17, 1.68), .13, 'plastik', 20); q.rohr((.16, -1.13, 1.70), (.16, -1.2, 1.70), .09, 'l_rot', 18); q.rohr((.0, 0, 3.3), (0, 0, 3.9), .12, 'messing', 14); q.kugel((0, 0, 4.0), .20, 'l_rot', 16); return P_ + [_st(q), _st(H, glatt=True)]


def ding(p):
    """Requisiten: schaufel, eimer, tasse, zeitung, lupe, vertrag (Handtuch), stift, handtuch, schraubenschluessel, ente, brief, tisch, liegestuhl, sessel, rad, fahne, toupet, koffer, thermometer, briefkasten, tonne, paddel, kasse, wasserhahn, topf, schild (text)."""
    a = p['art']; q = Bau(); gl = False; lk = p.get('lack', 'l_rot')
    if a == 'schaufel':
        q.rohr((0, 0, -.62), (0, 0, .42), .020, 'holz_c', 10); q.rohr((-.08, 0, .44), (.08, 0, .44), .020, 'holz_d', 8); _drehkoerper(q, [(.005, -1.02), (.10, -.94), (.125, -.80), (.115, -.62)], 'metall_c', 10, a0=.3, a1=math.pi - .3)
    elif a == 'eimer':
        _drehkoerper(q, [(.0, .01), (.13, .0), (.18, .32), (.19, .33), (.17, .32), (.125, .02)], lk, 26); q.rohr((0, 0, .25), (0, 0, .27), .165, 'wasser_c', 24); schlauch(q, [(math.cos(w) * .185, 0, .31 + math.sin(w) * .20) for w in np.linspace(0, math.pi, 14)], .010, 'metall_c', 6)
    elif a == 'tasse':
        _drehkoerper(q, [(0, .0), (.042, 0), (.055, .03), (.058, .10), (.050, .10), (.046, .02), (0, .02)], 'plastik', 24); q.rohr((0, 0, .078), (0, 0, .082), .050, 'tee', 20); schlauch(q, [(.052 + math.sin(w) * .032, 0, .055 + math.cos(w) * .032) for w in np.linspace(0, math.pi, 10)], .009, 'plastik', 7); _drehkoerper(q, [(.0585, .040), (.0595, .055)], 't_gruen', 24); gl = True
    elif a == 'zeitung':
        for s in (-1, 1):
            q.roh([(0, 0, -.24), (s * .30, -.07, -.24), (s * .30, -.07, .24), (0, 0, .24)], [[0, 1, 2, 3]], 'papier'); [q.roh([(s * x0, -.072 * x0 / .30 - .004 * 1, z), (s * x1, -.072 * x1 / .30 - .004, z), (s * x1, -.072 * x1 / .30 - .004, z + h_), (s * x0, -.072 * x0 / .30 - .004, z + h_)], [[0, 1, 2, 3]], 'tinte') for x0, x1, z, h_ in [(.03, .27, .155, .035)] + [(.03 + .13 * c, .14 + .13 * c, .12 - .022 * i, .008) for c in range(2) for i in range(15)]]; [q.roh([(s * x0, -.072 * x0 / .30 + .004, z), (s * x1, -.072 * x1 / .30 + .004, z), (s * x1, -.072 * x1 / .30 + .004, z + .008), (s * x0, -.072 * x0 / .30 + .004, z + .008)], [[0, 1, 2, 3]], 'tinte') for x0, x1, z in [(.03, .27, .18 - .024 * i) for i in range(16)]]
    elif a == 'lupe':
        R = .085; schlauch(q, [(math.cos(w) * R, 0, .20 + math.sin(w) * R) for w in np.linspace(0, 2 * math.pi, 28)], .012, 'messing', 8); q.rohr((0, -.004, .20), (0, .004, .20), R, 'fenster_c', 28); q.rohr((0, 0, -.06), (0, 0, .115), .016, 't_holz', 10)
    elif a == 'vertrag':                                              # nasses Handtuch mit Kleingedrucktem
        b, h = p.get('b', .62), p.get('h', .86); n = 10; V = [(-b / 2 + b * i / n, .018 * math.sin(i * 1.3 + j * .7) + .01 * j, h / 2 - h * j / 12) for j in range(13) for i in range(n + 1)]; q.roh(V, [[j * 11 + i, j * 11 + i + 1, (j + 1) * 11 + i + 1, (j + 1) * 11 + i] for j in range(12) for i in range(n)], 'tuch_a'); [q.kiste((0, .018 + .00, h / 2 - h * z), (b * .99, .022, .035), 'tuch_b') for z in (.06, .94)]
        if p.get('text', True):
            text_netz(q, 'VERTRAG', (0, -.035, h * .30), .105, 'tinte', tief=.004); [q.kiste((0, -.030, h * .16 - .055 * i), (b * (.74 - .1 * (i % 3 == 2)), .006, .012), 'tinte') for i in range(6)]; schlauch(q, [(-.05 + .024 * i, -.034, -h * .30 + .035 * math.sin(i * 1.9)) for i in range(12)], .006, 'l_blau', 5); text_netz(q, p.get('klein', 'Wer den Garten hat, mäht ihn auch.'), (0, -.033, -h * .40), .026, 'tinte', tief=.003)
    elif a == 'stift':
        q.rohr((0, 0, -.10), (0, 0, .10), .010, 'l_blau', 8); q.rohr((0, 0, -.13), (0, 0, -.10), .003, 'schwarz', 8, .010)
    elif a == 'schraubenschluessel':
        fk(q, (0, 0, 0), (.055, .022, .50), 'chrom', 0, .008); [q.rohr((0, -.016, z), (0, .016, z), .062, 'chrom', 18) for z in (-.27, .27)]; [fk(q, (0, 0, z), (.040, .05, .07), 'schwarz', 0, .003) for z in (-.31, .31)]
    elif a == 'ente':
        g = p.get('g', .16); aus_sdf(q, lambda P: {'l_gelb': K._smin(K._ell(P, (0, 0, .32), (.34, .46, .28)), K._ell(P, (0, -.26, .74), (.25, .25, .24)), .08), 'l_rot': K._ell(P, (0, -.52, .70), (.10, .12, .05)), 'schwarz': np.minimum(*[K._ell(P, (s * .11, -.46, .82), (.035, .035, .045)) for s in (-1, 1)])}, (-.45, -.75, -.05), (.45, .60, 1.1), .045, {}); q.V = [v * g for v in q.V]; gl = True
    elif a == 'brief':
        fk(q, (0, 0, 0), (.24, .012, .16), 'papier', 0, .003); q.roh([(-.12, -.008, .08), (.12, -.008, .08), (0, -.010, -.01)], [[0, 1, 2, 2]], 'tuch_a'); q.kiste((.085, -.008, .052), (.035, .004, .040), 'l_rot')
    elif a == 'tisch':
        b, t, h = p.get('b', 1.8), p.get('t', .8), p.get('h', .85); [fk(q, (0, -t / 2 + (i + .5) * t / 5, h), (b, t / 5 - .015, .05), 'holz_h') for i in range(5)]; [q.rohr((x, y, 0), (-x * .2 + x, y, h), .03, 'holz_c', 8) for x in (-b * .42, b * .42) for y in (-t * .38, t * .38)]; fk(q, (0, 0, h - .06), (b * .9, t * .8, .05), 'holz_c')
    elif a == 'liegestuhl':
        for s in (-1, 1):
            q.rohr((s * .32, .55, .02), (s * .32, -.42, .62), .024, 'holz_c', 8); q.rohr((s * .32, -.50, .02), (s * .32, .50, 1.18), .024, 'holz_c', 8)
        P = glaetten([(0, -.44, .60), (0, -.08, .36), (0, .22, .62), (0, .50, 1.16)], 8); n = len(P); q.roh([(s * .30, y, z) for _, y, z in P for s in (-1, 1)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n - 1)], 'tuch_c'); [q.rohr((-.33, y, z), (.33, y, z), .026, 'holz_c', 8) for y, z in ((-.44, .61), (.50, 1.17))]
    elif a == 'sessel':
        aus_sdf(q, lambda P: {'polster': np.min([K._kap(P, (-.30, .0, .34), (.30, .0, .34), .22, .22, (1, 1.5, .8)), K._kap(P, (-.24, .40, .62), (.24, .40, .62), .30, .30, (1, .62, 1)), K._kap(P, (-.20, .46, .98), (.20, .46, .98), .30, .30, (1, .58, 1)), K._kap(P, (-.50, -.28, .48), (-.50, .40, .52), .15), K._kap(P, (.50, -.28, .48), (.50, .40, .52), .15), K._ell(P, (0, .05, .22), (.58, .50, .18))], 0)}, (-.75, -.65, .02), (.75, .80, 1.45), .035, {}); [q.rohr((x, y, 0), (x, y, .12), .035, 't_holz', 10) for x in (-.4, .4) for y in (-.25, .4)]; gl = True
    elif a == 'rad':                                                  # großes Handrad mit Rohr
        R = p.get('r', .30); schlauch(q, [(math.cos(w) * R, 0, math.sin(w) * R) for w in np.linspace(0, 2 * math.pi, 30)], .032, 'l_rot', 10); [q.rohr((0, 0, 0), (math.cos(w) * R, 0, math.sin(w) * R), .020, 'l_rot', 8) for w in np.arange(5) * 2 * math.pi / 5]; q.rohr((0, -.04, 0), (0, .25, 0), .045, 'metall_c', 12)
    elif a == 'rohrwerk':                                             # Rohre, an denen Basti dreht
        R = .11; schlauch(q, glaetten([(-1.6, .35, .0), (-1.6, .35, .75), (-1.0, .35, 1.0), (0, .35, 1.0), (1.0, .35, 1.0), (1.7, .35, 1.5), (1.7, .35, 3.4)], 8), R, 'metall_c', 14); [q.rohr((x, .35, 1.0), (x + .10, .35, 1.0), .16, 'messing', 18) for x in (-.55, .45)]; q.rohr((0, .35, 1.0), (0, .12, 1.0), .10, 'messing', 16); q.rohr((.8, .35, 1.05), (.8, .35, 1.4), .05, 'metall_c', 10); q.rohr((.8, .28, 1.52), (.8, .40, 1.52), .16, 'plastik', 22)
    elif a == 'fahne':
        h = p.get('h', 1.5); q.rohr((0, 0, 0), (0, 0, h), .022, 'holz_h', 8); q.roh([(x, .05 * math.sin(x * 9), h - .05 - z * .42) for z in (0, 1) for x in np.linspace(0, .62, 9)], [[i, i + 1, i + 10, i + 9] for i in range(8)], 'l_rot'); text_netz(q, 'G', (.30, -.045, h - .27), .28, 'rahmen', tief=.006)
    elif a == 'toupet':
        import json; from ..config import ASSETS; c_ = json.loads((ASSETS / 'serie/figuren.json').read_text())[p.get('figur', 'guenther')]; g = K.kopf_netz(c_, .010); q.roh(g['V_haar'], np.c_[g['F_haar'], g['F_haar'][:, 2]], 'haar_t'); gl = True
    elif a == 'paddel':
        q.rohr((0, 0, -.75), (0, 0, .75), .020, 'holz_c', 8); [fk(q, (0, 0, z), (.17, .025, .36), 'l_rot', 0, .01) for z in (-.88, .88)]
    elif a == 'briefkasten':
        fk(q, (0, 0, .55), (.10, .10, 1.1), 'holz_c'); fk(q, (0, 0, 1.22), (.30, .46, .28), lk, 0, .06); q.kiste((0, -.235, 1.27), (.20, .012, .03), 'schwarz'); fk(q, (.17, -.05, 1.36), (.02, .05, .20), 'l_rot')
    elif a == 'tonne':
        _drehkoerper(q, [(.0, .0), (.25, .0), (.30, .85), (.0, .85)], 'metall_c', 24); _drehkoerper(q, [(.32, .85), (.32, .91), (.10, 1.0), (0, 1.0)], 'metall_c', 24); [_drehkoerper(q, [(.262 + .05 * z, z), (.280 + .05 * z, z + .02), (.262 + .05 * z, z + .04)], 'metall_c', 24) for z in (.2, .45, .7)]
    elif a == 'topf':
        g = p.get('g', .4); _drehkoerper(q, [(0, 0), (g * .38, 0), (g * .5, g * .8), (g * .56, g * .8), (g * .56, g * .95), (g * .46, g * .95), (g * .42, g * .75), (0, g * .75)], 'ton', 26); r = np.random.default_rng(p.get('seed', 1)); Z, N = _kugelpunkte(r, np.array([0, 0, g * 1.5]), g * .75, 160); _blaetter(q, Z, N, g * .20, ('laub_a', 'laub_b', 'laub_c'), r); q.rohr((0, 0, g * .7), (0, 0, g * 1.4), g * .06, 'rinde', 8)
    elif a == 'schild':
        T = p['text'].split('|'); g = p.get('g', .22); b = p.get('b') or max(len(t) for t in T) * g * .72 + .3; h = len(T) * g * 1.35 + .22; z = p.get('z', 1.25); fk(q, (0, 0, z), (b, .05, h), p.get('material', 'holz_h'), 0, .02); fk(q, (0, -.02, z), (b - .10, .03, h - .10), 'papier', 0, .01); [text_netz(q, t, (0, -.045, z + (len(T) / 2 - .5 - i) * g * 1.35), g, p.get('schrift', 'tinte'), tief=.006) for i, t in enumerate(T)]
        if p.get('pfosten', True):
            [fk(q, (x, .05, (z + h / 2) / 2), (.08, .06, z + h / 2), 'holz_c') for x in (-b * .36, b * .36)]
    elif a == 'thermometer':
        fk(q, (0, 0, 1.1), (.44, .06, 1.5), 'rahmen', 0, .05); q.rohr((0, -.04, .62), (0, -.04, 1.62), .045, 'plastik', 14); q.rohr((0, -.055, .55), (0, -.055, 1.55), .030, 'l_rot', 12); q.kugel((0, -.05, .55), .085, 'l_rot', 16); [q.kiste((.11, -.035, .7 + .09 * i), (.07 if i % 5 else .11, .01, .010), 'tinte') for i in range(11)]; text_netz(q, '38°', (0, -.045, 1.74), .16, 'l_rot', tief=.006); fk(q, (0, .04, .35), (.07, .07, .8), 'holz_c')
    elif a == 'handtuch':
        q.roh([(x, .02 * math.sin(x * 14) - .02, z) for z in (0, -.42) for x in np.linspace(-.24, .24, 9)], [[i, i + 1, i + 10, i + 9] for i in range(8)], p.get('material', 'tuch_b'))
    elif a == 'helm':
        g = p.get('g', .20); _drehkoerper(q, [(g * 1.32, 0), (g * 1.30, .015), (g * 1.02, .03), (g * .98, .10), (g * .78, .19), (g * .40, .235), (0, .245)], 'l_gelb', 36); [q.rohr((0, -g * .9, .13 + .0), (0, -g * .9, .131), .02, 'l_gelb', 8)]; fk(q, (0, .0, .215), (.05, g * 1.4, .07), 'l_gelb', 0, .02); gl = ('l_gelb',)
    elif a == 'duschhaube':
        pass
    elif a == 'rasenrolle':
        q.rohr((-.40, 0, .22), (.40, 0, .22), .22, 'halm_a', 24); q.rohr((-.41, 0, .22), (.41, 0, .22), .17, 'erde_c', 24); q.rohr((-.415, 0, .22), (.415, 0, .22), .08, 'halm_a', 16)
    elif a == 'leiterturm':                                           # Holzturm mit Plattform für eine Rutsche
        h = p.get('h', 4.7); [q.rohr((x, y, 0), (x * .8, y * .8, h), .07, 'holz_c', 10) for x in (-.7, .7) for y in (-.7, .7)]; fk(q, (0, 0, h), (1.5, 1.5, .12), 'holz_h'); [fk(q, (0, .72, .35 + .42 * i), (.9, .06, .08), 'holz_h') for i in range(int(h / .42))]; [fk(q, (x, 0, h + .75), (.07, 1.4, .07), 'holz_h') for x in (-.68, .68)]; [fk(q, (x, y, h + .4), (.07, .07, .75), 'holz_h') for x in (-.68, .68) for y in (-.66, .66)]
    elif a == 'kiste_h':
        fk(q, (0, 0, .28), (.95, .75, .54), 'holz_c', 0, .02); [fk(q, (0, -.39, z), (.98, .03, .10), 'holz_h', 0, .01) for z in (.08, .28, .48)]
    elif a == 'pakete':
        r = random.Random(4); [fk(q, (r.uniform(-.22, .22), r.uniform(-.25, .2), .14 + .24 * (i // 2)), (r.uniform(.28, .42), r.uniform(.24, .36), .23), 'holz_h', r.uniform(-.3, .3), .012) for i in range(6)]; [q.kiste((0, 0, .26 + .24 * k), (.05, .38, .005), 'tuch_a') for k in range(3)]
    return [_st(q, glatt=gl) if gl else _st(q)]


def gartenschlauch(p):
    """Schlauchende mit Spritzdüse, hängt von der Hand zum Boden."""
    q = Bau(); schlauch(q, glaetten([(0, -.02, .02), (.02, .10, -.10), (.10, .16, -.42), (.22, .10, -.78), (.55, .05, -.98), (1.1, .3, -1.0), (1.5, .9, -1.0)], 8), .026, 'l_gruen', 9); q.rohr((0, -.02, .02), (0, -.13, .06), .032, 'messing', 14); q.rohr((0, -.13, .06), (0, -.19, .08), .030, 'schwarz', 14, .040); return [_st(q, glatt=True)]


def schaumhaube(p):
    """Seifenschaum: orte [[x,y,z,r],...] oder zufällig als Haube."""
    r = np.random.default_rng(p.get('seed', 1)); q = Bau()
    for x, y, z, R in p['orte']:
        for k in range(9):
            n = r.normal(size=3); n /= np.linalg.norm(n); q.kugel((x + n[0] * R * .6, y + n[1] * R * .6, z + abs(n[2]) * R * .6), R * r.uniform(.35, .6), 'schaum_c', 12)
    return [_st(q, glatt=True)]


def badezimmer(p):
    """Bad mit Dusche, nach -y offen. Boden z=0."""
    q = Bau(); q.kiste((0, 1.5, -.05), (4.6, 3.6, .1), 'fliese_t'); q.kiste((0, 1.5, 3.10), (4.8, 3.9, .1), 'w_weiss'); q.kiste((0, 3.35, 1.5), (4.6, .1, 3.1), 'fliese_w'); q.kiste((-2.35, 1.5, 1.5), (.1, 3.7, 3.1), 'fliese_w'); q.kiste((2.35, 1.5, 1.5), (.1, 3.7, 3.1), 'fliese_w'); q.kiste((0, 3.29, 1.55), (4.6, .03, .10), 'fliese_t')
    fk(q, (0, 2.3, .10), (1.5, 1.5, .22), 'plastik', 0, .06); q.rohr((0, 3.28, .9), (0, 3.18, 2.80), .025, 'chrom', 10); schlauch(q, glaetten([(0, 3.2, 2.7), (0, 3.1, 2.92), (0, 2.80, 2.92), (0, 2.62, 2.84)], 8), .025, 'chrom', 10); q.rohr((0, 2.62, 2.85), (0, 2.58, 2.76), .06, 'chrom', 24, .17); [q.rohr((x, 3.28, 1.15), (x, 3.14, 1.15), .06, 'messing', 14) for x in (-.18, .18)]
    q.rohr((-.95, 1.5, 2.72), (.95, 1.5, 2.72), .022, 'chrom', 10)
    for s in (-1, 1):
        n = 22; q.roh([(s * (.92 - .40 * i / n), 1.5 + .06 * math.sin(i * 1.5), z) for z in (2.70, .22) for i in range(n + 1)], [[i, i + 1, i + n + 2, i + n + 1] for i in range(n)], 'tuch_c')
    fk(q, (1.62, 3.0, .82), (1.05, .55, .16), 'plastik', 0, .07); fk(q, (1.62, 3.05, .40), (.85, .45, .78), 't_beere'); q.rohr((1.62, 3.2, .9), (1.62, 3.2, 1.12), .025, 'messing', 10); q.rohr((1.62, 3.2, 1.12), (1.62, 3.02, 1.10), .02, 'messing', 10); q.rohr((1.62, 3.29, 1.85), (1.62, 3.26, 1.85), .44, 'messing', 36); q.rohr((1.62, 3.27, 1.85), (1.62, 3.245, 1.85), .39, 'fassade_c', 36); fk(q, (-1.62, 3.12, 1.35), (.9, .32, .05), 'holz_h'); [q.rohr((-1.95 + .2 * i, 3.1, 1.38), (-1.95 + .2 * i, 3.1, 1.62 + .05 * (i % 2)), .055, ('l_beere', 'l_tuerkis', 'l_gelb', 'plastik')[i], 14) for i in range(4)]; fk(q, (-1.62, 2.4, .02), (1., .7, .05), 'tuch_b', 0, .02); return [_st(q)]


def wohnzimmer(p):
    """Norberts Wohnzimmer, nach -y offen."""
    q = Bau(); r = random.Random(4); [q.kiste((0, -.6 + i * .30, -.04), (6.2, .285, .08), 'parkett') for i in range(16)]; q.kiste((0, 1.8, 3.10), (6.4, 4.9, .1), 'w_weiss'); fk(q, (0, 4.0, 2.98), (6.2, .14, .14), 'rahmen'); q.kiste((0, 4.1, 1.5), (6.2, .1, 3.1), 'tapete'); q.kiste((-3.1, 1.8, 1.5), (.1, 4.7, 3.1), 'tapete'); q.kiste((3.1, 1.8, 1.5), (.1, 4.7, 3.1), 'tapete'); [q.kiste((x, 4.04, 1.75), (.05, .02, 2.6), 'w_gruen') for x in np.arange(-3, 3.1, .30)]; fk(q, (0, 4.03, .45), (6.2, .06, .9), 'rahmen'); fk(q, (0, 4.0, .92), (6.2, .10, .07), 'rahmen'); q.rohr((0, 1.5, .005), (0, 1.5, .03), 1.6, 'teppich', 44); q.rohr((0, 1.5, .02), (0, 1.5, .035), 1.3, 'tuch_a', 44); q.rohr((0, 1.5, .03), (0, 1.5, .04), 1.2, 'teppich', 44)
    fk(q, (-2.1, 3.75, 1.15), (1.5, .42, 2.3), 't_holz'); 
    for e in range(4):
        q.kiste((-2.1, 3.58, .42 + e * .52), (1.38, .14, .44), 'schwarz'); x = -2.74
        while x < -1.5:
            b = r.uniform(.04, .09); h = r.uniform(.26, .40); fk(q, (x + b / 2, 3.56, .20 + e * .52 + h / 2), (b * .94, .22, h), ('t_rot', 't_blau', 't_gruen', 'papier', 'l_beere', 'ton')[r.randrange(6)], 0, .006); x += b
    _fenster(q, 1.55, 4.0, 1.75, 1.5, 1.35, 0, vorhang='tuch_c'); q.kiste((1.55, 4.02, 1.75), (1.5, .01, 1.35), 'lampe_f'); fk(q, (0, 3.98, 1.95), (.85, .05, .65), 'messing', 0, .03); fk(q, (0, 3.95, 1.95), (.70, .04, .50), 'halm_b'); q.kiste((0, 3.925, 2.05), (.68, .01, .26), 'fassade_c'); q.rohr((1.35, 2.6, 0), (1.35, 2.6, 1.55), .025, 'messing', 10); q.rohr((1.35, 2.6, 0), (1.35, 2.6, .04), .18, 'messing', 20); q.rohr((1.35, 2.6, 1.50), (1.35, 2.6, 1.85), .30, 'lampe_s', 26, .17); q.rohr((1.05, 1.35, 0), (1.05, 1.35, .55), .03, 't_holz', 8); q.rohr((1.05, 1.35, .55), (1.05, 1.35, .60), .30, 't_holz', 28); return [_st(q)]


FORMEN_SIEDLUNG = {k: (f, (f.__doc__ or '').strip().split('\n')[0]) for k, f in dict(gartenschlauch=gartenschlauch, laubbaum=laubbaum, strauch=strauch, hecke_c=hecke_c, rasenstueck=rasenstueck, beet=beet, haus_c=haus_c, garage_c=garage_c, zaun_c=zaun_c, strasse_c=strasse_c, weg_c=weg_c, pkw=pkw, bagger=bagger, rasenmaeher=rasenmaeher, poolfeld=poolfeld, flut=flut, grube=grube, erdhaufen=erdhaufen, flamingo=flamingo, schlauchboot=schlauchboot, rutsche_c=rutsche_c, saugmaschine=saugmaschine, ding=ding, schaumhaube=schaumhaube, badezimmer=badezimmer, wohnzimmer=wohnzimmer, wasserbogen=wasserbogen, baugrube=baugrube).items()}
