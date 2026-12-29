# Architektur

```
Browser → Next.js (Oberfläche, Proxy /api) → FastAPI → PostgreSQL
                                               ↓ Auftrag
                                             Redis → Celery-Worker → Anbieter (Claude, OpenAI, Runway, ElevenLabs)
                                                          ↓
                                                    Medienordner (Bilder, Stimme, Clips, Videos)
```

Der Proxy hält das Zugriffstoken auf dem Server und lehnt Schreibzugriffe fremder Webseiten ab. Lange Arbeiten laufen nie in einer Webanfrage, sondern als Auftrag mit Fortschritt und Abbruch.

## Ordner

| Ort | Inhalt |
|---|---|
| `backend/app/story/` | Regelwerk (`framework.py`: Aufbau, Prompts) und Prüfung (`quality.py`: Regeln, Punkte, Originalität) |
| `backend/app/providers/` | je Anbieter eine Datei, gemeinsame Schnittstellen in `base.py`, Auswahl in `registry.py` |
| `backend/app/media/` | Kamera und Effekte, Klangsynthese, Mischung, Untertitel, Endschnitt |
| `backend/app/services/` | Abläufe: Schreiben, Produktion, Varianten, Auswertung, Aufträge, Ablage |
| `backend/app/api/` | HTTP-Endpunkte |
| `backend/app/brand.py` | visuelle Identität und Safe Zones |
| `frontend/app/`, `frontend/components/` | Seiten und Bausteine nach dem Muster von shadcn/ui |

## Datenmodell

- **stories**: Einstellungen, Skript, Bewertung, Originalität, Status, Videos. `series_id` und `part` verbinden Teile, `parent_id` und `relation` Kopien, Varianten, A/B-Tests.
- **scenes**: Zeiten, Text, Bild, Kamera, Licht, Geräusche, Bewegung, Übergang, Verweise auf Medien.
- **characters**: feste Beschreibung und Referenzbild. Fließen in jeden Bild-Prompt ein.
- **assets**: Dateien mit `cache_key` (Prüfsumme aller Eingaben). Gleicher Schlüssel heißt: wiederverwenden statt neu bezahlen.
- **jobs**, **cost_entries**, **templates**, **video_stats**, **settings** (nie Zugangsdaten).

## Produktion

`services/production.py`: Referenzen → Bilder → Stimme → Zeitplan → Clips → Mischung → Untertitel → Schnitt → Vorschaubild. Die Szenenlängen folgen der echten Stimme und liegen genau auf Einzelbildern. Jeder Schritt speichert sofort, ein neuer Start setzt fort. Der Vorschau-Modus setzt die Kostengrenze auf null und ersetzt Fehlendes durch kostenloses Material, das nicht als fertig gilt.

## Bewertung

Acht Merkmale von 0 bis 10 vergibt ein eigener Claude-Aufruf, der den Text nicht geschrieben hat. Die Summe wird auf 100 umgerechnet. Je messbarem Regelverstoß (Hook zu lang, Abschnitt fehlt, Satz doppelt, falsche Länge) gibt es 4 Punkte Abzug, höchstens 20.

## Einen Anbieter ergänzen

1. Klasse aus `providers/base.py` erfüllen, zum Beispiel `ImageProvider.generate`.
2. In `providers/registry.py` in `PROVIDERS`, `LABEL` und `status()` eintragen, Schlüssel in `config.py`.
3. In `services/production.py` `_model()` ergänzen, damit ein Modellwechsel den Zwischenspeicher ungültig macht.
4. Test mit nachgebauter Antwort in `tests/test_providers.py`.

Die Oberfläche zeigt neue Anbieter ohne weitere Änderung an.

## Datenbank ändern

Modell in `models.py` ändern, dann `alembic revision --autogenerate -m "…"` und die Datei prüfen. Docker spielt Migrationen beim Start ein.
