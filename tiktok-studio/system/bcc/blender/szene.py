"""Animation und Kamera: jede Einstellung (Shot) ist eine Funktion, die Kamera, Menschen und Effekte festlegt."""
import math
import os
import random
import bpy
import numpy as np
from mathutils import Vector
from . import figuren, umgebung
from .material import Materialien
from .stadt import P, Bau, Stadt

# Sonnenstand (Azimut, Höhe) je Einstellung, damit Straßen und Gesichter Licht bekommen. None = Standard der Tageszeit
SONNE = {'finale': (17, 7), 'kind': (306, 13), 'strasse': (182, 25), 'nahaufnahme': (180.6, 27), 'park': (181, 32), 'bahn': (128, 24), 'bruecke': (205, 30), 'wasser': (181, 32), 'netze': (120, 24), 'netze_fern': (110, 22),
         'tropfen': (300, 24), 'schwingen': (246, 24), 'bruecke_waechst': (222, 30), 'tiefblick': (230, 42), 'vogel': (187, 40), 'turm_orbit': (235, 26)}
ARTEN = ['mann', 'frau', 'frau2', 'mann', 'frau', 'kind']


def weich(x):
    """Sanfter Start und Stopp, dazwischen fast gleichmäßig: keine ruckartigen Kameras."""
    x = min(1, max(0, x)); return .8 * x + .2 * x * x * (3 - 2 * x)


def misch(a, b, x):
    return tuple(p + (q - p) * x for p, q in zip(a, b))


class Szene:
    def __init__(self, assets, umg='wolken', zeit='morgen', seed=1):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.s = bpy.context.scene
        self.u = umgebung.hole(umg, zeit); self.M = Materialien(self.u); self.st = Stadt(self.M, self.u, seed)
        figuren.backe(f'{assets}/figuren')
        self.sam = bpy.data.collections.new('Shot'); self.s.collection.children.link(self.sam)
        self.fig = figuren.Figuren(f'{assets}/figuren', self.M.mensch)
        c = bpy.data.cameras.new('Kamera'); self.cam = bpy.data.objects.new('Kamera', c); self.s.collection.objects.link(self.cam)
        self.s.camera = self.cam; c.clip_start = .05; c.clip_end = 20000; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36
        self.rng = random.Random(seed * 7 + 1)
        self.beweglich = {o for z in self.st.zuege for o in z[0]} | {f[0] for f in self.st.flieger}

    # ---- Menschen
    def gruppe(self, a, b, breite, n, luecken=(), stehen=0):
        """n Menschen gehen in beide Richtungen auf einem Weg von a nach b. luecken: gesperrte Querbereiche."""
        a, b = np.array(a, float), np.array(b, float); r = (b - a) / np.linalg.norm(b - a); q = np.array([-r[1], r[0], 0]); r_ = self.rng; belegt = []
        L = np.linalg.norm(b - a)
        for _ in range(n * 30):
            if len(belegt) >= n:
                break
            x, y = r_.uniform(-breite / 2, breite / 2), r_.uniform(0, L)
            if any(l0 < x < l1 for l0, l1 in luecken) or any(abs(x - u) < .75 and abs(y - w) < 1.3 for u, w in belegt):
                continue
            belegt.append((x, y)); hin = x < 0
            p = a + r * y + q * x; z = p + r * (900 if hin else -900)
            art = r_.choice(ARTEN)
            if len(belegt) <= stehen:
                self.fig.neu(self.sam, art, p, None, r_.randrange(4), blick=r_.uniform(0, 6.28))
            else:
                self.fig.neu(self.sam, art, p, z, r_.randrange(4), r_.random(), r_.uniform(.9, 1.08))

    def promenade_leute(self, y0, y1, n, frei=(), **k):
        self.gruppe((0, y0, P + .015), (0, y1, P + .015), 24, n, luecken=tuple(frei) + ((-10.2, -5.8), (-5.4, -3.), (4.2, 6.6), (2.9, 4.3)), **k)

    # ---- Einstellungen: liefern kamera(x, t) -> (Position, Ziel, Brennweite mm)
    def shot(self, name, dauer, variante=0):
        for o in list(self.sam.objects):
            bpy.data.objects.remove(o)
        self.cam.data.dof.use_dof = False
        self.fig.laeufer.clear(); self.extra = []; self.d = dauer; self.rng.seed(sum(map(ord, name)) * 31 + variante)
        if not hasattr(self, 'shot_' + name):
            raise ValueError(f'Unbekannte Einstellung "{name}". Möglich: {", ".join(shots())}')
        self.st.sonne(*(SONNE.get(name) or (self.u['azimut'], self.u['hoehe'])) if not self.u.get('fest') and self.u['name'] != 'nacht' else (self.u['azimut'], self.u['hoehe']))
        self.kam = getattr(self, 'shot_' + name)(variante)
        self.verborgen = self.aussortieren()

    def aussortieren(self, fps=30):
        """Blendet alles aus, was im Verlauf der Einstellung weder sichtbar ist noch sichtbar Schatten wirft."""
        n = max(2, int(self.d * fps)); K = []
        for i in np.linspace(0, n - 1, 7).astype(int):
            self.bild(int(i), fps); bpy.context.view_layer.update()
            p = np.array(self.cam.location); f = self.cam.data.lens
            K.append((p, np.array(self.cam.matrix_world.inverted()), 18 / f * 9 / 16, 18 / f))
        so = np.array(self.u['sonne_richtung']); weg = 0
        for o in self.st.sam.objects:
            if o.type != 'MESH' or o.name.startswith(('Wolken', 'Meer', 'Grund', 'Gelaende', 'Decke')) or o in self.beweglich:
                continue
            bb = np.array([o.matrix_world @ Vector(c) for c in o.bound_box]); m = bb.mean(0); r = np.linalg.norm(bb - m, axis=1).max(); da = False
            for p, W, tx, ty in K:
                for q, extra in ((m, 0.), (m - so * min(r + 60, 420), r * .6)):      # Objekt selbst und sein Schattenbereich
                    v = W[:3, :3] @ q + W[:3, 3]; t = -v[2]; R = (r + extra) * 1.25
                    if t > -R and abs(v[0]) < max(t, 0) * tx + R * 1.4 and abs(v[1]) < max(t, 0) * ty + R * 1.4 and R / max(t, 1) > .0016:
                        da = True
                if da:
                    break
            o.hide_render = not da; weg += not da
        return weg

    def bild(self, i, fps=30):
        t = i / fps; x = weich(t / self.d)
        self.st.zeit(t); self.fig.setze(t)
        for f in self.extra:
            f(t, x)
        p, z, f = self.kam(x, t)
        self.cam.location = p; self.cam.data.lens = f
        self.cam.rotation_euler = (Vector(z) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()

    def shot_enthuellung(self, v):
        self.promenade_leute(-430, -300, 26)
        return lambda x, t: (misch((-40, -1090, 58), (10, -830, 215), x), misch((20, -300, 170), (0, 0, 160), x), 27)

    def shot_vogel(self, v):
        self.promenade_leute(-230, -60, 70)
        return lambda x, t: (misch((62, -330, 505), (10, -250, 420), x), misch((-8, -120, 120), (0, -60, 120), x), 30)

    def shot_wolkenflug(self, v):
        return lambda x, t: (misch((-420, -960, 72), (-330, -800, 88), x), misch((-60, -120, 95), (-20, -60, 125), x), 34)

    def shot_luftkreis(self, v):
        def k(x, t):
            a = math.radians(-52 + 24 * x + 90 * v); r = 1050 - 130 * x
            return (r * math.cos(a), r * math.sin(a), 430 + 40 * x), (0, 0, 120), 32
        return k

    def shot_turm_orbit(self, v):
        self.promenade_leute(130, 280, 40)
        def k(x, t):
            a = math.radians(-128 + 34 * x)
            return (64 + 178 * math.cos(a), 200 + 178 * math.sin(a), 205 + 60 * x), (58, 200, 196 + 28 * x), 26
        return k

    def shot_schwingen(self, v):
        """Einzelner Turm schwankt im Wind (zur Verdeutlichung stark überhöht)."""
        me, _, h, w = self.st.typen[6 if v == 0 else 0]
        o = bpy.data.objects.new('Einzelturm', me); self.sam.objects.link(o); o.location = (620, -620, 0)
        self.extra.append(lambda t, x: setattr(o, 'rotation_euler', (math.radians(1.1) * math.sin(t * 1.9 + .6), math.radians(3.1) * math.sin(t * 1.9), 0)))
        b = Bau()
        r = random.Random(4)
        for _ in range(46):                             # Windfäden
            y, z, x0, L = r.uniform(-150, 150), r.uniform(40, 430), r.uniform(-420, 260), r.uniform(26, 90)
            b.rohr((x0, y, z), (x0 + L, y, z + 2), .16, 'weiss', 5, .02)
        wi = bpy.data.objects.new('Wind', b.netz('Wind', self.M)); self.sam.objects.link(wi)
        self.extra.append(lambda t, x: setattr(wi, 'location', (560 + 62 * t, -620, 0)))
        return lambda x, t: (misch((520, -1130, 120), (610, -1090, 165), x), misch((620, -620, 205), (620, -620, 225), x), 30)

    def shot_bruecke_waechst(self, v):
        """Brückensegmente schieben sich von beiden Türmen zur Mitte und schließen die Lücke."""
        y, z = -90, 236
        seg = self.st.strecke((-64, y), (64, y), z)
        for o in seg:
            self.st.sam.objects.unlink(o); self.sam.objects.link(o)
        n = len(seg); ziel = [tuple(o.location) for o in seg]

        def f(t, x):
            for k, o in enumerate(seg):
                links = k < n / 2; rang = k if links else n - 1 - k
                q = min(1, max(0, (t - .12 - rang * .16) / .75)); q = 1 - (1 - q) ** 3
                o.location = (ziel[k][0] + (-1 if links else 1) * (1 - q) * 42, ziel[k][1], ziel[k][2]); o.hide_render = q <= 0
        self.extra.append(f)
        return lambda x, t: (misch((-20, -262, 262), (10, -232, 276), x), (0, -90, 232), 26)

    def shot_bruecke(self, v):
        self.gruppe((-50, 90, 232.02), (50, 90, 232.02), 8.6, 44)
        return lambda x, t: (misch((-35, 72, 239.5), (-14, 75, 240.5), x), misch((10, 91, 232), (42, 92, 231), x), 24)

    def shot_strasse(self, v):
        self.promenade_leute(-230, -100, 74, frei=((-2.95, 1.),))
        for k, (dx, art, pal) in enumerate(((-2.45, 'frau', 1), (-1.3, 'mann', 0), (-.25, 'kind', 2))):
            self.fig.neu(self.sam, art, (dx, -204.5 + .3 * k, P + .015), (dx, 600, P + .015), pal, .2 * k, 1.45 if art == 'kind' else 1.)
        return lambda x, t: ((-2.6 + 1.2 * x, -209.5 + 1.75 * t, P + 1.75 + .5 * x), (.2, -185 + 1.6 * t, P + 2.6 + 1.1 * x), 25)

    def shot_nahaufnahme(self, v):
        self.promenade_leute(120, 215, 60, frei=((-2.9, 2.9),))
        for dx, dy, art, pal in ((-.95, 0, 'mann', 0), (.05, .5, 'frau', 1), (.95, -.1, 'frau2', 2), (-2.0, 1.9, 'frau', 3), (1.95, 1.6, 'mann', 3)):
            self.fig.neu(self.sam, art, (dx, 150 + dy, P + .015), (dx, -600, P + .015), pal, dy * .37 + .1, 1.)
        g = figuren.schrittweite('mann') / figuren.ZYKLUS_S
        return lambda x, t: ((1.3 - .7 * x, 144.6 - g * t, P + 1.42), (0, 150 - g * t, P + 1.20), 30)

    def shot_park(self, v):
        for k in range(60):
            a = self.rng.uniform(0, 6.28); r = self.rng.uniform(15.5, 26)
            self.fig.neu(self.sam, self.rng.choice(ARTEN), (r * math.cos(a), r * math.sin(a), P + .015),
                         None if k % 2 else (r * math.cos(a) - 400 * math.sin(a), r * math.sin(a) + 400 * math.cos(a), P + .015), self.rng.randrange(4), self.rng.random(), blick=self.rng.uniform(0, 6.28))
        return lambda x, t: (misch((-1.6, -34, P + 1.7), (.4, -30.5, P + 2.5), x), misch((-1.2, 0, P + 3.6), (1., 0, P + 3.8), x), 24)

    def shot_bahn(self, v):
        """Die Kamera fliegt neben der Schwebebahn her. Fahrgäste sind Teil des Zuges."""
        z0 = self.st.zuege[0]; ps = []
        for w in range(3):
            for k in range(7):
                o = self.fig.neu(self.sam, self.rng.choice(ARTEN[:5]), (0, 0, 0), None, self.rng.randrange(4))
                ps.append((o, w, self.rng.uniform(-.75, .75), 2.4 + k * 1.95, self.rng.choice((0, 1.57, -1.57, 3.14))))
        self.fig.laeufer.clear()

        def f(t, x):
            for o, w, dx, dy, r in ps:
                l = z0[0][w].location; o.location = (l[0] + dx, l[1] + dy, l[2] - 1.0); o.rotation_euler[2] = r
        self.extra.append(f)
        self.promenade_leute(-190, 10, 46)
        return lambda x, t: ((35.5 - 4 * x, -150 + 16 * t + 71 - 5 * x, P + 11.6 + 1.6 * x), (15, -150 + 16 * t + 30, P + 7.6), 27)

    def shot_tiefblick(self, v):
        """Blick an einer Brücke vorbei senkrecht in die Tiefe."""
        self.gruppe((-50, -200, 216.02), (50, -200, 216.02), 8.6, 34); self.promenade_leute(-260, -140, 60)
        return lambda x, t: (misch((-25, -226, 262), (-12, -222, 285), x), misch((-3, -196, 150), (0, -192, 150), x), 24)

    def shot_netze_fern(self, v):
        return lambda x, t: (misch((172, 236, 44), (150, 256, 74), x), misch((64, 256, 52), (64, 256, 60), x), 24)

    def shot_netze(self, v):
        self.promenade_leute(180, 330, 50)
        return lambda x, t: (misch((88, 226, 34), (82, 240, 64), x), misch((62, 270, 50), (62, 282, 66), x), 24)

    def shot_tropfen(self, v):
        """Makroaufnahme: Tropfen wachsen an den Fäden und rutschen nach unten."""
        b = Bau(); m = .034; n = 15
        ox, oy, oz = 640., -900., 150.
        for i in range(-n, n + 1):
            b.rohr((0, i * m, -n * m * 1.6), (0, i * m, n * m * 1.6), .0013, 'gold', 6)
        for i in range(int(-n * 1.6), int(n * 1.6) + 1):
            b.rohr((.002, -n * m, i * m), (.002, n * m, i * m), .0013, 'gold', 6)
        o = bpy.data.objects.new('Makro', b.netz('Makro', self.M)); o.location = (ox, oy, oz); self.sam.objects.link(o)
        kb = Bau(); kb.kugel((0, 0, 0), 1., 'tropfen', 20, (1, 1, 1.18)); km = kb.netz('Tropfen', self.M, glatt=('tropfen',)); r = self.rng; tr = []
        for _ in range(130):
            i, j = r.randint(-6, 6), r.randint(-10, 10); q = bpy.data.objects.new('Tr', km); self.sam.objects.link(q)
            tr.append((q, i * m, j * m, r.uniform(.0045, .0125), r.uniform(0, 1.6), r.random() < .3))

        def f(t, x):
            for q, y, z, g, t0, rutscht in tr:
                s = g * (.55 + .45 * min(1, max(0, (t + .8 - t0) / 1.2))); fall = max(0, t - t0) if rutscht else 0
                q.location = (ox + .004, oy + y, oz + z - s * .5 - .16 * fall ** 2); q.scale = (s, s, s * (1 + min(.35, fall * .3)))
        self.extra.append(f); c = self.cam.data; c.dof.use_dof = True; c.dof.aperture_fstop = 5.6; c.dof.focus_distance = .47
        return lambda x, t: ((ox + .50 - .07 * x, oy - .13 + .07 * x, oz + .06 - .05 * x), (ox, oy + .015, oz - .01), 42)

    def shot_wasser(self, v):
        for k in range(22):
            a = -1.1 + k * .16 + self.rng.uniform(-.1, .1); r = 14.9 + self.rng.uniform(0, 1.3)
            self.fig.neu(self.sam, self.rng.choice(['kind', 'frau', 'mann', 'frau2', 'kind']), (r * math.cos(a), r * math.sin(a), P + .015), None, k % 4, blick=a - math.pi / 2)
        self.gruppe((-20, 22, P + .015), (22, 20, P + .015), 6, 10)
        return lambda x, t: (misch((-10.2, -9.6, P + 1.5), (-7.6, -11.2, P + 2.5), x), misch((2.5, 4, P + 1.9), (3.5, 3, P + 1.9), x), 23)

    def shot_kind(self, v):
        """Kind mit Erwachsenem am Geländer, Blick über das Wolkenmeer."""
        b = Bau(); b.kiste((0, 0, -.4), (14, 9, .8), 'beton'); b.tafel((-7, -4.5, .012), (14, 0, 0), (0, 9, 0), 'pflaster')
        from .stadt import gelaender
        gb = Bau(); gelaender(gb, 0, -7, 7, 0)
        ort = Vector((-330, -905, 178))
        for me, rz, off in ((b.netz('Balkon', self.M), 0, (0, 0, 0)), (gb.netz('Rand', self.M), math.pi / 2, (0, 4.3, 0))):
            o = bpy.data.objects.new('Balkon', me); o.location = ort + Vector(off); o.rotation_euler[2] = rz; self.sam.objects.link(o)
        for dx, dy, art, pal in ((-.10, 3.72, 'kind', 1), (.52, 3.62, 'frau', 0)):
            self.fig.neu(self.sam, art, ort + Vector((dx, dy, .015)), None, pal, blick=math.pi)
        return lambda x, t: (tuple(ort + Vector((-.75 + .45 * x, -.9 + 1.25 * x, 1.45 - .12 * x))), tuple(ort + Vector((.16, 3.9, 1.18 + .10 * x))), 27)

    def shot_finale(self, v):
        self.promenade_leute(-430, -250, 60)
        def k(x, t):
            return misch((-95, -800, 232), (-300, -1190, 318), x), misch((0, 0, 176), (0, 0, 150), x), 28
        return k


def shots():
    return [n[5:] for n in dir(Szene) if n.startswith('shot_')]


def einstellungen(s, breite, hoehe, proben, threads=0):
    """Cycles auf der CPU, mit Rauschunterdrückung. Findet Blender eine Grafikkarte, wird sie benutzt."""
    r = s.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = breite, hoehe; r.resolution_percentage = 100
    c = s.cycles; c.samples = proben; c.use_adaptive_sampling = True; c.adaptive_threshold = .06; c.adaptive_min_samples = max(3, proben // 3)
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 10
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3.
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
    c.seed = 7; c.use_animated_seed = False; c.use_light_tree = False
    c.use_fast_gi = True; c.fast_gi_method = 'REPLACE'; c.ao_bounces = 1; c.ao_bounces_render = 1
    s.world.light_settings.ao_factor = .75; s.world.light_settings.distance = 60
    r.use_persistent_data = True; r.film_transparent = False
    if threads:
        r.threads_mode = 'FIXED'; r.threads = threads
    gpu = os.environ.get('BCC_GPU')
    if gpu:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = gpu; pr.get_devices()
        for d in pr.devices:
            d.use = d.type != 'CPU'
        c.device = 'GPU'
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .35
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 96
