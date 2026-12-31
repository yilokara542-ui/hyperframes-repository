"""Zeigt echte Satzgrenzen (Stille im Klang) und Tonhöhe jeder Aufnahme."""
import sys, subprocess, numpy as np
from pathlib import Path
O = Path(__file__).resolve().parent
for p in (sys.argv[1:] or sorted(x.stem for x in (O / 'ton').glob('*.mp3') if x.stem != 'mix')):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(O / f'ton/{p}.mp3'), '-ar', '48000', '-ac', '1', str(O / f'ton/{p}.wav')]); import wave
    w = wave.open(str(O / f'ton/{p}.wav')); x = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768; h = 480; r = 20 * np.log10(np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)]) + 1e-6); seg = []; s = None; g = 0
    for i, v in enumerate(r > -52):
        if v:
            if s is None: s = i
            e = i; g = 0
        elif s is not None:
            g += 1
            if g >= 14: seg.append((s, e)); s = None
    if s is not None: seg.append((s, e))
    print(p, round(len(x) / 48000, 2)); y = x[::3]
    for a, b in seg:
        q = y[a * 160:(b + 1) * 160]; f = []
        for i in range(0, len(q) - 1024, 320):
            c = np.correlate(q[i:i + 1024] - q[i:i + 1024].mean(), q[i:i + 1024] - q[i:i + 1024].mean(), 'full')[1023:]; j = 26 + np.argmax(c[26:200])
            if c[j] > .5 * c[0] and c[0] > 1024 * (.08 * np.abs(q).max()) ** 2: f.append(16000 / j)
        print('  ', a / 100, round((b + 1) / 100, 2), int(r[a:b + 1].max()), 'dB', int(np.median(f)) if f else None, 'Hz')
