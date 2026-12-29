# Wo wirst du geboren? Deutschland

Gezeichneter Grusel-Trickfilm im Stich-Look, 67 s, 9:16. Eigene Geschichte im Format „Where will you be born?“, das seit dem 23.12.2026 auf
Englisch viral geht und auf Deutsch nicht zu finden war (Analyse in `../KANAELE.md`, Abschnitt „Englischer Raum gegen deutschen Raum“).
Video A im Vergleichstest mit `../horror-dachboden/`. Ein Erzähler (Stimme B), kein Beat, keine Effekte.

**Fassung 2 (29.12.2026).** Der Nutzer zu Fassung 1: „eine Vollkatastrophe von den Pausen her“. Ursache: Text aus Mini-Sätzen und dazu
künstlich eingefügte Stille (zusammen 17 % des Videos, längstes Loch 0,78 s). Jetzt ist es eine durchgehende Erzählung in ganzen Sätzen; Pausen
gibt es nur an Satzenden, so kurz wie beim natürlichen Sprechen, und jede wird im fertigen Ton nachgemessen. Gehetzte Sätze sind beruhigt
(246 Wörter je Minute, wie bei den Videos, die gefallen haben), und der Satz der Oma ist nicht mehr verstellt gesprochen.

**Ablauf:** Mama hängt „dein Todesurteil“ an die Wäscheleine, und du reichst ihr die Klammern → du bist acht, geboren auf einem alten Hof in
Deutschland, und für dich ist das nur ein Bettlaken → Oma lässt vor Schreck die Teller fallen: „Doch nicht in diesen Nächten!“ → nachts bellen
Hunde oben über dem Dach → am Morgen ist das Laken weg, zwei Klammern, keine Spur im Schnee → Oma deckt für vier und nimmt einen Teller wieder
weg: Die bringen es zurück, als Leichentuch, für einen aus diesem Haus → elf Nächte nichts → am 6. Januar hängt es wieder da, aber viel kleiner →
Papa zu kurz, Mama zu kurz, dann drehen sich alle zu dir um → und das Schlimmste: Die Regel gibt es wirklich → such selbst danach, aber sieh
vorher nach, was bei dir noch auf dem Balkon hängt.

## Was belegt ist und was erfunden

- **Echt:** der Brauch, zwischen Weihnachten und dem 6. Januar keine Wäsche aufzuhängen; dass manche Familien sich bis heute daran halten;
  die Vorstellung von der Wilden Jagd als Geisterheer in den zwölf Nächten; das weiße Laken, das zum Leichentuch wird.
- **Volksglaube bleibt Volksglaube:** Im Video heißt es „so erzählt man sich“, auf der Buchseite „so heißt es“. Regional ist der Brauch verschieden.
- **Erfunden:** die Familie, die Hunde über dem Dach, das Laken, das kleiner zurückkommt.
- Quellen (Suchauszüge, mehrere gleichlautend): inFranken, Berliner Zeitung, Berliner Kurier, Stuttgarter Zeitung, Salzburg24, Sonntagsblatt,
  Mimikama, Nordkurier, evangelisch.de. Die Seiten selbst waren von hier aus nicht zu öffnen.

## Dateien

| Datei | Zweck |
|---|---|
| `story.py` | Text (23 Zeilen, 270 Wörter) |
| `stimme/` | Aufnahme und Wortzeiten, bei Bedarf `farbe.json` (Klangausgleich); Werkzeuge in `../alte-akten-dschungel/stimme/werkzeug/` |
| `zeit.py` → `timeline.json` | Zeitleiste: kürzt zu lange Pausen und gibt aneinandergeklebten Sätzen eine kurze Atempause (`SATZ`, `LUFT` in `story.py`) |
| `einstellungen.py`, `schnittplan.py` | 43 Einstellungen, an Wörter gebunden, und die 2D-Kamerafahrten |
| `malen.py` | Globuskarte, Buch mit Stich der Wilden Jagd, Kalender, Wald, Stadt, Handy (`build/tex/`) |
| `kulissen.py`, `bauteile.py` | fünf Schauplätze: Schreibtisch, Hof, Stube, Himmel, Wohnung von heute |
| `figuren.py`, `mensch.py`, `kopf.py`, `skelett.py` | Kind, Mama, Oma, Papa, der Anführer mit dem Geweih, Hunde und Reiter |
| `regie.py`, `dreh.py`, `comic.py` | Spiel und Kamera je Einstellung (Bewegungen sitzen über `wt()` auf den Wörtern), Rechnen, Zeichenlook (Linien, Schraffur, nur Rot bleibt bunt) |
| `video.py`, `ton.py`, `schnitt.sh` | Titel, Untertitel, Beben; Ton auf −15 LUFS; fertiges Video |
| `cover.py` | Titelbild |

## Bauen

```
S=<Werkzeugordner>
$S/bl/bin/python malen.py                 # Bildtafeln
$S/vx/bin/python zeit.py; $S/vx/bin/python schnittplan.py; $S/vx/bin/python ton.py
./rechnen.sh $S                           # jedes zweite Bild, vier Spuren
./schnitt.sh $S                           # Untertitel, Kamera, Ton → out/geboren_deutschland.mp4
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python pruefen.py out/geboren_deutschland.mp4
```

## Sprache

Werkzeuge in `../alte-akten-dschungel/stimme/werkzeug/`; Reihenfolge: `kugel.py` (aufnehmen) → `teil_pruefen.py` → `zusammen.py` → `dehn_satz.py` →
`siegel.py` → `lautzeiten.py` → `zeit.py` → `ton.py`.

- `dehn_satz.py`: Sätze über 7 Silben je Sekunde werden grundtongenau gedehnt, Tonhöhe und Klang bleiben.
- `tonlage.py`: Tonhöhe je Zeile. Fand den Satz der Oma, den alle sieben Aufnahmen eine Oktave höher (verstellt) sprachen; jetzt liegt er in der
  normalen Erzählstimme. Dafür im Sprechtext Komma statt Doppelpunkt und Ausrufezeichen, sonst spielt das Modell eine Rolle.
- `einpassen.py`: setzt eine neu aufgenommene Stelle zeitgleich ein, damit fertige Bilder gültig bleiben.
- `ausklang.py`: lässt ein hart abgehacktes Wort weich ausklingen (am Ende der Aufnahme oder mit `eng` mitten im Text).
- `deutlicher.py`: macht ein einzelnes Wort klarer (Stimmabsatz vor einem Vokal, längeres Wort); der Platz kommt aus der nächsten Pause, alle
  anderen Wörter bleiben auf ihrer Zeit, die Bilder bleiben gültig.

## Endkontrolle (29.12.2026, Fassung 2)

- 67,1 s, 1080×1920, 30 Bilder je Sekunde, 2.012 Bilder, 43 Einstellungen, kein schwarzes Bild, an jedem geplanten Schnitt wechselt das Bild.
- Ton −15,1 LUFS, Spitze −1,7 dBTP. Wasserzeichen des Sprachmodells in allen sieben Abschnitten gefunden.
- Pausen im fertigen Video: 3,0 % Stille, längste 0,32 s (Fassung 1: 17 % und 0,78 s), 246 Wörter je Minute, erste Silbe nach 0,10 s.
- Whisper hört jede Zeile einzeln und ohne Zusammenhang. Zwei echte Verhörer, beide mit `deutlicher.py` behoben, ohne dass sich ein anderes Wort
  verschiebt: „reichst ihr“ klang wie „reichst dir“ (jetzt mit kleinem Stimmabsatz), „vor Schreck“ wie „verschreckt“ („vor“ ist jetzt länger).
  „Wäsche.“ in l22 brach hart ab und klingt jetzt aus (`ausklang.py … eng`).
- Klangfarbe: kein Satz weicht messbar ab. Ähnlichkeit zur Hörprobe der Stimme B 0,93 bis 0,94, Natürlichkeit (UTMOS) 3,6 bis 3,8.
- Nach der Bildkontrolle geändert: Tannenspitzen hinter dem Kalender weg (sahen aus wie Spitzhauben), Lichtspalt hinter den drei Schatten zu,
  Untertitel in der Bettszene über der Mütze statt über den Augen.

## Zum Posten

- Beschreibung: „Häng zwischen den Jahren bloß keine Bettlaken auf. 🌕 Glaubst du an die Rauhnächte? #rauhnächte #wildejagd #gruselgeschichte #aberglaube #animation“
- Kommentar zum Anpinnen: „Wo willst du als Nächstes geboren werden? 👇“
- „KI-generierte Inhalte“ einschalten. Am besten gleich am 29.12. abends: Die Rauhnächte laufen gerade (bis 6. Januar).
- Vergleich mit Video B (`../horror-dachboden/`): am nächsten Tag zur selben Uhrzeit, nach je 24 Stunden Wiedergabedauer, „vollständig
  angesehen“, Aufrufe und neue Follower nebeneinanderlegen.
