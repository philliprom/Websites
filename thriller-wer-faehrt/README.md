# Wer fährt?

Zug-Thriller mit Wendung als Comic in 3D, 66 s, 9:16. Eigene Geschichte; der Nutzer hat sie am 29.12.2026 ausgesucht („das mit dem Zug klingt nicht
schlecht. Mach das einfach mal“), nachdem ihm „Der Mann auf dem Dachboden“ zu langweilig war („keine Action dahinter“). Mit ihr sind eine leise,
treibende Musik und zwei eigene Stimmen für die beiden anderen Männer freigegeben.

**Ablauf:** Der Zug rast mit zweihundert durch die Nacht, und der Lokführer steht neben dem Schaffner und holt sich einen Kaffee → „Und wer fährt
dann?“ → der Becher fällt, „Da vorne sitzt keiner!“ → anrufen? „Wen denn? Mich?“ → sie rennen acht Wagen nach vorne, Koffer fliegen, der Mann springt
über den Getränkewagen → Tunnel, Licht weg, er reißt einer Frau die Hand von der Notbremse → die letzte Tür klemmt, ein Gegenzug donnert vorbei →
der Schlüssel fällt runter → die Tür geht auf, und da sitzt ein Mann im Hemd und fährt, ganz ruhig: „Hat einer von euch meine Jacke gesehen?“ → hinter
ihnen klickt das Schloss. „Danke. Ab hier fahre ich.“

**Auflösung:** Der Mann mit dem Kaffee ist nicht der Lokführer. Er trägt die gestohlene Jacke des echten (Huber), der Zug war nie führerlos. Er brauchte
nur jemanden, der ihm die Tür zum Führerstand aufschließt.

**Spuren fürs zweite Ansehen:** Die Jacke ist viel zu groß, die Ärmel reichen über die Finger, auf dem Schild steht HUBER. Auf dem Bildschirm im Bistro
läuft eine Fahndung mit seinem Gesicht. Hinter der dunklen Frontscheibe sieht man schwach ein weißes Hemd. Das Tempo bleibt immer bei 200, nichts
gerät außer Kontrolle. Er verhindert den Anruf und die Notbremse. Seine Hand zittert nicht. Im Führerstand hängt ein leerer Bügel mit dem Namen Huber.

**Regeln, die hier gelten** (aus der Rückmeldung des Nutzers): läuft live, Gefahr im ersten Satz, eine Uhr tickt, ein Gegner handelt, alle fünf bis acht
Sekunden passiert etwas Sichtbares, der letzte Satz beantwortet die Frage vom Anfang.

**Grenzen:** keine Bahngesellschaft, keine Marken, neutraler Zug, keine Waffen, kein Unfall, nur Kaffee. Die Uhr läuft höchstens 12 % schneller als echt.
Geprüft: Ein Zug bremst von allein, wenn der Fahrer nicht mehr reagiert (Sicherheitsfahrschaltung, deshalb der Satz „Aber der bremst doch von allein“),
und eine im Tunnel gezogene Notbremse kann der Fahrer überbrücken, damit der Zug nicht im Tunnel stehen bleibt.

## Dateien

| Datei | Zweck |
|---|---|
| `story.py` | Text (31 Zeilen, 253 Wörter), Sprecher, Stützstellen der Uhr |
| `stimme/` | zusammengesetzte Aufnahme mit Wortzeiten, `farbe.json` (Klangausgleich); Werkzeuge in `../alte-akten-dschungel/stimme/werkzeug/` |
| `dialog.py` | setzt den Erzähler (Stimme B) und die beiden anderen Männer zu einem Gespräch zusammen |
| `zeit.py` → `timeline.json` | Zeitleiste: kürzt zu lange Pausen, gibt den Wendungen Luft (`SATZ`, `LUFT` in `story.py`) |
| `einstellungen.py`, `schnittplan.py` | 51 Einstellungen, an Wörter gebunden, und die 2D-Kamerafahrten |
| `bilder.py` | Sitzstoff, Teppich, Leuchtanzeigen, Fahndungsbild, Fenster, Strecke (`build/tex/`) |
| `zug.py` | vier Schauplätze: außen, Bordbistro, Wagen, Führerstand mit Vorraum |
| `leute.py`, `mensch.py`, `kopf.py` | Schaffner, der Mann mit dem Kaffee, Lokführer Huber, Fahrgäste |
| `regie.py`, `dreh.py`, `comic.py` | Spiel und Kamera je Einstellung (Bewegungen sitzen über `wt()` auf den Wörtern), Rechnen, Comic-Look |
| `musik.py`, `mischen.py` | eigene Musik (Puls, Räder, Uhr, Herzschlag), leise unter die Stimmen gemischt |
| `video.py`, `ton.py`, `schnitt.sh` | Untertitel in drei Farben, Leuchtanzeige „KURVE IN 0:SS“; Stimmen auf −15 LUFS; fertiges Video |
| `cover.py` | Titelbild |

## Bauen

```
S=<Werkzeugordner>
$S/bl/bin/python bilder.py                # Bildtafeln
$S/vx/bin/python zeit.py; $S/vx/bin/python schnittplan.py; $S/vx/bin/python ton.py; $S/vx/bin/python musik.py; $S/vx/bin/python mischen.py
./rechnen.sh $S                           # jedes zweite Bild, vier Spuren
./schnitt.sh $S                           # Untertitel, Uhr, Ton → out/wer_faehrt.mp4
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python pruefen.py out/wer_faehrt.mp4
```

## Sprache und Musik

- Drei Stimmen, alle aus dem Sprachmodell, keine echte Person: Stimme B erzählt, der Mann mit dem Kaffee ist jünger und gehetzt, Huber gemütlich.
- Der Erzähler spricht den ganzen Text am Stück, auch die Sätze der anderen. So stimmt die Betonung; `dialog.py` schneidet seine Fassung der fremden Sätze
  heraus und setzt die anderen Stimmen ein. Gefunden und behoben: Ein Rechenfehler (Wurzel aus winzigen negativen Zahlen) ließ die Suche nach echter Stille
  ausfallen, dadurch fehlte zum Beispiel vom „N“ in „Nicht im Tunnel“ 70 ms.
- Übergang der beiden Erzähler-Aufnahmen mitten in l12, vor „Er springt einfach drüber“. Vorher kam „Aber der bremst doch von allein“ aus einer dritten
  Aufnahme, klang anders als der Rest (3,6 dB) und wurde als „brennt“ verstanden.
- `stimme/farbe.json`: leichter Klangausgleich für l19 und l20 (60 % der gemessenen Abweichung).
- Musik: d-Moll, 125 Schläge je Minute, so gewählt, dass zwischen „In einer Minute kommt die Kurve“ und „und da sitzt ein Mann im Hemd“ ganze Takte
  passen. Genau dort bricht sie ab, unter „Danke. Ab hier fahre ich.“ kommt der Puls zurück. Abstand zur Stimme 11 dB, gemessen ab 300 Hz, damit es auf
  dem Handy stimmt.
- `zeichen_zuletzt.sh` setzt das unhörbare KI-Wasserzeichen als letzten Schritt auf die fertige Mischung.

## Endkontrolle (30.12., am fertigen Video gemessen)

| Prüfung | Ergebnis | Grenze |
|---|---|---|
| Länge, Tempo | 65,9 s, 253 Wörter, 233 je Minute, 51 Einstellungen | über 60 s, mindestens 220 |
| Pausen (`build/stimme.wav`) | 6,4 % Stille, längste 0,34 s | 7 %, 0,40 s |
| Lautheit | −15,1 LUFS, Spitze −2,8 dBTP | −15, −1 |
| Musik unter der Stimme | im Mittel 11 dB leiser (ab 300 Hz), engste Stelle 7,1 dB | 9 bis 11 dB |
| Whisper | 27 von 31 Zeilen wortgleich; Rest: „30“ statt „dreißig“, „Brems doch“, „donnernt“, „Dreinummer“ | jede Zeile verständlich |
| KI-Wasserzeichen je 10 s | 0,99 bis 1,00 | über 0,5 in jedem Abschnitt |
| Blitze (mehr als drei je Sekunde) | höchstens 8,0 % des Bildes (erster Schnitt: 26 %) | 25 % der Bildfläche |
| Schwarze Bilder, Standbilder | 0, 0 | 0, 0 |

Dabei gefunden und behoben: Beim Schütteln (b06) schwang der Kopf des Schaffners fast viermal je Sekunde vor der Kamera durchs Bild, und das Licht des
Gegenzugs (w19) pulste 7,5-mal je Sekunde. Beides läuft jetzt unter drei Wechseln je Sekunde. Außerdem ist das Gesicht des Mannes mit dem Kaffee schon ab
1,9 s zu sehen (vorher erst ab 6 s).

## Texte zum Posten

- Beschreibung: „Der Lokführer holt sich einen Kaffee. Und wer fährt dann? 🚆 #thriller #gruselgeschichte #zug #animation #kurzgeschichte“
- Angepinnter Kommentar: „Wer hat's vorher gemerkt? Ein Zug ohne Fahrer bremst eigentlich von allein. 👀 Kleiner Tipp: Achtet mal auf den Bildschirm im Bistro.“
- Titelbild: `out/titelbild.png`. „KI-generierte Inhalte“ einschalten. Geplant: 30.12. gegen 13 Uhr.
