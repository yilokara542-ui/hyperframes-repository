# „Dein Hund will …“ – Videosystem

Aus einem absurden Hundewunsch entsteht ein fertiges deutsches TikTok-Video (1080×1920, 30 FPS, 70–80 s): Geschichte aus Problemen und Lösungen, sichtbarer Bau in 3D, schnelles Voiceover, Untertitel, Geräusche und Qualitätskontrolle.

## Benutzung

```bash
python -m bcc neu "Dein Hund will ein Trampolin über den Wolken"
```

Ohne Wunsch (`python -m bcc neu`) denkt sich das System mehrere aus, bewertet sie und nimmt den stärksten. Das fertige Video liegt danach in `export/`.

| Befehl | Wirkung |
|---|---|
| `python -m bcc ideen 8` | neue Wünsche entwickeln und bewerten |
| `python -m bcc skript ["Wunsch"]` | Geschichte und Bauplan mit automatischer Sichtprüfung |
| `python -m bcc vorschau 3` | Kontaktbögen: drei Bilder je Einstellung |
| `python -m bcc verbessern 3` | weitere Sichtprüfung: die KI sieht die Probebilder an und bessert nach |
| `python -m bcc weiter 3` | Projekt 3 fertigstellen oder nach einem Abbruch fortsetzen |
| `python -m bcc pruefen 3` | nur Qualitätskontrolle und Export |
| `python -m bcc umgebung` | zeigt, was installiert ist und was fehlt |
| `python -m bcc stadt "Thema"` | altes Stadt-Format |

Empfehlung: erst `skript`, dann `vorschau` ansehen, `projekt.json` nachbessern, dann `weiter`.

## Einrichtung

Benötigt: Python 3.13, FFmpeg mit libass. Blender kommt als Python-Modul `bpy` mit.

```bash
python3.13 -m venv .venv
```
```bash
.venv/bin/pip install -r requirements.txt
```
```bash
cp .env.example .env
```

| Dienst | Wofür | Ohne ihn |
|---|---|---|
| Claude-CLI (Claude-Abo) oder `ANTHROPIC_API_KEY` | Idee, Geschichte, Bauplan und Sichtprüfung | `projekt.json` selbst schreiben |
| `ELEVENLABS_API_KEY` | Voiceover mit der Markenstimme Helmut | Claude erzeugt es über den ElevenLabs-Connector und legt `stimme.mp3` und `woerter_roh.json` in `audio/` ab |

## Renderzeit

Ohne Grafikkarte dauert ein Video auf vier Prozessorkernen gut eine Stunde (intern 720×1280, danach hochgerechnet). Mit Grafikkarte in `config.yaml`: `gpu: OPTIX` (oder `METAL`, `HIP`), `breite: 1080`, `hoehe: 1920`, `proben_bau: 48`, `prozesse_bau: 1`.

## So hängt alles zusammen

1. `skript_bau.py`: Ideen, Bewertung, Geschichte, Bauplan (`projekt.json`). Verstöße gegen `regeln.py` gehen automatisch zur Korrektur zurück.
2. `stimme.py`: Voiceover mit Zeit je Wort. Daraus entsteht `audio/zeitplan.json`.
3. `blender/bauwelt.py`: eine durchgehende 3D-Welt mit einer Zeitachse. Jede Aktion nennt ein Wort (`"wort": "kippt"`) und startet genau dann. Jedes Teil existiert nur einmal, deshalb passen alle Einstellungen zusammen.
4. `blender/pruefe_bau.py`: prüft vor dem Rendern Kamera, Hund, leeren Anfang und vollständiges Ende.
5. `rendern.py`, `ton.py`, `untertitel.py`, `schnitt.py`: Bilder, Geräusche, Untertitel, Schnitt.
6. `pruefung.py`: Story, Animation, Audio, Schnitt, Technik. Nur bestandene Videos landen in `export/`.

| Datei | Hier erweitern |
|---|---|
| `blender/teile.py` | neue Bauteile (eine Funktion plus Eintrag in `FORMEN`), Farben |
| `blender/bauwelt.py` | Umgebungen, Lichtstimmungen, Aktionen (`_a_name`) |
| `blender/hund.py`, `figuren.py` | Hund und blaue Menschen |
| `blender/farbwelten.py` | Farbpaletten je Umgebung; `farben` in projekt.json für einzelne Geschichten |
| `config.yaml` | Marke, Stimme, Tempo, Untertitel, Renderqualität |

Muster für einen handverlesenen Bauplan: `projekte/002-whirlpool-eisberg/bauplan.py`.

## Grenzen der Qualitätskontrolle

Aufbau, Tempo, Synchronität, Kamera, Farben, Format und Bildfehler werden gemessen. Ob eine Geschichte lustig ist und packt, musst du selbst beurteilen.
