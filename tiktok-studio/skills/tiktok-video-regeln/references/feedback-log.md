# Feedback-Log

Neueste Einträge oben. Format:

    ## JJJJ-MM-TT – Videotitel
    - O-Ton: "..."
    - Regel: ... (dauerhaft | einmalig)

## 2026-12-30 – Selbstständig Themen finden (alle Videos)
- O-Ton: "es müssen nicht immer Horror Storys sein", "die ersten Sekunden sehr stark", "die Spannung immer besser wird", "Analysiere immer als erstes die besten viralsten tik toks und die schlechtesten", "abwechslungsreiche virale Themen über Themen wie wer lügt, horror, Kriminalfälle, Rätsel", "Mache noch kein Video"
- Regel: neuer Skill `themen-finder` mit Ablauf, Test und Account-Analyse (dauerhaft). Vor jedem neuen Thema zuerst Gewinner und Verlierer vergleichen.

## 2026-12-30 – Zwei Mamas Teil 2, fünfte Fassung (Treppen-Ende)
- O-Ton: "Füge in einer passenden stelle ein die szene ein, wo der sohn merkt dass die schlüsser der mama an der tür hängen und sie nie weg war", "Sage sowas wie: Mamas schlüssel sind hier, sie hat das haus nie verlassen"
- Umgesetzt bei 8–13,6 s, direkt nach dem Zuschlagen der Haustür. Regel: Beweise aus Teil 1 sichtbar auflösen (dauerhaft).

## 2026-12-30 – Zwei Mamas Teil 2, vierte Fassung
- O-Ton: "bei der Animation verdrehen sich manchmal die Beine", "mein Sohn ist hier" "verwirrt und macht die Story schlechte", "Das aus dem nichts die Mutter da ist ist verwirrend, zeige wie die anderen Mütter unten in den Keller kommen und baue da nochmal Spannung auf"
- Nachgemessen: Füße bis 179° gegen den Körper verdreht, Mia in 109 Prüfbildern mit gekreuzten Beinen. Ursache: Füße und Körper drehten in verschiedene Richtungen.
- Regel: drei Punkte in „Verständlich und fehlerfrei“ in `horror.md` (dauerhaft). `puppe.js` kann jetzt Treppen steigen (`boden`, `rast`, `hoehe`).

## 2026-12-30 – Zwei Mamas Teil 2, dritte Fassung (offenes Ende)
- O-Ton: "Die Idee ist gut", "Der plottwist an sich ist gut", "Beim Rennen ist die Animation nicht gut genug", "die Mütter sind zu nah, sodass sie direkt die Kinder packen könnten", "das Video sieht zu zerquetscht aus", "paar Stellen sind kompellt ohne Ton das wirkt langweilig", "Nachdem runter in den Keller gegangen wird soll die Animation flüssiger sein", "alles Sinn ergeben und … sehr verständlich"
- Nachgemessen: sieben Stellen unter −38 dB, Objektiv senkrecht 104°, Laufen war nur schnelles Gehen.
- Regel: Abschnitt „Verständlich und fehlerfrei“ in `horror.md` (dauerhaft). Neue Fassung: `aufzug/zwei-mamas-2d/`.

## 2026-12-30 – Zwei Mamas Teil 2, zweite Fassung (Rausrennen, Happy End)
- O-Ton: "viel zu langweilig", "keine Emotionen", "Die hook ist zu langweilig", Nachmachen "macht keinen Sinn und ist zu oberflächlich", "zeigt zu wenige Orte", "dass Ende soll nie ein Happy End sein", Plottwist "sehr unerwartet"
- Regel: Abschnitt „Grusel und Ende“ in `horror.md` (dauerhaft). Neue Fassung: `aufzug/zwei-mamas-2c/`.

## 2026-12-29 – Zwei Mamas Teil 2, erste Fassung (Tür zuhalten)
- O-Ton: "Zeige am Anfang wieder die Auswahl und wähle dann das zweite und baue darauf das Video auf", "Benutze passende soundeffekte und achte auf die Animation das alles stimmt", "Mache die ersten Sekunden am besten sodass Leute dran bleiben"
- Regel: Fortsetzungen beginnen wieder mit der Auswahl (dauerhaft, ersetzt die Regel „höchstens kleine Einblendung“). Lösung für die schwachen Zahlen: Karten nur 2,5 s und über laufender Handlung.
- Nebenbei gefunden: Drehfehler in `puppe.js`, wenn sich eine Figur einmal ganz im Kreis dreht. `bewegung.js` misst jetzt die Drehgeschwindigkeit.

## 2026-12-29 – Hundert abgelehnt, Zwei Mamas Teil 2 bestellt
- O-Ton: "Diese Versionen gefallen mir nicht" (Hundert, ohne Begründung), "Die Videos sollen erstmal höchstens 2 Teile haben", "Mache mir den kompletten Teil 2 für dieses Video" (Zwei Mamas V2)
- Regel: höchstens zwei Teile, Teil 2 schließt ab (dauerhaft). Vorbild für Stil und Tempo bleibt Zwei Mamas V2.

## 2026-12-29 – Toni, Master-Prompt 3.0
- O-Ton: "zu viele wiederholte Soundeffekte", "zu chaotisch", "steif und unnatürlich"
- Nachgemessen an Toni: ein Schreckeffekt 11-mal, 21 Ereignisse in 64 s, 14 von 26 Kamerafahrten unter 0,6 s, starre Oberkörper ohne Knie.
- Regel: Qualitätsregeln 3.0 in `horror.md` (dauerhaft). Testgeschichte: `aufzug/hundert/`. Musik wieder erwünscht ("Ist die Musik hörbar?"), Fassung ohne Musik liegt bei.

## 2026-12-29 – Toni (erstes Video nach Story-System 2.0)
- O-Ton: "Toni produzieren"
- Vergleichswerte zum Prüfen nach dem Posten: „Zwei Mamas V2“ 61 % nach 3 s, 23,7 s im Schnitt, 16,75 % ganz. Ziel: über 70 % nach 3 s. Auswertung mit `aufzug/kurve.py` und `aufzug/toni/drehbuch.json`.

## 2026-12-29 – Statistik „Zwei Mamas V2“ und „Der 13. Stock, Teil 2“
- O-Ton: "Wieso gehen diese Videos nicht viral? Was ist schlecht?" plus Prompt „Viral Storytelling System 2.0“
- Regel: Messwerte und Drehbuch-Prüfung in `horror.md` (dauerhaft). Die frühere Vorgabe, Fortsetzungen mit der Entscheidungskarte zu beginnen, ist durch die Zahlen ersetzt.
- Aus dem Prompt nicht übernommen: Hintergrundmusik (vom Nutzer am selben Tag abgelehnt), „mehr Schnitte“ (durch Messung nicht belegt).

## 2026-12-29 – Zwei Mamas V2, Musik
- O-Ton: "füge eine passende tik tok hintergrundmusik hinzu"
- Danach, O-Ton: "Mach Musik wieder weg"
- Regel: Horrorvideos bleiben ohne Hintergrundmusik (dauerhaft, siehe `horror.md`). Gültige Fassung ist V2 ohne Musik

## 2026-12-29 – Zwei Mamas, Testversion nach Master-Prompt (entschieden: V2)
- O-Ton: "mache das fertige Video nur als Test damit ich vergleichen kann welcher von beiden Version mir mehr gefällt"
- Im Test: heller Tag, harte Schnitte, Szenen von außen statt nur Ich-Perspektive, hörbare Musik, Problem löst nächstes Problem aus, Humor. 
- Entscheidung, O-Ton: "V2 ist besser". Gründe hat der Nutzer nicht genannt.
- Regel: V2 ist die Stilvorlage, der Teststil wird nicht übernommen (dauerhaft, siehe `horror.md`)

## 2026-12-29 – Zwei Mamas, Animation
- O-Ton: "Korregiere nochmal genau die Animation achte auf jede Kleinigkeit das auch alles richtig und im Richtigen Moment gezeigt wird"
- Regel: Vor jeder Abgabe das ganze Video mit mindestens 3 Bildern pro Sekunde ansehen (`sichtung.py`). Gegenstände werden sichtbar benutzt (Tür von Hand geöffnet, Zutaten fallen sichtbar), Beine und Arme bewegen sich beim Gehen, wichtige Details groß zeigen, Untertitel verdecken weder Gesicht noch Handytext (dauerhaft)

## 2026-12-29 – Zuschauerkurve „Der 13. Stock“, neues Video „Zwei Mamas“
- O-Ton: "achte auf die analysie für das Video und den Anfang"
- Regel: Anfang nach Messwerten planen, siehe Hook in `horror.md` (dauerhaft)

## 2026-12-29 – Der 13. Stock, Teil 2 (Horror)
- O-Ton: "füge am Anfang noch die zwei Entscheidungen ein und wähle dann drin bleiben damit die Zuschauer genau wissen was passiert"
- Regel: Fortsetzungen beginnen mit der Entscheidungskarte des vorigen Teils, die gewählte Antwort leuchtet auf (rund 3 s), dann sofort die Handlung (dauerhaft)

## 2026-12-29 – Der 13. Stock / Nicht aussteigen! (Horror)
- O-Ton: "Weniger unnötig erzählen. Mehr zeigen. Mehr handeln. Mehr Überraschungen. Mehr Eskalation."
- Regel: eigenes Format mit `horror.md` (dauerhaft). Geschichte neu geschrieben statt gekürzt
- O-Ton: "In Sekunde 47 ist ein soundeffekt der mir nicht gefällt entferne ihm aus dem ganzen Video"
- Regel: kein ächzendes Seil-Geräusch in dieser Serie (dauerhaft)
- O-Ton: "gucke ob im Voicover alles passt und nichts doppelt aufgenommen wurde und alles flüssig ist"
- Regel: Schnitt an echten Pausen, jede Aufnahme einmal (dauerhaft)
- O-Ton: "redet die alte Frau aber es kommt die Männer Stimme"
- Regel: Held spricht nicht, während sie groß im Bild ist (dauerhaft)
- O-Ton: "Benutze wieder das alte Voicover von der Frau"
- Regel: Nachbarin behält die ursprüngliche Stimme (dauerhaft). Ersetzt den Wechsel zu einer höheren Stimme. Bei Feedback nur das Genannte ändern

## 2026-12-28 – Dein Hund will ein Hotel für Einbrecher (gilt für alle „Dein Hund will …“-Videos)
- O-Ton: "wichtig das video sollte immer zwischen 70 bis 80 sekunden sein"
- Regel: Jedes Video 70–80 s, 235–255 Wörter, automatisch geprüft (`config.yaml`, `regeln.py`) (dauerhaft). Ersetzt 62–75 s
- O-Ton: "mache alles nach den regeln der analyse"
- Regel: Erkenntnisse aus der Analyse von @survialinstinctsi als eigener Abschnitt in SKILL.md (dauerhaft)

## 2026-12-27 – Neue Serie THE CRAZY NEIGHBORHOOD
- O-Ton: "Ich gebe dir jetzt meine komplett eigene Idee, analysiere und setze genau so um", "NEUER ANIMATIONSSTIL: HIGH-QUALITY 3D CARTOON",
  "Erstelle wiederverwendbare 3D-Charaktermodelle und speichere deren genaue visuelle Eigenschaften", "Videolänge von mindestens 60 Sekunden"
- Regel: eigenes Format mit eigenen Regeln in `nachbarschaft.md`, feste Figuren in `assets/serie/figuren.json` (dauerhaft)
- Das Konzert-Video (008) wurde vom Nutzer abgebrochen

## 2026-12-27 – Dein Hund will ein Konzert im Hafen geben (nach drei neuen Referenzvideos)
- O-Ton: "Analysiere diese Videos ganz genau. Mache mir dannach genau so ein Video aber alles auf Deutsch ."
- Regel: Schickt der Nutzer solche Architektur-Videos als Vorlage, entsteht ein eigenes deutsches Video nach demselben Muster
  („Echtes Bauwerk“, siehe SKILL.md): Alltagswunsch, Problem-Lösungs-Kette, sichtbare Umformung, Auflösung als echtes Gebäude (V, abgeleitet)
- Nicht übernommen, weil frühere Vorgaben gelten: Musik, schwarze Figuren, Sprüche und Running Gags, Nachtszene am Ende, quadratisches Format
- Untertitel wie in den Vorlagen höchstens 3 Wörter je Einblendung, nur für dieses Muster (V)

## 2026-12-26 – Einheitlicher visueller Stil (alle Videos)
- O-Ton: "70 % natürliche, neutrale Farben, 20 % dezente Akzentfarben, 10 % stärkere Farben für wichtige Objekte", "Keine
  unnötigen Zooms oder Kamerafahrten", "Ein verrücktes Ereignis in einer normalen Umgebung ist genau der gewünschte Kontrast",
  "Erstelle vor jedem Rendern eine visuelle Qualitätskontrolle. Vergleiche alle Szenen miteinander."
- Regel: feste natürliche Palette, weiches Licht, matte Materialien, ruhige Kamera, automatische Stilprüfung vor dem Rendern (dauerhaft)
- Ersetzt: "farbenfroh und kontrastreich", eigene bunte Farbwelt je Geschichte, bunte Bauteilgruppen

## 2026-12-26 – Umgebung passt zum Thema (alle Videos)
- O-Ton: "Verwende nicht automatisch eine grüne Wiese als Hintergrund", "Jede Geschichte bekommt eine eigene, passende Umgebung",
  "Erstelle eine kurze Umgebungsplanung für jede Szene"
- Regel: umgebungsplan ist Pflicht, eigene zusammenhängende Welt mit passenden Details, keine Wiederholung (dauerhaft)
- Ersetzt: leeres Grundstück auf einer Wiese als Standard

## 2026-12-26 – Dein Hund klaut aus Versehen das Auto von deinem Nachbarn
- O-Ton: "Mache mir ein komplettes video mit dem thema "Dein Hund klaut ausversehen, dass Auto von deinem Nachbarn""
- Regel: Gibt der Nutzer den Themensatz selbst vor, ist er wörtlich (Rechtschreibung bereinigt) der erste Satz, auch ohne „will“. Feld `einstieg` in projekt.json. Alles andere bleibt gleich (V, abgeleitet)

## 2026-12-26 – Dein Hund will einen Garten unter deinem Garten (gilt für alle Videos)
- O-Ton: "Mache das Ende länger lasse das Video länger laufen, sodass es immer über einer Minute ist"
- O-Ton: "Lass am Ende ohne was neues zu machen nur das Video länger laufen"
- Regel: Jedes Video 62–75 s; das letzte Bild läuft nach dem Schlusssatz mindestens 5 s weiter, keine neuen Szenen, automatisch geprüft (dauerhaft)
- Ersetzt: 55–65 s, Ende 2 s nach dem Schlusssatz
- O-Ton: "Entferne den Satz "also baust du Ihn einen" fange direkt an mit "also...." und erwähne sofort die erste Handlung"
- Regel: Satz 2 beginnt mit „Also“ und nennt sofort die erste sichtbare Handlung, automatisch geprüft (dauerhaft)
- Ersetzt: „Also baust du ihm einen/eine/eins.“ als fester zweiter Satz

## 2026-12-26 – Story-Upgrade, erstes Video „Garten unter deinem Garten“ (gilt für alle Videos)
- O-Ton: "Auf jedes Problem muss direkt eine kreative und nachvollziehbare Lösung folgen." / "ungefähr 3–5 unterschiedliche Probleme"
- Regel: 3–5 Probleme je Video, direkt danach die Lösung (dauerhaft). Ersetzt zwei bis drei Probleme
- O-Ton: "Entwickle mindestens 8 unterschiedliche mögliche Probleme." / "Jede Episode braucht ihre eigene Ideenwelt."
- Regel: Pflichtschritt `problemideen` vor dem Skript, automatisch geprüft, keine Wiederholung aus früheren Videos (dauerhaft)
- O-Ton: "Die Lösungen dürfen nicht immer einfach nur aus zusätzlichen Stützen oder Verstärkungen bestehen."
- Regel: Standardprobleme und Standardlösungen je höchstens einmal, Lösungen verbessern das Bauwerk (dauerhaft)
- O-Ton: "Der Humor soll durch die Animation entstehen und nicht durch übertriebene Witze im Voiceover." / "Der Zuschauer soll das Problem auch ohne Ton verstehen können."
- Regel: Jede Problem-Szene zeigt mindestens zwei sichtbare Ereignisse, lustige Details nur im Bild (dauerhaft)

## 2026-12-26 – Dein Hund will eine Achterbahn durch den Dschungel (gilt für alle Videos)
- Lob: farbenfrohe Dschungelwelt, Wasser und Pflanzen, 3D-Optik, Achterbahn, kleiner Hund, Bau Schritt für Schritt → beibehalten (dauerhaft)
- O-Ton: "Der Anfang zeigt zu lange hauptsächlich die Dschungellandschaft."
- Regel: Idee in den ersten Sekunden als bewegtes Modell und Planlinie zeigen, keine Landschaftstotale im Einstieg (dauerhaft)
- O-Ton: "Der Bau muss deutlich nachvollziehbarer werden." / "Bereits gebaute Teile müssen in späteren Szenen erhalten bleiben."
- Regel: Mindestens 7 einzelne Bauphasen, fertige Teile nie austauschen (automatisch geprüft in `pruefe_bau`) (dauerhaft)
- O-Ton: "Vermeide aber künstliche Probleme, nur um die Geschichte länger zu machen."
- Regel: Zwei bis drei echte Bauprobleme (ersetzt durch Story-Upgrade: drei bis fünf kreative Probleme)
- O-Ton: "Mein neues Ziel sind ungefähr 55 bis 65 Sekunden."
- Regel: Länge 55–65 s (dauerhaft). Ersetzt 70–90 s
- Regel: Finale erst Gesamtansicht, dann kurze dynamische Fahrt mit Hund, helles Tageslicht, klare Farbtrennung (dauerhaft)
- Eigene Prüfung des fertigen Videos: Erdfleck schwebte mit dem Fundament, Seile hingen vor den Schienen im Leeren
- Regel: Seile erst nach dem gehaltenen Teil, Erde als eigenes Teil am Boden (`erdflecken`), fertiges Video vor Abgabe Einstellung für Einstellung ansehen (dauerhaft)

## 2026-12-25 – Qualitätsupdate Farbe und Voiceover (alle Videos)
- O-Ton: "Mein aktuelles Video wirkt insgesamt zu grau, blass und teilweise farblos." / "Entwickle für jede Geschichte eine passende Farbpalette."
- Regel: Kräftige, natürliche Farben, klarer blauer Himmel, weiße Wolken, eigene Farbwelt je Geschichte (`bcc/blender/farbwelten.py`), messbar: Buntheit mindestens 20, Farbspitzen mindestens 36 (dauerhaft)
- O-Ton: "Das Voiceover ist aktuell teilweise zu erzählerisch." / "Weniger erzählen, mehr informieren."
- Regel: Sachlich-unterhaltsam informieren, keine Füllwörter und Stimmungssätze; „Dein Hund will …“ bleibt (dauerhaft)
- O-Ton: Story-Struktur, Problem-Lösung, 3D-Stil, Baufortschritt und Finale "gefallen mir" → nicht verändern (dauerhaft)
- Länge: Hier steht "ungefähr 60 Sekunden", vorher ausdrücklich "immer 1:10 bis 1:30". Umgesetzt als kurzes Ende dieser Spanne, rund 1:10

## 2026-12-25 – Dein Hund will einen Whirlpool auf einem Eisberg (gilt für alle Videos)
- O-Ton: "benutze am Ende den Satz „Fertig ist sein Whirlpool“ um ein fertiges Ende zu haben"
- Regel: Letzter Satz jedes Videos: „Fertig ist sein/seine [Wunsch].“ (dauerhaft)
- O-Ton: "Der soundeffekt vom schiff ist zu viel zu laut"
- Regel: Geräusche immer deutlich leiser als die Stimme; länger laufende Geräusche (Schiff, Wasser, Motor) nur ganz leise im Hintergrund (dauerhaft)
- O-Ton: "entferne die hintergrundmusik"
- Regel: Keine Hintergrundmusik, nur Stimme und Geräusche (dauerhaft)
- O-Ton: "Mache die Videos immer ungefähr eine 1:10 bis 1:30 lange"
- Regel: Länge 70–90 s, Ziel rund 80 s (dauerhaft). Ersetzt 55–65 s
- O-Ton: "benutze einfache Wörter, benutze statt „fräst“ lieber „Du machst ein Loch ins Eis“"
- Regel: Nur einfache Alltagswörter, die ein Kind versteht. Keine Fachwörter: Loch machen statt fräsen, Arme statt Ausleger,
  großes Schiff statt Frachter, Maschine statt Wärmepumpe (dauerhaft)
- O-Ton: "Mache die Stimme schneller und hastiger"
- Regel: Stimme schneller und gehetzt, mindestens 195 Wörter pro Minute (dauerhaft). Ersetzt 165–180

## 2026-12-25 – Markenkern „Dein Hund will …“ (alle Videos, höchste Priorität)
- O-Ton: "JEDES einzelne Video MUSS mit folgendem Satzanfang beginnen: „Dein Hund will …“", "keine optionale Formulierung"
- Regel: Erster Satz „Dein Hund will [absurder Wunsch]. Also baust du ihn/sie/es.“ Kein anderer Einstieg (dauerhaft)
- Regel: Vor jedem Video mehrere Ideen entwickeln, bewerten, die stärkste nehmen; Themen nicht wiederholen (dauerhaft)
- Ersetzt: „Was passiert, wenn eine Stadt plötzlich …“

## 2026-12-25 – Neues Format nach Video 001 „über den Wolken“ (alle Videos)
- O-Ton: "zeigen am Anfang eine fast vollständig fertige Stadt … nur noch erklärt. Das möchte ich NICHT mehr."
- O-Ton: "Der Zuschauer muss den gesamten Entstehungsprozess miterleben."
- Regel: Leere Ausgangslage, dann Kette aus Bau, Problem, Lösung; jede Lösung sichtbar gebaut; fertiges Objekt erst am Ende.
- Regel: Schnelle, direkte Stimme (1,2–1,3-fach, so erzeugt, nicht nachträglich beschleunigt), 55–65 s, viele Szenen,
  Ereignis im Bild genau beim gesprochenen Wort. Klare, einfache 3D-Optik statt Hochglanz (dauerhaft)
- Ersetzt: ruhige Doku-Erzählung, fertige Megastädte, langsame Drohnenflüge, 5-Szenen-Schema

## 2026-12-25 – Stimme (alle Videos)
- O-Ton: "nimm helmut"
- Regel: Immer ElevenLabs-Stimme Helmut, JiW03c2Gt43XNUQAumRP (dauerhaft)

## 2026-12-25 – Markenauftrag BLUE CITY CHRONICLES (alle Videos)
- O-Ton: "Verändere niemals den Anfang", "NIEMALS schwarze menschliche Silhouetten verwenden",
  "Keine kindlichen Cartoon-Grafiken", "Länge: 45–65 Sekunden", "1080 x 1920"
- Regel: Marke, Einstiegssatz, blaue Menschen, Realismus, Format, 5-Szenen-Aufbau, Stimme (dauerhaft)
- Ersetzt: Gebäude-Rätsel mit "du" als Architekt, Gag mit Ton-Aussetzer, Low-Poly, schwarze Figuren, 60–80 s.
- Vollständig nachgereicht: gleiche Betonung des ersten Satzes, Untertitel unten mittig mit höchstens 6–9 Wörtern, ruhige
  Kamera, Automatik aus einem Thema, Qualitätskontrolle vor Export, erstes Video „über den Wolken“.

## 2026-12-25 – Grundsatz (alle Videos)
- O-Ton: "Videos auf Deutsch"
- Regel: Voiceover, Untertitel, Bildtexte und Caption immer auf Deutsch (dauerhaft)

## 2026-12-30 – „Meine Beerdigung“ (aufzug/beerdigung)
- O-Ton: „mache mir ein komplettes video mit der nr 7“ (Idee 7 aus dem Themen-Finder, Krimi, 86 s)
- Beim Bauen gelernt: Kamera im Hook erst nach dem ersten Satz auf die Figur zubewegen, sonst rutscht sie unten aus dem Bild. Wer spricht, dreht sich vorher zur Kamera und zeigt auf das, wovon er redet. Hinweise doppelt zeigen (Schild am Sarg und Handy mit demselben Datum)
- Untertitel nie über Datum oder Schild legen, das der Zuschauer lesen soll. Licht schräg von vorn, sonst wirkt der Haarschatten wie ein Bart
- Rückmeldung des Nutzers: „Mir gefällt das Thema nicht nenne mir weitere Themen“. Grund nicht genannt. Folge: Thema nicht weiterführen, bei neuen Vorschlägen Abstand zu Beerdigung, Sarg und Grab halten, kein Video ohne Auswahl durch den Nutzer

## 2026-12-30 – „Mach nicht auf“ (aufzug/mach-nicht-auf)
- O-Ton: „Mache mir ein komplettes Video mit der nr1“ (Idee 1 aus der zweiten Themenrunde, Betrug, 82,5 s)
- Beim Bauen gelernt: Ein sichtbarer Countdown hält die Spannung und muss mit dem gesprochenen Text übereinstimmen. Eine Requisite führt den Blick zur Wendung (gelbes Kabel bis unter die Tür). Dieselbe Figur in zwei Rollen (Paketbotin, Polizistin) an Gesicht und Zopf erkennbar lassen
- Rückmeldung des Nutzers zum fertigen Video: steht noch aus

## 2026-12-31 – Analyse @levrai_nox
- O-Ton: „In den videos sieht man, dass der dem erzähler antwortet und der erzähler darauf hin auch mit ihm spricht das fehlt unseren videos noch füge das deinem skill hinzu. … Dein ziel ist es am ende mir selbständig ein thema raussuchen zu können und mir bessere videos als die viralen tiktoks mit deiner analyse machen zu können.“
- Regel: neues Standardformat „Erzähler-Duell“ (`erzaehler-duell.md`), Prüfung in `drehbuch.py` und `themen_test.py`
- Unterscheidung: Das Gespräch mit dem Erzähler kommt in 2 der 6 Videos vor. Sichtbare Figur, trockene Haltung, Schnitte und Schleife kommen in fast allen vor

## 2026-12-31 – Theo als feste Hauptfigur, „Der Erzähler“ (aufzug/erzaehler)
- O-Ton: „mache die videos immer mit theo als hauptcharakter damit ich ein wiedererkennungswert hab“, „wir haben doch schon ein theo der dunkelbraun ist 6 jahre alt und wie ein gangster ist mit braids als haare“, „das ist dein theo benutze ihn weiterhin“ (mit Video)
- Regel: `theo.md`. Theo ist die Hauptfigur in jedem neuen Video, Aussehen und Stimme bleiben gleich. Frieda ist verworfen
- Gelernt: Nennt der Nutzer eine Figur, zuerst nach der vorhandenen suchen oder fragen, nie eine eigene Fassung erfinden

## 2026-12-31 – Rückmeldung zu „Der Erzähler“
- O-Ton: „Der erzähler ist keine person die gezegit wird sie ist einfach nur zum erzählen da, theo und der erzähler tauschen nur paar mal die wörter miteinander. Der erzähler an sich hat nie was mit der story zutun … Die geschichte soll nicht immer gleich stattfinden und die story soll sich nicht wiederholen. Sonst wirkt das zu langweilig. … Deine Ziel ist es bei jedem neuen video ein starkes thema mit eigener story und umsetzung zu erstellen nur der hauptcharakter und der erzähler bleiben die gleichen.“
- Regeln: Erzähler nur Stimme, zwei bis vier Wortwechsel, neuer Ort, neue Spielidee, neue Umsetzung in jedem Video (`erzaehler-duell.md`, `verlauf.json`, beide Prüfungen)

- O-Ton: „nutze auch diesen account für mehr ideen“ (@shortscreepypastas). Regel: Jeder Gegner hat eine Regel, Theo dreht sie um

## 2026-12-31 – „Das längste Spiel der Welt“ (aufzug/spiel)
- O-Ton: „Spiel mit dem Tod bauen“ (91 s, heller Park, erstes Video mit dem Erzähler nur als Stimme)
- Rückmeldung des Nutzers zum fertigen Video: steht noch aus

## Offene Entscheidungen des Nutzers
- keine
