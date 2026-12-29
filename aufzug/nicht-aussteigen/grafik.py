"""Untertitel je Sprecher und Entscheidungskarte (nur 41,0–45,3 s, während die Kabine absackt)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from plan import P, ECHO
O = Path(__file__).resolve().parent; z = lambda t: f'0:{int(t // 60):02d}:{t % 60:05.2f}'; F = dict(ls='&H004FC0FF', frau='&H00CFE8B8', du='&H00FFFFFF')
o = "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
for k, c in F.items(): o += f"Style: {k},Montserrat ExtraBold,60,{c},&H0,&H00101010,&H80000000,0,{-1 if k == 'ls' else 0},0,0,100,100,0,0,1,5,2,5,90,90,0,1\n"
o += "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
for t, k, a, b, T in P:
    for i, (s, w) in enumerate(T):
        e = T[i + 1][1] if i + 1 < len(T) else b + .12; g = '\\fs84' if s.isupper() else '\\i1\\alpha&H40&' if t == ECHO else ''; o += f"Dialogue: 0,{z(max(0, t + w - a - .04))},{z(t + e - a - .04)},{k},,0,0,0,,{{\\pos(540,1330){g}}}{s}\n"
(O / 'untertitel.ass').write_text(o)
f = lambda s: ImageFont.truetype(str(O.parent / 'Montserrat-ExtraBold.ttf'), s); S = 2; im = Image.new('RGBA', (1080 * S, 1920 * S)); sh = im.copy(); d, q = ImageDraw.Draw(im), ImageDraw.Draw(sh)
def tx(x, y, s, g, c, a='mm', D=d): D.text((x * S, y * S), s, font=f(g * S), fill=c, anchor=a)
tx(540, 336, 'WÜRDEST DU AUSSTEIGEN?', 66, (0, 0, 0, 230), D=q); tx(540, 330, 'WÜRDEST DU AUSSTEIGEN?', 66, (255, 255, 255, 255))
for x, s, c in ((285, 'JA', (63, 140, 205)), (795, 'NEIN', (201, 66, 48))): q.rounded_rectangle([(x - 215) * S, 1085 * S, (x + 215) * S, 1235 * S], 40 * S, fill=(0, 0, 0, 170)); d.rounded_rectangle([(x - 215) * S, 1078 * S, (x + 215) * S, 1222 * S], 40 * S, fill=c + (255,), outline=(22, 24, 25, 255), width=7 * S); tx(x, 1150, s, 78, (255, 255, 255, 255))
Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * S)), im).resize((1080, 1920), Image.LANCZOS).save(O / 'karte.png')
