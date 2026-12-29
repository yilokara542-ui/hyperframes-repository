"""Untertitel je Rolle, Zwischenfrage und Endkarte."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from plan import P
O = Path(__file__).resolve().parent; z = lambda t: f'0:{int(t // 60):02d}:{t % 60:05.2f}'; F = dict(k='&H00B9CFFF', d='&H00FFD8A8', a='&H004FC0FF', w='&H005A5AFF', mia='&H00C9A6FF', du='&H00FFFFFF')
o = "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
for k, c in F.items(): o += f"Style: {k},Montserrat ExtraBold,64,{c},&H0,&H00101010,&H80000000,0,{-1 if k in 'da' else 0},0,0,100,100,0,0,1,6,2,5,70,70,0,1\n"
o += "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
for t, k, _, a, b, T in P:
    for i, (s, w) in enumerate(T):
        y = 1480 if 30 < t < 36 else 1000 if 37 < t < 40 or 49 < t < 54.5 else 1350                    # Handy und Gesichter frei lassen
        e = T[i + 1][1] if i + 1 < len(T) else b + .15; g = '\\fs92' if s == 'RAUS DA!' else '\\fs76' if s.isupper() else ''; o += f"Dialogue: 0,{z(max(0, t + w - a - .05))},{z(t + e - a - .05)},{k},,0,0,0,,{{\\pos(540,{y}){g}}}{s}\n"
(O / 'untertitel.ass').write_text(o)
f = lambda s: ImageFont.truetype(str(O.parent / 'Montserrat-ExtraBold.ttf'), s); S = 2
def karte(titel, wahl, unten=None, y0=430):
    im = Image.new('RGBA', (1080 * S, 1920 * S)); sh = im.copy(); d, q = ImageDraw.Draw(im), ImageDraw.Draw(sh); t = lambda x, y, s, g, c, a='mm', D=d: D.text((x * S, y * S), s, font=f(g * S), fill=c, anchor=a)
    for i, s in enumerate(titel): t(540, y0 + 110 * i + 6, s, 100, (0, 0, 0, 220), D=q); t(540, y0 + 110 * i, s, 100, (255, 255, 255, 255))
    for y, nr, (s, u), c in zip((820, 1130), '12', wahl, ((201, 66, 48), (63, 140, 205))):
        q.rounded_rectangle([70 * S, (y - 108) * S, 1010 * S, (y + 128) * S], 44 * S, fill=(0, 0, 0, 170)); d.rounded_rectangle([70 * S, (y - 115) * S, 1010 * S, (y + 115) * S], 44 * S, fill=(236, 226, 204, 255), outline=(22, 24, 25, 255), width=7 * S)
        d.ellipse([105 * S, (y - 80) * S, 265 * S, (y + 80) * S], fill=c + (255,), outline=(22, 24, 25, 255), width=8 * S); t(185, y + 2, nr, 96, (255, 255, 255, 255)); t(300, y - 26, s, 66, (22, 24, 25, 255), 'lm'); t(302, y + 48, u, 40, (72, 70, 64, 255), 'lm')
    t(540, 978, 'ODER', 50, (255, 192, 79, 255)); unten and t(540, 1355, unten, 46, (255, 255, 255, 255))
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * S)), im).resize((1080, 1920), Image.LANCZOS)
karte(['WELCHE MAMA', 'IST ECHT?'], [('KÜCHE', 'Der Schlüssel hängt hier'), ('HAUSTÜR', 'Mia darf keine Nüsse')]).save(O / 'karte0.png')
karte(['WAS WÜRDEST', 'DU TUN?'], [('TÜR ZUHALTEN', 'Und still sein'), ('RAUSRENNEN', 'An beiden vorbei')], 'Schreib 1 oder 2 in die Kommentare').save(O / 'karte1.png')
