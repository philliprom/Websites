# Der Mann auf dem Dachboden

Horror-Geschichte mit Wendung als Comic in 3D, 63 s, 9:16. Eigener Stoff in der Machart des Videos, das der Nutzer am 28.12.2026 gefunden hat
(Analyse in `../KANAELE.md`, Abschnitt „Fund des Nutzers“). Video B im Vergleichstest mit `../geboren-deutschland/`. Erzähler ist Stimme B,
dazu eine zweite Stimme für den panischen Fremden. Kein Beat, keine Effekte.

**Ablauf:** Auf dem Dachboden wohnt heimlich ein Fremder → der Alte weiß es längst und ruft nicht die Polizei, er kocht → Suppe, Klöße, Torte,
der Fremde wird rund → eines Nachts steht er am Bett und will den Alten retten: „In Ihrem Keller ist jemand!“ → „Das ist doch nur meine Frau.“
→ seit drei Wochen hat sie nichts gegessen, der Letzte war ihr zu dünn → Haustür abgeschlossen, Blick auf den Bauch, er versteht die Torte →
drei Riegel auf: „Schatz? Essen ist fertig!“ → der Dachboden ist wieder frei. Isst du gern Torte?

Gezeigt wird nichts Blutiges: Der Schrecken steckt in Augen, Händen und der Tür.

## Dateien

| Datei | Zweck |
|---|---|
| `story.py` | Text (25 Zeilen, 215 Wörter), Zeilen des Fremden in `FREMD` |
| `stimme/` | Aufnahmen mit Wortzeiten: Erzähler, Fremder und `leiter` (nur Zeile l08, weil „knarrt“ sonst wie „knacht“ klang), `farbe.json` (Klangausgleich für vier Sätze); Werkzeuge in `../alte-akten-dschungel/stimme/werkzeug/` |
| `zeit.py` → `timeline.json` | Zeitleiste, setzt beide Stimmen ineinander |
| `einstellungen.py`, `schnittplan.py` | 43 Einstellungen, an Wörter gebunden, und die 2D-Kamerafahrten |
| `bilder.py` | Tapeten, Holz, Zeitung, Hochzeitsfoto, Nachthimmel (`build/tex/`) |
| `haus.py` | das Haus im Querschnitt: Dachboden, Küche, Keller, Kellertreppe, Schlafzimmer |
| `mensch.py`, `kopf.py`, `skelett.py` | der Alte, der Fremde (dünn und rund), die Frau, der Vorgänger |
| `regie.py`, `dreh.py`, `comic.py` | Spiel und Kamera je Einstellung, Rechnen, Comic-Look |
| `video.py`, `ton.py`, `schnitt.sh` | Untertitel, Kamerafahrt, Beben; Ton auf −15 LUFS; fertiges Video |
| `cover.py` | Titelbild |

## Bauen

```
S=<Werkzeugordner>
$S/bl/bin/python bilder.py                # Bildtafeln
$S/vx/bin/python zeit.py; $S/vx/bin/python schnittplan.py; $S/vx/bin/python ton.py
./rechnen.sh $S                           # jedes zweite Bild, zwei Spuren
./schnitt.sh $S                           # Untertitel, Kamera, Ton → out/horror_dachboden.mp4
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python pruefen.py out/horror_dachboden.mp4
```


## Endkontrolle (28.12.2026)

- 63,4 s, 1080×1920, 30 Bilder je Sekunde, 1.902 Bilder, 43 Einstellungen, kein schwarzes Bild, an jedem geplanten Schnitt wechselt das Bild.
- Ton −15,1 LUFS, Spitze −1,9 dBTP. Wasserzeichen des Sprachmodells in allen sieben Abschnitten gefunden.
- Whisper versteht alle 25 Zeilen richtig („sage ich“ klingt umgangssprachlich wie „sag ich“).
- Klangfarbe je Satz: beim Erzähler weicht kein Satz mehr messbar ab. Ähnlichkeit zur Hörprobe der Stimme B 0,90 bis 0,93, Natürlichkeit
  (UTMOS) 3,3 bis 3,8, wie bei den letzten beiden Videos.
- Nach der Bildkontrolle geändert: Braut auf dem Hochzeitsfoto (vorher spitzer Schleier), Lakenseil am Dachfenster, Schriftfarbe auf orangen Bildern.

## Zum Posten

- Beschreibung: „Auf meinem Dachboden wohnt ein fremder Mann. Er glaubt, ich weiß es nicht. 🍰 #horror #gruselgeschichte #horrorstory #animation #schwarzerhumor“
- Kommentar zum Anpinnen: „Isst du gern Torte? 👇“
- „KI-generierte Inhalte“ einschalten. Für den Vergleich mit Video A am Tag danach zur selben Uhrzeit posten.
- Das Vorbild hat leise, dunkle Musik in den Sprechpausen, dieses Video nur Stimme (Wunsch des Nutzers). Wenn es damit nicht zündet, ist das
  die erste Stellschraube.
