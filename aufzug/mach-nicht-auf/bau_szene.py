"""Setzt szene.js zusammen: Zeichenstil (../zwei-mamas/szene.js), Bewegungssystem (../puppe.js), Kulisse (welt.js), Regie (regie.js)"""
from pathlib import Path
O = Path(__file__).resolve().parent; s = (O.parent / 'zwei-mamas/szene.js').read_text().replace('TY = 1.485, TX = .835', 'TY = 1.01, TX = .570'); T = lambda a, b: s[s.index(a):s.index(b)]
kopf = s[:s.index("  // ------------------------------------------------ Küche")].replace('/zwei-mamas/zeit.json', '/mach-nicht-auf/zeit.json').replace("'haar_mama',", "'haar_mama', 'kopf_du', 'haar_du',").replace("export async function bau", (O.parent / 'puppe.js').read_text() + "\nexport async function bau")
arme = T("  const ich = new T.Group()", "  const rtD = new T.WebGLRenderTarget").replace('F.jacke', '0x4a5a72'); bild = T("  // ------------------------------------------------ Bildaufbau", "  // ================================================== Regie").replace("float v=1.-.50*pow", "float v=1.-.42*pow").replace("t=r*.9076", "t=r*.7400")
(O / 'szene.js').write_text(kopf + (O / 'welt.js').read_text() + arme + bild + (O / 'regie.js').read_text())
