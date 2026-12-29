"""Untertitel je Rolle, Hinweis auf Teil 2 und Schlusskarte."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from plan import P
O = Path(__file__).resolve().parent; z = lambda t: f'0:{int(t // 60):02d}:{t % 60:05.2f}'; F = dict(w='&H005A5AFF', echt='&H00B9CFFF', mia='&H00C9A6FF', du='&H00FFFFFF')
o = "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
for k, c in F.items(): o += f"Style: {k},Montserrat ExtraBold,70,{c},&H0,&H00101010,&H80000000,0,{-1 if False else 0},0,0,100,100,0,0,1,6,2,5,70,70,0,1\n"
o += "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
for t, k, _, a, b, T in P:
    for i, (s, w) in enumerate(T):
        y = 1350
        e = T[i + 1][1] if i + 1 < len(T) else b + .15; g = ''; o += f"Dialogue: 0,{z(max(0, t + w - a - .05))},{z(t + e - a - .05)},{k},,0,0,0,,{{\\pos(540,{y}){g}}}{s}\n"
o += "Dialogue: 1,0:00:00.00,0:00:02.90,du,,0,0,0,,{\\pos(540,250)\\fs84\\fad(0,250)}TEIL 2\n"
(O / 'untertitel.ass').write_text(o)
f = lambda s: ImageFont.truetype(str(O.parent / 'Montserrat-ExtraBold.ttf'), s); S = 2
im = Image.new('RGBA', (1080 * S, 1920 * S)); sh = im.copy(); d, q = ImageDraw.Draw(im), ImageDraw.Draw(sh)
for y, s, g, c in ((300, 'ENDE', 150, (255, 255, 255, 255)), (440, 'Hättest du die echte', 66, (255, 206, 112, 255)), (522, 'Mama erkannt?', 66, (255, 206, 112, 255))): q.text((540 * S, (y + 6) * S), s, font=f(g * S), fill=(0, 0, 0, 230), anchor='mm'); d.text((540 * S, y * S), s, font=f(g * S), fill=c, anchor='mm')
Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * S)), im).resize((1080, 1920), Image.LANCZOS).save(O / 'karte1.png')
