# Viral Story Engine

Aus einer Idee wird ein fertiges Hochkantvideo: Geschichte, Bewertung, Szenen, Bilder, Animation, Stimme, Geräusche, Musik, Untertitel, Schnitt. Du gibst jedes Video frei, bevor du es exportierst.

Die Anwendung verspricht keine Reichweite. Punkte und Auswertungen helfen beim Handwerk, mehr nicht.

## Starten

1. [Docker Desktop](https://www.docker.com) installieren und öffnen.
2. Doppelklick auf `start.command` (Mac) oder `start.bat` (Windows). Unter Linux: `./start.sh`. Der erste Start lädt einige Minuten.
3. <http://localhost:3000> öffnet sich.

Ohne Schlüssel läuft der ganze Ablauf kostenlos mit Testmaterial: Demo-Autor, gezeichnete Platzhalterbilder, Computerstimme.

## Echte Anbieter verbinden

Trage die Schlüssel in die Datei `.env` ein (beim ersten Start angelegt) und starte erneut. Unter **Einstellungen** siehst du, was verbunden ist.

| Schritt | Anbieter | Variable | Ohne Schlüssel |
|---|---|---|---|
| Ideen, Skript, Bewertung, Szenen | Claude | `ANTHROPIC_API_KEY` | Demo-Autor mit festen Bausteinen, bis etwa 110 Sekunden, nur Du-Perspektive |
| Bilder und Figuren | OpenAI | `OPENAI_API_KEY` | gezeichnete Platzhalter |
| Stimme | ElevenLabs | `ELEVENLABS_API_KEY` | Computerstimme (eSpeak NG) |
| Animation | lokal | keine | Kamerafahrt, Regen, Nebel, Feuer, Schnee, Licht: immer kostenlos |
| Bewegte Figuren | Runway, freiwillig | `RUNWAY_API_KEY` | lokale Animation |
| TikTok-Zahlen | TikTok Display API | `TIKTOK_ACCESS_TOKEN` | von Hand oder als CSV |

Nach dem Verbinden von ElevenLabs wählst du unter **Einstellungen → Stimmen** eine Stimme je Stimmtyp. Claude Opus 5.6 speichert Anfragen bei Anthropic 30 Tage. Für ein anderes Modell: `CLAUDE_MODEL`.

Bilder oder Clips aus Werkzeugen ohne API lädst du im Szenen-Editor hoch („Eigene Datei verwenden“).

## So entsteht ein Video

**Neue Story** → Genre und Länge wählen → fünf Ideen → eine auswählen. Skript, Bewertung und Szenen entstehen automatisch. Unter 75 Punkten wird bis zu dreimal überarbeitet, die beste Fassung bleibt. Danach **Video → Vorschau rendern** (kostenlos), **Video rendern**, ansehen, freigeben, exportieren.

## Kosten

- Vor jeder Produktion siehst du die Schätzung je Bereich und bestätigst eine Obergrenze. Wird sie erreicht, hält die Produktion an. Fertige Teile bleiben.
- Gleiche Eingaben erzeugen nie zweimal Kosten: Bilder, Stimme und Clips werden wiederverwendet.
- Die Preise in den Einstellungen sind Richtwerte. Maßgeblich ist die Rechnung des Anbieters. Nur Runway meldet den tatsächlichen Betrag zurück; bei den übrigen rechnet die Anwendung mit echtem Verbrauch mal eingestelltem Preis.

## Was die Anwendung nicht kann

- **Originalität** prüft sie nur gegen deine eigene Bibliothek und eine kleine Liste bekannter Figuren, nicht gegen das Internet.
- **Gleichbleibende Figuren** hängen vom Bildmodell ab. Referenzbilder helfen stark, garantieren aber nichts.
- **Hochladen zu TikTok** ist nicht eingebaut. Du exportierst das MP4 und lädst es selbst hoch.
- **KI-Kennzeichnung:** Prüfe vor dem Hochladen die aktuellen TikTok-Regeln für KI-Inhalte.

## Fehlerhilfe

| Meldung | Lösung |
|---|---|
| Der Server ist nicht erreichbar | `docker compose ps`, dann `docker compose logs api` |
| Die Auftragsverarbeitung ist nicht erreichbar | `docker compose restart redis worker` |
| Ein Auftrag stürzt ab | `docker compose logs worker`; ein neuer Start nutzt fertige Teile weiter |
| Anhalten | `docker compose down` (Daten bleiben) |

**Sicherung:** `docker compose exec db pg_dump -U vse vse > sicherung.sql`. Bilder und Videos liegen im Docker-Volume `viral-story-engine_media`.

## Entwicklung ohne Docker

Braucht Python 3.12+, Node 22, FFmpeg mit libass, PostgreSQL und auf Wunsch `espeak-ng`.

```bash
cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
```
```bash
export DATABASE_URL=postgresql+psycopg://vse:vse@localhost:5432/vse JOB_BACKEND=thread && .venv/bin/alembic upgrade head && .venv/bin/uvicorn app.main:app --reload
```
```bash
cd frontend && npm install && npm run dev
```

`JOB_BACKEND=thread` spart Redis und Celery. Tests brauchen keine Schlüssel und keine Datenbank:

```bash
cd backend && .venv/bin/python -m pytest -n auto
```

API-Dokumentation bei laufendem Backend: <http://localhost:8000/docs>. Aufbau und Erweiterung: [docs/ARCHITEKTUR.md](docs/ARCHITEKTUR.md). Schrift: Montserrat und Instrument Sans (SIL Open Font License).
