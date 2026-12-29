# THE CRAZY NEIGHBORHOOD – Die verrückte Nachbarschaft

Eigene Serie des Nutzers (Auftrag vom 2026-12-27). **Hier gelten nur diese Regeln**, nicht die von „Dein Hund will …“
(kein Markensatz, keine blauen Menschen, kein „Fertig ist sein …“, Musik ist erlaubt).

## Kern
- Normale Situation in einer Nachbarschaft kippt in nachvollziehbares, immer größeres Chaos. Jede Folge ist in sich verständlich, Figuren
  und Ereignisse dürfen weiterleben.
- Aufbau: Hook (0–5 s, ungewöhnliche Aussage, keine Begrüßung) → Ausgangslage (bis 20 s) → Eskalation (bis 40 s) → Chaos (bis 65 s)
  → Lösung (bis 85 s) → Twist. Mindestens drei verschiedene Probleme, eine clevere Lösung aus der Geschichte heraus, überraschendes Ende
  mit Vorfreude auf die nächste Folge. Eskalationsketten nie wiederholen.
- **80–110 Sekunden**, ideal um 90, niemals unter 60. Nicht strecken.
- Einfache Sprache, lebendige deutsche Erzählerstimme. Erzähler ist Norbert, der ruhige Nachbar, trocken und lustig (V), Stimme Helmut (V).

## Stil: hochwertiger, ausdrucksstarker 3D-Cartoon
- Echte 3D-Figuren mit ausdrucksstarken Gesichtern und Augen, eigenen Frisuren, Kleidern, Körperformen. Keine Strichmännchen, nichts Flaches,
  keine Low-Poly-Menschen. Figuren handeln und reagieren in jeder Einstellung.
- Detaillierte Umgebung passend zum Thema, nicht immer dieselbe Kulisse. Weiche Schatten, natürliche, lebendige, kontrollierte Farben,
  Materialien mit Struktur. Kein Neon, kein Plastikglanz, keine sterile KI-Optik.
- Filmische Kamera: Fahrten, Nahaufnahmen, Weite, Perspektivwechsel, immer für die Handlung.
- Stil über alle Folgen gleich.

## Figuren (genaues Aussehen: `assets/serie/figuren.json`, nie ohne Auftrag ändern)
| Figur | Rolle | Erkennungszeichen |
|---|---|---|
| Günther Grossmann | Visionär | Schnauzer, Tolle (Toupet!), Hawaiihemd, Socken in Sandalen |
| Regina Protz | Konkurrentin | hohe blonde Frisur, Perlen, beerenfarbener Blazer, weiße Villa |
| Basti Blum | Chaot | wilde rote Haare, große Ohren, senfgelber Pulli |
| Oma Elli Funke | Erfinderin | grauer Dutt, Schutzbrille, weißer Kittel, Werkstatt |
| Norbert Leise | Ruhiger, Erzähler | Halbglatze, runde Brille, grüne Weste, Teetasse |
| Herr Pfeil | Postbote | Kappe, gelbes Hemd |

## Technik
- `projekt.json` mit `"serie": "nachbarschaft"`. Muster: `projekte/009-kleiner-pool/bauplan.py`. Danach `python -m bcc weiter N`.
- Figuren und Mimik: `bcc/blender/cartoon.py` (POSEN, MIMIK), Regie über Aktion `spiel` (id, pos|weg, pose, mimik, schaut, gruppe).
  Dinge in die Hand: Gruppe `<figur>_hr`, aufrecht `<figur>_hra`, vor den Bauch `<figur>_brust`, auf den Kopf `<figur>_kopf`.
- Häuser, Fahrzeuge, Requisiten, Wasser: `bcc/blender/siedlung.py`. Regeln und Endkontrolle: `bcc/serie.py`.
- 1080×1920, H.264, 24 Bilder pro Sekunde (V), Untertitel höchstens 4 Wörter (V), Musik leise, Geräusche deutlich leiser als die Stimme.
- Vor dem Rendern Standbilder jeder Einstellung ansehen (Gesichter frei? Dinge richtig in der Hand? Kamera nicht verdeckt?).

## Folgen
1. „Mein Nachbar wollte nur einen kleinen Pool bauen“: Günther trifft das Wasserrohr, tauscht Wasser gegen Gärten, muss 14 Rasen mähen.
   Ende: Norbert hat den Pool für sich, Regina gräbt nachts einen „kleinen Keller“ (Vorlage für Folge 2).
