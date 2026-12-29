"""Musik und Geräusche werden vollständig selbst synthetisiert: keine Lizenzen, kein Urheberrechtsrisiko."""
import subprocess
import wave
import numpy as np
from .config import C

SR = 44100


def _tief(x, fc):
    """Weicher Tiefpass über FFT."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))


def _band(x, a, b):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6
    return np.fft.irfft(X / (1 + (f / b) ** 4) / (1 + (a / f) ** 4), len(x))


def _hall(x, laenge=3.2, seed=0):
    r = np.random.default_rng(seed); n = int(laenge * SR); t = np.arange(n) / SR
    h = _tief(r.normal(size=n), 4200) * np.exp(-t * 6.9 / laenge); h /= np.sqrt((h ** 2).sum())
    m = 2 ** int(np.ceil(np.log2(len(x) + n)))
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[:len(x)]


def _ton(f):
    return 440 * 2 ** ((f - 69) / 12)


def musik(dauer, wende, finale, seed=1):
    """Ruhige filmische Fläche, die bis zur Überraschung wächst und im Finale aufgelöst wird."""
    n = int(dauer * SR); t = np.arange(n) / SR; L, R = np.zeros(n), np.zeros(n); rng = np.random.default_rng(seed)
    transp = [0, -2, 3, 1, -3][seed % 5]
    folge = [(50, 57, 62, 65, 69), (46, 53, 62, 65, 70), (41, 53, 60, 65, 69), (48, 55, 60, 64, 67)]
    takt = 5.0; energie = np.interp(t, [0, 3, wende * .6, wende, wende + 1, finale, dauer - 1.5, dauer], [.65, .55, .8, 1., .6, .95, .75, 0])
    for k in range(int(np.ceil(dauer / takt))):
        a, b = int(k * takt * SR), min(n, int(((k + 1) * takt + 2.2) * SR)); u = np.arange(b - a) / SR
        h = np.clip(u / 1.6, 0, 1) * np.clip((takt + 2.2 - u) / 2.2, 0, 1); h = h * h * (3 - 2 * h)
        for i, m in enumerate(folge[k % 4]):
            for seite, spur in ((-1, L), (1, R)):
                f = _ton(m + transp) * (1 + seite * .0016 * (i + 1) * .5); p = rng.uniform(0, 6.28)
                w = sum(np.sin(2 * np.pi * f * o * u + p * o) / o ** 1.9 for o in (1, 2, 3, 4))
                spur[a:b] += w * h * (.30 if i == 0 else .13) * (1 + .12 * np.sin(2 * np.pi * .21 * u + i))
        for j in range(10):                              # sanfte Glockentöne
            s = a + int((j * .5 + .02) * SR)
            if s >= n or t[min(s, n - 1)] < 4 or (j + k) % 3 == 1:
                continue
            m = folge[k % 4][1 + (j * 2 + k) % 4] + 12 + transp; e = min(n, s + int(1.8 * SR)); v = np.arange(e - s) / SR
            g = np.sin(2 * np.pi * _ton(m) * v) * np.exp(-v * 3.4) * .10 + np.sin(2 * np.pi * _ton(m) * 3.01 * v) * np.exp(-v * 7) * .02
            q = .5 + .38 * np.sin(j * 1.7 + k); L[s:e] += g * (1 - q); R[s:e] += g * q
    for s0 in np.arange(4.1, dauer - 4, 2.5):            # tiefer Puls
        s = int(s0 * SR); v = np.arange(min(n - s, int(1.1 * SR))) / SR
        g = np.sin(2 * np.pi * (46 * v + 5 * (1 - np.exp(-v * 22)))) * np.exp(-v * 4.2) * .42; L[s:s + len(v)] += g; R[s:s + len(v)] += g
    aus = []
    for i, x in enumerate((L, R)):
        x = _tief(x, 5200); aus.append((x * .7 + _hall(x, seed=i) * .55) * energie)
    return np.stack(aus, 1)


def _rauschen(n, r):
    return r.normal(size=n)


GERAEUSCH = {'enthuellung': 'wind', 'wolkenflug': 'wind', 'vogel': 'stadt', 'luftkreis': 'wind', 'turm_orbit': 'wind', 'schwingen': 'sturm', 'bruecke_waechst': 'bau', 'bruecke': 'menschen', 'strasse': 'menschen',
             'nahaufnahme': 'schritte', 'park': 'wasser', 'bahn': 'bahn', 'tiefblick': 'wind', 'netze_fern': 'wind', 'netze': 'nebel', 'tropfen': 'tropfen', 'wasser': 'wasser', 'kind': 'abend', 'finale': 'wind'}


def geraeusch(art, d, seed):
    r = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR; x = np.zeros((n, 2))
    for c in (0, 1):
        if art in ('wind', 'sturm', 'abend', 'nebel'):
            a, b = dict(wind=(120, 700), sturm=(90, 1100), abend=(120, 450), nebel=(300, 1800))[art]
            boe = .6 + .4 * np.sin(2 * np.pi * (.31 if art != 'sturm' else .30) * t + c * .7 + r.uniform(0, 6)); x[:, c] = _band(_rauschen(n, r), a, b) * boe * dict(wind=1.1, sturm=2.2, abend=.55, nebel=.7)[art]
        elif art in ('stadt', 'menschen', 'schritte'):
            x[:, c] = _band(_rauschen(n, r), 180, 900) * .45
            if art != 'stadt':
                x[:, c] += _band(_rauschen(n, r), 350, 1500) * (.35 + .3 * np.sin(2 * np.pi * 2.3 * t + r.uniform(0, 6)) * np.sin(2 * np.pi * .7 * t))
        elif art == 'bahn':
            h = np.sin(np.pi * t / d) ** .7; x[:, c] = (_band(_rauschen(n, r), 140, 1600) * 1.0 + .10 * np.sin(2 * np.pi * (176 * t + 6 * np.sin(np.pi * t / d))) + .06 * np.sin(2 * np.pi * 352 * t)) * h
        elif art in ('wasser', 'tropfen'):
            x[:, c] = _band(_rauschen(n, r), 700, 5200) * (1.0 if art == 'wasser' else .12)
        elif art == 'bau':
            x[:, c] = _band(_rauschen(n, r), 120, 500) * .5
    def dazu(s, g, pan=.5):
        a = int(s * SR); e = min(n, a + len(g))
        if a < n:
            x[a:e, 0] += g[:e - a] * (1 - pan) * 2; x[a:e, 1] += g[:e - a] * pan * 2
    if art in ('schritte', 'menschen'):
        for k, s in enumerate(np.arange(.1, d, .275 if art == 'schritte' else .21)):
            v = np.arange(int(.09 * SR)) / SR; dazu(s + r.uniform(-.02, .02), _band(_rauschen(len(v), r), 250, 2600) * np.exp(-v * 60) * (1.3 if art == 'schritte' else .6), .35 + .3 * (k % 2))
    if art == 'bau':
        for k in range(10):
            v = np.arange(int(.5 * SR)) / SR; f = 150 + 22 * k
            dazu(.62 + k * .16, (np.sin(2 * np.pi * f * v) * np.exp(-v * 16) * .5 + np.sin(2 * np.pi * f * 2.76 * v) * np.exp(-v * 24) * .22 + _band(_rauschen(len(v), r), 200, 2400) * np.exp(-v * 45) * .8) * .55, .3 if k % 2 else .7)
    if art == 'tropfen':
        for s in (.12, .55, .8, 1.25, 1.62):
            v = np.arange(int(.35 * SR)) / SR; f = r.uniform(900, 1500); dazu(s, np.sin(2 * np.pi * (f * v + 900 * v ** 2)) * np.exp(-v * 24) * .55, r.uniform(.25, .75))
    return x


def _wav(p, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(p), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())


def _lies(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(float)


def _pegel(x, db):
    """Setzt den Pegel (RMS der lauten Hälfte) auf db."""
    b = x[:len(x) // 2048 * 2048].reshape(-1, 2048, *x.shape[1:]); e = np.sqrt((b ** 2).mean(axis=tuple(range(1, b.ndim)))); e = np.sort(e)[len(e) // 2:]
    return x * 10 ** (db / 20) / (e.mean() + 1e-9)


# ---------------------------------------------------------------- Bau-Format: treibende Musik und Geräusche je Ereignis
def musik_bau(dauer, S, rollen, seed=1):
    """Flotte, verspielte Musik (Marimba, Bass, Schlagwerk). Bei Problemen fällt der Beat weg, bei Lösungen setzt er wieder ein."""
    n = int(dauer * SR); L, R = np.zeros(n + SR * 3), np.zeros(n + SR * 3); rng = np.random.default_rng(seed); bpm = 124; b = 60 / bpm; tr = [0, 2, -2, 3, -3][seed % 5]
    def dazu(t, g, pan=.5):
        a = int(t * SR)
        if 0 <= a < n:
            L[a:a + len(g)] += g * (1 - pan) * 2; R[a:a + len(g)] += g * pan * 2
    def v(d):
        return np.arange(int(d * SR)) / SR
    def marimba(m, k=1.):
        u = v(.5); f = _ton(m); return (np.sin(2 * np.pi * f * u) * np.exp(-u * 9) + .35 * np.sin(2 * np.pi * f * 3.93 * u) * np.exp(-u * 26) + .10 * np.sin(2 * np.pi * f * 9.2 * u) * np.exp(-u * 60)) * .20 * k
    def bass(m, d):
        u = v(d); f = _ton(m); return np.tanh(2.2 * (np.sin(2 * np.pi * f * u) + .3 * np.sin(4 * np.pi * f * u))) * np.exp(-u * 3.5) * np.clip(u / .004, 0, 1) * .22
    u = v(.22); kick = np.sin(2 * np.pi * (48 * u + 7 * (1 - np.exp(-u * 40)))) * np.exp(-u * 17) * .62; u = v(.05); hat = _band(rng.normal(size=len(u)), 6500, 15000) * np.exp(-u * 85) * .32; u = v(.16); clap = _band(rng.normal(size=len(u)), 900, 5200) * np.exp(-u * 26) * .42
    dur, moll = [(60, 64, 67, 71), (57, 60, 64, 67), (65, 69, 72, 76), (55, 59, 62, 65)], [(57, 60, 64, 67), (53, 57, 60, 65), (50, 57, 62, 65), (52, 56, 59, 64)]; muster = [0, 2, 1, 3, 2, 1, 3, 2]
    for q in range(int(dauer / (b / 2))):
        t = q * b / 2; i = next((k for k, s in enumerate(S) if t < s['ende']), len(S) - 1); ro = rollen[i]; pr = ro == 'Problem'; fin = ro == 'Finale'; A = (moll if pr else dur)[(q // 8) % 4]; e = q % 8
        dazu(t, marimba(A[muster[e]] + 12 * (e in (3, 6)) + tr, .8 if pr else 1.), .32 + .36 * (e % 2))
        if fin:
            dazu(t, marimba(A[(muster[e] + 1) % 4] + 12 + tr, .6), .7)
        if e in ((0, 3, 6) if not pr else (0,)):
            dazu(t, bass(A[0] - 24 + tr, b * (.7 if not pr else 1.8)))
        if ro != 'Wunsch' or t > 2.4:
            if not pr:
                (e % 2 == 0) and dazu(t, kick if e % 4 == 0 else kick * .0); (e % 4 == 2) and dazu(t, clap, .5); dazu(t, hat * (1. if e % 2 else .5), .62)
            elif e % 4 == 0:
                dazu(t, kick * .8)
    aus = np.stack([_tief(x[:n], 9000) + .16 * _hall(x[:n], 1.3, k) for k, x in enumerate((L, R))], 1); return aus * np.clip((dauer - np.arange(n) / SR) / 1.3, 0, 1)[:, None]


def ereignisse(pr):
    """Zeitpunkte aller Aktionen (gleiche Regel wie in der Bauwelt)."""
    z = pr.json('audio/zeitplan.json'); N = lambda w: ''.join(c for c in w.lower() if c.isalnum()); L = []
    for i, e in enumerate(pr.shots()):
        for a in e.get('aktionen', []):
            t = z['shots'][i]['start']
            if a.get('wort'):
                w = [x for x in z['woerter'] if x['shot'] == i and N(x['text']).startswith(N(a['wort']))]; t = w[min(a.get('nr', 1), len(w)) - 1]['start'] if w else t
            L.append((t + a.get('versatz', 0.), a))
    return sorted(L, key=lambda x: x[0])


def geraeusche_bau(pr, dauer):
    n = int(dauer * SR); x = np.zeros((n + SR * 4, 2)); r = np.random.default_rng(3); tl = np.arange(n) / SR; T = {t['id']: t for t in pr.d['teile']}; umg = pr.d['umgebung']
    def dazu(t, g, pan=.5, k=1.):
        a = int(max(0, t) * SR)
        if a < n:
            x[a:a + len(g), 0] += g * (1 - pan) * 2 * k; x[a:a + len(g), 1] += g * pan * 2 * k
    v = lambda d: np.arange(round(d * SR)) / SR; ra = lambda d, a, b: _band(r.normal(size=round(d * SR)), a, b)
    def holz(k):
        u = v(.16); f = r.uniform(260, 420) * (1 + .04 * k); return (np.sin(2 * np.pi * f * u) * np.exp(-u * 42) * .7 + ra(.16, 500, 3500) * np.exp(-u * 75) * .9) * .5
    def metall(k):
        u = v(.5); f = r.uniform(210, 300) * (1 + .03 * k); return (np.sin(2 * np.pi * f * u) * np.exp(-u * 13) + .5 * np.sin(2 * np.pi * f * 2.76 * u) * np.exp(-u * 19) + .3 * np.sin(2 * np.pi * f * 5.4 * u) * np.exp(-u * 30)) * .28 + ra(.5, 300, 5000) * np.exp(-u * 60) * .35
    def glas(k):
        u = v(.35); f = 1500 * 2 ** ((k % 12) / 12); return (np.sin(2 * np.pi * f * u) * np.exp(-u * 17) + .4 * np.sin(2 * np.pi * f * 2.4 * u) * np.exp(-u * 30)) * .16
    def wumm(k=1.):
        u = v(.6); return (np.sin(2 * np.pi * (42 * u + 6 * (1 - np.exp(-u * 26)))) * np.exp(-u * 8) * .9 + ra(.6, 80, 900) * np.exp(-u * 15) * .6) * k
    def zisch(d, a=300, b=5000, auf=True):
        u = v(d); h = np.sin(np.pi * (u / d) ** (1.6 if auf else .6)); return ra(d, a, b) * h * .45
    bett = np.stack([_band(r.normal(size=n), *((90, 420) if umg == 'unterwasser' else (160, 1500))) * (.55 + .45 * np.sin(2 * np.pi * .19 * tl + c)) for c in (0, 1.3)], 1) * (.30 if umg in ('meer', 'polarmeer', 'unterwasser') else .20 if umg == 'hafen' else .16); x[:n] += bett
    st = np.zeros(n); wert = 0.
    if umg in ('dschungel', 'wald', 'wiese', 'garten', 'siedlung'):                # leise Vögel
        for t in np.arange(.6, dauer, 1.7):
            f = r.uniform(1900, 3600)
            for j in range(int(r.integers(2, 5))):
                u = v(.09); dazu(t + r.uniform(0, .8) + j * .13, np.sin(2 * np.pi * (f * u + r.uniform(1500, 4500) * u * u)) * np.exp(-u * 34) * .05, r.uniform(.15, .85))
    for t, a in ereignisse(pr):
        k = a['aktion']; d = a.get('dauer', 1.2); pan = .5
        if k == 'bauen':
            for i, q in enumerate(a['ids'][:3]):
                f = T[q]['form']; art = holz if f in ('bahnbeine', 'bahnhof', 'wasserrad', 'kiste', 'deck', 'runddeck', 'treppe', 'wendeltreppe', 'haus', 'fasssauna', 'hundehuette', 'liegestuhl') else glas if f in ('kuppel', 'glaswand', 'laterne', 'lichterkette', 'wasser_rund', 'wasser_eckig') else metall
                m = {'kuppel': 16, 'runddeck': 7, 'haus': 6, 'wendeltreppe': 6, 'fachwerk': 9, 'schiene': 9, 'bahnbeine': 7, 'kette': 12, 'lichter': 8}.get(f, 1) * (T[q].get('kreis') or T[q].get('reihe') or {'n': 1})['n'] if d > .1 else 0; m = min(14, m)
                for j in range(m):
                    dazu(t + (d - .1) * (j + 1) / m, art(j), .3 + .4 * (j % 2), .8 if m > 1 else 1.1)
            if any(T[q]['form'] == 'huehner' for q in a['ids']):           # gackern
                for j in range(9):
                    w = v(.11); f = r.uniform(520, 760) * (1.5 if j % 4 == 3 else 1); g = np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-w * 40))) / SR); dazu(t + j * .13 + r.uniform(0, .05), (np.tanh(3 * g) * .5 + ra(.11, 900, 3500) * .25) * np.sin(np.pi * w / .11) * .13, r.uniform(.25, .75))
            if a.get('art', 'fallen') == 'fallen' and d > .1:
                dazu(t, zisch(d * .62, 400, 3500), .5, .7); dazu(t + d * .6, wumm(), .5, 1.)
            elif a.get('art') == 'poppen' and d < .8:
                u = v(.12); dazu(t + .05, np.sin(2 * np.pi * (420 * u + 1900 * u * u)) * np.exp(-u * 22) * .4)
        elif k == 'form':
            if a['form'] == 'loch' and a.get('wert', 1) > 0:
                u = v(d); dazu(t, (ra(d, 200, 2600) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 27 * u))) + .25 * np.sin(2 * np.pi * 88 * u)) * np.clip(u / .08, 0, 1) * np.clip((d - u) / .15, 0, 1) * .8)
            else:
                dazu(t, zisch(d, 1800, 9000, False), .5, .9)
        elif k in ('spritzer', 'strahl'):
            m = a.get('material', 'gischt'); d = 1.1 if k == 'spritzer' else a.get('dauer', 1.5); u = v(d); dazu(t, (ra(d, 350, 6500) * (np.exp(-u * 3.6) if k == 'spritzer' else np.clip(u / .1, 0, 1) * np.clip((d - u) / .4, 0, 1))) * (.75 if m == 'gischt' else .35), r.uniform(.35, .65), min(1.2, a.get('staerke', 8) / 9) * a.get('laut', 1. if k == 'spritzer' or d <= 2 else (.9 / d) ** 1.0))      # Dauergeräusche bleiben im Hintergrund
        elif k == 'welle':
            dazu(t - 1.3, zisch(1.5, 60, 900), .4, 2.4); dazu(t - .05, wumm(1.6)); u = v(2.); dazu(t, ra(2., 150, 5000) * np.exp(-u * 1.9) * 1.1)
        elif k == 'blitz':
            u = v(1.8); dazu(t + .12, ra(1.8, 40, 700) * np.exp(-u * 2.4) * (1 + .5 * np.sin(2 * np.pi * 9 * u)) * 1.3)
        elif k == 'sturm':
            z = a.get('staerke', 1.); s0 = int(t * SR); s1 = min(n, s0 + int(d * SR))
            if s0 < n:
                st[s0:s1] = np.linspace(wert, z, max(0, s1 - s0)); st[s1:] = z; wert = z
        elif k == 'wackeln' and any('wecker' in q for q in a['ids']):      # Wecker klingelt
            u = v(min(1.5, d)); s = (np.sin(2 * np.pi * 2090 * u) + .6 * np.sin(2 * np.pi * 2637 * u) + .3 * np.sin(2 * np.pi * 5300 * u)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 19 * u))); dazu(t, s * np.clip((len(u) / SR - u) / .2, 0, 1) * .085)
        elif k in ('bewegen', 'wackeln') and d > .3 and any(q in pr.d.get('gruppen', {}) for q in a['ids']) and (k == 'wackeln' or 'dreh' in a):
            u = v(min(1.4, d + .3)); f = 70 + 26 * np.sin(2 * np.pi * 1.7 * u); dazu(t, np.tanh(4 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-u * 1.6) * np.clip(u / .05, 0, 1) * .16 + zisch(len(u) / SR, 90, 800) * .9)
        elif k == 'fluss':
            for j in range(5):
                u = v(.14); dazu(t + .1 + j * .13, np.sin(2 * np.pi * (300 + 90 * j) * u) * np.exp(-u * 24) * .13)
        elif k == 'fahrt' and d > .3 and abs(a.get('bis', 1) - a.get('von', 0)) > .004:
            u = v(d); h = np.clip(u / .12, 0, 1) * np.clip((d - u) / .15, 0, 1); tempo = min(1., abs(a.get('bis', 1) - a.get('von', 0)) / d * 9); dazu(t, (ra(d, 140, 900) * .30 + ra(d, 900, 5000) * .10 * tempo) * h * (.35 + .5 * tempo) * a.get('laut', .5))
            for s in np.arange(.05, d - .05, .16 - .08 * tempo):      # Räder klackern über die Schwellen
                w = v(.05); dazu(t + s, (np.sin(2 * np.pi * 330 * w) * .5 + ra(.05, 500, 3000)) * np.exp(-w * 90) * .16 * a.get('laut', .5))
        elif k == 'ton':                                               # gezielte Geräusche der Serie, Motoren bewusst leise
            b_ = a['art']; u = v(d); h = np.clip(u / .08, 0, 1) * np.clip((d - u) / .2, 0, 1)
            if b_ in ('maeher', 'bagger', 'sauger'):
                f = {'maeher': 92, 'bagger': 46, 'sauger': 210}[b_]; w = f * (1 + .05 * np.sin(2 * np.pi * 1.3 * u)); s = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(w) / SR)) * .5 + ra(len(u) / SR, 200, 3800 if b_ == 'sauger' else 1600)[:len(u)] * .8; dazu(t, s * h * {'maeher': .16, 'bagger': .22, 'sauger': .15}[b_])
            elif b_ == 'bellen':                                       # zwei bis drei kurze, leise Beller
                for q in np.arange(0, d - .1, .30):
                    w = v(.17); f = 330 + 330 * np.exp(-w * 16); g = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * .6 + ra(.17, 400, 2600)[:len(w)] * .7; dazu(t + q, g * np.clip(w / .012, 0, 1) * np.exp(-w * 17) * .55)
            elif b_ == 'schnarchen':
                f = 62 + 14 * np.sin(2 * np.pi * .9 * u); dazu(t, (np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * .35 + ra(len(u) / SR, 120, 900)[:len(u)] * .5) * np.clip(np.sin(2 * np.pi * .95 * u), 0, 1) ** .7 * h * .5)
            elif b_ == 'klingel':                                      # Tischklingel
                w = v(1.1); [dazu(t + q, (np.sin(2 * np.pi * 2350 * w) + .5 * np.sin(2 * np.pi * 4720 * w) + .25 * np.sin(2 * np.pi * 7100 * w)) * np.exp(-w * 5) * .15) for q in ((0,) if d < .6 else (0, .2, .4))]
            elif b_ == 'schritte':
                [dazu(t + q, ra(.09, 120, 1400) * np.exp(-v(.09) * 48) * .5, .4 + .2 * (i % 2)) for i, q in enumerate(np.arange(.05, d, .32))]
            elif b_ == 'schaufel':
                [dazu(t + q, ra(.24, 500, 5200) * np.exp(-v(.24) * 13) * .55) for q in np.arange(.15, d, .62)]
            elif b_ == 'quietsch':
                f = 900 + 260 * np.sin(2 * np.pi * 2.6 * u); dazu(t, np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * h * .07 * (.5 + .5 * np.sin(2 * np.pi * 5 * u)))
            elif b_ == 'plumps':
                w = v(.22); dazu(t, np.sin(2 * np.pi * (240 * w + 900 * w * w)) * np.exp(-w * 15) * .5 + ra(.22, 400, 3000) * np.exp(-w * 26) * .4)
            elif b_ == 'plopp':
                w = v(.5); dazu(t, np.sin(2 * np.pi * (300 * w + 1500 * w * w)) * np.exp(-w * 12) * .55); dazu(t + .12, zisch(.7, 500, 4200, False), .6, .6)
            elif b_ == 'ping':
                w = v(.9); [dazu(t + q, np.sin(2 * np.pi * f * w) * np.exp(-w * 5) * .16) for q, f in ((0, 1320), (.09, 1760))]
            elif b_ == 'schnipp':
                [dazu(t + .05 + i * d / 14, np.sin(2 * np.pi * (420 + 40 * i) * v(.1)) * np.exp(-v(.1) * 40) * .30, .2 + .6 * (i % 2)) for i in range(14)]
            elif b_ == 'kessel':
                f = 700 + 900 * u / d; dazu(t, np.sin(2 * np.pi * np.cumsum(f) / SR) * h * .07 + ra(len(u) / SR, 2500, 8000)[:len(u)] * h * .10)
        elif k == 'dampf' and a.get('ton') == 'horn':                  # Schiffshorn: tief, weich und bewusst leise
            w = min(1.7, d); u = v(w); s = sum(np.sin(2 * np.pi * f * u + q) * g for f, q, g in ((98, 0, 1.), (147, 1, .6), (196, .4, .35), (294, 2, .15))); dazu(t, np.tanh(s * .9) * np.clip(u / .12, 0, 1) * np.clip((w - u) / .35, 0, 1) * .24, .4)
        elif k == 'dampf':
            dazu(t, zisch(min(2.5, d), 2500, 9000, False), .5, .25)
        elif k == 'hund' and a.get('pose') == 'springen':
            dazu(t, zisch(.4, 500, 4000), .5, .5)
    x[:n] += np.stack([_band(r.normal(size=n), 110, 1500) * (.65 + .35 * np.sin(2 * np.pi * .4 * tl + c)) for c in (0, 1.)], 1) * st[:, None] * 1.1
    if umg == 'unterwasser':
        x = np.stack([_tief(x[:, c], 900) for c in (0, 1)], 1)
    return np.tanh(x[:n] * .8)


def mische_bau(pr):
    z = pr.json('audio/zeitplan.json'); S = z['shots']; dauer = z['dauer']; n = round(dauer * SR); st = _lies(pr.ordner / 'audio/stimme.mp3')[:n]; st = np.pad(st, (0, n - len(st))); st = _pegel(st, -16)
    mu = _pegel(musik_bau(dauer, S, [e['rolle'] for e in pr.shots()], pr.d.get('seed', 1)), -16 + C['ton']['musik_bau_db'])[:n] if C['ton'].get('musik_bau') else np.zeros((n, 2)); mu = np.pad(mu, ((0, n - len(mu)), (0, 0))); fx = geraeusche_bau(pr, dauer)[:n]; fx = np.pad(fx, ((0, n - len(fx)), (0, 0))); fx = fx * C['ton']['effekte_bau_faktor']
    f = int(.05 * SR); hk = np.convolve(np.abs(st), np.ones(f) / f, 'same')[::64]; hk = np.convolve(hk > .012, np.ones(120) / 120, 'same'); duck = np.interp(np.arange(n), np.arange(len(hk)) * 64, 1.35 - .40 * hk)[:, None]
    aus = st[:, None] + (mu + fx) * duck; aus[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None]; aus /= max(1., np.abs(aus).max() / .95); roh = pr.ordner / 'audio/mischung_roh.wav'; _wav(roh, aus)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(roh), '-af', f'loudnorm=I={C["ton"]["lautheit"]}:TP=-1.5:LRA=9,aresample=48000', str(pr.ordner / 'audio/mischung.wav')], check=True)


def mische(pr):
    if pr.d.get('format') == 'bau':
        return mische_bau(pr)
    z = pr.json('audio/zeitplan.json'); S = z['shots']; dauer = z['dauer']; n = round(dauer * SR); E = pr.shots()
    st = _lies(pr.ordner / 'audio/stimme.mp3')[:n]; st = np.pad(st, (0, n - len(st))); st = _pegel(st, -17)
    wende = next(s['start'] for s, e in zip(S, E) if e['szene'] == 4); fin = next(s['start'] for s, e in zip(S, E) if e['szene'] == 5)
    mu = _pegel(musik(dauer, wende, fin, pr.d.get('seed', 1)), -17 + C['ton']['musik_db'] + 6)
    fx = np.zeros((n, 2)); ue = .25
    for i, (s, e) in enumerate(zip(S, E)):
        a = max(0, s['start'] - ue / 2); d = min(dauer, s['ende'] + ue / 2) - a; art = GERAEUSCH.get(e['shot'], 'wind'); g = geraeusch(art, d, 100 + i)
        if pr.d['umgebung'] == 'unterwasser':
            g = np.stack([_tief(g[:, c], 500) for c in (0, 1)], 1)
        h = np.clip(np.arange(len(g)) / (ue * SR), 0, 1) * np.clip(np.arange(len(g))[::-1] / (ue * SR), 0, 1); k = int(a * SR); m = min(n - k, len(g)); fx[k:k + m] += (g * h[:, None])[:m]
    fx = fx / (np.sqrt((fx ** 2).mean()) + 1e-9) * 10 ** ((-17 + C['ton']['effekte_db']) / 20)
    # Musik und Geräusche weichen der Stimme aus
    hk = np.abs(st); f = int(.05 * SR); hk = np.convolve(hk, np.ones(f) / f, 'same')[::64]; hk = np.convolve(hk > .012, np.ones(150) / 150, 'same')
    duck = np.interp(np.arange(n), np.arange(len(hk)) * 64, 1.35 - .42 * hk)[:, None]
    aus = st[:, None] + (mu + fx) * duck; aus[-int(1.1 * SR):] *= np.linspace(1, 0, int(1.1 * SR))[:, None] ** 1.3
    aus /= max(1., np.abs(aus).max() / .95); roh = pr.ordner / 'audio/mischung_roh.wav'; _wav(roh, aus); _wav(pr.ordner / 'audio/musik.wav', mu / max(1., np.abs(mu).max()))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(roh), '-af', f'loudnorm=I={C["ton"]["lautheit"]}:TP=-1.5:LRA=9,aresample=48000', str(pr.ordner / 'audio/mischung.wav')], check=True)
