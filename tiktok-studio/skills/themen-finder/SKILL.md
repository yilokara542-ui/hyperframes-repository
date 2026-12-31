---
name: themen-finder
description: Findet selbstständig abwechslungsreiche virale Themen für die TikTok-Videos des Nutzers (Wer lügt, Kriminalfall, Rätsel, Horror, Betrug, Familiengeheimnis, Überleben) und prüft sie mit einem geeichten Test, bevor ein Video entsteht. Immer verwenden, wenn ein neues Thema, eine Idee, ein Hook oder ein Plottwist gesucht wird, wenn der Nutzer „mach ein neues Video“ ohne Thema sagt, TikTok-Links oder Accounts zum Analysieren schickt oder fragt, warum Videos viral gehen.
---

# Themen-Finder

Ziel des Nutzers: selbstständig starke Themen wählen, **abwechslungsreich, nicht immer Horror**. Entscheidend sind starke erste Sekunden, Spannung, die immer weiter steigt, und ein sehr guter Plottwist. Danach folgt die Produktion im **Format „Erzähler-Duell“** (`../tiktok-video-regeln/references/erzaehler-duell.md`): Hauptfigur ist **immer Theo** (`../tiktok-video-regeln/references/theo.md`), er erlebt jedes Mal eine **ganz neue Geschichte an einem neuen Ort**. Der Erzähler ist nur eine Stimme und nie Teil der Handlung. Jede Idee muss zu ihm passen. Technik, Ton und Verständlichkeit weiter nach `../tiktok-video-regeln/references/horror.md`.

**Ein Video erst bauen, wenn der Nutzer es verlangt.** Sagt er „nur analysieren“, enden die Schritte bei 6.

## Ablauf
1. **Immer zuerst analysieren (Vorgabe des Nutzers):** beste und schlechteste Videos der Vorbild-Accounts vergleichen, neueste zuerst. Vorbilder: @levrai_nox (Analyse in `references/analyse-levrai-nox.md`, wichtigstes Vorbild für Figur, Witz und Gespräch mit dem Erzähler), **@shortscreepypastas** (`references/analyse-shortscreepypastas.md`, Vorbild für Ideen: ein Monster, eine Regel, das Kind dreht sie um), @survialinstinctsi, @exodus.story (deutsch, unsere Zielgruppe), @taraminds. Schickt er neue Links, kommen sie dazu.
   - Kurzlink auflösen: `curl -o /dev/null -w '%{redirect_url}' https://www.tiktok.com/t/<code>/` (vm.tiktok.com ist gesperrt).
   - Zahlen: `python werkzeug/recherche.py <account> …`. Zählt ist der **Faktor zum Median des Accounts**, nicht die nackte Zahl.
   - Je 3–5 Gewinner und Verlierer **aus demselben Zeitraum** ansehen: erste 6 s in Bildern, ganzer Text, Länge, Schnitte. Fortsetzungen nicht mit neuen Geschichten vergleichen.
   - Fragen: Worin unterscheiden sie sich wirklich? Welcher Verlierer hatte fast dasselbe Thema, und was war anders?
   - Neue Erkenntnisse in `references/account-analyse.md`, neue Datenpunkte in `references/eichung.json` eintragen.
2. **Breit suchen:** Websuche (`allowed_domains: tiktok.com`) in mindestens vier Genres, dazu aktuelle Ereignisse und Jahreszeit. Trend-Blogs sind nur Hinweise, echte Aufrufzahlen zählen.
3. **Mindestens 10 eigene Ideen** aus mindestens vier Genres in `themen.json`. Vom Vorbild nur den **Motor** übernehmen, nie Handlung, Figuren, Sätze oder Titel. Per Websuche prüfen, ob es die Geschichte schon gibt, Treffer in `aehnlich` eintragen.
4. **Test:** `python werkzeug/themen_test.py themen.json`. Jeder Punkt braucht einen Beleg. Ehrlich bewerten: im Zweifel die niedrigere Zahl. Durchgefallene überarbeiten oder streichen, nie Punkte hochsetzen, damit es passt.
5. **Zweiter Blick, ohne Punkte:** Würde ich selbst weiterschauen? Kann ich es in einem Satz weitererzählen? Verstehe ich die Wendung sofort? Ergibt jede Handlung Sinn?
6. **Empfehlung:** die drei besten mit Satz, erster Sekunde, Spannungstreppe, Wendung und dem Grund, warum Leute es anschauen. Eine klar empfehlen. Genre der letzten zwei Videos meiden (`zuletzt_genres`).
7. **Nach dem Bauen:** Video in `references/verlauf.json` eintragen.
8. **Nach dem Posten:** Kurve mit `aufzug/kurve.py` auswerten, Ergebnis unter `eigene` in `eichung.json` eintragen, Regeln anpassen.

## Was ein Thema stark macht (7 Kriterien, je 0–2, mindestens 11 von 14)
| Kriterium | 2 Punkte, wenn … |
|---|---|
| satz | ein Widerspruch in höchstens 16 Wörtern („Mein Mann schreibt mir. Er liegt neben mir.“) |
| gegner | ein Mensch oder Wesen mit Absicht da ist, keine Katastrophe |
| falle | man nicht einfach weggehen kann |
| naehe | es dein Kind, deine Familie oder dich trifft |
| beweis | ein Gegenstand es zeigt (Handy, Plakat, Schlüssel) |
| klar | niemand Politik, Orte oder Regeln erklärt bekommen muss |
| mitdenken | der Zuschauer etwas entschlüsselt oder mehr weiß als der Gegner |

**Nie wiederholen:** `references/verlauf.json` listet alle Videos. Ort, Spielidee und Wendungsart müssen neu sein, die Gegnerart anders als in den letzten drei. Ideen, die zu Hause bei Nacht spielen, meiden.

**Zusätzlich im Format Erzähler-Duell** (`"format": "duell"`, Feld `duell`): `"erzaehler": "nur_stimme"`, `ort`, `gegner`, `spielidee`, `wendung`, `umsetzung`, **`regel_umgedreht`** (Der Gegner kann genau eine Sache, Theo schlägt ihn damit), klare falsche Priorität der Hauptfigur, zwei bis vier kurze Wortwechsel mit Rede und Antwort, drei Übertreibungen, eine ernste Stelle, ein Rückgriff, eine Schleife. Grund: Ein gleich gutes Thema hatte beim Vorbild mit ängstlicher Figur 91.000 Aufrufe, mit frecher Figur 171.000 bis 1,8 Mio.

## Harte Regeln
- **Hook:** erster Satz höchstens 9 Wörter, Figur groß im Bild, genau eine Frage, ohne Ton verständlich. Kein Titel, kein „Teil 1“, kein „Würdest du …?“ am Anfang.
- **Treppe:** mindestens 5 Stufen, jede schlimmer als die davor, Höhepunkt ganz am Ende.
- **Wendung:** in einem Satz erklärbar, mindestens 2 sichtbare Hinweise vorher, höchstens 2 von 5 erraten sie, sie verändert, was das erste Bild bedeutet. Letztes Bild öffnet eine neue Frage, kein Happy End.
- **Machbar:** 2–6 Orte, höchstens 5 Figuren.
- **Keine echten Opfer, Täter oder Fälle.** Kriminalfälle sind immer erfunden, das steht auch in der Beschreibung.
- Der Test sortiert Schwaches aus. **Er garantiert keine Aufrufe**, das dem Nutzer auch so sagen.

Motoren, Genres und Belege: `references/account-analyse.md`. Aktuelle Ideen: `themen.json`.
