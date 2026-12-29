"""Wird als eigener Prozess gestartet: rendert Bilder einer Einstellung. Vorhandene Bilder werden übersprungen."""
import argparse
import json
import os
import time
import bpy
from .szene import Szene, einstellungen


def menschen_im_bild(sz, i, B, H):
    """Pixelpositionen der Oberkörper aller unverdeckten Menschen im Bild i."""
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    sz.bild(i); vl = bpy.context.view_layer; vl.update(); dg = bpy.context.evaluated_depsgraph_get(); aus = []
    auge = sz.cam.matrix_world.translation
    for o in sz.sam.objects:
        if not o.name.startswith('Mensch_'):
            continue
        z = o.matrix_world @ Vector((0, 0, o.bound_box[1][2] * .70)); k = world_to_camera_view(sz.s, sz.cam, z)
        if not (.03 < k.x < .97 and .03 < k.y < .97 and k.z > 0):
            continue
        gross = o.dimensions[2] / k.z * sz.cam.data.lens / 36 * H
        if gross < 45:
            continue
        r = (z - auge).normalized(); start = auge.copy(); frei = False
        for _ in range(6):                               # durch klares Glas hindurchsehen
            ok, ort, _n, fi, ob, _m = sz.s.ray_cast(dg, start, r)
            if not ok:
                break
            if ob.name.startswith('Mensch_'):
                frei = ob.name == o.name; break
            me = ob.data; mi = me.polygons[fi].material_index
            if me.materials[mi].name != 'klarglas':
                break
            start = ort + r * .02
        if frei:
            aus.append([round(k.x * B), round((1 - k.y) * H), round(gross)])
    return dict(bild=i, menschen=aus)


def kamera_frei(sz, n, nah=2.5):
    """Fährt die Kamera ohne Rendern ab und meldet Bilder, in denen sie etwas durchstößt oder viel zu nah davor steht."""
    from mathutils import Vector
    vl = bpy.context.view_layer; alt = None; schlecht = []
    for i in sorted({*range(0, n, 3), n - 1}):
        sz.bild(i); vl.update(); dg = bpy.context.evaluated_depsgraph_get(); m = sz.cam.matrix_world; p = m.translation.copy(); treffer = None; innen = 0
        ty = 18 / sz.cam.data.lens; tx = ty * 9 / 16
        for u in (-1, -.5, 0, .5, 1):
            for w in (-1, -.5, 0, .5, 1):
                r = (m.to_3x3() @ Vector((u * tx, w * ty, -1))).normalized(); ok, ort, no, _f, ob, _m = sz.s.ray_cast(dg, p, r)
                innen += ok and no.dot(r) > 0 and ob.name.startswith(('Turm', 'Gelaende', 'Einzelturm', 'Block'))      # Rückseite zuerst gesehen = im Körper
                if ok and (ort - p).length < nah and not ob.name.startswith('Mensch_'):
                    treffer = f'{ob.name} {(ort - p).length:.1f} m vor der Kamera'
        if innen > 12:
            treffer = 'steckt in einem Körper'
        if alt is not None and (p - alt).length > 1e-4:
            ok, _o, _n, _f, ob, _m = sz.s.ray_cast(dg, alt, (p - alt).normalized(), distance=(p - alt).length)
            if ok and not ob.name.startswith('Mensch_'):
                treffer = f'durchstößt {ob.name}'
        alt = p
        if treffer:
            schlecht.append([i, treffer])
    return schlecht


# Mindestabstand je Einstellung (m), wo die Kamera absichtlich nah am Boden oder am Motiv ist
NAH = {'tropfen': .1, 'strasse': .8, 'nahaufnahme': .8, 'park': .6, 'wasser': .5, 'kind': .5}


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--assets', required=True); a.add_argument('--umgebung', default='wolken'); a.add_argument('--zeit', default='morgen'); a.add_argument('--seed', type=int, default=1)
    a.add_argument('--shots', required=True, help='name:variante:dauer:ordner[,...]'); a.add_argument('--breite', type=int, default=1080); a.add_argument('--hoehe', type=int, default=1920)
    a.add_argument('--proben', type=int, default=8); a.add_argument('--bilder', default='alle', help='alle | mitte | 0,30,60 | teil/von'); a.add_argument('--threads', type=int, default=0)
    a.add_argument('--nur-menschen', help='schreibt Bildpositionen aller sichtbaren Menschen für die Qualitätskontrolle')
    a.add_argument('--kamera-pruefen', help='schreibt Kollisionen der Kamera je Einstellung')
    a = a.parse_args()
    t0 = time.time(); sz = Szene(a.assets, a.umgebung, a.zeit, a.seed); einstellungen(sz.s, a.breite, a.hoehe, a.proben, a.threads)
    print(f'SZENE fertig {time.time() - t0:.1f}s', flush=True)
    ergebnis = {}
    for q in a.shots.split(','):
        name, var, dauer, ordner = q.split(':'); dauer = float(dauer); n = round(dauer * 30); os.makedirs(ordner, exist_ok=True)
        sz.shot(name, dauer, int(var))
        if a.kamera_pruefen:
            ergebnis[f'{name}:{var}'] = kamera_frei(sz, n, NAH.get(name, 2.5)); continue
        if a.nur_menschen:
            ergebnis[ordner] = menschen_im_bild(sz, n // 2, a.breite, a.hoehe); continue
        if a.bilder == 'alle':
            L = range(n)
        elif a.bilder == 'mitte':
            L = [n // 2]
        elif '/' in a.bilder:
            i, von = map(int, a.bilder.split('/')); L = range(i, n, von)
        else:
            L = [int(x) for x in a.bilder.split(',')]
        for i in L:
            ziel = f'{ordner}/{i:05d}.jpg'
            if os.path.exists(ziel):
                continue
            t = time.time(); sz.bild(i); sz.s.render.filepath = ziel + '.teil.jpg'
            bpy.ops.render.render(write_still=True); os.replace(ziel + '.teil.jpg', ziel)
            print(f'BILD {name} {i} {time.time() - t:.1f}s', flush=True)
    if a.kamera_pruefen:
        json.dump(ergebnis, open(a.kamera_pruefen, 'w'), ensure_ascii=False)
    if a.nur_menschen:
        json.dump(ergebnis, open(a.nur_menschen, 'w'))


if __name__ == '__main__':
    main()
