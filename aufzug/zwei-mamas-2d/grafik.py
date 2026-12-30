"""Untertitel je Rolle, Hinweis auf Teil 2 und Schlusskarte."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from plan import P, alt
O = Path(__file__).resolve().parent; z = lambda t: f'0:{int(t // 60):02d}:{t % 60:05.2f}'; F = dict(w='&H009AAAFF', echt='&H00B9CFFF', mia='&H00C9A6FF', du='&H00FFFFFF', junge='&H008CE6FF')
o = "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
for k, c in F.items(): o += f"Style: {k},Montserrat ExtraBold,70,{c},&H0,&H00101010,&H80000000,0,{-1 if False else 0},0,0,100,100,0,0,1,7,2,5,70,70,0,1\n"
o += "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
for t, k, _, a, b, T in P:
    for i, (s, w) in enumerate(T):
        y = 1190 if t < 2.4 else 860 if 37 < alt(t) < 42 else 1400 if 56 < alt(t) < 61 else 1480 if 74 < alt(t) < 78 else 1350
        if not s: continue
        e = T[i + 1][1] if i + 1 < len(T) else b + .15; g = ''; o += f"Dialogue: 0,{z(max(0, t + w - a - .05))},{z(t + e - a - .05)},{k},,0,0,0,,{{\\pos(540,{y}){g}}}{s}\n"
(O / 'untertitel.ass').write_text(o)
f = lambda s: ImageFont.truetype(str(O.parent / 'Montserrat-ExtraBold.ttf'), s); S = 2
T = lambda D, x, y, s, g, c, a='mm': D.text((x * S, y * S), s, font=f(g * S), fill=c, anchor=a)
def fertig(im, sh, datei): Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * S)), im).resize((1080, 1920), Image.LANCZOS).save(O / datei)
def leer(): im = Image.new('RGBA', (1080 * S, 1920 * S)); sh = im.copy(); return im, sh, ImageDraw.Draw(im), ImageDraw.Draw(sh)
im, sh, d, q = leer()
for y, s, g, c in ((860, 'WER BIST DU?', 122, (255, 255, 255, 255)), (985, 'Schreib deine Theorie', 56, (232, 92, 84, 255)), (1055, 'in die Kommentare', 56, (232, 92, 84, 255))): T(d, 540, y, s, g, c)
fertig(im, sh, 'karte1.png')
def auswahl(gewaehlt, datei):
    im, sh, d, q = leer()
    for y, s, g, c in ((112, 'TEIL 2', 40, (255, 206, 112, 255)), (176, 'WAS WÜRDEST DU TUN?', 66, (255, 255, 255, 255))): T(q, 540, y + 6, s, g, (0, 0, 0, 235)); T(d, 540, y, s, g, c)
    for x, nr, a, b, c in ((282, '1', 'TÜR', 'ZUHALTEN', (201, 66, 48)), (798, '2', 'RAUS-', 'RENNEN', (63, 140, 205))):
        an = gewaehlt and nr == '2'; aus = gewaehlt and nr == '1'; m = 246 if an else 232; h = 100 if an else 88; y = 322; fl = (255, 246, 214, 255) if an else (120, 116, 106, 150) if aus else (236, 226, 204, 250); tx = (22, 24, 25, 120 if aus else 255)
        q.rounded_rectangle([(x - m) * S, (y - h + 8) * S, (x + m) * S, (y + h + 14) * S], 40 * S, fill=(0, 0, 0, 90 if aus else 185)); d.rounded_rectangle([(x - m) * S, (y - h) * S, (x + m) * S, (y + h) * S], 40 * S, fill=fl, outline=(63, 190, 96, 255) if an else (22, 24, 25, 150 if aus else 255), width=(14 if an else 7) * S)
        d.ellipse([(x - 208) * S, (y - 62) * S, (x - 84) * S, (y + 62) * S], fill=(63, 190, 96, 255) if an else c + (120 if aus else 255,), outline=(22, 24, 25, 150 if aus else 255), width=7 * S); T(d, x - 146, y + 2, nr, 76, (255, 255, 255, 140 if aus else 255)); T(d, x - 62, y - 32, a, 45, tx, 'lm'); T(d, x - 62, y + 28, b, 45, tx, 'lm')
    fertig(im, sh, datei)
auswahl(False, 'karteA.png'); auswahl(True, 'karteB.png')
