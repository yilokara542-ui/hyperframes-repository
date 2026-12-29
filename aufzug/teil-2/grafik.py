"""Untertitel je Sprecher, Endkarte, kleiner Hinweis „Teil 2“."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from plan import P
O = Path(__file__).resolve().parent; z = lambda t: f'0:{int(t // 60):02d}:{t % 60:05.2f}'; F = dict(ls='&H004FC0FF', frau='&H00CFE8B8', du='&H00FFFFFF', mia='&H00C9A6FF')
o = "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
for k, c in F.items(): o += f"Style: {k},Montserrat ExtraBold,60,{c},&H0,&H00101010,&H80000000,0,{-1 if k == 'ls' else 0},0,0,100,100,0,0,1,5,2,5,90,90,0,1\n"
o += "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
for t, k, a, b, T in P:
    k = k.rstrip('0')
    for i, (s, w) in enumerate(T):
        e = T[i + 1][1] if i + 1 < len(T) else b + .12; g = '\\fs84' if s.isupper() else ''; o += f"Dialogue: 0,{z(max(0, t + w - a - .04))},{z(t + e - a - .04)},{k},,0,0,0,,{{\\pos(540,1330){g}}}{s}\n"
(O / 'untertitel.ass').write_text(o)
f = lambda s: ImageFont.truetype(str(O.parent / 'Montserrat-ExtraBold.ttf'), s); S = 2; im = Image.new('RGBA', (1080 * S, 1920 * S)); sh = im.copy(); d, q = ImageDraw.Draw(im), ImageDraw.Draw(sh)
def tx(x, y, s, g, c, a='mm', D=d): D.text((x * S, y * S), s, font=f(g * S), fill=c, anchor=a)
stufen = {}
for y, s in ((430, 'WAS WÜRDEST'), (540, 'DU TUN?')): tx(540, y + 6, s, 104, (0, 0, 0, 210), D=q); tx(540, y, s, 104, (255, 255, 255, 255))
fertig = lambda: Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * S)), im).resize((1080, 1920), Image.LANCZOS); fertig().save(O / 'karte0.png')
for y, nr, s, u, c in ((820, '1', 'SIE BLEIBT', 'Du bist frei. Sie nicht.', (63, 140, 205)), (1130, '2', 'SIE STEIGT AUS', 'Der 13. Stock holt sie.', (201, 66, 48))):
    q.rounded_rectangle([70 * S, (y - 108) * S, 1010 * S, (y + 128) * S], 44 * S, fill=(0, 0, 0, 170)); d.rounded_rectangle([70 * S, (y - 115) * S, 1010 * S, (y + 115) * S], 44 * S, fill=(168, 168, 158, 255), outline=(22, 24, 25, 255), width=7 * S)
    d.ellipse([105 * S, (y - 80) * S, 265 * S, (y + 80) * S], fill=c + (255,), outline=(22, 24, 25, 255), width=8 * S); tx(185, y + 2, nr, 96, (255, 255, 255, 255)); tx(300, y - 26, s, 68, (22, 24, 25, 255), 'lm'); tx(302, y + 48, u, 42, (62, 66, 66, 255), 'lm')
tx(540, 978, 'ODER', 50, (255, 192, 79, 255)); tx(540, 1355, 'Schreib 1 oder 2 in die Kommentare', 46, (255, 255, 255, 255)); fertig().save(O / 'karte1.png')
t2 = Image.new('RGBA', (1080, 1920)); e = ImageDraw.Draw(t2); e.rounded_rectangle([430, 1431, 650, 1509], 22, fill=(16, 18, 19, 190)); e.text((540, 1471), 'TEIL 2', font=f(48), fill=(255, 192, 79, 255), anchor='mm'); t2.save(O / 'teil2.png')
