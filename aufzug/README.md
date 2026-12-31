# Der 13. Stock

Kurzfilm (92 s, 1080×1920) in 3D-Ich-Perspektive, gerendert mit three.js in Headless-Chromium.

| Datei | Inhalt |
|---|---|
| `plan.py` | Dialoge, Zeiten, Untertitel; schreibt `zeit.json` |
| `netze.py` | formt Köpfe, Haare, Kleidung, Hände nach `netz/` |
| `szene.js` | Kulisse, Figuren, Licht, Regie |
| `render.js` | rendert Einzelbilder nach `bilder/` |
| `ton.py`, `grafik.py` | Tonmischung; Untertitel und Endkarte |
| `schau.sh`, `fertig.sh` | Vorschaubogen; fertiges MP4 |
| `ton/*.mp3` | Sprachaufnahmen (ElevenLabs) |
| `nicht-aussteigen/` | zweites Video „Nicht aussteigen!“ mit eigenem Plan, Szene, Ton, Storyboard |
| `teil-2/` | „Der 13. Stock – Teil 2“ mit eigenem Plan, Szene, Ton, Storyboard |
| `zwei-mamas/` | „Zwei Mamas“ (Haus, Türkamera, Schrank) mit eigenem Plan, Szene, Ton, Storyboard |
| `zwei-mamas-test/` | Verworfene Testversion (Nutzer wählte V2): hell, lustiger, mit Schnitten und Musik (`regie.js`, `bau_szene.py`) |
| `drehbuch.py` | prüft `<name>/drehbuch.json` vor dem Rendern (Hook, offene Fragen, Karten, Ursache und Folge) |
| `kurve.py` | liest die Zuschauerkurve aus einem TikTok-Screenshot, Verlust je Szene |
| `toni/` | „Toni“ (Babyfon, wer ist der Babysitter?) mit eigener Kulisse (`welt.js`, `regie.js`) |
| `puppe.js` | Bewegungssystem für Figuren (Gehen, Knien, Greifen, Blick, Atmung), wird einmal simuliert |
| `klang.py`, `geraeusche/` | zentrale Geräusch-Verwaltung mit Prüfung, echte Aufnahmen |
| `zwei-mamas-2d/` | „Zwei Mamas“, Teil 2, korrigierte Fassung (Laufzyklus, natürliches Objektiv, durchgehender Ton, Spiegel), aktuelles Muster |
| `zwei-mamas-2c/` | „Zwei Mamas“, Teil 2 mit offenem Ende (sechs Orte, zwei Wendungen) |
| `zwei-mamas-2b/` | „Zwei Mamas“, Teil 2 mit Antwort 2 (Rausrennen), Anfang mit Auswahlkarten, Muster für Fortsetzungen |
| `zwei-mamas-2/` | „Zwei Mamas“, Teil 2 (Abschluss), nutzt Wohnung und Köpfe aus Teil 1 mit dem neuen Bewegungssystem |
| `beerdigung/` | „Meine Beerdigung“ (Krimi), Muster für eine ganz neue Welt mit drei Orten, Hemd und Krawatte über Eckpunktfarben (`anzug`) |
| `mach-nicht-auf/` | „Mach nicht auf“ (Betrug), Muster für ein Fernsehbild aus einer zweiten Kamera, Blick durch den Türspion, Countdown |
| `hundert/` | „Hundert“ (Verstecken), Muster für die Qualitätsregeln 3.0 |
| `erzaehler/` | „Der Erzähler“, nur Technik-Muster (**Theo**, Geschichte vom Nutzer abgelehnt): Comic-Kopf (`KopfC`), harte Schnitte (`SH_`), Schleife |
| `theo.js` | **Theo**, festes Modell für alle neuen Videos |
| `spiel/` | „Das längste Spiel der Welt“ (Theo gegen den Tod), aktuelles Muster: heller Park, Jahreszeiten, Menge, Requisiten |
| `messung.py` | Bewegung, Schnitte, Lautheit fremder Videos messen |

Voraussetzungen: Node mit `playwright` und Chromium, ffmpeg, Python mit `numpy`, `scipy`, `scikit-image`, `pillow`.

```bash
npm install
for f in ls du frau ls2 du2 frau2; do ffmpeg -y -i ton/$f.mp3 -ar 48000 -ac 1 ton/$f.wav; done
python plan.py && python ton.py && python grafik.py
for k in 0 1 2 3; do node render.js bilder teil:$k/4 & done; wait
bash fertig.sh
```
