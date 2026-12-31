# Theo: feste Hauptfigur in allen neuen Videos (Vorgabe des Nutzers, 31.12.2026)

O-Ton: „mache die videos immer mit theo als hauptcharakter damit ich ein wiedererkennungswert hab“ und „das ist dein theo benutze ihn weiterhin“.
**Nie eine andere Hauptfigur, nie das Aussehen ändern.** Vorlage ist das Video des Nutzers (Hachishakusama, 109 s). Fehlt etwas, dort nachsehen oder fragen, nicht neu erfinden.

## Aussehen
- 6 Jahre, dunkelbraune Haut (`0x6e4028`), sehr großer runder Kopf, runde Nase, grüne Augen
- Schwere, halb geschlossene Lider, dicke gerade Brauen, schiefes Grinsen, **ein Goldzahn**
- Schwarze **Braids** mit Mittelscheitel, seitlich und hinten bis auf die Schultern, unten **goldene Perlen**. Die Stirn bleibt frei
- Große schwarze Kopfhörer mit orangen Polstern
- Dunkelblaue Steppweste mit goldenem Reißverschluss, weißer Pulli mit Rollkragen, dunkle Hose, weiße Schuhe
- Goldene Gliederkette mit Anhänger **T**, goldenes Armband
- Weißer Controller, wenn er zum Ort passt. Zusätze zum Ort sind erlaubt (Schal, Schwimmring), Kopf, Haare, Kette und Weste bleiben. Lieblingsessen: Pizza ohne Pilze

## Art
- Kleiner Gangster: cool, frech, gelangweilt. Hat nie Angst und behandelt Monster wie lästige Leute
- Zockt oder isst weiter, während das Schreckliche passiert. Falsche Priorität ist sein Humor. **Nicht immer Pizza und Zocken**: jedes Mal etwas, das zum Ort passt (Kakao im Lift, Plüsch-Hai im Automaten)
- Sprache: „Digga“, „Alter“, „Ey“, „Boah“, dazu lustige Spitznamen („du Lauch“, „du Spargel“, „du Brummkreisel“, „du Lappen“). Kurze Sätze, höchstens ein „Digga“ je 20 s
- Keine Flüche, keine Waffen, keine Drogen, kein Alkohol: Er ist sechs, „Gangster“ meint nur Stil und Haltung
- Nie aus der Rolle: Er weint nicht und bittet nicht. Selten wird er ernst, dann ist es wichtig

## Stimme
- ElevenLabs `zSZt1oqqaKBGI3MI8LHm` („Leto Ulbricht“), `eleven_v4`, Regie im Text: `[cheeky six year old boy, bored, unimpressed]`, `[annoyed, street slang]`
- Danach **Tonhöhe ×1,35 bei gleichem Tempo**: `ffmpeg -af "rubberband=pitch=1.35:pitchq=quality"` (gemessen am Video des Nutzers: 286 statt 212 Hz)
- Teurer als die anderen Stimmen: rund 420 Credits für 16 kurze Sätze. Alle Sätze in einer Aufnahme, nicht mehrfach erzeugen
- Keine andere Figur bekommt diese Stimme

## Der Erzähler (bleibt ebenfalls immer gleich, nur Stimme)
ElevenLabs `wA27YdIdSd63EF6hvj7b` („Tim“), `eleven_v4`, tief, ruhig, feierlich. Nie zu sehen, nie Teil der Handlung (`erzaehler-duell.md`).

## Technik
**`aufzug/theo.js` ist das feste Modell** (Kopf, Braids, Goldzahn, Weste, Kette). `bau_szene.py` jedes Videos setzt es ein (`//THEO` in `welt.js`). Benutzen: `new Puppe(S, theoOpt({ augen: 1.68, sitzHoehe, haengt, regie }))`, `kleideTheo(theo)`, je Bild `theoSchmuck(theo, t)`. Muster: `aufzug/spiel`. Am Aussehen nichts ändern.
`augen` setzt die echte Augenhöhe, sonst schaut er beim Sitzen an allen vorbei nach oben. Lider zwischen .40 und .56, Brauen `sorge` um −.45. Pupille nie unter .84 verkleinern, sonst verschwindet das Grün.
Sitzt er auf einer Kante, `haengt: true` setzen, sonst stecken die Oberschenkel im Möbel. Steht die Kamera dort, wo er ist, ihn für diese Einstellung ausblenden (`SICHT`). Redet er über einen Gegenstand, muss der im selben Bild zu sehen sein.
Schaut eine Figur mit Kapuze oder Kopfhörern jemanden neben sich an, sieht man nur Stoff: Kamera auf die Seite des Angeschauten stellen oder den Blick halb zur Kamera drehen.
