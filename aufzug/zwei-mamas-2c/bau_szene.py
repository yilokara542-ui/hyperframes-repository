"""Setzt szene.js zusammen: Wohnung und Zeichenstil aus Teil 1, Bewegungssystem, neue Räume (welt.js), Regie (regie.js)"""
from pathlib import Path
O = Path(__file__).resolve().parent; s = (O.parent / 'zwei-mamas/szene.js').read_text(); T = lambda a, b: s[s.index(a):s.index(b)]
kopf = s[:s.index("  // ------------------------------------------------ Küche")].replace('/zwei-mamas/zeit.json', '/zwei-mamas-2c/zeit.json').replace("'haar_mama',", "'haar_mama', 'kopf_du', 'haar_du',").replace("export async function bau", (O.parent / 'puppe.js').read_text() + "\nexport async function bau")
w = T("  // ------------------------------------------------ Küche", "  // ------------------------------------------------ Figuren")
def r(a, b):
    global w
    assert a in w, a; w = w.replace(a, b, 1)
r("for (const x of [-2.3, 2.1]) box(ku, .06, 2.56, 4.1, m.wand, x, 1.25, -.7);", "box(ku, .06, 2.56, 4.1, m.wand, 2.1, 1.25, -.7); box(ku, .06, 2.56, 2.40, m.wand, -2.3, 1.25, -1.55); box(ku, .06, 2.56, .80, m.wand, -2.3, 1.25, .95); box(ku, .06, .46, .90, m.wand, -2.3, 2.31, .10); for (const z of [-.36, .56]) box(ku, .14, 2.10, .07, m.weiss, -2.3, 1.05, z); box(ku, .14, .07, 1.0, m.weiss, -2.3, 2.10, .10);")
r("box(dr, 14, .05, 12, mat(0x1c2630), 0, -.06, 11.2)", "box(dr, 14, .05, 12, mat(0x1c2630), 0, -.06, 11.2)")
arme = T("  const ich = new T.Group()", "  const anruf = "); licht = T("  // ------------------------------------------------ Licht", "  // ------------------------------------------------ Bildaufbau"); bild = T("  // ------------------------------------------------ Bildaufbau", "  // ================================================== Regie").replace("float v=1.-.50*pow", "float v=1.-.48*pow")
(O / 'szene.js').write_text(kopf + w + (O / 'welt.js').read_text() + arme + licht + bild + (O / 'regie.js').read_text())
