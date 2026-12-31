"""Untertitel je Rolle, Schlusskarte."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from plan import P
O = Path(__file__).resolve().parent; z = lambda t: f'0:{int(t // 60):02d}:{t % 60:05.2f}'; F = dict(erz='&H00FFFFFF', theo='&H0066D6FF', mon='&H007FB4FF', paul='&H00FFD9A0')
o = "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
for k, c in F.items(): o += f"Style: {k},Montserrat ExtraBold,70,{c},&H0,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,7,2,5,70,70,0,1\n"
o += "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
for t, k, _, a, b, T in P:
    for i, (s, w) in enumerate(T):
        y = 1560 if 63 < t < 65 or t > 81 or t < 1 or 9 < t < 11 or 39 < t < 42 else 1450; mx = 540
        if not s: continue
        e = T[i + 1][1] if i + 1 < len(T) else b + .15; g = ''; o += f"Dialogue: 0,{z(max(0, t + w - a - .05))},{z(t + e - a - .05)},{k},,0,0,0,,{{\\pos({mx},{y}){g}}}{s}\n"
(O / 'untertitel.ass').write_text(o)
