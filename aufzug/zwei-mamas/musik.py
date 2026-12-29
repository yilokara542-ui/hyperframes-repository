"""Legt Hintergrundmusik unter die fertige Mischung von V2: python musik.py  (ton/musik.mp3 + ton/mix.wav -> ton/mix_musik.wav)
Stimme zuerst: Musik weicht bei jedem Satz aus und schweigt kurz vor den Schreckmomenten."""
import subprocess, sys, numpy as np
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O.parents[1] / 'viral-story-engine/backend')); sys.path.insert(0, str(O))
from app.media.dsp import SR, read_wav, write_wav
from plan import P, ENDE, KARTE
def band(y, lo, hi):                                                              # Filter ohne Pegelangleichung (dsp.band gleicht an)
    f = np.fft.rfftfreq(len(y), 1 / SR); m = np.clip((f - lo * .8) / (lo * .4), 0, 1) * np.clip((hi * 1.2 - f) / (hi * .4), 0, 1); return np.fft.irfft(np.fft.rfft(y) * m, len(y))
UEBER = 10.0                                                                      # Stimme so viele dB über der Musik
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(O / 'ton/musik.mp3'), '-ar', str(SR), '-ac', '1', str(O / 'ton/musik.wav')], check=True)
mix = read_wav(O / 'ton/mix.wav'); N = len(mix); x = read_wav(O / 'ton/musik.wav'); laut = np.abs(x) > .02 * np.abs(x).max(); x = x[max(0, int(np.argmax(laut)) - 240):]; x = np.pad(x, (0, max(0, N - len(x))))[:N]; u = np.arange(N) / SR
h = lambda a, b: np.clip((u - a) / (b - a), 0, 1); q = lambda y: np.sqrt((y ** 2).mean() + 1e-12); rede = np.zeros(N, bool)
for t, _, _, a, b, _ in P: rede[int(t * SR):int((t + b - a) * SR)] = True
# Lautheit des Stücks grob glätten, damit Anfang und Ende gleich gut hörbar sind
k = 4 * SR; c = np.cumsum(np.r_[np.zeros(k // 2), x ** 2, np.zeros(k // 2 + 1)]); e = np.sqrt((c[k:k + N] - c[:N]) / k) + 1e-6; x *= (q(x) / np.maximum(e, .35 * q(x))) ** .6
x -= .45 * band(x, 900, 3600)                                                     # Platz für Sprache
x *= q(mix[rede]) / q(x[rede]) * 10 ** (-UEBER / 20)
bm, bx = band(mix, 300, 3400), band(x, 300, 3400); g = np.full(N, 1.9)                # in Sprechpausen lauter
for t, _, _, a, b, _ in P:                                                        # je Satz so weit runter, dass er mindestens 10 dB frei steht
    i, j = int(t * SR), int((t + b - a) * SR); ziel = min(1.1, q(bm[i:j]) / q(bx[i:j]) * 10 ** (-10 / 20), q(mix[i:j]) / q(x[i:j]) * 10 ** (-8 / 20)); s = h(t - .25, t) * (1 - h(t + b - a, t + b - a + .45)); g = np.minimum(g, 1.9 - (1.9 - ziel) * s)
for a, b, r in ((12.85, 14.5, .15), (20.95, 21.8, .10), (35.05, 35.32, .0), (47.7, 49.7, .20), (52.1, 52.64, .0), (54.45, 56.3, .25)): g *= 1 - (1 - r) * h(a, a + .15) * (1 - h(b, b + .12))
g *= 1 - .45 * h(KARTE + 1, ENDE); g *= 1 - h(ENDE - .7, ENDE)
m = mix + x * g; m = np.tanh(m * 1.15) / 1.15; write_wav(O / 'ton/mix_musik.wav', m * min(1, .9 / np.abs(m).max()))
print('Spitze', np.abs(m).max().round(2)); mu = x * g
for t, r, _, a, b, T in P:
    i, j = int(t * SR), int((t + b - a) * SR); print(f'{t:5.1f} {r:3s} Stimme über Musik {20 * np.log10(q(mix[i:j]) / q(mu[i:j])):3.0f} dB, im Sprachbereich {20 * np.log10(q(band(mix[i:j], 300, 3400)) / q(band(mu[i:j], 300, 3400))):3.0f} dB  {T[0][0]}')
print('Musikpegel je 5 s (dB):', [round(20 * np.log10(q(mu[i:i + 5 * SR]))) for i in range(0, N - SR, 5 * SR)]); print('Musik beginnt bei', round(float(np.argmax(np.abs(mu) > .003)) / SR, 2), 's')
