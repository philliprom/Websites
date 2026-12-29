# Der Mann auf dem Dachboden

Horror-Geschichte mit Wendung als Comic in 3D, 75 s, 9:16. Eigener Stoff in der Machart des Videos, das der Nutzer am 28.12.2026 gefunden hat
(Analyse in `../KANAELE.md`, Abschnitt „Fund des Nutzers“). Video B im Vergleichstest mit `../geboren-deutschland/`. Eine Stimme (B) erzählt alles
aus der Ich-Sicht. Kein Beat, keine Effekte.

**Fassung 2 (29.12.2026).** Der Nutzer zu Fassung 1: „ganz in Ordnung vom Videostil her, aber trotzdem nicht so das, was mich begeistert“, dazu die
Sprache. Fassung 1 hatte 23 % Stille und eine zweite, panische Stimme. Jetzt erzählt der Alte die Geschichte in einem Zug, man ahnt ab Satz drei
etwas (die Kellertür), es gibt mehr Komik, und der Schluss führt zurück zum Anfang. Jeder Satz stammt aus der Aufnahme, die ihn am deutlichsten
spricht; gehetzte Sätze sind beruhigt, die Pointen haben Luft.

**Ablauf:** Auf dem Dachboden wohnt seit drei Wochen ein Fremder und glaubt, der Alte hätte es nicht gemerkt → nachts isst er die Reste, nur um die
Kellertür macht er einen großen Bogen → er steht am Bett, der Alte „schnarcht“ → statt der Polizei gibt es Torte, jeden Abend mehr, bis die Leiter
stöhnt → ob ihn jemand vermisst? Nichts in der Zeitung, „das beruhigt mich sehr“ → nachts will der Fremde den Alten retten: Im Keller ist jemand,
gerade kamen Finger durch → „Ach, Junge, das ist doch nur meine Frau“ → der Letzte war ihr zu dünn → Haustür abgeschlossen, Blick auf den Bauch, er
versteht die Sache mit der Torte → „Schatz, Essen ist fertig!“ → oben ist es wieder ruhig, nur gestern Nacht hat die Leiter geknarrt: „Ich glaube,
ich backe mal eine Torte.“

Gezeigt wird nichts Blutiges: Der Schrecken steckt in Augen, Händen und der Tür.

## Dateien

| Datei | Zweck |
|---|---|
| `story.py` | Text (26 Zeilen, 296 Wörter) |
| `stimme/` | Aufnahme und Wortzeiten, bei Bedarf `farbe.json` (Klangausgleich); Werkzeuge in `../alte-akten-dschungel/stimme/werkzeug/` |
| `zeit.py` → `timeline.json` | Zeitleiste: kürzt zu lange Pausen und gibt aneinandergeklebten Sätzen eine kurze Atempause (`SATZ`, `LUFT` in `story.py`) |
| `einstellungen.py`, `schnittplan.py` | 43 Einstellungen, an Wörter gebunden, und die 2D-Kamerafahrten |
| `bilder.py` | Tapeten, Holz, Zeitung, Hochzeitsfoto, Nachthimmel (`build/tex/`) |
| `haus.py` | das Haus im Querschnitt: Dachboden, Küche, Keller, Kellertreppe, Schlafzimmer |
| `mensch.py`, `kopf.py`, `skelett.py` | der Alte, der Fremde (dünn und rund), die Frau, der Vorgänger |
| `regie.py`, `dreh.py`, `comic.py` | Spiel und Kamera je Einstellung (Bewegungen sitzen über `wt()` auf den Wörtern), Rechnen, Comic-Look |
| `video.py`, `ton.py`, `schnitt.sh` | Untertitel, drei gezeichnete Geräuschwörter, Kamerafahrt, Beben; Ton auf −15 LUFS; fertiges Video |
| `cover.py` | Titelbild |

## Bauen

```
S=<Werkzeugordner>
$S/bl/bin/python bilder.py                # Bildtafeln
$S/vx/bin/python zeit.py; $S/vx/bin/python schnittplan.py; $S/vx/bin/python ton.py
./rechnen.sh $S                           # jedes zweite Bild, vier Spuren
./schnitt.sh $S                           # Untertitel, Kamera, Ton → out/horror_dachboden.mp4
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python pruefen.py out/horror_dachboden.mp4
```


## Sprache

Werkzeuge in `../alte-akten-dschungel/stimme/werkzeug/`, Reihenfolge wie in `../geboren-deutschland/README.md`.

- `dehn_satz.py` (Vorgabe `ART=vokal`): dehnt in Sätzen über 7 Silben je Sekunde nur die Vokale, Konsonanten und Pausen bleiben unberührt.
- `stimme/farbe.json`: Klangausgleich für drei Sätze; unter `anlaute` das F von „Finger“, das sonst wie „Singer“ klingt.
- `ausklang.py`: Das letzte Wort war abgehackt, sein letzter Vokal klingt jetzt aus. Dasselbe bei „gerufen“ mitten im Text (Zusatz `eng`, weil der
  nächste Satz direkt daran klebte).
- `zeichen_zuletzt.sh`: setzt das unhörbare KI-Wasserzeichen als letzten Schritt auf die fertige Mischung (braucht die Aufnahme ohne Zeichen). Sonst geht
  es beim Begrenzen stellenweise verloren (Prüfung: `siegel_pruefen.py`, jeder Abschnitt über 0,5).
- Die Torten-Pointe ist einzeln aufgenommen („Aber ich, ich habe ihm lieber eine Torte gebacken“), vorher war sie mit 11 Silben je Sekunde zu schnell.

## Endkontrolle (29.12.2026, Fassung 2)

- 74,6 s, 1080×1920, 30 Bilder je Sekunde, 2.238 Bilder, 43 Einstellungen, kein schwarzes Bild, an jedem geplanten Schnitt wechselt das Bild.
- Ton −15,1 LUFS, Spitze −1,8 dBTP.
- Pausen im fertigen Video: 3,6 % Stille, längste 0,23 s (Fassung 1: 23 % und 0,76 s), 242 Wörter je Minute, erste Silbe nach 0,09 s.
- Whisper versteht 25 von 26 Zeilen wortgenau, die letzte bis auf „hab“ statt „habe“.
- Klangfarbe: kein Satz weicht messbar ab. Ähnlichkeit zur Hörprobe der Stimme B 0,91 bis 0,95, Natürlichkeit (UTMOS) 3,1 bis 3,9; am niedrigsten in
  der aufgeregten Szene am Bett.
- Wasserzeichen des Sprachmodells: Der Begrenzer in `ton.py` hatte es in zwei Abschnitten fast gelöscht (0,13 und 0,24). Es wird jetzt erst auf die
  fertige Mischung gesetzt (`zeichen_zuletzt.sh`) und ist überall da (0,99 bis 1,00).
- Nach der Bildkontrolle geändert: Beim Wort „kreidebleich“ weicht die Farbe aus dem Gesicht; bei „tut er mir fast ein bisschen leid“ sieht man sein
  Gesicht (vorher war der Kopf abgeschnitten); Torte in den Pupillen groß und hell; Schild „Vertreter für Diäten“ lesbar und frei von den TikTok-Knöpfen;
  Untertitel verdecken weder das Vorhängeschloss noch den Zeitungswitz.

## Zum Posten

- Beschreibung: „Auf meinem Dachboden wohnt ein fremder Mann. Er glaubt, ich weiß es nicht. 🍰 #horror #gruselgeschichte #horrorstory #animation #schwarzerhumor“
- Kommentar zum Anpinnen: „Isst du gern Torte? 👇“
- „KI-generierte Inhalte“ einschalten. Für den Vergleich mit Video A am Tag danach zur selben Uhrzeit posten (30.12.).
- Das Vorbild hat leise, dunkle Musik in den Sprechpausen, dieses Video nur Stimme (Wunsch des Nutzers). Wenn es damit nicht zündet, ist das
  die erste Stellschraube.
