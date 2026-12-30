"""Untertitel je Rolle, Schlusskarte."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from plan import P
O = Path(__file__).resolve().parent; z = lambda t: f'0:{int(t // 60):02d}:{t % 60:05.2f}'; F = dict(host='&H0066D6FF', ich='&H00FFFFFF', pol='&H00FFD9A0', nele='&H00C9A6FF')
o = "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
for k, c in F.items(): o += f"Style: {k},Montserrat ExtraBold,70,{c},&H0,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,7,2,5,70,70,0,1\n"
o += "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
for t, k, _, a, b, T in P:
    for i, (s, w) in enumerate(T):
        y = 1290 if 9 < t < 15 else 1500 if 40 < t < 44.8 else 1690 if t < 1 or 28 < t < 32 or 60 < t < 64 else 1400; mx = 540
        if not s: continue
        e = T[i + 1][1] if i + 1 < len(T) else b + .15; g = ''; o += f"Dialogue: 0,{z(max(0, t + w - a - .05))},{z(t + e - a - .05)},{k},,0,0,0,,{{\\pos({mx},{y}){g}}}{s}\n"
(O / 'untertitel.ass').write_text(o)
f = lambda s: ImageFont.truetype(str(O.parent / 'Montserrat-ExtraBold.ttf'), s); S = 2
T = lambda D, x, y, s, g, c, a='mm': D.text((x * S, y * S), s, font=f(g * S), fill=c, anchor=a)
def fertig(im, sh, datei): Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * S)), im).resize((1080, 1920), Image.LANCZOS).save(O / datei)
def leer(): im = Image.new('RGBA', (1080 * S, 1920 * S)); sh = im.copy(); return im, sh, ImageDraw.Draw(im), ImageDraw.Draw(sh)
im, sh, d, q = leer()
for y, s, g, c in ((860, 'HÄTTEST DU GEÖFFNET?', 78, (255, 255, 255, 255)), (985, 'Schreib deine Theorie', 56, (232, 92, 84, 255)), (1055, 'in die Kommentare', 56, (232, 92, 84, 255))): T(d, 540, y, s, g, c)
fertig(im, sh, 'karte1.png')
