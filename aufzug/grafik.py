"""Untertitel (ASS, Farbe je Sprecher) und Endkarte im Stil des Aufzug-Bedienfelds."""
from plan import P, ENDE, KARTE
from PIL import Image, ImageDraw, ImageFont, ImageFilter
z = lambda t: f'{int(t // 3600)}:{int(t // 60 % 60):02d}:{t % 60:05.2f}'
F = dict(ls='&H004FC0FF', frau='&H00CFE8B8', du='&H00FFFFFF')
o = "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
for k, c in F.items(): o += f"Style: {k},Montserrat ExtraBold,58,{c},&H0,&H00101010,&H80000000,0,{-1 if k == 'ls' else 0},0,0,100,100,0,0,1,5,2,5,90,90,0,1\n"
o += "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
for t, k, a, b, T in P:
    k = k.rstrip('2')
    for i, (s, w) in enumerate(T):
        e = T[i + 1][1] if i + 1 < len(T) else b + .15; o += f"Dialogue: 0,{z(t + w - a - .04)},{z(t + e - a - .04)},{k},,0,0,0,,{{\\pos(540,1330)}}{s}\n"
open('untertitel.ass', 'w').write(o)
f = lambda s: ImageFont.truetype('Montserrat-ExtraBold.ttf', s); S = 2
def karte(stufe):
    im = Image.new('RGBA', (1080 * S, 1920 * S), (0, 0, 0, 0)); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = ImageDraw.Draw(sh)
    def tx(x, y, s, g, c, a='mm', D=d): D.text((x * S, y * S), s, font=f(g * S), fill=c, anchor=a, stroke_width=0)
    for y, s in ((470, 'WAS WÜRDEST'), (580, 'DU TUN?')): tx(540, y + 6, s, 104, (0, 0, 0, 200), D=q); tx(540, y, s, 104, (255, 255, 255, 255))
    if stufe:
        for y, nr, s, u, c in ((850, '1', 'AUSSTEIGEN', 'Der Stimme glauben', (63, 140, 205)), (1160, '2', 'DRINBLEIBEN', 'Der Nachbarin glauben', (201, 66, 48))):
            q.rounded_rectangle([90 * S, (y - 108) * S, 990 * S, (y + 128) * S], 44 * S, fill=(0, 0, 0, 170)); d.rounded_rectangle([90 * S, (y - 115) * S, 990 * S, (y + 115) * S], 44 * S, fill=(168, 168, 158, 255), outline=(22, 24, 25, 255), width=7 * S)
            d.ellipse([125 * S, (y - 80) * S, 285 * S, (y + 80) * S], fill=c + (255,), outline=(22, 24, 25, 255), width=8 * S); tx(205, y + 2, nr, 96, (255, 255, 255, 255)); tx(325, y - 26, s, 72, (22, 24, 25, 255), 'lm'); tx(327, y + 48, u, 42, (62, 66, 66, 255), 'lm')
        tx(540, 1008, 'ODER', 50, (255, 192, 79, 255)); tx(540, 1385, 'Schreib 1 oder 2 in die Kommentare', 46, (255, 255, 255, 255))
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * S)), im).resize((1080, 1920), Image.LANCZOS)
karte(0).save('karte0.png'); karte(1).save('karte1.png'); b = Image.new('RGB', (1080, 1920), (46, 48, 44)); k = karte(1); b.paste(k, (0, 0), k); b.resize((540, 960)).save('karte_probe.png')
