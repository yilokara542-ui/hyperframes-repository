# Zwei Mamas, Testversion (65,6 s)

Vergleichsfassung nach dem Master-Prompt. V2 liegt unverändert in `../zwei-mamas`.

**Schwächen von V2 (gemessen):** 27 von 57 s mit Sprache, längste Pause 7 s, 23 % der Bilder sehr dunkel, fast nur Ich-Perspektive, keine Musik.

| Zeit | Bild | Text | Zweck |
|---|---|---|---|
| 0–1,9 | Zwei gleiche Mamas zeigen aufeinander | „Das ist NICHT eure Mama!“ | Hook |
| 1,9–6,5 | Mia nah, dann Liste MAMA-TEST | „Zwei Mamas?“ „Also machen wir einen Test.“ | Grundidee |
| 6,5–11,4 | Über die Schultern, dann beide Finger hoch | „Wann hab ich Geburtstag?“ „Am dritten Mai!“ „Beide richtig.“ | Test 1 scheitert |
| 11,4–18,9 | Nusskuchen fliegt und landet als Hut | „Kuchen für alle!“ „Sie darf keine Nüsse!“ „Ach ja.“ | Test 2 klappt |
| 18,9–26,8 | Zettel ECHT auf die Stirn, beide tauchen ab, Geschirr fliegt, beide tragen Hut und Zettel | „Erwischt!“ „Och nö.“ | Lösung macht es schlimmer |
| 26,8–34,2 | MAMA ruft an, beide kippen den Kopf | „Ich bin noch auf der Arbeit.“ „Leg auf.“ | Wendung 1 |
| 34,2–37,5 | Mia kippt die Nüsse aus, beide rutschen aus | „Nehmt das!“ | Nüsse werden zur Waffe |
| 37,5–48,7 | Flur, Tür zu, beide stehen wie Bretter auf, Schlüssel, Tür vor der Nase zu | „Abgeschlossen!“ „Mamas Schlüssel!“ | Höhepunkt der Flucht |
| 48,7–54,2 | Sonniger Vorgarten, rotes Auto, Umarmung | „Geschafft.“ „Da seid ihr ja!“ „Mama!“ | Erleichterung |
| 54,2–61,5 | Haselnuss-Schokolade, das Handy ist noch dran, zwei Köpfe tauchen auf | „Ich bin noch im Büro.“ | Wendung 2 |
| 61,5–65,6 | Karte | Wegrennen / Ins Auto | Entscheidung |

Bauen: `python plan.py; python bau_szene.py; python ton.py; python grafik.py`, dann `../render.js` und `fertig.sh`.
