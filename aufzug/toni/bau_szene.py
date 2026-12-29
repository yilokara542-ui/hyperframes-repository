"""Figurenbau, Arme und Zeichenstil aus ../zwei-mamas/szene.js, dazu eigene Kulisse (welt.js) und Regie (regie.js) -> szene.js"""
from pathlib import Path
O = Path(__file__).resolve().parent; s = (O.parent / 'zwei-mamas/szene.js').read_text(); T = lambda a, b: s[s.index(a):s.index(b)]
kopf = s[:s.index("  // ------------------------------------------------ Küche")].replace('/zwei-mamas/zeit.json', '/toni/zeit.json').replace("'kopf_frau', 'haar_frau'", "'kopf_frau', 'kopf_du', 'haar_du', 'haar_frau'").replace("wand: mat(0xb9a98a)", "wand: mat(0xa9b0a6)")
mia = T("  function machMia()", "  const kM = machMama()"); arme = T("  const ich = new T.Group()", "  const rtD = new T.WebGLRenderTarget"); bild = T("  // ------------------------------------------------ Bildaufbau", "  // ================================================== Regie").replace("float v=1.-.50*pow", "float v=1.-.42*pow")
(O / 'szene.js').write_text(kopf + (O / 'welt.js').read_text().replace('//MIA//', mia).replace('//ARME//', arme) + bild + (O / 'regie.js').read_text())
