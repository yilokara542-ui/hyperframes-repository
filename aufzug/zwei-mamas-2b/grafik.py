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
        y = 560 if t < 2.5 else 1350
        e = T[i + 1][1] if i + 1 < len(T) else b + .15; g = ''; o += f"Dialogue: 0,{z(max(0, t + w - a - .05))},{z(t + e - a - .05)},{k},,0,0,0,,{{\\pos(540,{y}){g}}}{s}\n"
(O / 'untertitel.ass').write_text(o)
f = lambda s: ImageFont.truetype(str(O.parent / 'Montserrat-ExtraBold.ttf'), s); S = 2
im = Image.new('RGBA', (1080 * S, 1920 * S)); sh = im.copy(); d, q = ImageDraw.Draw(im), ImageDraw.Draw(sh)
for y, s, g, c in ((300, 'ENDE', 150, (255, 255, 255, 255)), (440, 'Hättest du die echte', 66, (255, 206, 112, 255)), (522, 'Mama erkannt?', 66, (255, 206, 112, 255))): q.text((540 * S, (y + 6) * S), s, font=f(g * S), fill=(0, 0, 0, 230), anchor='mm'); d.text((540 * S, y * S), s, font=f(g * S), fill=c, anchor='mm')
Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * S)), im).resize((1080, 1920), Image.LANCZOS).save(O / 'karte1.png')
def auswahl(gewaehlt, datei):
    im = Image.new('RGBA', (1080 * S, 1920 * S)); sh = im.copy(); d, q = ImageDraw.Draw(im), ImageDraw.Draw(sh); t = lambda x, y, s, g, c, a='mm', D=d: D.text((x * S, y * S), s, font=f(g * S), fill=c, anchor=a)
    for y, s, g, c in ((205, 'TEIL 2', 52, (255, 206, 112, 255)), (300, 'WAS WÜRDEST', 92, (255, 255, 255, 255)), (400, 'DU TUN?', 92, (255, 255, 255, 255))): t(540, y + 6, s, g, (0, 0, 0, 235), D=q); t(540, y, s, g, c)
    for y, nr, s, u, c in ((1130, '1', 'TÜR ZUHALTEN', 'Und still sein', (201, 66, 48)), (1400, '2', 'RAUSRENNEN', 'An beiden vorbei', (63, 140, 205))):
        an = gewaehlt and nr == '2'; aus = gewaehlt and nr == '1'; m = 45 if an else 70; h = 122 if an else 108; fl = (255, 246, 214, 255) if an else (120, 116, 106, 150) if aus else (236, 226, 204, 255); tx = (22, 24, 25, 130 if aus else 255)
        q.rounded_rectangle([m * S, (y - h + 8) * S, (1080 - m) * S, (y + h + 14) * S], 44 * S, fill=(0, 0, 0, 90 if aus else 180)); d.rounded_rectangle([m * S, (y - h) * S, (1080 - m) * S, (y + h) * S], 44 * S, fill=fl, outline=(63, 190, 96, 255) if an else (22, 24, 25, 160 if aus else 255), width=(14 if an else 7) * S)
        d.ellipse([105 * S, (y - 76) * S, 257 * S, (y + 76) * S], fill=c + (130 if aus else 255,), outline=(22, 24, 25, 160 if aus else 255), width=8 * S); t(181, y + 2, nr, 92, (255, 255, 255, 140 if aus else 255)); t(296, y - 26, s, 68 if an else 64, tx, 'lm'); t(298, y + 46, u, 40, (72, 70, 64, 130 if aus else 255), 'lm')
        if an: d.ellipse([890 * S, (y - 52) * S, 994 * S, (y + 52) * S], fill=(63, 190, 96, 255)); d.line([(916 * S, (y + 2) * S), (936 * S, (y + 24) * S), (970 * S, (y - 22) * S)], fill=(255, 255, 255, 255), width=13 * S, joint='curve')
    Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * S)), im).resize((1080, 1920), Image.LANCZOS).save(O / datei)
auswahl(False, 'karteA.png'); auswahl(True, 'karteB.png')
