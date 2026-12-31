# Das neue Jahr steht vor der Tür

Schnelle Animations-Comedy mit Jonas, 67 s, 9:16, für den 31.12.2026. Eigene Geschichte. Anlass war der Satz des Nutzers vom 30.12., 19:23 Uhr:
„Das Video bekommt auch kaum Aufrufe brauchen was neues“.

**Warum genau so:** Die Comedy mit Jonas hatte auf dem Kanal zuletzt 2.600 bis 6.500 Aufrufe bei 8 bis 10 % Likes, alles danach (rote Fälle, Sagen,
Thriller) 600 bis 1.100. Gleichzeitig läuft auf kleinen deutschen Konten gerade derbe, sehr schnelle Animations-Comedy in Du-Form mit viel Dialog.
Übernommen ist nur die Machart: absurdes Bild in Sekunde 0, rund 220 Wörter je Minute, Schnitt etwa jede Sekunde, jedes frühe Detail zahlt sich aus,
fieser letzter Satz. Figuren, Bilder und Geschichte sind eigene.

**Ablauf:** 2027 steht als grimmiges Baby mit Schärpe vor Jonas' Tür, kommt nicht an die Klingel und tritt dagegen → auf der Couch liegt noch der Alte
(2026): „Noch fünf Minuten.“ → drei Kisten: zweiundfünfzig Mal Montag, die Nebenkostenabrechnung, die Ex → „Du schiebst das ganze Scheißjahr wieder
raus. Der Alte bleibt!“ → draußen zählt die Menge runter, „Eins? Eins!“, die Raketen bleiben am Himmel hängen → nie wieder Montag, aber die Pizza
braucht noch zwei Minuten, für immer → halb Deutschland steht vor der Tür, nur Nachbar Uwe will, dass zu bleibt: Er hat den Böller noch in der Hand →
Jonas macht auf, 2027 ist weg, an der Tür klebt ein Zettel: „Schade. Im Auto war noch dein Lottogewinn.“ → hinten hustet einer, alle springen genau
eins fünfzig zur Seite: 2020, mit Klopapier. „Moin. Ich spring ein.“ → „Und, wie lange bleibst du?“ „Ach. Nur zwei Wochen.“

**Details fürs zweite Ansehen:** die Fußmatte „NICHT VOR 14 UHR“, Kistenstapel „BLOSS NICHT ÖFFNEN“, die Posten auf der Rechnung („NOCHMAL MÜLL“, „LUFT“,
„GRUNDLOS“), der Kalender auf dem 31. Dezember, die Uhr auf fünf vor zwölf, die vielen Schlösser an der Tür, der Böller mit der Aufschrift „BUMM“,
und in der letzten Sekunde Uwe mit verkohltem Partyhut hinter dem Fenster.

**Regeln, die hier gelten** (aus der Rückmeldung des Nutzers): eigenständiges Video, kein Teil 2; über 60 s; Haken im ersten Bild; keine Soundeffekte und
keine Musik im Video (wie bei SO HIGH, der Sound kommt in TikTok darunter); Stimme B erzählt, jede Figur hat eine eigene, gleichbleibende Stimme; keine
toten Pausen, keine abgeschnittenen Satzenden.

**Grenzen:** kein Alkohol, keine Drogen, keine Marken, keine echten Personen, keine Verletzung (Uwes Böller geht in der letzten Sekunde
doch noch los, verkohlt ist danach nur sein Partyhut).

## Dateien

| Datei | Zweck |
|---|---|
| `story.py` | Text (38 Zeilen, 245 Wörter), Sprecher, Pausen |
| `dialog.py` | setzt Erzähler und Figurenstimmen zu einem Gespräch zusammen; `ersatz` tauscht einzelne Sätze gegen eine andere Aufnahme derselben Stimme |
| `zeit.py` → `timeline.json` | Zeitleiste: kürzt zu lange Pausen, gibt engen Stellen etwas Luft |
| `einstellungen.py`, `schnittplan.py` | 58 Einstellungen, an Wörter gebunden |
| `cast.py`, `figur.py`, `bau.py` | Figuren aus Knete: 2027, der Alte, Jonas, Ex, 2020, Uwe, Menge |
| `haus.py`, `orte.py`, `kulissen.py`, `dinge.py`, `muster.py`, `bilder.py` | Haustür, Wohnzimmer, Ofen, Straße mit Menge, Requisiten, Aufdrucke |
| `regie.py`, `dreh.py`, `rechnen.sh` | Spiel und Kamera je Einstellung, Rechnen in zwei Spuren |
| `video.py`, `schnitt.sh`, `cover.py` | Titelfrage, farbige Untertitel, Countdown, Türspion, Rechnungsstempel; fertiges Video; Titelbild |
| `ton.py`, `lautheit.py`, `pruefen.py`, `technik.py` | Lautheit, Whisper-Prüfung Zeile für Zeile, technische Prüfung |

## Bauen

```
S=<Werkzeugordner>
$S/bl/bin/python muster.py; $S/bl/bin/python bilder.py                      # Aufdrucke und Muster
$S/vx/bin/python zeit.py; $S/vx/bin/python schnittplan.py; $S/vx/bin/python ton.py
PY=$S/bl/bin/python bash rechnen.sh 0                                       # jedes zweite Bild
PY=$S/bl/bin/python bash rechnen.sh 1                                       # Zwischenbilder, dann 30 Bilder je Sekunde
bash ../alte-akten-dschungel/stimme/werkzeug/zeichen_zuletzt.sh $S neujahr-vor-der-tuer <Gespräch ohne Zeichen.wav>
bash schnitt.sh $S                                                          # → out/neujahr_vor_der_tuer.mp4
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python pruefen.py out/neujahr_vor_der_tuer.mp4
```

## Sprache

- Erzähler ist Stimme B (`eigen_km_3`), dieselbe wie in „Wer fährt?“. 2027, der Alte, die Ex, der Teenager, die Schwangere, Uwe und 2020 haben je eine eigene,
  vom Sprachmodell erfundene Stimme; kein echter Mensch steckt dahinter. Die Rufe der Menge sind vier dieser Stimmen übereinander.
- Der Erzähler ist in zwei Blöcken am Stück gesprochen, nicht Satz für Satz: So bleibt die Klangfarbe über das ganze Video gleich (Ähnlichkeit zur Vorlage je
  4 bis 5 s: 0,89 bis 0,93; Maßstab aus einer einzelnen Aufnahme: 0,91).
- Ein Satz („Und die dritte Kiste klopft von innen.“) stammt aus einer anderen Aufnahme desselben Blocks, weil „klopft“ sonst wie „klop“ klang.
- „Moin. Ich spring ein.“ (2020) stammt aus einer zweiten Aufnahme derselben Stimme: In der ersten fehlte das „sch“, Whisper hörte „Ich bringe ein“. Der neue
  Satz sitzt an derselben Stelle, alle anderen Zeiten sind unverändert.
- Keine Geräusche und keine Musik im Video: leisen TikTok-Sound beim Hochladen drunterlegen.

## Endkontrolle (31.12., am fertigen Video gemessen)

| Prüfung | Ergebnis | Grenze |
|---|---|---|
| Länge, Tempo | 66,7 s, 245 Wörter, 223 je Minute, 58 Einstellungen | über 60 s, mindestens 220 |
| Pausen | 5,9 % Stille, längste 0,27 s; 0,76 s Bild nach dem letzten Wort | 7 %, 0,40 s |
| Lautheit | −15,1 LUFS, Spitze −1,7 dBTP | −15, −1 |
| Whisper | 33 von 38 Zeilen wortgleich; Rest nur Schreibweise: „52“, „2020“, „1,50“, „geht es“ statt „gehts“, „springe“ statt „spring“ | jede Zeile verständlich |
| KI-Wasserzeichen je 10 s | 1,00 in allen sieben Abschnitten | über 0,5 in jedem Abschnitt |
| Blitze (mehr als drei je Sekunde) | höchstens 22 % des Bildes (fliegende Wecker bei 12,8 s) | 25 % der Bildfläche |
| Schwarze Bilder, Standbilder | 0, 0 (2.002 Bilder, 30 je Sekunde) | 0, 0 |
| Zwischenbilder gegen ihre Nachbarn | je Einstellung in der Mitte 0,9 bis 1,3 (fliegende Wecker 1,6); einzelne Ausreißer nur bei gewollten Stößen und Zittern | über 1,8 ansehen |

Dabei gefunden und behoben: In „Ich spring ein“ war das „sch“ verschluckt (neu gesprochen). Beim Blick durch den Türspion lagen die Untertitel über den
Mündern (tiefer gesetzt), und Uwe winkte sich vor das eigene Auge. Die Hustenwolke sah aus wie durchsichtige Blütenblätter (jetzt drei Wölkchen aus Knete).
Und als Jonas den Zettel entdeckt (51 s), rutschte sein Kopf mitten durch den Türpfosten: Jetzt steht er schon in der Tür und dreht nur den Kopf.

## Texte zum Posten

- Beschreibung: „2027 steht vor deiner Tür. Machst du auf? 🚪🎆 #silvester #2027 #neujahr #animation #comedy“
- Angepinnter Kommentar: „Würdest du aufmachen? Schreib AUF oder ZU 👇“
- Titelbild: `out/titelbild.png`. „KI-generierte Inhalte“ einschalten. Geplant: 31.12., mittags bis früher Abend.
