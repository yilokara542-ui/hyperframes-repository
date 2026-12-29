"""Charaktersystem der Serie THE CRAZY NEIGHBORHOOD: hochwertige 3D-Cartoon-Figuren mit Skelett, Kleidung, Mimik und Gestik.

Das Aussehen jeder Figur steht dauerhaft in assets/serie/figuren.json, dadurch sieht sie in jeder Folge gleich aus.
Körper und Kopf entstehen aus weichen Grundkörpern (SDF, Marching Cubes) und werden in assets/serie/netze gespeichert.
Bewegung: Skelett mit inverser Kinematik für Arme und Beine, Posen und Mimik werden weich ineinander überblendet.
"""
import hashlib
import json
import math
import os
import numpy as np

VERSION = 9
A = lambda *v: np.array(v, float)
GRAD = math.pi / 180


# ---------------------------------------------------------------- weiche Grundkörper
def _kap(P, a, b, ra, rb=None, st=(1, 1, 1)):
    rb = ra if rb is None else rb; s = A(*st); q, a, b = P / s, A(*a) / s, A(*b) / s; d = b - a; t = np.clip((q - a) @ d / max(1e-9, d @ d), 0, 1); return (np.linalg.norm(q - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)) * min(st)


def _ell(P, m, r):
    r = A(*r); q = P - A(*m); k = np.linalg.norm(q / r, axis=-1); g = np.linalg.norm(q / r ** 2, axis=-1); return k * (k - 1) / np.maximum(g, 1e-6)


def _smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def _gitter(lo, hi, s):
    n = np.ceil((A(*hi) - A(*lo)) / s).astype(int); return np.stack(np.meshgrid(*[lo[i] + s * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).astype(np.float32)


def _netz(D, lo, s):
    from skimage.measure import marching_cubes
    V, F, _, _ = marching_cubes(D, 0, spacing=(s,) * 3, allow_degenerate=False); V = _ebnen(V, F); return V + A(*lo), F[:, ::-1].astype(np.int32)


def _ebnen(V, F, n=3):
    """Taubin-Glättung: entfernt winzige Dellen, ohne die Form zu schrumpfen."""
    from scipy.sparse import coo_matrix
    E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); E = np.vstack([E, E[:, ::-1]]); M = coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(V),) * 2).tocsr(); g = np.maximum(np.asarray(M.sum(1)).ravel(), 1)[:, None]; V = V.astype(float)
    for _ in range(n):
        for l in (.55, -.57):
            V = V + l * (M @ V / g - V)
    return V


# ---------------------------------------------------------------- Skelett
KNOCHEN = ['becken', 'bauch', 'brust', 'hals', 'oarm_r', 'oarm_l', 'uarm_r', 'uarm_l', 'hand_r', 'hand_l', 'fing_r', 'fing_l', 'zeig_r', 'zeig_l', 'obein_r', 'obein_l', 'ubein_r', 'ubein_l', 'fuss_r', 'fuss_l']
KI = {k: i for i, k in enumerate(KNOCHEN)}
NACHBAR = [('becken', 'bauch'), ('bauch', 'brust'), ('brust', 'hals')] + [p for s in 'rl' for p in (('brust', f'oarm_{s}'), (f'oarm_{s}', f'uarm_{s}'), (f'uarm_{s}', f'hand_{s}'), (f'hand_{s}', f'fing_{s}'), (f'hand_{s}', f'zeig_{s}'), ('becken', f'obein_{s}'), (f'obein_{s}', f'ubein_{s}'), (f'ubein_{s}', f'fuss_{s}'))]


def gelenke(c):
    """Ruhelage in Metern, Blick nach -y. Rechts (r) ist aus Sicht der Figur rechts, also -x."""
    k = c['koerper']; h = c['groesse']; kh = c['kopf']['hoehe']; L = h * k.get('bein', .40); T = h - L - kh * .90; J = {'becken': A(0, 0, L), 'bauch': A(0, 0, L + T * .30), 'brust': A(0, 0, L + T * .62), 'hals': A(0, 0, L + T * .98), 'kopf': A(0, -.012, L + T + kh * .02)}
    w = 38 * GRAD; al = h * k.get('arm', .335)
    for s, x in (('r', -1), ('l', 1)):
        S = A(x * k['schulter'], 0, L + T * .86); d = A(x * math.sin(w), 0, -math.cos(w)); J[f'schulter_{s}'] = S; J[f'ellb_{s}'] = S + d * al * .5; J[f'hand_{s}'] = S + d * al; J[f'hdir_{s}'] = d
        H = A(x * k['huefte'], 0, L * .97); J[f'huefte_{s}'] = H; J[f'knie_{s}'] = H + A(x * .006, -.006, -L * .47); J[f'knoe_{s}'] = A(x * (k['huefte'] + .012), 0, .075); 
    J['arm'], J['bein'] = al, L; return J


def koerper_netz(c, s=.0088):
    """Körper mit Kleidung: Punkte, Flächen, Farbe, Stoffart, Gewichte."""
    J = gelenke(c); k = c['koerper']; f = c['farben']; kl = c['kleidung']; h = c['groesse']; top = J['hals'][2] + .16; lo, hi = A(-.88 * h / 1.75, -.42, -.03), A(.88 * h / 1.75, .42, top); P = _gitter(lo, hi, s); G = {}; B = {}
    def dazu(g, bone, d, kk=.03):
        G[g] = d if g not in G else _smin(G[g], d, kk); B[bone] = d if bone not in B else np.minimum(B[bone], d)
    be, ba, br, ha = J['becken'], J['bauch'], J['brust'], J['hals']; sch = k['schulter']; tb, tt = k['brust']; bb, bt, bv = k['bauch']; ht = k.get('hueft_r', bb)
    ob, ho = 'oberteil', 'hose'
    # Rumpf
    dazu(ob, 'brust', _ell(P, br + A(0, 0, .02), (tb, tt, .17)), .05); dazu(ob, 'brust', _kap(P, J['schulter_r'] * A(.8, 1, 1) + A(0, .005, -.02), J['schulter_l'] * A(.8, 1, 1) + A(0, .005, -.02), .062 + k['arm_r'] * .5, st=(1, 1.1, 1)), .07); dazu(ob, 'bauch', _ell(P, ba + A(0, -bv, .0), (bb, bt, k.get('bauch_h', .17))), .07); dazu(ob, 'becken', _ell(P, be + A(0, -bv * .5, .05), (ht * 1.02, bt * .94, .11)), .05)
    if k.get('busen'):
        for x in (-1, 1):
            dazu(ob, 'brust', _ell(P, br + A(x * .062, -tt * .72, .015), (.068, .062, .066)), .05)
    dazu(ho, 'becken', _ell(P, be + A(0, -bv * .3, -.015), (ht, bt * .90, .115)), .04)
    # Beine
    kurz = kl.get('hose') == 'kurz'; rock = kl.get('rock')
    for s_, x in (('r', -1), ('l', 1)):
        H, K, F = J[f'huefte_{s_}'], J[f'knie_{s_}'], J[f'knoe_{s_}']; r = k['bein_r']
        if kurz:
            dazu(ho, f'obein_{s_}', _kap(P, H, H + (K - H) * .86, r * 1.18, r * 1.22), .03); dazu('haut', f'obein_{s_}', _kap(P, H, K, r * .95, r * .72), .02); dazu('haut', f'ubein_{s_}', _kap(P, K, F, r * .74, r * .50), .02); dazu('haut', f'ubein_{s_}', _ell(P, K * .62 + F * .38 + A(0, .016, 0), (r * .78, r * .82, .10)), .02)
        else:
            dazu(ho, f'obein_{s_}', _kap(P, H, K, r * 1.12, r * .92), .03); dazu(ho, f'ubein_{s_}', _kap(P, K, F + A(0, 0, .015), r * .92, r * kl.get('saum', .86)), .03)
        so = kl.get('socken')
        if so:
            dazu('socken', f'ubein_{s_}', _kap(P, F + A(0, 0, .0), F + (K - F) * so, r * .60, r * .74), .015)
        sf = kl.get('schuh', 'schuh'); l = .118 * h / 1.75 * k.get('fuss', 1.); y0 = F + A(0, .02, -.022)
        if sf == 'sandale':
            dazu('socken', f'fuss_{s_}', _kap(P, y0 + A(0, .0, .004), y0 + A(x * .012, -l * .95, -.010), .046, .042, (1.05, 1, .9)), .02); dazu('schuh', f'fuss_{s_}', _kap(P, y0 + A(0, .012, -.040), y0 + A(x * .014, -l * 1.05, -.042), .050, .056, (1.05, 1, .30)), .01); dazu('schuh', f'fuss_{s_}', _kap(P, y0 + A(-.045, -l * .62, .010), y0 + A(.052, -l * .62, .010), .020, .020, (1, 1.2, 1.2)), .015)
        else:
            dazu('schuh', f'fuss_{s_}', _kap(P, y0 + A(0, .006, .002), y0 + A(x * .012, -l * .92, -.012), .056, .053, (1.02, 1, .92)), .03); dazu('schuh', f'fuss_{s_}', _kap(P, y0 + A(0, .012, -.036), y0 + A(x * .013, -l * 1.0, -.038), .056, .058, (1.06, 1, .34)), .012)
            if sf == 'pantoffel':
                dazu('schuh', f'fuss_{s_}', _ell(P, y0 + A(x * .012, -l * 1.02, .034), (.030, .030, .028)), .008)
    if rock:                                                        # Kittel, Rock oder langer Mantel als Glocke um die Beine
        z1, r1 = J['becken'][2] + .04, ht * 1.06; z0 = J['becken'][2] * (1 - rock); u = np.clip((z1 - P[..., 2]) / (z1 - z0), 0, 1); R = r1 + u * kl.get('weit', .05); d = np.hypot(P[..., 0] / 1., (P[..., 1] + bv * .4) / (bt / bb * 1.05)) - R; d = np.maximum(np.abs(d + .010) - .010, np.maximum(P[..., 2] - z1, z0 - P[..., 2])) if not kl.get('voll') else np.maximum(d, np.maximum(P[..., 2] - z1, z0 - P[..., 2])); g = kl.get('rock_ist', 'mantel')
        G[g] = d if g not in G else _smin(G[g], d, .02); vorn = P[..., 0]
        for s_, x in (('r', -1), ('l', 1)):
            B[f'obein_{s_}'] = np.minimum(B[f'obein_{s_}'], np.where(vorn * x > 0, d + .035 * (1 - u), 9.))
        B['becken'] = np.minimum(B['becken'], d + .10 * u)
    # Arme und Hände
    aer = kl.get('aermel', 1.)
    for s_, x in (('r', -1), ('l', 1)):
        S, E, W, d = J[f'schulter_{s_}'], J[f'ellb_{s_}'], J[f'hand_{s_}'], J[f'hdir_{s_}']; r = k['arm_r']; q = A(0, -1, 0); nn = np.cross(d, q)
        dazu('haut', f'oarm_{s_}', _kap(P, S, E, r, r * .82), .02); dazu('haut', f'uarm_{s_}', _kap(P, E, W, r * .84, r * .60), .02)
        if aer > .55:
            dazu(ob, f'oarm_{s_}', _kap(P, S, E, r * 1.32, r * 1.16), .04); u = min(1., (aer - .5) * 2); dazu(ob, f'uarm_{s_}', _kap(P, E, E + (W - E) * u * .97, r * 1.16, r * kl.get('aermel_r', 1.02)), .02)
        else:
            dazu(ob, f'oarm_{s_}', _kap(P, S, S + (E - S) * aer * 2, r * 1.34, r * kl.get('aermel_r', 1.45)), .04)
        g = k.get('hand', 1.); M = W + d * .052 * g; dazu('haut', f'hand_{s_}', _ell(P - 0, M, (.040 * g, .034 * g, .046 * g)), .018)
        for i, y in enumerate((-.027, .001, .028)):                   # drei Finger, Daumen
            o = M + d * .034 * g + q * -y * g; e = o + d * (.058, .064, .054)[i] * g + q * -y * .22 * g; dazu('haut', f'{"zeig" if i == 0 else "fing"}_{s_}', _kap(P, o, e, .0165 * g, .0145 * g), .010)
        o = M + q * .026 * g - d * .012 * g; dazu('haut', f'hand_{s_}', _kap(P, o, o + (q * .8 + d * .62) * .050 * g, .0175 * g, .0155 * g), .012)
    dazu('haut', 'hals', _kap(P, ha + A(0, .012, -.05), ha + A(0, .0, .12), k.get('hals', .058), k.get('hals', .058)), .02)
    # Kleidungsdetails
    if kl.get('kragen'):
        a = P - (ha + A(0, .004, -.022)); rr = np.hypot(a[..., 0], a[..., 1] * 1.05); d = np.hypot(rr - k.get('hals', .058) * 1.32, np.maximum(np.abs(a[..., 2]) - .016, 0)) - .013; B['brust'] = np.minimum(B['brust'], d); G['kragen'] = d
    if kl.get('kapuze'):
        d = _kap(P, ha + A(-.075, .075, -.045), ha + A(.075, .075, -.045), .058, .058, (1, 1.05, .8)); d = _smin(d, _ell(P, ha + A(0, .10, -.10), (.10, .055, .10)), .03); G[ob] = _smin(G[ob], d, .015); B['brust'] = np.minimum(B['brust'], d)
    if kl.get('kette'):
        a = P - (ha + A(0, -.022, -.060)); rr = np.hypot(a[..., 0], a[..., 1] * .95); w = np.arctan2(a[..., 1], a[..., 0]); d = np.hypot(rr - .098, a[..., 2] - .55 * a[..., 1] - .018) - (.0125 + .005 * np.cos(w * 26)); G['kette'] = d; B['brust'] = np.minimum(B['brust'], d)
    if kl.get('guertel'):
        a = P - (be + A(0, -bv * .5, .075)); d = np.maximum(np.abs(_ell(P, be + A(0, -bv * .6, .075), (ht * 1.07, bt * 1.03, .4))) - .008, np.abs(a[..., 2]) - .020); G['guertel'] = d; B['becken'] = np.minimum(B['becken'], d)
    for i, t in enumerate(kl.get('taschen', [])):
        pass
    nam = list(G); D = np.stack([G[g] for g in nam], -1); ges = D[..., 0]
    for i in range(1, len(nam)):
        ges = _smin(ges, D[..., i], .006)
    V, F = _netz(ges, lo, s); ix = tuple(np.clip(np.round((V - lo) / s).astype(int), 0, A(*P.shape[:3]).astype(int) - 1).T); from scipy.ndimage import map_coordinates
    q = ((V - lo) / s).T; DD = np.stack([map_coordinates(D[..., i], q, order=1, mode='nearest') for i in range(len(nam))], -1); wer = DD.argmin(1); BD = np.stack([map_coordinates(B[b], q, order=1, mode='nearest') if b in B else np.full(len(V), 9.) for b in KNOCHEN], -1); m = BD.argmin(1); N = np.eye(len(KNOCHEN), dtype=bool)
    for a, b in NACHBAR:
        N[KI[a], KI[b]] = N[KI[b], KI[a]] = True
    W = np.clip(1 - (BD - BD.min(1, keepdims=True)) / .075, 0, 1) ** 2 * N[m]; W /= W.sum(1, keepdims=True); W = _glaetten(W, F, 5); col = np.zeros((len(V), 3)); art = np.zeros(len(V), int); STOFF = {'haut': 0, 'schuh': 2, 'kette': 3, 'guertel': 2}
    for i, g in enumerate(nam):
        j = wer == i; col[j] = f.get(g, f.get('oberteil')); art[j] = STOFF.get(g, 1)
        if g in kl.get('muster', {}):
            col[j] = _muster(V[j], kl['muster'][g], col[j])
    for x in kl.get('besatz', []):                                      # Knöpfe, Reißverschluss, Saum, Aufschlag als Farbe
        j = np.isin(wer, [nam.index(g) for g in x['auf'] if g in nam]); y = V[:, 1] < x.get('y', 0.)
        if x['art'] == 'streif':
            j &= y & (np.abs(V[:, 0] - x.get('x', 0)) < x['b']) & (V[:, 2] > x['z0']) & (V[:, 2] < x['z1'])
        elif x['art'] == 'keil':
            j &= y & (np.abs(V[:, 0]) < x['b'] * np.clip((V[:, 2] - x['z0']) / (x['z1'] - x['z0']), 0, 1)) & (V[:, 2] > x['z0'])
        elif x['art'] == 'knoepfe':
            j &= y & (np.min([np.hypot(V[:, 0] - x.get('x', 0), V[:, 2] - z) for z in x['z']], 0) < x['r'])
        col[j] = x['farbe']
    return dict(V=V.astype(np.float32), F=F, C=col.astype(np.float32), S=art.astype(np.int8), W=W.astype(np.float32))


def _glaetten(W, F, n):
    from scipy.sparse import coo_matrix
    E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); E = np.vstack([E, E[:, ::-1]]); M = coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(W),) * 2).tocsr(); g = np.asarray(M.sum(1)).ravel()[:, None]
    for _ in range(n):
        W = .4 * W + .6 * (M @ W) / np.maximum(g, 1)
    return W / W.sum(1, keepdims=True)


def _muster(V, m, c):
    r = np.random.default_rng(m.get('seed', 3)); c = c.copy()
    if m['art'] == 'blumen':
        Z = r.uniform(V.min(0), V.max(0), (int(m.get('n', 260)), 3)); from scipy.spatial import cKDTree
        Z = V[cKDTree(V).query(Z)[1]]; K = [Z[0]]
        for z in Z:
            if min(np.linalg.norm(z - k) for k in K) > m.get('ab', .088):
                K.append(z)
        K = np.array(K); d, i = cKDTree(K).query(V); q = V - K[i]; w = np.arctan2(q[:, 2], q[:, 0] + q[:, 1] * .7) + i; R = m.get('r', .036) * (.72 + .28 * np.cos(5 * w)); F = np.array(m['farben']); j = d < R; c[j] = F[i[j] % len(F)]; c[d < .010] = m.get('mitte', (.75, .5, .12)); j = (d > R * 1.12) & (d < R * 1.5) & (np.cos(2.5 * w + 1) > .55); c[j] = m.get('blatt', (.12, .26, .10))
    elif m['art'] == 'ringel':
        j = (V[:, 2] / m['b'] % 2) < 1; c[j] = m['farbe']
    elif m['art'] == 'karo':
        a, b = (np.abs((V[:, 0] + .5 * V[:, 1]) / m['b'] % 1 - .5) < m.get('d', .09)), (np.abs((V[:, 2]) / m['b'] % 1 - .5) < m.get('d', .09)); c[a | b] = m['farbe']; c[a & b] = np.array(m['farbe']) * .8
    elif m['art'] == 'rauten':
        a = np.abs(((V[:, 0] + V[:, 2] * .7) / m['b']) % 1 - .5) + np.abs(((V[:, 0] - V[:, 2] * .7) / m['b']) % 1 - .5); c[a < .34] = m['farbe']
    return c


# ---------------------------------------------------------------- Kopf, Haare, Gesicht
def kopf_netz(c, s=.0075):
    """Kopf ohne Augen und Mund (die sind beweglich), Ursprung am Halsansatz. Dazu Haare und Tiefenkarte fürs Gesicht."""
    k = c['kopf']; f = c['farben']; H = k['hoehe']; m = A(0, 0, H * .50); rx, ry, rz = k['schaedel']; lo, hi = A(-.36, -.40, -.16), A(.36, .38, H + .30); P = _gitter(lo, hi, s); jb, jt, jz = k['kiefer']
    ko = _ell(P, m + A(0, .012, H * .08), (rx, ry, rz)); ko = _smin(ko, _ell(P, m + A(0, -.022, -H * jz), (jb, jt, H * .27)), .07)
    for x in (-1, 1):
        ko = _smin(ko, _ell(P, m + A(x * k.get('backe_x', .085), -ry * .66, -H * .13), (k.get('backe', .062),) * 3), .06)
    if k.get('kinn'):
        ko = _smin(ko, _ell(P, m + A(0, -jt * .80, -H * jz - H * .19), (k['kinn'], k['kinn'] * .8, k['kinn'] * .75)), .035)
    ko = _smin(ko, _kap(P, A(0, .012, -.10), A(0, .012, .06), c['koerper'].get('hals', .058)), .05)
    flach = ko.copy(); az = m[2] + k.get('auge_z', .035); ax, ar = k.get('auge_x', .073), k.get('auge_r', .064)
    n = k['nase']; nz = m[2] + n.get('z', -.030); yv = -ry * n.get('y', .96); na = _kap(P, A(0, yv + .03, nz + n['h']), A(0, yv - n['l'], nz), n['r'] * .62, n['r'], (1.12, 1, .96))
    for x in (-1, 1):
        na = _smin(na, _ell(P, A(x * n['r'] * .85, yv - n['l'] * .35, nz - n['r'] * .15), (n['r'] * .55,) * 3), .016)
    D = {'haut': _smin(ko, na, .022)}
    for x in (-1, 1):
        o = m + A(x * (rx + .012) * k.get('ohr_x', .96), .02, -.005); e = _ell(P, o, (.026, .042 * k.get('ohr', 1), .058 * k.get('ohr', 1))); e = np.maximum(e, -_ell(P, o + A(x * .026, -.012, .004), (.018, .024, .036))); D['haut'] = _smin(D['haut'], e, .018)
    ha = _haare(P, c, m, H, rx, ry, rz, flach); nam = ['haut'] + list(ha); DD = [D['haut']] + [ha[g] for g in ha]; V, F = _netz(D['haut'], lo, s); from scipy.ndimage import map_coordinates
    C = np.tile(np.array(f['haut'], float), (len(V), 1)); rot = np.array(f['haut']) * A(1.02, .70, .66)
    for x in (-1, 1):                                                 # Wangenröte, Nase etwas wärmer
        w = np.exp(-(np.linalg.norm((V - (m + A(x * .115, -ry * .8, -H * .12))) / A(.05, .09, .042), axis=1)) ** 2) * k.get('rouge', .55); C = C * (1 - w[:, None]) + rot * w[:, None]
    w = np.exp(-(np.linalg.norm(V - A(0, yv - n['l'], nz), axis=1) / (n['r'] * 1.2)) ** 2) * .5; C = C * (1 - w[:, None]) + rot * w[:, None]
    if k.get('bartschatten'):
        w = np.clip((m[2] - .055 - V[:, 2]) / .04, 0, 1) * np.clip((-.01 - V[:, 1]) / .05, 0, 1) * np.clip((V[:, 2] - .035) / .03, 0, 1) * .30; C = C * (1 - w[:, None]) + np.array(f['haar'])[None] * w[:, None]
    R = dict(V=V.astype(np.float32), F=F, C=C.astype(np.float32))
    for g in ha:                                                      # jede Haargruppe als eigenes Netz
        v, t = _netz(ha[g], lo, s); R[f'V_{g}'], R[f'F_{g}'] = v.astype(np.float32), t
    inn = flach < 0; y = P[0, :, 0, 1]; erst = np.where(inn.any(1), inn.argmax(1), len(y) - 1); a0 = np.take_along_axis(flach, np.maximum(erst - 1, 0)[:, None, :], 1)[:, 0]; a1 = np.take_along_axis(flach, erst[:, None, :], 1)[:, 0]; T = y[erst] - s * np.clip(-a1 / np.maximum(a0 - a1, 1e-6), 0, 1); R['T'] = T.astype(np.float32); R['Tl'] = np.array([lo[0], lo[2], s], np.float32); return R


def _haare(P, c, m, H, rx, ry, rz, flach):
    """Frisuren und Bärte aus weichen Strähnen."""
    h = c['kopf'].get('frisur', 'glatze'); G = {}; oben = m + A(0, .012, H * .08); w = np.arctan2(P[..., 0], -(P[..., 1])); z = P[..., 2]; kappe = lambda d, y0, z0, z1: np.maximum(flach - d, -(z - np.where(P[..., 1] < y0, z1, z0 + (z1 - z0) * np.clip((-P[..., 1] + ry) / (ry + y0 + 1e-6) - 1, 0, 1) * 0 + 0)) ) if False else None
    rille = lambda f, a: a * np.sin(w * f + 9 * z)
    def schale(d, stirn, nacken, seite):                               # Haarkappe mit Haaransatz
        g = np.where(P[..., 1] < 0, seite + (stirn - seite) * np.clip(-P[..., 1] / ry, 0, 1) ** 1.6, seite + (nacken - seite) * np.clip(P[..., 1] / ry, 0, 1)); return np.maximum(flach - d, (g - z)) + 0.
    if h == 'tolle':                                                   # Günther: mächtige Tolle (Toupet)
        d = schale(.024, m[2] + .125, m[2] - .06, m[2] + .02); d = _smin(d, _kap(P, m + A(-.07, -.085, .185), m + A(.055, -.155, .245), .062, .075), .03); d = _smin(d, _kap(P, m + A(.05, -.13, .245), m + A(.125, -.045, .215), .066, .040), .03); d = _smin(d, _kap(P, m + A(-.08, .03, .195), m + A(.07, .03, .21), .075, .075), .04); G['haar'] = d + rille(17, .0035)
    elif h == 'hochsteck':                                             # Regina: große glatte Hochsteckfrisur
        d = schale(.026, m[2] + .118, m[2] - .10, m[2] + .0); d = _smin(d, _ell(P, m + A(0, .055, .235), (.135, .130, .125)), .03); d = _smin(d, _ell(P, m + A(0, .03, .345), (.088, .088, .075)), .02); d = _smin(d, _kap(P, m + A(-.10, -.10, .15), m + A(.09, -.145, .125), .030, .040), .025)
        for x in (-1, 1):
            d = _smin(d, _kap(P, m + A(x * (rx + .006), -.045, .03), m + A(x * (rx + .012), -.050, -.075), .016, .007), .012)
        G['haar'] = d + .0035 * np.sin(20 * np.arctan2(P[..., 0], z - m[2]) + 14 * P[..., 1])
    elif h == 'wuschel':                                               # Basti: wild abstehende Strähnen
        d = schale(.026, m[2] + .105, m[2] - .09, m[2] - .0); r = np.random.default_rng(c['kopf'].get('seed', 5))
        for i in range(30):
            a, b = i * 2.399, .25 + .95 * ((i + .5) / 30) ** .8; n = A(math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)); 
            if n[1] < -.5 and n[2] < .45:
                continue
            o = oben + n * A(rx, ry, rz) * .94; e = o + (n + A(*r.uniform(-.55, .55, 3)) + A(0, -.18, .25)) * r.uniform(.075, .125); d = _smin(d, _kap(P, o, e, .038, .009), .016)
        G['haar'] = d
    elif h == 'kranz':                                                 # Norbert: Halbglatze mit Haarkranz
        d = np.maximum(schale(.024, 9., m[2] - .085, m[2] - .01), z - (m[2] + .085 + .02 * np.cos(w * 1.0))); d = np.where(P[..., 1] < -.045, 9., d); d = np.maximum(d, -(P[..., 1] + .035)); G['haar'] = d + rille(26, .003); q = lambda x, y: oben + A(x, y, rz * math.sqrt(max(0, 1 - (x / rx) ** 2 - (y / ry) ** 2)) + .003); X = np.linspace(-.105, .10, 9); G['haar2'] = np.min([_kap(P, q(a, -.035 - .030 * i - .02 * math.sin(3 * a * 9)), q(b, -.035 - .030 * i - .02 * math.sin(3 * b * 9)), .0075, .0075) for i in range(3) for a, b in zip(X, X[1:])], 0)
    elif h == 'dutt':                                                  # Elli: grauer Dutt
        d = schale(.027, m[2] + .105, m[2] - .09, m[2] + .0); d = _smin(d, _ell(P, m + A(0, .075, .255), (.088, .082, .078)), .012); G['haar'] = d + .0035 * np.sin(24 * np.arctan2(P[..., 0], P[..., 1] - .05))
        for x in (-1, 1):
            G['haar'] = _smin(G['haar'], _kap(P, m + A(x * .055, -ry * .93, .112), m + A(x * (rx * .98), -.05, .055), .026, .020), .015)
    elif h == 'kurz':
        G['haar'] = schale(.022, m[2] + .115, m[2] - .06, m[2] + .02) + rille(22, .003)
    elif h == 'pferdeschwanz':
        d = schale(.024, m[2] + .11, m[2] - .06, m[2] + .02); G['haar'] = _smin(d, _kap(P, m + A(0, ry + .03, .12), m + A(0, ry + .09, -.10), .052, .022), .02) + rille(20, .003)
    b = c['kopf'].get('bart'); y = -c['kopf']['schaedel'][1]
    if b == 'schnauzer':
        zz = m[2] + c['kopf']['nase'].get('z', -.03) - .036; X, Y, Z_ = P[:, 0, 0, 0], P[0, :, 0, 1], P[0, 0, :, 2]
        def haut(x, z):                                                # Gesichtsoberfläche an dieser Stelle, damit der Bart aufliegt
            a, b_ = int(np.abs(X - x).argmin()), int(np.abs(Z_ - z).argmin()); f = flach[a, :, b_] < 0; return float(Y[f.argmax()]) if f.any() else y
        d = 9 * np.ones(P.shape[:3])
        for x in (-1, 1):
            Q = [(x * u, zz - .002 - 3.2 * max(0, u - .035) ** 2 * 1.6 + .016 * max(0, (u - .088) / .03) ** 2) for u in (.008, .032, .056, .080, .102, .118)]; R_ = (.025, .027, .025, .021, .014, .005); W_ = [A(a, haut(a, z) - .010, z) for a, z in Q]
            for k in range(5):
                d = _smin(d, _kap(P, W_[k], W_[k + 1], R_[k], R_[k + 1]), .008)
        G['bart'] = d + .0028 * np.sin(P[..., 0] * 230 + 40 * P[..., 2])
    elif b == 'ziegen':
        G['bart'] = _kap(P, A(0, y + .015, .055), A(0, y + .01, .02), .020, .010)
    return G


# ---------------------------------------------------------------- Mimik: Augenlider, Brauen, Mund
# lo/lu: Oberlid offen, Unterlid hoch; bh/bw: Braue hoch, innen tief (+ wütend, - besorgt); b/auf/l: Mund breit, offen, Lächeln; z: Zähne; p: Pupille; as: schief
MIMIK = {
    'neutral': dict(lo=.72, lu=.12, bh=.0, bw=.0, b=.72, auf=.0, l=.10, z=0, p=1., s=0), 'froh': dict(lo=.80, lu=.28, bh=.35, bw=-.1, b=1.0, auf=.34, l=.85, z=1, p=1.05, s=0), 'lachen': dict(lo=.18, lu=.52, bh=.55, bw=-.1, b=1.1, auf=.85, l=.95, z=1, p=1., s=0),
    'stolz': dict(lo=.42, lu=.22, bh=.55, bw=.0, b=.92, auf=.0, l=.75, z=0, p=1., s=.35), 'schock': dict(lo=1.18, lu=-.1, bh=1.1, bw=-.45, b=.62, auf=1.15, l=-.25, z=0, p=.62, s=0), 'wut': dict(lo=.60, lu=.34, bh=-.75, bw=1.1, b=.92, auf=.36, l=-.85, z=1, p=.85, s=0),
    'sauer': dict(lo=.40, lu=.28, bh=-.6, bw=.9, b=.62, auf=.0, l=-.75, z=0, p=.95, s=.12), 'skeptisch': dict(lo=.40, lu=.22, bh=.05, bw=.25, b=.6, auf=0, l=-.25, z=0, p=1., s=.9), 'traurig': dict(lo=.52, lu=.16, bh=.35, bw=-1.1, b=.6, auf=.05, l=-.8, z=0, p=1.1, s=0),
    'panik': dict(lo=1.2, lu=.0, bh=.9, bw=-.9, b=1.0, auf=.62, l=-.7, z=1, p=.55, s=0), 'selig': dict(lo=.0, lu=.30, bh=.4, bw=-.3, b=.85, auf=.0, l=.9, z=0, p=1., s=0), 'muede': dict(lo=.24, lu=.18, bh=.1, bw=-.35, b=.6, auf=.0, l=-.3, z=0, p=1., s=0),
    'fies': dict(lo=.52, lu=.36, bh=-.35, bw=.75, b=1.1, auf=.30, l=.9, z=1, p=.8, s=.3), 'ekel': dict(lo=.42, lu=.42, bh=-.3, bw=.5, b=.72, auf=.22, l=-.7, z=1, p=.8, s=.4), 'staunen': dict(lo=1.05, lu=.0, bh=.9, bw=-.2, b=.5, auf=.55, l=.1, z=0, p=1.05, s=0), 'konzentriert': dict(lo=.50, lu=.32, bh=-.35, bw=.45, b=.5, auf=.0, l=.0, z=0, p=.95, s=.2),
    'erschoepft': dict(lo=.34, lu=.10, bh=.45, bw=-.8, b=.78, auf=.55, l=-.35, z=0, p=1., s=0),
}

# ---------------------------------------------------------------- Posen. Hände relativ zur Schulter in Armlängen (x nach außen, y nach hinten, z hoch), Füße relativ zur Ruhelage in Metern
S = lambda t, f=1., p=0.: math.sin(2 * math.pi * (f * t + p))
def _p(**k): return {**dict(hr=(.28, -.12, -.90), hl=(.28, -.12, -.90), er=(.5, .8, -.1), el=(.5, .8, -.1), fr=(0, 0, 0), fl=(0, 0, 0), b=(0, 0, 0), kipp=(0, 0, 0), brust=(0, 0, 0), kopf=(0, 0, 0), gr=.25, gl=.25, zr=0., zl=0., dr=(0, 0, 0), dl=(0, 0, 0), st=1., kn=(0, -1, 0)), **k}


def _gehen(t, v=1., arm=.55, lehn=6, hoch=.055, weit=.24, f=1.55):
    q = f * v * t; a, b = S(q), S(q, 1, .5); hf = lambda p: (0, -weit * math.cos(2 * math.pi * (q + p)), max(0, math.sin(2 * math.pi * (q + p))) * hoch * 2.2)
    return _p(hr=(.26, -.10 + arm * .62 * math.cos(2 * math.pi * q), -.86 + .10 * abs(a)), hl=(.26, -.10 - arm * .62 * math.cos(2 * math.pi * q), -.86 + .10 * abs(a)), fr=hf(0), fl=hf(.5), b=(0, 0, .022 * S(q, 2, .1) - .02), kipp=(lehn, 0, 5 * math.cos(2 * math.pi * q)), brust=(0, 2.5 * a, -9 * math.cos(2 * math.pi * q)), kopf=(-lehn * .6, 0, 4 * math.cos(2 * math.pi * q)), gr=.45, gl=.45)


POSEN = {
    'stehen': lambda t: _p(b=(.006 * S(t, .22), 0, .004 * S(t, .4)), brust=(1.5 * S(t, .4), 0, 1.5 * S(t, .19)), hr=(.27, -.10, -.90 + .008 * S(t, .4))),
    'gehen': _gehen, 'rennen': lambda t: _gehen(t, 1.75, 1.0, 14, .12, .34), 'stampfen': lambda t: {**_gehen(t, 1.05, .8, 9, .11, .22), 'gr': 1., 'gl': 1.},
    'huefte': lambda t: _p(hr=(.16, -.10, -.56), hl=(.16, -.10, -.56), er=(1, .25, 0), el=(1, .25, 0), brust=(-7 + 1.5 * S(t, .5), 0, 0), b=(0, -.01, 0), gr=.5, gl=.5, kopf=(-3, 3 * S(t, .3), 0)),
    'verschraenkt': lambda t: _p(hr=(-.44, -.36, -.34), hl=(-.42, -.28, -.42), er=(.9, -.1, -.6), el=(.9, -.1, -.6), brust=(-4 + S(t, .5), 0, 0), gr=.6, gl=.6, dr=(0, 0, 0)),
    'idee': lambda t: _p(hr=(.44, -.34, .74 + .05 * S(t, 2.2)), er=(1, .3, -.5), zr=0., gr=1., hl=(.14, -.10, -.56), el=(1, .25, 0), brust=(-5, 0, 3), kopf=(-6, -4, 0), b=(0, 0, .012 * abs(S(t, 1.1)))),
    'jubeln': lambda t: _p(hr=(.42, -.18, .82 + .08 * S(t, 2.6)), hl=(.42, -.18, .82 - .08 * S(t, 2.6)), er=(1, .2, 0), el=(1, .2, 0), b=(0, 0, .05 * abs(S(t, 1.3))), brust=(-8, 0, 4 * S(t, 1.3)), kopf=(-12, 0, 0), gr=.7, gl=.7),
    'zeigen': lambda t: _p(hr=(.12, -.95, .10 + .03 * S(t, 1.5)), er=(.6, .3, -.8), gr=1., zr=0., brust=(4, 0, 8), hl=(.14, -.10, -.56), el=(1, .25, 0)),
    'erklaeren': lambda t: _p(hr=(.22 + .12 * S(t, .9), -.62, -.18 + .16 * S(t, 1.3)), hl=(.22 - .12 * S(t, .8, .3), -.62, -.18 + .16 * S(t, 1.1, .4)), er=(.9, .3, -.6), el=(.9, .3, -.6), brust=(3 * S(t, .7), 0, 7 * S(t, .45)), kopf=(3 * S(t, 1.1), 5 * S(t, .6), 0), gr=.15, gl=.15, dr=(-30, 0, 0), dl=(-30, 0, 0)),
    'schock': lambda t: _p(hr=(.02, -.40, .52), hl=(.02, -.40, .52), er=(1, 0, -.7), el=(1, 0, -.7), brust=(-9, 0, 1.5 * S(t, 7)), kopf=(-4, 0, 2 * S(t, 6)), b=(0, .03, .0), gr=0, gl=0, st=1.02),
    'wueten': lambda t: _p(hr=(.24, -.55, -.42 + .16 * S(t, 3.2)), hl=(.24, -.55, -.42 + .16 * S(t, 3.2, .5)), er=(1, .4, -.3), el=(1, .4, -.3), gr=1., gl=1., brust=(8, 0, 3 * S(t, 3.2)), kopf=(4, 3 * S(t, 6), 4 * S(t, 3)), b=(0, -.02, .012 * abs(S(t, 3.2)))),
    'schimpfen': lambda t: _p(hr=(.10, -.86, .20 + .14 * S(t, 2.8)), er=(.7, .3, -.7), gr=1., zr=0., hl=(.14, -.10, -.56), el=(1, .25, 0), brust=(9, 0, 6), kopf=(6 + 3 * S(t, 2.8), 0, 4 * S(t, 1.4)), b=(0, -.03, 0)),
    'denken': lambda t: _p(hr=(-.26, -.44, .24), er=(.7, -.1, -.9), gr=.8, zr=.2, hl=(-.52, -.40, -.42), el=(.9, 0, -.5), kopf=(4, 7, 6 * S(t, .3)), brust=(3, 0, 0)),
    'winken': lambda t: _p(hr=(.42 + .12 * S(t, 2.2), -.20, .62), er=(.9, .2, -.5), gr=0., brust=(0, 0, 0), kopf=(-3, 5, 0)),
    'zucken': lambda t: _p(hr=(.52, -.36, -.20), hl=(.52, -.36, -.20), er=(.4, .5, -.9), el=(.4, .5, -.9), gr=0, gl=0, dr=(-70, 0, 0), dl=(-70, 0, 0), kopf=(0, 9, 0), brust=(-2, 0, 0)),
    'stirn': lambda t: _p(hr=(-.22, -.52, .62), er=(.8, -.2, -.8), gr=.1, kopf=(13, 0, 3 * S(t, .8)), brust=(9, 0, 0), hl=(.2, -.05, -.92)),
    'halten': lambda t: _p(hr=(-.10, -.62, -.34 + .01 * S(t, .5)), hl=(-.10, -.62, -.34 + .01 * S(t, .5)), er=(.9, .5, -.6), el=(.9, .5, -.6), gr=.8, gl=.8, brust=(2, 0, 0)),
    'hochhalten': lambda t: _p(hr=(.02, -.62, .44 + .03 * S(t, 1.6)), hl=(.02, -.62, .44 + .03 * S(t, 1.6)), er=(1, .2, -.5), el=(1, .2, -.5), gr=.9, gl=.9, brust=(-6, 0, 0), kopf=(-4, 0, 0)),
    'tasse': lambda t: _p(hr=(-.26, -.52, -.16), er=(.7, .3, -.9), gr=.85, hl=(.26, -.10, -.88), kopf=(2, 0, 0), brust=(1.5 * S(t, .3), 0, 0)),
    'trinken': lambda t: _p(hr=(-.28, -.52, .30), er=(1, 0, -.5), gr=.85, hl=(.26, -.10, -.88), kopf=(-9, 0, 0)),
    'lesen': lambda t: _p(hr=(-.06, -.62, -.06), hl=(-.06, -.62, -.06), er=(.8, .4, -.9), el=(.8, .4, -.9), gr=.8, gl=.8, kopf=(9, 0, 5 * S(t, .35)), brust=(3, 0, 0)),
    'lupe': lambda t: _p(hr=(-.20, -.66, .34), er=(1, 0, -.6), gr=.9, hl=(-.12, -.62, -.20), el=(.8, .4, -.9), gl=.8, kopf=(12, 0, 3 * S(t, .5)), brust=(6, 0, 0)),
    'schreiben': lambda t: _p(hr=(-.26 + .04 * S(t, 2.1), -.62, -.30 + .02 * S(t, 4)), er=(.9, .5, -.6), gr=.9, hl=(-.10, -.56, -.42), el=(.9, .5, -.6), gl=.3, kopf=(14, 0, 0), brust=(8, 0, 0)),
    'schwingen': lambda t: _p(hr=(-.20, -.52, .10 + .55 * S(t, .9)), hl=(-.40, -.52, -.22 + .55 * S(t, .9)), er=(1, .4, -.4), el=(1, .4, -.4), gr=1, gl=1, brust=(14 - 16 * S(t, .9), 0, 0), kipp=(8 - 8 * S(t, .9), 0, 0), b=(0, 0, -.05 + .03 * S(t, .9)), kopf=(6, 0, 0)),
    'drehen': lambda t: _p(hr=(-.10 + .20 * S(t, 1.1), -.74, -.10 + .20 * S(t, 1.1, .25)), hl=(-.10 - .20 * S(t, 1.1), -.74, -.10 - .20 * S(t, 1.1, .25)), er=(1, .4, -.4), el=(1, .4, -.4), gr=1, gl=1, brust=(8, 0, 8 * S(t, 1.1)), kopf=(4, 5 * S(t, 1.1), 0)),
    'frieren': lambda t: _p(hr=(-.62, -.40, -.22), hl=(-.60, -.36, -.32), er=(.8, -.1, -.8), el=(.8, -.1, -.8), gr=.7, gl=.7, brust=(6, 1.2 * S(t, 8), 0), b=(.004 * S(t, 9), 0, -.02), kopf=(4, 2 * S(t, 9), 0)),
}


POSEN['tuch'] = lambda t: _p(hr=(.18, -.74, .06), hl=(.18, -.74, .06), er=(.9, .5, -.6), el=(.9, .5, -.6), gr=.9, gl=.9, brust=(-3, 0, 1.5 * S(t, .6)), kopf=(2, 0, 2 * S(t, .5)))
POSEN['kopf_halten'] = lambda t: _p(hr=(-.06, -.16, .92), hl=(-.06, -.16, .92), er=(1, .1, 0), el=(1, .1, 0), gr=.1, gl=.1, brust=(-4, 0, 3 * S(t, 2)), kopf=(4, 0, 0))
POSEN['traurig_steh'] = lambda t: _p(hr=(.24, -.14, -.92), hl=(.24, -.14, -.92), brust=(12, 0, 0), kopf=(14, 0, 3 * S(t, .4)), b=(0, 0, -.01))


def _sitz(tiefe=.0, vor=.40, hoch=.0, breit=.05):
    return dict(fr=(-breit, -vor, hoch), fl=(breit, -vor, hoch), kn=(0, -.5, 1))


POSEN.update({
    'sitzen': lambda t: _p(**_sitz(), b=(0, 0, -.30), hr=(.10, -.52, -.44), hl=(.10, -.52, -.44), er=(1, .3, 0), el=(1, .3, 0), brust=(-3 + 1.2 * S(t, .35), 0, 0)),
    'sitz_lesen': lambda t: _p(**_sitz(), b=(0, 0, -.30), hr=(.02, -.62, -.10), hl=(.02, -.62, -.10), er=(.8, .4, -.9), el=(.8, .4, -.9), gr=.8, gl=.8, kopf=(6, 0, 4 * S(t, .3)), brust=(-4, 0, 0)),
    'sitz_tasse': lambda t: _p(**_sitz(), b=(0, 0, -.30), hr=(-.24, -.52, -.12), er=(.7, .3, -.9), gr=.85, hl=(.10, -.52, -.44), el=(1, .3, 0), brust=(-4 + S(t, .3), 0, 0)),
    'sitz_lupe': lambda t: _p(**_sitz(), b=(0, 0, -.30), hr=(-.18, -.66, .32), er=(1, 0, -.6), gr=.9, hl=(-.08, -.62, -.24), el=(.8, .4, -.9), gl=.8, kopf=(13, 0, 3 * S(t, .5)), brust=(5, 0, 0)),
    'treiben': lambda t: _p(fr=(-.09, -.50, .20 + .02 * S(t, .4)), fl=(.09, -.50, .20 + .02 * S(t, .4, .3)), kn=(0, -.5, 1), b=(0, 0, -.30), kipp=(-26, 2 * S(t, .3), 0), hr=(.72, -.10, -.30), hl=(.72, -.10, -.30), er=(.6, .6, -.5), el=(.6, .6, -.5), kopf=(16, 4 * S(t, .25), 0)),
    'treib_tasse': lambda t: _p(fr=(-.09, -.50, .20), fl=(.09, -.50, .20 + .02 * S(t, .4, .3)), kn=(0, -.5, 1), b=(0, 0, -.30), kipp=(-26, 2 * S(t, .3), 0), hr=(.16, -.46, .12), er=(.9, .2, -.8), gr=.85, hl=(.72, -.10, -.30), el=(.6, .6, -.5), kopf=(16, 4 * S(t, .25), 0)),
    'rudern': lambda t: _p(**_sitz(vor=.45, hoch=.06), b=(0, 0, -.30), kipp=(-6 + 12 * S(t, .8), 0, 0), brust=(6 + 12 * S(t, .8), 0, 0), hr=(.18, -.62 - .24 * S(t, .8), -.30 + .10 * S(t, .8, .25)), hl=(.18, -.62 - .24 * S(t, .8), -.30 + .10 * S(t, .8, .25)), er=(1, .5, -.2), el=(1, .5, -.2), gr=1, gl=1),
    'fahren': lambda t: _p(**_sitz(vor=.45, hoch=.04), b=(0, 0, -.30), hr=(.02, -.72, -.16 + .06 * S(t, 1.3)), hl=(.02, -.72, -.16 - .06 * S(t, 1.3)), er=(1, .4, -.5), el=(1, .4, -.5), gr=1, gl=1, brust=(4, 2 * S(t, 2), 0)),
    'schieben': lambda t: {**_gehen(t, .85, 0, 24, .07, .26), 'hr': (.02, -.78, -.34), 'hl': (.02, -.78, -.34), 'er': (1, .5, -.4), 'el': (1, .5, -.4), 'gr': 1., 'gl': 1., 'kopf': (-8, 3 * S(t, 1.3), 0)},
    'schieben_steh': lambda t: _p(hr=(.02, -.78, -.40), hl=(.02, -.78, -.40), er=(1, .5, -.4), el=(1, .5, -.4), gr=1, gl=1, kipp=(16, 0, 0), brust=(8 + 5 * S(t, .8), 0, 0), kopf=(-4, 0, 0)),
    'tragen': lambda t: {**_gehen(t, 1., 0, 4, .05, .20), 'hr': (-.08, -.62, -.30), 'hl': (-.08, -.62, -.30), 'er': (.9, .5, -.6), 'el': (.9, .5, -.6), 'gr': .9, 'gl': .9},
})


# ---------------------------------------------------------------- Drehungen
def _rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def _ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def _rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def _eul(g): return _rz(g[2] * GRAD) @ _ry(g[1] * GRAD) @ _rx(g[0] * GRAD)
def _nrm(v): return v / (np.linalg.norm(v) + 1e-9)
def _rahmen(d, n): d = _nrm(d); n = _nrm(n - (n @ d) * d); return np.stack([d, n, np.cross(d, n)], 1)


def _ik(o, z, l1, l2, pol):
    """Zwei-Knochen-IK: Mitte (Ellbogen/Knie) und erreichtes Ende."""
    d = z - o; L = min(np.linalg.norm(d), (l1 + l2) * .995); L = max(L, abs(l1 - l2) + .02); e = _nrm(d); a = (l1 * l1 + L * L - l2 * l2) / (2 * L); h = math.sqrt(max(0, l1 * l1 - a * a)); p = pol - (pol @ e) * e; return o + e * a + _nrm(p) * h, o + e * L


class Schauspieler:
    """Eine Figur in Blender: Körper, Kopf, Haare, Augen, Lider, Brauen, Mund."""

    def __init__(self, welt, c, ordner):
        import bpy
        self.bpy, self.w, self.c = bpy, welt, c; self.J = gelenke(c); self.id = c['id']; os.makedirs(ordner, exist_ok=True); key = hashlib.md5((json.dumps(c, sort_keys=True) + str(VERSION)).encode()).hexdigest()[:10]; p = f'{ordner}/{c["id"]}_{key}.npz'
        if not os.path.exists(p):
            K, Q = koerper_netz(c), kopf_netz(c); np.savez_compressed(p + '.teil.npz', **{'k_' + a: b for a, b in K.items()}, **{'q_' + a: b for a, b in Q.items()}); os.replace(p + '.teil.npz', p)
        d = np.load(p); self.K = {a[2:]: d[a] for a in d.files if a.startswith('k_')}; Q = {a[2:]: d[a] for a in d.files if a.startswith('q_')}; M = welt.CM; self.obj = []
        self.koerper = self._neu('Koerper', self.K['V'], self.K['F'], [M['haut'], M['stoff'], M['leder'], M['perle']], self.K['C'], self.K['S'], ruhe=True); self.V1 = np.c_[self.K['V'], np.ones(len(self.K['V']))]; self.W = self.K['W']
        self.kopf = bpy.data.objects.new('K_' + self.id, None); welt.sam.objects.link(self.kopf); self.T, self.Tl = Q['T'], Q['Tl']; self._neu('Kopf', Q['V'], Q['F'], [M['haut']], Q['C'], eltern=self.kopf, ruhe=True); f = c['farben']; self.haar = []
        for g in ('haar', 'haar2', 'bart'):
            if f'V_{g}' in Q:
                self.haar.append(self._neu('Haar_' + g, Q[f'V_{g}'], Q[f'F_{g}'], [M['haar']], np.tile(np.array(f['bart'] if g == 'bart' and 'bart' in f else f['haar'], np.float32), (len(Q[f'V_{g}']), 1)), eltern=self.kopf, ruhe=True))
        self._gesicht(); self.stand = None

    def _neu(self, name, V, F, mats, C=None, S=None, eltern=None, ruhe=False):
        bpy = self.bpy; me = bpy.data.meshes.new(f'{self.id}_{name}'); me.from_pydata(np.asarray(V, float), [], [list(map(int, q)) for q in F])
        for m in mats:
            me.materials.append(m)
        if C is not None:
            a = np.ones((len(V), 4), np.float32); a[:, :3] = C; me.color_attributes.new('farbe', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', a.ravel())
        if ruhe:
            me.attributes.new('ruhe', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.asarray(V, np.float32).ravel())
        if S is not None:
            me.polygons.foreach_set('material_index', np.asarray(S)[np.array([q[0] for q in F])].astype(np.int32))
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); o = bpy.data.objects.new(f'Figur_{self.id}_{name}', me); self.w.sam.objects.link(o); o.parent = eltern; self.obj.append(o); return o

    def tiefe(self, x, z):
        """Gesichtsoberfläche (y) an x, z im Kopfsystem."""
        u = np.clip((np.asarray(x) - self.Tl[0]) / self.Tl[2], 0, self.T.shape[0] - 1.01); v = np.clip((np.asarray(z) - self.Tl[1]) / self.Tl[2], 0, self.T.shape[1] - 1.01); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; T = self.T; return (T[i, j] * (1 - a) + T[i + 1, j] * a) * (1 - b) + (T[i, j + 1] * (1 - a) + T[i + 1, j + 1] * a) * b

    def _gesicht(self):
        k = self.c['kopf']; f = self.c['farben']; H = k['hoehe']; M = self.w.CM; r = k.get('auge_r', .064); ax, az = k.get('auge_x', .073), H * .5 + k.get('auge_z', .035); self.ar, self.az = r, az; n = 40
        def kugel(R, a0, a1, m=n, q=20):                             # Kugelteil um die x-Achse: Polwinkel von vorn (-y)
            th = np.linspace(a0, a1, q); ph = np.arange(m) * 2 * np.pi / m; V = np.stack([np.outer(np.sin(th), np.cos(ph)), -np.outer(np.cos(th), np.ones(m)), np.outer(np.sin(th), np.sin(ph))], -1).reshape(-1, 3) * R; F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(q - 1) for j in range(m)]; return V, F, np.repeat(th, m)
        self.aug, self.lid_o, self.lid_u, self.brau = [], [], [], []; hd = np.array(f['haut']) * .93
        for s in (-1, 1):
            o = np.array([s * ax, float(self.tiefe(s * ax, az)) + r * k.get('auge_tief', .52), az]); e = self.bpy.data.objects.new('Auge', None); self.w.sam.objects.link(e); e.parent = self.kopf; e.location = o; e.scale = (1, .92, k.get('auge_h', 1.16)); e.rotation_euler = (0, 0, s * .10)
            V, F, th = kugel(r, 0, np.pi, n, 60); ir = k.get('iris', .47); C = np.tile(A(.86, .855, .83), (len(V), 1)); C[th < ir] = f['iris']; C[(th > ir * .86) & (th < ir)] = np.array(f['iris']) * .45; C[th < ir * .52] = (.006, .006, .008); self.aug.append((self._neu('Auge', V, F, [M['auge']], C, eltern=e), e, s, V, th, ir))
            # Glanzpunkt
            V, F, _ = kugel(r * .115, 0, np.pi, 10, 6); g = self._neu('Glanz', V, F, [M['glanz']], eltern=e); d = _nrm(A(-.20, -1, .30)); g.location = d * r * 1.0; g.scale = (1, .35, 1); g.rotation_euler = (math.atan2(d[2], -d[1]) * -1, 0, 0)
            # Lider: Halbkugelschalen, die sich über das Auge drehen
            for wo, L in ((1, self.lid_o), (-1, self.lid_u)):
                th = np.linspace(0, np.pi, 26); ph = np.linspace(0, np.pi, 14); R, Ri = r * 1.075, r * 1.02; V = [(math.cos(t) * q, -math.sin(t) * math.cos(p) * q, wo * math.sin(t) * math.sin(p) * q) for q in (R, Ri) for t in th for p in ph]; N = len(th) * len(ph); F = [[i * 14 + j, i * 14 + j + 1, (i + 1) * 14 + j + 1, (i + 1) * 14 + j] for i in range(25) for j in range(13)]; F = F + [[x + N for x in q[::-1]] for q in F] + [[i * 14, (i + 1) * 14, N + (i + 1) * 14, N + i * 14] for i in range(25)]
                C = np.tile(np.array(f.get('lid', hd)), (len(V), 1)); C[::14] = np.array(f.get('wimper', hd * .45)); L.append((self._neu('Lid', V, F, [M['haut']], C, eltern=e), s))
            # Braue
            b = k.get('braue', .017); u = np.linspace(-1, 1, 15); w = np.arange(8) * np.pi / 4; X = u * r * k.get('braue_l', .92); Z = -.20 * r * u * u * 1.6; Rr = b * (1 - .55 * np.clip(s * u, 0, 1) ** 1.5) * (1 - .25 * np.abs(u) ** 6); Y = .012 * u * u + s * u * .010; V = np.stack([np.repeat(X, 8), (Y[:, None] + Rr[:, None] * .75 * np.cos(w)).ravel(), (Z[:, None] + Rr[:, None] * np.sin(w)).ravel()], 1); F = [[i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j] for i in range(14) for j in range(8)] + [[0, j + 1, j, j] for j in range(1, 7)] + [[112, 112 + j, 113 + j, 113 + j] for j in range(1, 7)]
            F = [q if q[2] != q[3] else q[:3] for q in F]; self.brau.append((self._neu('Braue', V, F, [M['haar']], np.tile(np.array(f.get('braue', f['haar']), np.float32), (len(V), 1)), eltern=self.kopf, ruhe=True), s, o))
        # Mund: Höhle, Zähne, Zunge, Lippen als ein Netz, Punkte werden je Bild gesetzt
        self.nu, nr = 25, 7; nu = self.nu; F, mi, n0 = [], [], 0
        for m, zeilen in ((0, nr), (1, 3), (2, 4)):
            F += [[n0 + a * nu + i, n0 + a * nu + i + 1, n0 + (a + 1) * nu + i + 1, n0 + (a + 1) * nu + i] for a in range(zeilen - 1) for i in range(nu - 1)]; mi += [m] * ((zeilen - 1) * (nu - 1)); n0 += zeilen * nu
        R = 2 * nu - 2; F += [[n0 + a * 8 + b, n0 + a * 8 + (b + 1) % 8, n0 + (a + 1) % R * 8 + (b + 1) % 8, n0 + (a + 1) % R * 8 + b] for a in range(R) for b in range(8)]; mi += [3] * (R * 8); lp = self.bpy.data.materials.new('Lippe_' + self.id); lp = self.w.stoff_farbe(tuple(f.get('lippe', np.array(f['haut']) * A(.80, .62, .60))), .5)
        self.mund = self._neu('Mund', np.zeros((n0 + R * 8, 3)), F, [M['mund'], M['zahn'], M['zunge'], lp], S=None, eltern=self.kopf); self.mund.data.polygons.foreach_set('material_index', np.array(mi, np.int32)); self.mz = k.get('mund_z', H * .5 - .115); self.mb = k.get('mund_b', .078); self.lr = k.get('lippe', .0085)

    def _setze_mund(self, m, red):
        nu = self.nu; u = np.linspace(-1, 1, nu); b = self.mb * (m['b'] - .16 * red); auf = max(0., m['auf']) + red * .55; l = m['l']; x = u * b; bogen = .034 * l * (u * u - .45); sch = m['s'] * .012 * u; offen = np.sqrt(np.clip(1 - u ** 2, 0, 1)); zm = self.mz + bogen + sch; zo = zm + offen * auf * .016 * (1 + max(0, -l) * 1.3); zu = zm - offen * auf * .062 * (1 + .25 * max(0, l)); zo[[0, -1]] = zu[[0, -1]] = zm[[0, -1]]; P = []
        y = lambda X, Z, d: self.tiefe(X, Z) - d
        for a in np.linspace(0, 1, 7):
            Z = zu + (zo - zu) * a; P.append(np.stack([x, y(x, Z, .0022), Z], 1))
        hz = np.minimum((zo - zu) * .42, .020) * min(1, m['z'] * 1.)
        for a in np.linspace(0, 1, 3):
            Z = zo - hz * a; X = x * .93; P.append(np.stack([X, y(X, Z, .0045 if m['z'] > .02 else -.02), Z], 1))
        zh = (zo - zu) * .46 * min(1, auf * 2.2) * np.clip(1 - (u / .72) ** 2, 0, 1) ** .5
        for a in np.linspace(0, 1, 4):
            Z = zu + zh * a; X = x * .80; P.append(np.stack([X, y(X, Z, .0036 + .003 * math.sin(a * math.pi) if auf > .08 else -.02), Z], 1))
        R = np.vstack([np.stack([x, zo], 1), np.stack([x, zu], 1)[-2:0:-1]]); T = np.roll(R, -1, 0) - np.roll(R, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.stack([T[:, 1], -T[:, 0]], 1); w = np.arange(8) * np.pi / 4; dick = self.lr * (1.0 - .35 * np.abs(R[:, 0] / b) ** 3); Q = R[:, None] + N[:, None] * (np.cos(w)[None, :, None] * dick[:, None, None]); YY = y(R[:, 0], R[:, 1], .001)[:, None] - np.sin(w)[None] * dick[:, None] * .75; P.append(np.stack([Q[..., 0], YY, Q[..., 1]], -1).reshape(-1, 3)); me = self.mund.data; me.vertices.foreach_set('co', np.vstack(P).astype(np.float32).ravel()); me.update()

    def zeige(self, an, ohne_haar=False):
        for o in self.obj:
            o.hide_render = o.hide_viewport = not an or (ohne_haar and o in self.haar[:1])

    def setze(self, pos, blick, p, mi, schau, blinzel, red, gross=1.):
        """pos: Füße in der Welt, blick: Drehung (0 = -y), p: Pose, mi: Mimik, schau: Ziel in der Welt oder None."""
        from mathutils import Matrix
        J, c = self.J, self.c; Z = {}; B = np.zeros((len(KNOCHEN), 4, 4)); st = p['st']; bew = A(*p['b']) + A(0, 0, 0)
        def setz(k, R, rest, neu):
            M = np.eye(4); M[:3, :3] = R; M[:3, 3] = neu - R @ rest; B[KI[k]] = M; return M
        R0 = _eul(p['kipp']); be = J['becken'] + bew; setz('becken', R0, J['becken'], be); R1 = R0 @ _eul(np.array(p['brust']) * .5); ba = be + R0 @ (J['bauch'] - J['becken']); setz('bauch', R1, J['bauch'], ba); R2 = R1 @ _eul(np.array(p['brust']) * .5); br = ba + R1 @ (J['brust'] - J['bauch']); setz('brust', R2, J['brust'], br); ha = br + R2 @ (J['hals'] - J['brust']); Rk = R2 @ _eul(np.array(p['kopf']) * .35); setz('hals', Rk, J['hals'], ha); ko = ha + Rk @ (J['kopf'] - J['hals'])
        wR = _rz(blick); Rh = R2 @ _eul(p['kopf']); gier = nick = 0.; ez = [0., 0.]
        if schau is not None:                                         # Kopf folgt dem Ziel teilweise, die Augen übernehmen den Rest
            v = wR.T @ (np.asarray(schau, float) - (wR @ (ko * gross) + pos)) - A(0, 0, self.az * gross * 1.2); v = Rh.T @ v; g = math.atan2(v[0], -v[1]); n = math.atan2(v[2], math.hypot(v[0], v[1])); g = max(-1.6, min(1.6, g)); n = max(-.9, min(.9, n)); gier, nick = max(-1., min(1., g * .62)), max(-.55, min(.55, n * .55)); ez = [max(-.62, min(.62, g - gier)), max(-.42, min(.42, n - nick))]
        Rh = Rh @ _rz(gier) @ _rx(-nick); al, L = J['arm'], J['bein']
        for s, x in (('r', -1), ('l', 1)):
            S_ = br + R2 @ (J[f'schulter_{s}'] - J['brust']); h = np.array(p['h' + s]) * A(x, 1, 1) * al; ziel = S_ + R2 @ h; E, W = _ik(S_, ziel, al * .5, al * .5, R2 @ (np.array(p['e' + s]) * A(x, 1, 1))); d0 = J[f'hdir_{s}']; n0 = np.cross(d0, A(0, 1, 0)); pol = R2 @ (np.array(p['e' + s]) * A(x, 1, 1)); n1 = np.cross(_nrm(W - S_), pol); Ro = _rahmen(E - S_, n1) @ _rahmen(d0, n0).T; Ru = _rahmen(W - E, n1) @ _rahmen(d0, n0).T
            setz(f'oarm_{s}', Ro, J[f'schulter_{s}'], S_); setz(f'uarm_{s}', Ru, J[f'ellb_{s}'], E); dr = np.array(p['d' + s]) * A(1, x, x); H = _rahmen(d0, n0); Rd = Ru @ (H @ _rx(dr[0] * GRAD * x) @ _ry(dr[1] * GRAD) @ _rz(dr[2] * GRAD) @ H.T); setz(f'hand_{s}', Rd, J[f'hand_{s}'], W)
            ax = np.cross(d0, A(0, -1, 0)); ax = _nrm(ax); mitte = J[f'hand_{s}'] + d0 * .086 * c['koerper'].get('hand', 1.); q = W + Rd @ (mitte - J[f'hand_{s}'])
            for nm, w in (('fing', p['g' + s]), ('zeig', p['z' + s] if p['g' + s] >= .99 and 'z' + s in p and p.get('_z' + s, True) else p['g' + s])):
                w = w * 1.75; a_ = A(0, 1, 0) * 1.; t = _nrm(a_ - (a_ @ d0) * d0) * x * -1; K = np.array([[0, -t[2], t[1]], [t[2], 0, -t[0]], [-t[1], t[0], 0]]); Rf = np.eye(3) + math.sin(w) * K + (1 - math.cos(w)) * K @ K; setz(f'{nm}_{s}', Rd @ Rf, mitte, q)
            Z['h' + s] = (W + Rd @ (d0 * .075), Rd)
            Hh = be + R0 @ (J[f'huefte_{s}'] - J['becken']); F_ = J[f'knoe_{s}'] + A(*p['f' + s]); l1, l2 = np.linalg.norm(J[f'knie_{s}'] - J[f'huefte_{s}']), np.linalg.norm(J[f'knoe_{s}'] - J[f'knie_{s}']); pk = A(*p['kn']) + A(x * .15, 0, 0); Kn, F1 = _ik(Hh, F_, l1, l2, pk); a0, b0 = J[f'knie_{s}'] - J[f'huefte_{s}'], J[f'knoe_{s}'] - J[f'knie_{s}']; nn0 = A(1, 0, 0); nk = np.cross(_nrm(F1 - Hh), pk) * -1; nk = nk if nk[0] > 0 else -nk
            setz(f'obein_{s}', _rahmen(Kn - Hh, nk) @ _rahmen(a0, nn0).T, J[f'huefte_{s}'], Hh); setz(f'ubein_{s}', _rahmen(F1 - Kn, nk) @ _rahmen(b0, nn0).T, J[f'knie_{s}'], Kn); sp = p['f' + s]; ne = -.6 * min(1, max(0, sp[2]) * 6) * (1 if sp[1] > -.02 else -.35); setz(f'fuss_{s}', _rx(ne if abs(sp[1]) < .33 else -.25), J[f'knoe_{s}'], F1)
        SK = np.diag([st ** -.5, st ** -.5, st]); M = np.einsum('vb,bij->vij', self.W, B[:, :3, :]); V = np.einsum('vij,vj->vi', M, self.V1) @ SK.T; me = self.koerper.data; me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.update()
        WM = np.eye(4); WM[:3, :3] = wR * gross; WM[:3, 3] = pos; self.koerper.matrix_world = Matrix(WM); ks = c['kopf'].get('skala', 1.22); KM = np.eye(4); KM[:3, :3] = Rh * ks; KM[:3, 3] = SK @ ko; self.kopf.matrix_world = Matrix(WM @ KM); self.anker = {'kopf': WM @ KM}
        for s in 'rl':
            H = np.eye(4); H[:3, :3] = Z['h' + s][1]; H[:3, 3] = SK @ Z['h' + s][0]; self.anker['h' + s] = WM @ H
        H = np.eye(4); H[:3, :3] = R2; H[:3, 3] = SK @ br; self.anker['brust'] = WM @ H
        for s in 'rl':                                                # aufrechte Anker für Tasse, Eimer und Co.
            H = np.eye(4); H[:3, 3] = SK @ Z['h' + s][0]; self.anker[f'h{s}a'] = WM @ H
        # Gesicht
        k_ = c['kopf']
        for i, (o, e, s, V0, th, ir) in enumerate(self.aug):
            o.rotation_euler = (-ez[1] * -1 * -1, 0, ez[0]); lo = max(0., mi['lo'] * (1 - blinzel)); schief = mi['s'] * (.16 if s > 0 else -.10); lo = min(1.25, lo + schief * (lo > .05)); lu = mi['lu'] + blinzel * .25; ro = mi['bw'] * .34 * s
            self.lid_o[i][0].rotation_euler = (-1.42 * lo + .10, -ro * .55, 0); self.lid_u[i][0].rotation_euler = ((1.05 - 1.15 * max(0, lu)), 0, 0)
            b, sb, m0 = self.brau[i]; r = self.ar; bx = m0[0] + s * r * .05; bz = m0[2] + r * (k_.get('braue_h', 1.42) + .34 * mi['bh'] + (.55 * mi['s'] if s > 0 else -.18 * mi['s'])) * 1.05; b.location = (bx, min(float(self.tiefe(bx, bz)), m0[1] - r * .55) - .010, bz); b.rotation_euler = (0, -s * mi['bw'] * .42, 0)
        self._setze_mund(mi, red)


def mische(a, b, u):
    """Zwei Posen oder Mimiken überblenden."""
    r = {}
    for k in b:
        x, y = a.get(k, b[k]), b[k]; r[k] = tuple(p + (q - p) * u for p, q in zip(x, y)) if isinstance(y, tuple) else x + (y - x) * u
    return r
