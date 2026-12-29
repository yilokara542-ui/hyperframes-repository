"""Zentrale Geräusch-Verwaltung. Jedes Geräusch braucht ein sichtbares Ereignis als Grund.
Verboten ohne Begründung: derselbe Ausschnitt zweimal, mehr als zwei Geräusche gleichzeitig, reine Übergangs- oder Schreckeffekte."""
import subprocess, numpy as np
from pathlib import Path
O = Path(__file__).resolve().parent; SR = 48000; VERBOTEN = ('wisch', 'whoosh', 'stich', 'riser', 'hit', 'uebergang')
def lade(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout, '<i2').astype(np.float64) / 32768
def pegel(x): h = SR // 50; r = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, max(1, len(x) - h), h)]); return float(np.percentile(r, 92)) + 1e-9
def blende(x, a, b): x = x.copy(); n, m = int(a * SR), int(b * SR); x[:n] *= np.linspace(0, 1, n); x[len(x) - m:] *= np.linspace(1, 0, m); return x
class Klang:
    def __init__(s, ende): s.N = int(ende * SR); s.spur = np.zeros(s.N); s.liste = []; s.cache = {}
    def setze(s, t, datei, grund, db=-30., ab=0., bis=None, tempo=1., wieder=None):
        """db: Pegel des Geräuschs; ab/bis: Ausschnitt der Aufnahme; wieder: Begründung, falls der Ausschnitt schon vorkam"""
        x = s.cache.setdefault(datei, lade(O / f'geraeusche/{datei}.mp3')); x = x[int(ab * SR):int(bis * SR) if bis else None]
        if tempo != 1: x = np.interp(np.arange(0, len(x) - 1, tempo), np.arange(len(x)), x)
        x = blende(x, min(.012, len(x) / SR / 4), min(.08, len(x) / SR / 3)); x *= 10 ** (db / 20) / pegel(x); i = int(t * SR); n = min(len(x), s.N - i); s.spur[i:i + n] += x[:n]; s.liste.append(dict(t=t, bis=t + len(x) / SR, datei=datei, stueck=(round(ab, 2), bis), grund=grund, wieder=wieder))
    def pruefe(s):
        F = []; L = sorted(s.liste, key=lambda e: e['t'])
        for i, e in enumerate(L):
            if not e['grund']: F.append(f'{e["t"]:.1f} s {e["datei"]}: kein sichtbarer Grund')
            if any(v in e['datei'] for v in VERBOTEN): F.append(f'{e["t"]:.1f} s {e["datei"]}: reiner Effekt')
            if not e['wieder'] and any(v['datei'] == e['datei'] and v['stueck'] == e['stueck'] for v in L[:i]): F.append(f'{e["t"]:.1f} s {e["datei"]} {e["stueck"]}: Wiederholung ohne Begründung')
            if sum(v['t'] < e['t'] < v['bis'] for v in L if v is not e) > 1: F.append(f'{e["t"]:.1f} s: mehr als zwei Geräusche gleichzeitig')
        print(f'Geräusche: {len(L)} Einsätze, {len({(e["datei"], e["stueck"]) for e in L})} verschiedene Ausschnitte, {len(F)} Fehler'); [print('  FEHLER', f) for f in F]; return not F
