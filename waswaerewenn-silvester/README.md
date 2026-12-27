# Was wäre, wenn … du an Silvester einfach nichts machst?

3D-Komödie im Knet-Look, 69 s, 9:16. Zweite eigene Geschichte im Format der „Was wäre, wenn“-Videos, die Ende Dezember 2026 viral gingen
(Analyse in `../KANAELE.md`, Abschnitt „Was gerade viral geht“). Ein Erzähler (Stimme B), kein Beat, keine Effekte.

**Ablauf der Geschichte:** Kollege Jens fragt, was du an Silvester machst → „Nichts“ → der Kaffee fällt, der Drucker hört auf → Kerze und
Foto auf deinem Platz → deine Mutter hört es im Radio → Nachrichten, Schweigeminute, Spendengala → du liegst endlich auf der Couch → das SEK
kommt mit Hütchen durchs Fenster und trägt dich raus, mitsamt der Couch → achtzig Millionen Menschen zählen für dich runter → du schläfst →
alle ziehen die Schuhe aus und schleichen nach Hause, das SEK macht den Mond aus → am Morgen sitzt Jens neben dir: „Und, was machst du an
Ostern?“ Der letzte Satz läuft in den ersten zurück.

## Dateien

Baukasten, Werkzeuge und Reihenfolge der Befehle sind dieselben wie in `../waswaerewenn-raclette/README.md`. Eigen sind hier:

| Datei | Zweck |
|---|---|
| `story.py` | Text (27 Zeilen, 258 Wörter) |
| `orte.py` | neun Schauplätze: Büro, Wohnzimmer, Küche, Studio, Haustür, Bundestag, Gala, Platz bei Nacht, Platz am Morgen; dazu Menge, Mond, Sterne |
| `foto.py` | rechnet das gerahmte Porträt, das in vielen Bildern hängt (`build/tex/foto.png`) |
| `cast.py`, `figur.py` | neue Figuren und die Schaffnermütze |
| `regie.py`, `einstellungen.py` | 61 Einstellungen, an Wörter gebunden |
| `video.py` | Titel, Untertitel, Nachrichtengrafik (erfundener Sender „GLOTZE 24“), Bauchbinden, Countdown |

## Endkontrolle (27.12.2026)

`out/waswaerewenn_silvester.mp4`: 68,9 s, 1080×1920, 30 Bilder je Sekunde, 2.066 Bilder, 61 Einstellungen (im Schnitt alle 1,13 s ein neues
Bild), −15,1 LUFS, Spitze −1,9 dBTP. Kein Schwarzbild, kein Standbild, alle 60 Schnitte sitzen. Stimme: 24 von 27 Zeilen exakt erkannt, der
Rest ist nur Schreibweise; das Stimmbild bleibt gleich, nur der empörte Nachbar klingt mit Absicht anders. Wasserzeichen der Stimme überall
nachweisbar.

## Zum Posten

- Beschreibung: „Schick das der Person, die an Silvester einfach nur schlafen will. 🛋️ #silvester #introvertiert #waswärewenn #animation #comedy“
- Kommentar zum Anpinnen: „Und, was machst DU an Silvester? 👇“
- Zeitpunkt: zwischen 28. und 30.12., danach ist das Thema vorbei. „KI-generierte Inhalte“ einschalten.
