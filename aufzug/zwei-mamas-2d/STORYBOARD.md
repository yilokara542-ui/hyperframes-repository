# Zwei Mamas, Teil 2 (89,2 s)

Antwort 2 (Rausrennen). Sechs Orte, zwei Wendungen: Das Mädchen neben uns ist nicht Mia, und wir selbst sind auch nicht echt. Am Schlüsselbrett merkt der Junge, dass Mama nie weg war (Rückgriff auf den Anruf aus Teil 1, Hinweis auf den Keller).

| Zeit | Ort | Bild | Text |
|---|---|---|---|
| 0 | Schrank | Zwei Hände brechen durch die Schranktür, eine packt Mia. Darüber die Auswahl, Karte 2 leuchtet auf. | Hilfe! Sie hat mich! |
| 2.5 | Flur | Wir treten die Tür auf. Beide schreien, fliegen gegen die Wand und bleiben bewusstlos liegen. Wir rennen zur Haustür. |  |
| 5 | Flur | Blitz. Im Garten stehen vier weitere Mamas im Regen. | Da draußen sind noch mehr! |
| 7 | Flur | Zweiter Blitz: Sie sind näher. Wir schlagen die Haustür zu. |  |
| 8.8 | Flur | Die Schlüssel am Brett neben der Tür klimpern. Er greift nach dem Anhänger MAMA, daneben hängt KELLER. | Mamas Schlüssel sind hier. Sie hat das Haus nie verlassen! Ich kenne ein Versteck! |
| 15.3 | Flur | Die zwei liegen reglos an der Wand. Als wir vorbei sind, geht ein Auge auf. |  |
| 18.4 | Küche | Mia steht am Nusskuchen, mit dem Rücken zu uns. | Mia, komm! |
| 19.8 | Küche | Beide stehen am Ende des Flurs, dann rennen sie los. | Lauft doch nicht weg. |
| 22.9 | Wohnzimmer | Tür zu, Riegel vor. Fäuste hämmern dagegen, dann hören sie plötzlich auf. |  |
| 26.6 | Wohnzimmer | Der Fernseher zeigt die Haustürkamera: Von innen wird geöffnet, vier Mamas gehen hinein. | Sie sind im Haus. |
| 31.5 | Kinderzimmer | Wir schieben die Glastür zu. Im Spiegel sehen wir uns: ein Junge mit roter Jacke, dahinter Mia. |  |
| 35.2 | Kinderzimmer | Hinter dem Glas laufen vier Gestalten vorbei, bleiben gleichzeitig stehen und drehen sich um. |  |
| 40.7 | Kinderzimmer | Es kaut jemand. Mia sitzt neben uns, Nusskuchen in der Hand. | Mia? Du darfst doch keine Nüsse. |
| 46.4 | Kinderzimmer | Blitz. Mia lächelt breit. | Ich weiß. |
| 48.9 | Kinderzimmer | Mia geht zur Glastür, ruft die Mamas und lässt sie herein. | Mama! Hier sind wir! Kommt, Kinder. |
| 53.1 | Geheimtreppe | Hinter dem Bücherregal ist unser Versteck. Sie rennen los, das Regal schließt sich vor ihnen. Unten schluchzt jemand. |  |
| 58.6 | Keller | Die echte Mama hält die echte Mia im Arm. | Mama! Ich bin's! |
| 61.8 | Keller | Mama springt auf, stellt sich vor Mia und schreit uns an. | Nein! Bleib weg von uns! Du bist nicht mein Sohn! |
| 67.0 | Keller | Aus dem Dunkeln tritt der Junge, den wir aus dem Spiegel kennen. | Mama? Wer ist das? |
| 70.8 | Keller | Wir schauen auf unsere eigenen Hände. |  |
| 73.1 | Keller | Oben schiebt jemand das Bücherregal auf. Das Licht flackert, die Familie starrt an uns vorbei zur Treppe. |  |
| 75.6 | Keller | Wir drehen uns um. Die falsche Mama kommt Stufe für Stufe herunter, hinter ihr die falsche Mia und die anderen Mamas. |  |
| 80.3 | Keller | Sie bleibt vor uns stehen, legt uns die Hand auf die Schulter und lächelt stolz. | Gut gemacht, mein Schatz. |
| 84.1 | Keller | Sie gehen an uns vorbei auf die Familie zu. Die Glühbirne platzt. | Nein! |
| 86.5 | Keller | Schwarz. Wer bist du? |  |

Bauen: erst `python schnitt.py mia mia2 mama du echt echt3 falsch schl` (legt die wav-Dateien an), dann `bash alles.sh`.

Zeiten: `regie.js`, `plan.py` und `ton.py` rechnen intern in der Planzeit ohne Einschub; `neu(t)`/`alt(t)` verschieben ab 8,05 s um 5,6 s.
