"""Setzt szene.js zusammen: dieselbe Wohnung und derselbe Zeichenstil wie Teil 1 (../zwei-mamas/szene.js), Bewegungssystem (../puppe.js), Falltür und Figuren (welt.js), Regie (regie.js)"""
from pathlib import Path
O = Path(__file__).resolve().parent; s = (O.parent / 'zwei-mamas/szene.js').read_text(); T = lambda a, b: s[s.index(a):s.index(b)]
kopf = s[:s.index("  // ------------------------------------------------ Küche")].replace('/zwei-mamas/zeit.json', '/zwei-mamas-2b/zeit.json').replace("export async function bau", (O.parent / 'puppe.js').read_text() + "\nexport async function bau")
wohnung = T("  // ------------------------------------------------ Küche", "  // ------------------------------------------------ Figuren")
alt = "box(fl, 2.2, .06, 3.9, m.boden2, 0, -.03, 3.28); box(fl, .95, .012, 2.7, mat(0x8a3a34), 0, .006, 3.2);"; assert alt in wohnung                    # Boden mit Öffnung für die Falltür
wohnung = wohnung.replace(alt, "for (const [w, d, x, z] of [[.6, 3.9, -.80, 3.28], [.6, 3.9, .80, 3.28], [1.0, .59, 0, 1.625], [1.0, 2.45, 0, 4.005]]) box(fl, w, .06, d, m.boden2, x, -.03, z);")
arme = T("  const ich = new T.Group()", "  const rtD = new T.WebGLRenderTarget"); licht = T("  // ------------------------------------------------ Licht", "  // ------------------------------------------------ Bildaufbau"); bild = T("  // ------------------------------------------------ Bildaufbau", "  // ================================================== Regie").replace("float v=1.-.50*pow", "float v=1.-.42*pow")
(O / 'szene.js').write_text(kopf + wohnung + (O / 'welt.js').read_text() + arme + licht + bild + (O / 'regie.js').read_text())
