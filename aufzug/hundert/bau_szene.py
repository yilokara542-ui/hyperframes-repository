"""Setzt szene.js zusammen: Grundbausteine und Zeichenstil (../zwei-mamas/szene.js), Bewegungssystem (../puppe.js), Kulisse (welt.js), Regie (regie.js)"""
from pathlib import Path
O = Path(__file__).resolve().parent; s = (O.parent / 'zwei-mamas/szene.js').read_text(); T = lambda a, b: s[s.index(a):s.index(b)]
kopf = s[:s.index("export async function bau")] + (O.parent / 'puppe.js').read_text() + '\n' + T("export async function bau", "  // ------------------------------------------------ Küche").replace('/zwei-mamas/zeit.json', '/hundert/zeit.json').replace("'kopf_frau', 'haar_frau'", "'kopf_frau', 'kopf_du', 'haar_du', 'haar_frau'")
arme = T("  const ich = new T.Group()", "  const rtD = new T.WebGLRenderTarget"); bild = T("  // ------------------------------------------------ Bildaufbau", "  // ================================================== Regie").replace("float v=1.-.50*pow", "float v=1.-.40*pow")
(O / 'szene.js').write_text(kopf + (O / 'welt.js').read_text().replace('//ARME//', arme) + bild + (O / 'regie.js').read_text())
