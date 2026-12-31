"""Setzt szene.js zusammen: Zeichenstil (../zwei-mamas/szene.js), Bewegung (../puppe.js), Theo (../theo.js), Kulisse (welt.js), Regie (regie.js)"""
from pathlib import Path
O = Path(__file__).resolve().parent; s = (O.parent / 'zwei-mamas/szene.js').read_text().replace('TY = 1.485, TX = .835', 'TY = 1.01, TX = .570'); T = lambda a, b: s[s.index(a):s.index(b)]
kopf = s[:s.index("  // ------------------------------------------------ Küche")].replace('/zwei-mamas/zeit.json', '/spiel/zeit.json').replace("export async function bau", (O.parent / 'puppe.js').read_text() + "\nexport async function bau")
bild = T("  // ------------------------------------------------ Bildaufbau", "  // ================================================== Regie").replace("float v=1.-.50*pow", "float v=1.-.22*pow").replace("t=r*.9076", "t=r*.7400").replace("PerspectiveCamera(2 * Math.atan(TY) * 180 / Math.PI, TX / TY, .03, 30)", "PerspectiveCamera(2 * Math.atan(TY) * 180 / Math.PI, TX / TY, .05, 60)").replace(".03*30./(30.-z*(30.-.03))", ".05*60./(60.-z*(60.-.05))")
w = (O / 'welt.js').read_text()
(O / 'szene.js').write_text(kopf + w.replace('  //THEO', (O.parent / 'theo.js').read_text()) + bild + (O / 'regie.js').read_text())
