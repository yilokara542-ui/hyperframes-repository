---
name: tiktok-video-regeln
description: Alle Regeln für die TikTok-Videos des Nutzers im Format „Erzähler-Duell“ (Story-Videos mit der festen Hauptfigur Theo) und „Dein Hund will …“ (faceless 3D-Bau-Geschichten auf Deutsch, absurde Wünsche eines Hundes, Problem und Lösung, sichtbarer Baufortschritt). Immer zuerst lesen, wenn es um ein Video, Thema, Skript, Hook, Voiceover, Untertitel, Storyboard, Blender-Szene oder Render für diesen Account geht. Gilt auch für die Serie THE CRAZY NEIGHBORHOOD / „Die verrückte Nachbarschaft“ (3D-Cartoon-Comedy). Ebenso immer verwenden, wenn der Nutzer Feedback zu einem Video oder Entwurf gibt ("zu langsam", "Untertitel größer", "mach das immer so", "das gefällt mir"), damit es hier als Regel gespeichert wird.
---

# Video-Regeln

**Hauptfigur in jedem neuen Video: Theo** (6, Braids, Goldkette, kleiner Gangster). Zuerst `references/theo.md` lesen, nie eine andere Hauptfigur erfinden.

**Drei Formate.** Story-Videos (Horror, Krimi, Rätsel, Wer lügt …): **zuerst** `references/erzaehler-duell.md` (Standard seit 31.12.2026: Theo ist sichtbar, der Erzähler ist **nur eine Stimme** und nie Teil der Handlung, jedes Video hat neuen Ort, neue Geschichte und neue Umsetzung), dazu `references/horror.md` für Technik und Ton. Thema mit dem Skill `themen-finder` wählen. THE CRAZY NEIGHBORHOOD (verrückte Nachbarschaft, Günther, Regina, Norbert …): **nur**
`references/nachbarschaft.md` lesen und befolgen. Alles hier unten gilt für „Dein Hund will …“.

Rangfolge bei Widerspruch: neuestes Nutzer-Feedback > ältere Nutzer-Vorgaben > Werte aus den Referenzen.
Mit (V) markierte Punkte sind Vorschläge oder Referenzwerte, keine Vorgaben des Nutzers.

## Unverhandelbar
1. Jedes Video beginnt mit **„Dein Hund will [absurder Wunsch].“** Der zweite Satz beginnt mit **„Also“** und nennt
   sofort die **erste sichtbare Handlung**: „Also gräbst du einen tiefen Schacht in den Rasen …“. Den leeren Satz
   „Also baust du ihm einen/ihn“ gibt es **nicht mehr**, das Bild zeigt ab „Also“ schon die Arbeit. Nie Bruder, Katze,
   Freund, „Stell dir vor“ oder „Was wäre, wenn“. Pronomen grammatisch richtig wählen.
   Gibt der Nutzer den Themensatz selbst vor („Dein Hund klaut aus Versehen …“), beginnt das Video genau damit (`einstieg`).
   Jedes Video endet mit dem Satz **„Fertig ist sein/seine [Wunsch].“**, zum Beispiel „Fertig ist sein Whirlpool.“
   Davor kein anderer Satz mit „Fertig ist“.
2. Am Anfang steht **nichts** vom Wunschobjekt. Passende Umgebung mit freier Baufläche, Hund, Baubeginn. Vollständig zu sehen ist es erst im
   Finale. Der Einstieg zeigt trotzdem sofort, worum es geht: kleines bewegtes Modell, dann eine leuchtende Planlinie im
   Gelände. Keine Landschaftstotale (Kamera höchstens 45 m entfernt).
3. Der Zuschauer sieht die **gesamte Entstehung** in mindestens 7 klar getrennten Bauphasen: Fundament, Stützen, erste
   Teile, großer Abschnitt, Verbindung, letztes Teil, Test. Nie große Teile auf einmal. **Fertige Teile bleiben stehen**
   und werden nie ausgetauscht. Jede Lösung wird im Bild montiert.
   Reihenfolge logisch halten: Tragende Teile zuerst, Seile erst, wenn das Teil da ist, das sie halten. Erde und Schatten
   liegen immer am Boden, nichts hängt oder schwebt ohne Grund in der Luft.
4. Kette: Wunsch → Bau → Problem → Lösung → Problem → Lösung → … → Extras → fertiges Objekt. **Drei bis
   fünf** überraschende, lustige Probleme aus der eigenen Welt der Bauidee (siehe „Probleme und Lösungen“). Auf jedes folgt
   **direkt** die Lösung, sichtbar umgesetzt. Nie dieselbe Kette wiederholen.
5. Alles auf **Deutsch**: Stimme, Untertitel, Titel, Beschreibung.
6. **1080×1920, 30 fps, MP4, immer 70 bis 80 Sekunden** (Vorgabe des Nutzers, Ziel rund 74 s, 235–255 Wörter, meist 5 Probleme), keine schwarzen Ränder.
7. Menschen sind **blau**, nie schwarze Silhouetten. Blau kommt an Bauteilen nicht vor.
8. Referenzvideos nur als Orientierung für Tempo und Dramaturgie. Keine Geschichten, Figuren oder Sprüche übernehmen
   (kein „Herzlichen Glückwunsch“, kein „Nur Spaß“, kein verzinkter Stahl).

## Was bei erfolgreichen Vorbildern wirkt (Analyse @survialinstinctsi, 44 Videos, vom Nutzer als Maßstab gesetzt)
- Ein Satz mit eingebautem Widerspruch, der allein schon „Wie geht das aus?“ auslöst. Nur eine Idee, keine zweite Hintergrundgeschichte.
- Eine offene Frage gleich zu Beginn („Warum er das will, verrät er nicht.“), aufgelöst erst in den letzten Sekunden. Im ersten Bild darf ein kleiner Hinweis stecken.
- Kein Textkasten im Einstieg. Jede Lösung löst das nächste Problem aus. Ruhiges, nicht überladenes Bild, kleine Untertitel.
- Muster: `projekte/010-hotel-fuer-einbrecher/bauplan.py`; Bausteine in `bcc/blender/hotel.py`, Figur `dieb` (Mütze und Maske) in `figuren.py`.

## Ideen
- Vor jedem Video mehrere Wünsche entwickeln und bewerten: Interesse, Bildstärke, Zahl der Probleme, Kreativität der
  Lösungen, Finale, Unterhaltung. Die stärkste nehmen, Themen nicht wiederholen.
- Der Wunsch muss sofort „Wie soll das funktionieren?“ auslösen: absurd, fantastisch, Dinge kombinieren, die nicht
  zusammengehören. Keine Standardhäuser.

## Muster „Echtes Bauwerk“ (wenn der Nutzer Architektur-Videos als Vorlage schickt)
- Aus einem kleinen Alltagswunsch des Hundes wird Schritt für Schritt ein **echtes, berühmtes Bauwerk**. Der Name fällt erst kurz vor
  Schluss („Du hast gerade die Elbphilharmonie in Hamburg gebaut, 110 Meter hoch.“), danach der feste Schlusssatz.
- Jede Lösung gibt es am echten Gebäude wirklich, Zahlen stimmen (in `fakten` festhalten). Eigene Gebäude wählen, nie die der Vorlage.
- Takt der Vorlagen: alle 4–5 s „Doch …“ oder „Also …“, rund 230 Wörter, 72–78 s. Das Gebäude formt sich in fast jeder Einstellung
  sichtbar um: aufstapeln, hochziehen, verbiegen, anheben, aufschneiden (Formziele, z. B. `glashaut` und `wellendach`).
- Ein Rückgriff am Ende auf das erste Problem (das Schiff hupt wieder, drinnen hört es keiner).
- Untertitel höchstens 3 Wörter (`untertitel_woerter: 3`). Alle anderen Regeln bleiben. Muster: `projekte/008-konzert-im-hafen/bauplan.py`,
  Bausteine für Hafen und Saal in `bcc/blender/hafen.py`, Innenlicht über `lampen` in projekt.json.

## Probleme und Lösungen
- **Pflicht vor jedem Skript:** Bauidee analysieren, mindestens 8 verschiedene Probleme mit je einer kreativen Lösung
  entwickeln (`problemideen` in projekt.json), die 3–5 besten wählen, jede andere Art (Tier, Hund, Pflanze, Wasser, Technik,
  Nachbar ...), nach steigender Spannung ordnen, erst dann den Sprechertext schreiben. `pruefe_probleme` prüft das.
- Fragen: Wer lebt dort? Was wächst dort? Was stellt der Hund an? Was passiert darüber, darunter, nebenan? Unter der Erde
  andere Probleme als im Dschungel, unter Wasser oder auf den Wolken. Nichts aus früheren Videos wiederholen.
- Standardprobleme (Regen, Sturm, Boden, zu schwer, wackelt, Wand fällt um) höchstens einmal je Video.
- Lösungen machen das Bauwerk besser: Hindernis einbauen, Tier zum Mitarbeiter machen, umleiten, neue Funktion geben.
  Verstärkung, Streben oder Seile höchstens einmal. Ideal: Jede Lösung löst das nächste Problem aus.
- Problem ohne Ton verständlich: Auslöser, Ereignis groß im Bild, Folge. Danach ohne Umweg die Lösung.
- Humor entsteht in der Animation (Maulwurf mit Helm, Zwerg steht nach dem Absturz noch auf dem Beet), nie durch Sprüche.
- Alle paar Sekunden etwas Neues. Orientierung: 0–5 s Wunsch, 5–23 s Bau, Problem 1, Lösung, 23–50 s weitere Paare, dann Finale.

## Sprache und Stimme
- **Informieren, nicht erzählen**: was gebaut wird, welches Problem auftritt, welche Lösung kommt. Sachlich, unterhaltsam,
  wie ein Erklärvideo über Architektur, nie wie eine Kindergeschichte. Jeder Satz = ein sichtbares Ereignis.
  Gut: „Deshalb verlängerst du die Stützen auf 20 Meter.“ Schlecht: „Zum Glück hast du eine tolle Idee.“
- Verboten: zum Glück, leider, blöd nur, plötzlich, einfach, endlich, sofort, richtig cool, wunderschön, freut sich,
  „Jetzt kommt das Beste“, „Und dein Hund?“ (Sperrliste `FUELL` in `bcc/regeln.py`).
- Klare Verben und konkrete Angaben (Material, runde Maße, die zum Bild passen). Übergänge abwechseln.
- **Einfache Wörter**, die jedes Kind versteht, keine Fachwörter: „Du machst ein Loch ins Eis“ statt „Du fräst ein Becken“,
  Arme statt Ausleger, Maschine statt Wärmepumpe, großes Schiff statt Frachter.
- Schnell und gehetzt: mindestens 195 Wörter pro Minute. Mehr Länge heißt mehr Handlung, nie mehr Pausen.
- ElevenLabs „Helmut“, voice_id `JiW03c2Gt43XNUQAumRP`, keine andere. Modell `eleven_v4`, stability 0.4, similarity 0.85,
  Regie im Text: `[speaking extremely fast] [rushed]` am Anfang und alle paar Sätze neu. **Nie die fertige Datei
  beschleunigen.** Gemessen: rund 205 Wörter pro Minute.

## Umgebung: jedes Thema bekommt seine eigene Welt
- **Nie automatisch eine grüne Wiese.** Zuerst überlegen: Wo würde die Geschichte wirklich spielen? Welche Gebäude, Straßen,
  Gegenstände gehören dazu? Welche Orte braucht die Handlung? Wie macht der Ort die Geschichte interessanter?
- Zuschauer erkennen sofort, wo sie sind und warum der Ort passt. Mehrere Schauplätze, wenn die Handlung sie braucht, aber
  **räumlich zusammenhängend**; derselbe Ort sieht immer gleich aus.
- Glaubwürdige Details (mindestens 4 je Ort), Hintergrund nie leer oder künstlich, aber auch nicht überladen.
- **Umgebungsplanung vor dem Rendern** für jede Szene: Feld `umgebungsplan` in projekt.json (warum, orte, szenen). Dieselben
  Schauplätze wie in einem früheren Video werden abgelehnt (`pruefe_umgebung`).
- Beispiele des Nutzers, nicht nur kopieren: Nachbar → Einfamilienhäuser, gemeinsame Straße, Vorgärten; Freizeitpark → Insel mit
  Strand und Hafen; geheimer Keller → Wohnhaus, Treppenhaus, Kellerräume; Baumhaus → Garten mit großen Bäumen und Haus.
- Bausteine in `bcc/blender/ort.py` (Wohnhaus, Scheune, Hecke, Bodenflächen für Straße, Hof, Feld …), fehlende neu bauen.

## Bild und Animation
- **Verrückte Handlung in normaler Umgebung.** Die Story darf völlig übertrieben sein, Bild und Animation bleiben schlicht
  und natürlich. Schlicht heißt nicht langweilig.
- **Farben: 70 % natürlich und neutral, 20 % dezente Akzente, 10 % stärkere Farbe** für das wichtigste Objekt (z. B. rotes Auto).
  Gras wie echtes Gras, Himmel natürlich blau, Häuser in normalen Farben (Putz, Weiß, Ziegel, Grau). Verboten: Neon,
  übersättigt, Regenbogen, Spielzeugwelt, Mobile-Game-Optik, Farbfilter, starke Glanz- oder Leuchteffekte.
- Weiches Tageslicht, natürliche Schatten, matte bis leicht glänzende Materialien, kein Plastik-Look. Gras, Himmel, Licht und
  Bildkorrektur sind für alle Videos gleich eingestellt (`farbwelten.py`, `teile.py`), das ist die gemeinsame Handschrift.
- Figuren: einfach, sympathisch, natürliche Proportionen, schlichtes Gesicht. Keine unnötigen Accessoires oder Farbwechsel.
- Keine unnötigen Effekte, keine überladenen Hintergründe.
- Eine durchgehende Welt: Teile, Farben, Figuren und Positionen bleiben über das ganze Video gleich.
- Bauwerk hebt sich klar von der Umgebung ab, durch Material und Helligkeit (Holz, Beton, Stahl, Weiß), nicht durch bunte Farben.
- Nichts direkt vor der Kamera (Pfosten, Seile, Vögel). Jede Kamerabewegung zeigt etwas Neues.
- Bauteile kommen sichtbar an ihren Platz (fallen, wachsen, einschieben, aufklappen).
- Ereignis im Bild genau beim gesprochenen Wort.
- Der Hund ist die Markenfigur: weiß, karamellbraune Schlappohren, Fleck über einem Auge, rotes Halsband. Immer dasselbe
  Modell, im ersten und letzten Bild, dazwischen in sinnvollen Momenten; Hauptattraktion bleibt das Bauwerk. (V: Größe 1,9)
- „Du“ bist der blaue Bauherr. (V)

## Kamera und Schnitt
- 28–40 Einstellungen, im Schnitt rund 2 s, harte Schnitte. Jede zeigt etwas Neues aus einer anderen Perspektive. (Takt: V)
- **Ruhige, gut lesbare Einstellungen:** Nahaufnahme bei wichtigen Ereignissen, Weitwinkel für den Überblick. Drehung und Zoom sind
  automatisch auf ein Viertel gedämpft; `"bewegt": true` nur, wenn die Fahrt die Handlung unterstützt. Keine unnötigen Zooms.
- Finale bei hellem Tageslicht: erst die Gesamtansicht, dann erlebt der Hund das fertige Objekt in kurzen, schnellen Einstellungen, dann der feste Schlusssatz, sonst keine Abmoderation.
- **Langes Ende:** Nach dem Schlusssatz läuft das **letzte Bild einfach weiter**, mindestens 5 s und bis das Video mindestens 70 s
  lang ist. Nichts Neues zeigen, keine zusätzlichen Szenen: ruhige Kamerafahrt zurück, Wasser und Figuren bewegen sich weiter.

## Untertitel
- Weiß, Montserrat ExtraBold, dezenter Schatten, zentriert, 500 px über dem unteren Rand, synchron.
- Höchstens 6–9 Wörter pro Einblendung (eingestellt: 5, 68 px, wegen des Tempos).

## Ton (V)
- **Keine Hintergrundmusik** (Vorgabe des Nutzers). Nur Stimme, dazu ein Geräusch zu jedem Ereignis und leise Umgebung.
  Geräusche deutlich leiser als die Stimme; Dauergeräusche (Schiff, Wasser, Motor) nur ganz leise.
- −14 LUFS, Spitzen unter −1 dBTP.

## Ablauf: Produktionssystem verwenden
Ordner `blue-city-chronicles`; fehlt er, liegt der Code im Plugin unter `system/` (kopieren, nach README einrichten).
1. Diese Datei und `references/feedback-log.md` lesen.
2. `python -m bcc skript ["Wunsch"]`: Ideen, Bewertung, Geschichte, Bauplan, automatische Sichtprüfung.
   Umgebungsplanung nicht vergessen (siehe „Umgebung“).
3. `python -m bcc vorschau N`: Kontaktbögen selbst ansehen, `projekt.json` nachbessern. Hier entsteht die Qualität.
4. Voiceover: ohne ELEVENLABS_API_KEY über den ElevenLabs-Connector erzeugen, mit `creative_transcribe_audio` Wortzeiten
   holen, als `audio/stimme.mp3` und `audio/woerter_roh.json` ablegen.
   **Visuelle Qualitätskontrolle vor jedem Rendern:** `weiter` vergleicht automatisch alle Einstellungen (`bcc/stil.py`,
   Übersicht in `protokolle/stil.jpg`) und bricht ab, wenn eine zu bunt ist oder herausfällt. Dann Farben anpassen.
5. `python -m bcc weiter N` im Hintergrund (ohne Grafikkarte gut eine Stunde). Abbrüche werden fortgesetzt.
6. Nur Videos aus `export/` abliefern und vorher selbst in Einzelbildern ansehen.
Muster für einen guten Bauplan: `projekte/007-hund-klaut-auto/bauplan.py` (**Umgebung und Farbstil**), `projekte/006-garten-unter-dem-garten/bauplan.py` (Story, Humor, Schnitt durch die Erde), `projekte/005-achterbahn-dschungel-neu/bauplan.py` (Strecken, Bauphasen).

## Checkliste vor Abgabe
- [ ] Hook in 3 s verständlich, Baufläche im ersten Bild noch frei
- [ ] Mindestens 7 Bauphasen, drei bis fünf überraschende Probleme (aus mindestens 8 Ideen), direkt danach die sichtbare Lösung
- [ ] Ereignisse treffen das Wort, keine langen Pausen, mindestens 195 Wörter pro Minute, nur einfache Wörter
- [ ] Keine schwebenden oder springenden Teile, Kamera nie in einem Objekt
- [ ] Finale vollständig und aus mehreren Perspektiven, langes Ende nach dem Schlusssatz, Video 70–80 s lang
- [ ] Umgebung passt zum Thema, eigene Welt, keine leere Wiese
- [ ] Farben natürlich und ruhig, alle Szenen im selben Stil, nur die Handlung ist verrückt
- [ ] Hund und blaue Menschen gut zu sehen, alles auf Deutsch

Altes Stadt-Format („Was passiert, wenn eine Stadt plötzlich …“) nur noch auf ausdrücklichen Wunsch: `python -m bcc stadt`.
Messwerte der Referenzvideos: `references/referenz-analyse.md`.

## Feedback
Bei jedem Feedback des Nutzers, auch beiläufigem und auch Lob, ohne extra Aufforderung:
1. Eintrag in `references/feedback-log.md` ergänzen: Datum, Video, O-Ton, abgeleitete Regel.
2. Die passende Regel hier ändern. Widerspricht sie einer alten, die alte ersetzen, nicht beide stehen lassen.
3. Gilt das Feedback nur für ein einzelnes Video, nur ins Log und als "einmalig" markieren.
4. Allgemeine Regel als messbaren Wert formulieren ("Untertitel 48 px" statt "größer").
5. In einem Satz sagen, was gespeichert wurde.
6. Version in `.claude-plugin/plugin.json` erhöhen und den Skill sichern, denn Cloud-Container werden gelöscht:
   `sichern.sh` im Systemordner ausführen (packt Regeln und Code nach `../tiktok-studio.plugin`), die Datei mit
   SendUserFile schicken und den Nutzer bitten, auf der Karte "Save plugin" zu drücken. Auf dem eigenen
   Rechner stattdessen das Tool SavePlugin verwenden.
