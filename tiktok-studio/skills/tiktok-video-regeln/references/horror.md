# 3D-Cartoon-Horror (Aufzug-Serie): Story-Regeln

**Neu seit 31.12.2026: Zuerst `erzaehler-duell.md` lesen.** Neue Videos entstehen in dieser Form (dritte Person, sichtbare Hauptfigur, Gespräch mit dem Erzähler, harte Schnitte). Bei Widerspruch geht sie vor. Diese Datei gilt weiter für Technik, Ton, Verständlichkeit und Sicherheit.

Vorgabe des Nutzers vom 2026-12-29. Gilt für alle Horrorvideos in Ich-Perspektive (`aufzug/`). Storytelling ist wichtiger als Länge.
Weniger erzählen, mehr zeigen. Animationsstil, Figuren und visuelle Identität bleiben, nur die Geschichte wird besser.

**Neues Thema gesucht?** Zuerst den Skill `themen-finder` benutzen (Analyse, Test, Genre abwechseln). Die Regeln hier gelten für die Umsetzung aller Genres.

## Hook (0–3 s)
- Beginnt mit einem außergewöhnlichen Ereignis, das Bild und Stimme zugleich tragen. Reaktion: „Was zur Hölle passiert hier?“
- Kurzer Vorgeschmack auf später, ohne die Auflösung zu verraten.
- Nie: Begrüßung, Erklärung, Vorstellung von Figuren, gewöhnlicher Alltag ohne Spannung.

- Fortsetzung (Vorgabe des Nutzers): beginnt mit der Auswahl aus Teil 1, die gewählte Antwort leuchtet auf, dann baut das Video darauf auf. Die Karten liegen höchstens 2,5 s **über der laufenden Gefahr** (Gesichter bleiben frei, Stimme ab 0,0 s) und halten nie die Handlung an: Teil 2 von „Der 13. Stock“ hatte 3 s stehende Karte und nur 10,3 s im Schnitt.

- Messwert „Der 13. Stock“ (338 Aufrufe): nach 3 s noch 38 %, danach nur langsamer Verlust, 7,7 % bis zum Ende. Ursache: 3,5 s nur Bedienfeld, kein Mensch, beruhigender Satz, schwacher Kontrast.
- Deshalb Pflicht: eine Figur groß im ersten Bild, der stärkste Satz ab 0,0 s, der ganze Widerspruch in einem Bild, Helligkeitskontrast (Standardabweichung) über 45, eine Reaktion vor 2 s, Länge 60–70 s.

## Qualitätsregeln 3.0 (neueste Vorgabe des Nutzers, geht bei Widerspruch vor)
„Spannend, aber nicht chaotisch. Dynamisch, aber nicht hektisch. Natürlich animiert statt steif.“ Rangfolge: Verständlichkeit, Animation, Tempo, Geräusche, Bild, Spannung.
- **Verständlich:** wenige Figuren (höchstens 5), jeder Ortswechsel mit sichtbarem Weg. Eine Regel oder Gefahr, die laut ausgesprochen wird. Gegenstände bleiben, wo sie sind, bis sie jemand sichtbar nimmt.
- **Tempo:** im Schnitt mindestens 3,6 s je Ereignis, nie zwei Ereignisse hintereinander unter 2 s. Enthüllungen stehen 2–4 s. Kameradrehungen dauern mindestens 1,3 s.
- **Animation:** Figuren nur mit `aufzug/puppe.js` (Knie, aufgesetzte Füße, biegsamer Oberkörper, Blickführung, Atmung, Nachschwingen). Starre Figuren aus älteren Projekten nicht mehr verwenden. Jede Berührung (Hand, Tür, Hut) hat einen echten Kontaktpunkt. `bewegung.js` misst Fußrutschen, Rucke und Kamerahalte.
- **Geräusche:** nur über `aufzug/klang.py`, echte Aufnahmen aus `aufzug/geraeusche/`. Jedes braucht ein sichtbares Ereignis als Grund. Keine Wisch- oder Schreckeffekte, keine Wiederholung ohne Begründung, höchstens zwei gleichzeitig. Schritte liegen genau auf den Fußaufsätzen.
- **Ton-Rangfolge:** Stimme, Handlungsgeräusch, Musik, Raumton. Musik leise hörbar, mindestens 8 dB unter der Stimme, tritt vor Enthüllungen zurück. Immer zusätzlich eine Fassung ohne Musik ausgeben, weil der Nutzer sich hier schon umentschieden hat.

## Verständlich und fehlerfrei (neueste Vorgabe des Nutzers, geht bei Widerspruch vor)
„Das wichtige ist, dass die Zuschauer alles verstehen und keine komischen Sachen aus dem Video erkennen.“ Muster: `aufzug/zwei-mamas-2d/`.
- **Sinn-Check jeder Szene vor dem Rendern:** Warum tut die Figur das? Warum greift der Verfolger nicht zu? Woher weiß der Zuschauer das? Fehlt eine Antwort im Bild, wird die Szene geändert.
- **Verfolger halten glaubwürdigen Abstand:** mindestens 2,5 m oder ein sichtbares Hindernis (Tür mit Riegel, Glas, Regal). Wer uns packen könnte, braucht einen sichtbaren Grund, es nicht zu tun (bewusstlos, ausgesperrt, will uns gar nicht fangen).
- **Rennen sieht nach Rennen aus:** Wege mit `lauf: 1` in `puppe.js` (große Schritte, hohe Knie, Vorlage, pumpende angewinkelte Arme). Kinder etwa 2–3 m/s. Nie schnelles Gehen als Rennen verkaufen.
- **Bild nicht zerquetscht:** Objektiv senkrecht rund 85° (`TY = 1.01, TX = .570`, Shader `r*.7400`), Flure mindestens 3 m breit, Figuren nicht am Rand verzerrt oder ineinander.
- **Keine tonlose Stelle:** durchgehend Raumton, Spannungsteppich und Atem. `ton.py` bricht die Freigabe ab, sobald ein Fenster von 0,5 s unter −38 dB liegt. Ersetzt „plötzliche Stille vor der Wendung“: leiser werden ja, stumm nie.
- **Fahrten fließen:** Wege durch Türen und Treppen als eine durchgehende Kurve mit gleichmäßigem Tempo (`lin` in `K(...)`), kein Anhalten auf jeder Etappe. Leere Wand höchstens 0,8 s im Bild.
- **Spannung steigt bis zur Wendung:** Jede Szene endet schlimmer, als sie begann. Der Plottwist ist der Höhepunkt und kommt im letzten Fünftel.
- **Was die Wendung braucht, sieht man vorher deutlich** (Beispiel: eigenes Spiegelbild, damit man den Doppelgänger sofort erkennt).
- **Beine dürfen sich nie verdrehen oder kreuzen:** Drehungen laufen über kleine Schritte (höchstens 60° je Schritt, äußerer Fuß zuerst), der Körper folgt den Füßen. `bewegung.js` meldet unter `BEINE` die schlechten Bilder, erlaubt sind **0** bei jeder Figur.
- **Niemand taucht aus dem Nichts auf:** Kommt eine Figur dazu, sieht man ihren Weg (Tür geht auf, Treppe herunter, erst Beine, dann Gesicht). Ihr Kommen selbst ist eine Spannungsszene: Geräusch, Reaktion der anderen, wir drehen uns um, sie kommt Schritt für Schritt näher. Kein Versetzen, solange der Zuschauer nicht wusste, dass sie in der Nähe ist.
- **Beweise aus Teil 1 löst die Hauptfigur sichtbar auf:** Sie sieht den Gegenstand groß im Bild, berührt ihn und sagt in einem klaren Satz, was er bedeutet („Mamas Schlüssel sind hier. Sie hat das Haus nie verlassen!“). Die Erkenntnis führt direkt zur nächsten Handlung.
- **Sätze am Höhepunkt sagen direkt, was los ist** („Du bist nicht mein Sohn!“ statt „Mein Sohn ist hier!“). Muss man über einen Satz nachdenken, wird er ersetzt.
- Vor Abgabe das ganze Video in Einzelbildern ansehen: schwebende Teile, Hände vor Gesichtern, Körper in Wänden, plötzliches Auftauchen.

## Grusel und Ende (Vorgabe des Nutzers)
- **Nie ein Happy End.** Schluss ist immer offen und spannend oder eine überraschende Wendung, die neue Fragen aufwirft. Zuschauer sollen sich fragen, was passiert ist. Schlusskarte lädt zu Theorien ein.
- **Jede Wendung überrascht und macht die Geschichte größer** (aus zwei werden viele, das Kind neben uns ist falsch, wir selbst sind falsch). Vorher mindestens ein Hinweis, der im Rückblick passt.
- **Mehrere Orte:** mindestens vier verschiedene Räume, durch sichtbare Wege verbunden.
- **Gefühle sieht und hört man:** Wer Schreckliches sieht, erschrickt, schreit, weicht zurück. Wer getroffen wird oder fällt, schreit. Keine neutralen Gesichter in Schreckmomenten.
- **Regeln der Wesen gelten von Anfang an.** Keine neue Fähigkeit mitten in der Geschichte, die vorher nicht zu sehen war (Beispiel: plötzliches Nachmachen).
- **Hook:** im ersten Bild passiert schon etwas Gewaltsames oder Unmögliches (Hand bricht durch die Tür und packt das Kind), kein ruhiges Standbild.
- **Flackerlicht und Blitze: höchstens drei Hell-Dunkel-Wechsel je Sekunde** (sonst gefährlich für Menschen mit Epilepsie). Gesichter in Schreckmomenten liegen in der hellen Phase.
- Mittel, die funktionieren: Blitz zeigt etwas, beim zweiten Blitz ist es näher; Gestalten hinter Milchglas; Geräusch ohne sichtbare Quelle, dann langsames Umdrehen; Spannungston, der kurz vor der Wendung abreißt (Raumton bleibt).

## Reihen
- Eine Geschichte hat **höchstens zwei Teile** (Vorgabe des Nutzers). Teil 2 beendet die Reihe ohne neue Entscheidungskarte, das Ende bleibt aber offen (siehe oben), Schlusskarte mit einer Frage an die Zuschauer. Im `drehbuch.json` `"abschluss": true` setzen.
- Teil 2 zeigt das Schlussbild von Teil 1 mit der Auswahl. Welche Antwort gewinnt, entscheidet der Nutzer; sonst nachfragen. Auch ohne Teil 1 verständlich. Beweise aus Teil 1 wieder aufgreifen. Muster: `aufzug/zwei-mamas-2d/`.
- Musik wie in Teil 1.

## Messwerte aus dem eigenen Kanal (29.12.2026)
„Zwei Mamas V2“, 667 Aufrufe nach 3 h, 23,7 s im Schnitt, 16,75 % ganz: 0–3 s 100 → 61 %, 3–6,5 s → 46 %, danach nur 1–2 % Verlust je Sekunde. Ausnahme: **Karte bei 25,2–28,7 s 33 → 24 %, 8,8 % je Sekunde.**
- Karten nur ganz am Ende oder in den ersten 2,5 s einer Fortsetzung. Nie eine Pause, Frage oder Einblendung, die die Handlung anhält.
- Hook: **ein Satz, eine Gefahr, eine Frage.** Alltag, den jeder kennt, plus etwas, das nicht stimmt. Zuschauer darf nichts entschlüsseln müssen (V2 hatte drei Rätsel zugleich).
- Bis 6 s klar: Was ist die Gefahr, wen trifft sie, wen beschütze ich?
- Hauptfrage bis zum Schluss offen halten. Wird eine Frage beantwortet, ist die nächste schon da.
- Ein starker Moment zwischen 20 und 42 s.
- Schnitttempo ist nicht der Hebel: Die drei meistgesehenen Vorbildvideos (5,2, 4,4, 2,4 Mio.) haben 9–17 große Bildwechsel je Minute, V2 hatte 42.

## Pflicht vor jedem Rendern
1. Geschichte als `aufzug/<name>/drehbuch.json` schreiben, `python aufzug/drehbuch.py` muss ohne Fehler durchlaufen. Muster: `aufzug/zwei-mamas-2d/`.
2. Danach selbst lesen: Die Prüfung sieht Aufbau, nicht ob die Geschichte gut ist.
3. Nach dem Posten Kurve mit `python aufzug/kurve.py` auswerten und die Messwerte hier ergänzen.

## Stilvorlage: „Zwei Mamas V2“ (Wahl des Nutzers gegen die Testversion)
- Vorlage ist `aufzug/zwei-mamas/`: Ich-Perspektive, durchgehende Kamera, dunkle und ruhige Gruselstimmung, wenig Dialog, Stille vor dem Schreck.
- Nicht übernehmen aus `aufzug/zwei-mamas-test/`: heller Tag, Slapstick, viele harte Schnitte.
- Musik: siehe Qualitätsregeln 3.0. Teststil nur auf ausdrücklichen Wunsch.

## Szenen
- Jede Szene hat mindestens eine Funktion: neues Problem, überraschende Information, Konflikt, Wendung, nähere Gefahr, erzwungene Entscheidung, widerlegte Annahme. Sonst streichen.
- Verboten: lange Erklärungen, Wiederholungen, Figuren, die nur stehen und reden, Szenen ohne Veränderung, unnötige Übergänge, Zeitfüller.
- Kette: Problem → Lösungsversuch → klappt zunächst → größeres Problem → Eskalation → Wendung → schwere Entscheidung → Höhepunkt mit Konsequenz. Eine Lösung darf alles verschlimmern.
- Spannung wechselt und steigt: Rätsel, Überraschung, Gefahr, psychologisch, Wendung, Konsequenz.
- Klischees sparsam: Monster, dunkle Flure, Flackerlicht, Lachen, immer gleiche Warnungen. Jedes Thema bekommt eine eigene Identität.
- Mindestens zwei Wendungen: überraschend, passend, situationsverändernd, im Nachhinein nachvollziehbar.

## Tempo
60–100 s, nur wenn die Geschichte es trägt. 0–3 Hook, 3–12 Lage, 12–25 erstes Problem, 25–40 Eskalation, 40–60 schnelle Wendungen, 60–80 Höhepunkt, zuletzt Cliffhanger oder Entscheidung. Mehr Ereignisse in derselben Zeit, nicht schneller sprechen.

## Bild
Wichtiges sichtbar machen (Anzeige, Gesten, Umgebung), Reaktionen zeigen, Perspektiven wechseln, Ereignisse wirklich stattfinden lassen. Keine langen Einstellungen ohne Bewegung oder neue Information.

## Höhepunkt und Ende
Stärkster Abschnitt, Hauptfigur handelt, sichtbare Gefahr, klare Konsequenz, wenig Dialog. Ende: letzter unerwarteter Moment, Enthüllung, Cliffhanger oder Entscheidung. Keine Zusammenfassung, kein künstliches Verlängern.

## Sprache und Ton
Direkt, natürlich, dynamisch, mit echten Emotionen, ohne Füllsätze. Die Stimme erzählt nicht, was man sieht. Kein ächzendes Seil-Geräusch.
- Jede Figur hat eine klar unterscheidbare Stimme: Nachbarin = „Lilith Nightfal“ (`t7VaN65ClS2VrEUwk1nR`, vom Nutzer bestätigt, nicht wechseln), Held = Lennart, Notruf = Henrik.
- Der Held (nur Stimme, nicht im Bild) spricht nie, während eine andere Figur groß zu sehen ist.
- Sätze an den Pausen im Klang schneiden, nie nach Zeitstempeln der Abschrift. Keine Aufnahme doppelt oder überlagert.

## Qualitätskontrolle vor der Produktion
Je 1–10: Hook, Kreativität, Ereignisse, Spannung, Wendungen, Tempo, Umsetzbarkeit, Ende. Unter 8 wird überarbeitet, langweilige Geschichten werden neu geschrieben.
Fragen: Schaut man nach 3 s weiter? Passiert ständig Neues? Unnötige Dialoge? Vorhersehbar? Kreative Lösungen? Wird es immer interessanter? Höhepunkt am stärksten? Grund, bis zum Ende zu bleiben?

## Ablauf
Grundidee → Hook → Geschichte mit Problemen und Wendungen → Tempo prüfen, kürzen → Szenen (Handlung, Figuren, Umgebung, Kamera, Text, Übergang) → Abgleich Bild und Ton → erst dann rendern.
Beispiel: `aufzug/nicht-aussteigen/` (`STORYBOARD.md`).
