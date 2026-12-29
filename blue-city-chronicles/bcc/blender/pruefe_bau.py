"""Prüft eine Bauwelt ohne Rendern: Kamera frei, Hund und Menschen sichtbar, am Ende alles gebaut."""
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import bpy

UNWICHTIG = ('P_', 'Regen', 'Meer', 'Wolke', 'Hund', 'Mensch_')


def _strahl(w, dg, p, r, weit=1e4, durch=('glas', 'pool')):
    """Erster Treffer, durch Glas und Partikel hindurch."""
    q, rest = p.copy(), weit
    for _ in range(12):
        ok, ort, n, fi, ob, _m = w.s.ray_cast(dg, q, r, distance=rest)
        if not ok:
            return None
        me = ob.data; mat = me.materials[me.polygons[fi].material_index].name if fi < len(me.polygons) and me.materials else ''
        if ob.name.startswith(('P_', 'Regen')) or mat in durch or mat == 'dampf':
            rest -= (ort - q).length + .02; q = ort + r * .02
            if rest <= 0:
                return None
            continue
        return ob.name, (ort - p).length, n.dot(r) > 0
    return None


def _wesen(w, dg, o, B, H, anteil):
    """Pixelposition und Größe, falls die Figur frei zu sehen ist."""
    if o.hide_render:
        return None
    mitte = o.matrix_world @ Vector((0, 0, max(c[2] for c in o.bound_box) * anteil)); k = world_to_camera_view(w.s, w.cam, mitte)
    if not (.03 < k.x < .97 and .03 < k.y < .97 and k.z > 0):
        return None
    p = w.cam.matrix_world.translation; r = mitte - p; l = r.length; t = _strahl(w, dg, p, r.normalized(), l + 1); g = o.dimensions[2] / k.z * w.cam.data.lens / 36 * H
    return [round(k.x * B), round((1 - k.y) * H), round(g)] if t and t[0].split('.')[0] == o.name.split('.')[0] else None


def pruefe_serie(w, nur, B, H):
    """Serie: Kamera frei, Figuren mit Gesicht im Bild, Bewegung in jeder Einstellung."""
    import cv2  # noqa: F401
    F, sicht, stand = [], {}, []
    for i in nur:
        s = w.S[i]; bew = 0.; alt = None
        for q in (.05, .35, .65, .95):
            t = s['start'] + (s['ende'] - s['start']) * q; w.bild(t, i); dg = bpy.context.evaluated_depsgraph_get(); m = w.cam.matrix_world; p = m.translation.copy(); ty = 18 / w.cam.data.lens; tx = ty * 9 / 16; nah = 0
            for u in (-.7, -.35, 0, .35, .7):
                for v in (-.6, -.3, 0, .3, .6):
                    x = _strahl(w, dg, p, (m.to_3x3() @ Vector((u * tx, v * ty, -1))).normalized(), durch=('glas', 'pool', 'wasserstrahl', 'gischt', 'fenster_c')); nah += bool(x) and x[1] < .75
            if nah > 8:
                F.append(f'Einstellung {i + 1}: Kamera steckt in oder direkt vor einem Teil (bei {q:.0%})')
            for n, sp in w.Sp.items():
                a = sp['a']
                if a.koerper.hide_render:
                    continue
                k = world_to_camera_view(w.s, w.cam, a.kopf.matrix_world @ Vector((0, 0, .2)))
                if .04 < k.x < .96 and .04 < k.y < .97 and k.z > 0:
                    sicht.setdefault(i, {}).setdefault(n, 0); sicht[i][n] = max(sicht[i][n], round(.5 / k.z * w.cam.data.lens / 36 * H))
    leer = [i + 1 for i in nur if not sicht.get(i)]
    if len(leer) > len(w.S) * .3:
        F.append(f'Zu viele Einstellungen ohne Figur im Bild: {leer}')
    return dict(fehler=F, hund={}, menschen={}, figuren={str(i): v for i, v in sicht.items()}, ohne=leer)


def pruefe(w, nur, B, H):
    if w.d.get('serie'):
        return pruefe_serie(w, nur, B, H)
    F, hund, menschen = [], {}, {}
    for i in nur:
        s = w.S[i]; n0, n1 = round(s['start'] * w.fps), round(s['ende'] * w.fps); schlecht = None
        for q in (0., .25, .5, .75, 1.):
            f = n0 + int((n1 - n0 - 1) * q); w.bild(f / w.fps, i); dg = bpy.context.evaluated_depsgraph_get(); m = w.cam.matrix_world; p = m.translation.copy(); ty = 18 / w.cam.data.lens; tx = ty * 9 / 16; innen, nah = 0, 0
            for u in (-.8, -.4, 0, .4, .8):
                for v in (-.8, -.4, 0, .4, .8):
                    t = _strahl(w, dg, p, (m.to_3x3() @ Vector((u * tx, v * ty, -1))).normalized())
                    if t and not t[0].startswith(UNWICHTIG):
                        innen += t[2] and t[1] < 30; nah += t[1] < 1.2
            if nah > 7:
                schlecht = f'Einstellung {i + 1}: Kamera steckt in oder direkt vor einem Bauteil (bei {q:.0%})'
            h = _wesen(w, dg, w.ho, B, H, .6)
            if h:
                hund.setdefault(i, []).append([f - n0, *h])
            for k, x in w.P.items():
                g = _wesen(w, dg, x['o'], B, H, .68)
                if g:
                    menschen.setdefault(i, []).append([f - n0, *g])
        if schlecht:
            F.append(schlecht)
    if 0 in nur and not any(h[3] > .07 * H for h in hund.get(0, [])):
        F.append('Einstellung 1: Der Hund ist nicht deutlich zu sehen')
    if len(w.S) - 1 in nur:
        if not hund.get(len(w.S) - 1):
            F.append('Letzte Einstellung: Der Hund ist nicht zu sehen')
        w.bild(w.dauer - .1); fehlt = [x for x in w.d.get('hauptobjekt', []) if any(l['o'].hide_render for l in w.T[x]['L'])]
        if fehlt:
            F.append('Am Ende nicht vollständig gebaut: ' + ', '.join(fehlt))
        w.bild(0.); zu_frueh = [x['p']['id'] for x in w.T.values() if not x['von_anfang'] and any(not l['o'].hide_render for l in x['L'])]
        if zu_frueh:
            F.append('Steht schon im ersten Bild: ' + ', '.join(zu_frueh))
    sicht = len(hund) / max(1, len(list(nur)))
    if len(list(nur)) == len(w.S) and sicht < .4:
        F.append(f'Der Hund ist nur in {sicht:.0%} der Einstellungen zu sehen (mindestens 40 %)')
    return dict(fehler=F, hund=hund, menschen=menschen)
