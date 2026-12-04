# DIE VORAHNUNG · TEIL 1

Neue Serie im Format „Unbekannte Nummer“ (Skill `unbekannte-nummer`), angelehnt an den Stil von Vorahnungs-Horror
(Vision eines Unglücks, Rettung in letzter Sekunde, „der Tod holt sich die Überlebenden in Reihenfolge“). Eigene
Geschichte und Figuren, kein Filmname, kein Blut: Der Absturz wird schwarz geschnitten.

## Geschichte (85,9 s inkl. Endkarte)

0. **Haken (0–2,6 s, 3. Fassung nach Rückmeldung „catcht nicht“):** Sekunde 0 zeigt schon den Höhepunkt – Außenkamera,
   der Bus schlingert schon aufs Geländer zu, kracht durch (Splitter, Lara schreit), kippt über die Kante und stürzt
   in die Tiefe; die Kamera schwenkt mit nach unten (ganz von außen, damit es im kleinen Bild sofort lesbar ist). Groß im Bild:
   „Du siehst den Unfall…“ / „…bevor er passiert.“ (rot). Weißer Blitz, Schnitt in die Vision.
1. **Vision:** Finn (POV) sitzt vorn im Reisebus der Klassenfahrt. Emil zeigt sofort auf den Laster vorn: „Guck mal,
   beim Laster da vorne ist ein Gurt locker.“ – Lara: „Hör auf! Mir ist eh schon schlecht.“ **Unfall in fünf schnellen Schnitten** (Überarbeitung nach
   Rückmeldung „zu billig“): Gurt-Nahaufnahme, Gurt reißt, Laster schlingert – Rohre überschlagen sich, springen auf
   der Fahrbahn, eins knallt in die Frontscheibe (Sprung im Glas, weißer Blitz) – der Fahrer reißt das Lenkrad herum
   („Festhalten!“) – Außenkamera neben der Brücke über dem Abgrund: der Bus kracht durchs Geländer (Splitter, Funken)
   und kippt über die Kante – innen: durch die Frontscheibe rasen die Pfeiler vorbei, das Wasser füllt die Scheibe,
   schwarz.
2. **Aufwachen:** Der Bus steht noch vor der Schule, oben „ABFAHRT IN 0:SS“ (Countdown bis die Tür zugeht). Lara sagt
   exakt denselben Satz wie in der Vision (dieselbe Aufnahme). Regel 1: „Steig aus. Bevor die Türen zugehen.“
3. Finn schreit „Alle raus hier!“, Herr Wolff schickt ihn raus, Emil und Lara kommen mit. Die Tür zischt zu, der Bus fährt
   ohne sie. „Super. Jetzt sind wir die Idioten.“
4. **„12 MINUTEN SPÄTER“:** Martinshörner. Herr Wolff am Telefon: „Der Bus ist… von der Brücke gestürzt?“ – Lara: „Finn…
   woher wusstest du das?“ Regel 2: „Ihr hättet heute sterben sollen. Jetzt holt er euch. In der richtigen Reihenfolge.“
   Regel 3: „Erst Herr Wolff. Dann Lara. Dann Emil. Dann du.“ – Lara: „Finn… was steht da? Zeig her!“
5. Endkarte **WAS TUST DU?** LISTE ZEIGEN / GEHEIM HALTEN · „Teil 2 entscheidet ihr.“ · „Schreib's in die Kommentare!“

## Technik (neu)

| Datei | Neu |
|---|---|
| `set_bus.py` | Reisebus (innen/außen, beweglich, Mitschüler fahren mit), Brücke (Deck, Geländer, Laternen, Pfeiler, Fluss 50 m tiefer, Boote, Ufer), Laster mit Rohren und Gurt, Schule mit Haltestelle |
| `shots.py` | Bus steht, **die Welt fährt** (`welt_bruecke` −y, 15 m/s); Kurve und Absturz drehen/verschieben `welt_dreh` (Drehpunkt am Bus) |
| `timeline.py` | Ereignisse `schwarz` (Absturz), `countdown` (bis die Bustür zugeht), `zeitsprung` („12 MINUTEN SPÄTER“) |
| `assemble.py` | Text-Haken über der Crash-Vorschau (0–2,6 s), Countdown, Zeitsprung-Tafel, Tageslicht-Look, Aufblenden nach dem Schwarz |
| `sound.py` | echte CC0-Geräusche (Reisebus, Reifen + Aufprall, Crash, Rohr, Martinshörner, Wusch; `assets/sfx/QUELLEN.md`) |
| `story.py` | Stimmen: Finn = Leon, Emil = Ben, Lara = Lina, Herr Wolff = Kramer, Fahrer (Referenzen in `tts_cache/refs/`) |

## 4. Fassung (Rückmeldung: „Stimmen emotionslos“, „sieht billo aus“, „Riss wie ein Einschussloch“)

- **Stimmen:** Die alten Takes waren Klone neutraler Referenzen. `voices_emo.py` erzeugt für die 7 dramatischsten Zeilen
  (Emil v03, Fahrer v04, Lara v05, Finn w04/w06, Wolff w05/w11) je 6 VoiceDesign-Entwürfe aus der ursprünglichen
  Figurenbeschreibung + starker Emotion. Auswahl: Text exakt (Whisper), Sprecher nah an der Referenz, dann die
  angestrengteste Variante (Spektral-Neigung). Fahrer v04 von Hand (e2, 252 Hz, alle Entwürfe lagen über der 230-Hz-Grenze).
  Alte Takes: `tts_cache/alt/`.
- **Details** (`details_bus.py`, vor allem für die ersten Sekunden): Schrägseil-Pylone mit Seilfächern, Leitplanke,
  dichteres Geländer in 6-m-Abschnitten (bricht an der Absturzstelle auf), Schaum/Wellen/Kielwasser, Wolken, Hügel,
  Stadt mit Kirche; Bus außen (Spiegel, Klima, Wischer, Zielanzeige, Schriftzug „KLASSENFAHRT“, „Reisen Brandt“),
  innen (Gepäckablagen mit Taschen, Lichtleisten, Monitor, Innenspiegel, Sonnenblenden, Armaturen, Nothammer, Teppich).
  Crash: 28 Funken (Bus schrammt ab dem ersten Bild an der Leitplanke), 18 Glassplitter, 12 Geländerteile (Wurfparabeln).
- **Look:** Höhlen-Schattierung (Workbench-Cavity) im Bus-Set; der Haken (0–2,64 s) in voller Auflösung mit 8×AA,
  im Schnitt Bewegungsunschärfe, mehr Kontrast und Sättigung.
- **Riss:** über den ganzen Bildschirm (Spinnennetz, Äste bis über die Ränder, Splitterkern, Glasschleier).

## 5. Fassung (Rückmeldung: „ein paar Schreie, bis jetzt nur die eine Dame, die Nein ruft“)

- Nur der Ton ist neu (kein neuer Render): `sound.py` baut mit `menge()` einen schreienden Bus aus 21 einzelnen
  Angstschreien (`assets/sfx/schreie/`, CC0). Jeder Einsatz hat eine andere Tonhöhe (−3 bis +2 Halbtöne), Seite und
  Lautstärke, dazu Raumhall.
- Auswahl: Ein AudioSet-Erkenner (AST) hat jede Aufnahme geprüft. Genommen wurden nur Stellen mit „Screaming“ ≥ 0,4 und
  ohne Lachen, Jubel, Sprache oder Musik. Menschenmengen- und Spielplatz-Aufnahmen klangen für ihn nach Reden oder Jubel
  und sind deshalb nicht drin.
- Einsätze:
  - Haken: Der ganze Bus schreit, ab dem ersten Bild leiser, ab dem Aufprall voll, bis zum weißen Blitz.
  - Vision: ab dem Rohr in der Scheibe. Außen (04d) dumpf durch die Buswand, innen (04e) nah, dazu ein Mädchen direkt
    neben Finn. Beim Schwarz harter Schnitt in die Stille.
  - Aufwachen: Finn schreit kurz (+3 Halbtöne), passend zu Emils „Du hast geschrien“. Das ersetzt das Einatmen.
- Die Schreie haben eine eigene schnelle Absenkung (25 ms Vorlauf): Während der Wörter liegen sie ≥ 15 dB unter der
  Stimme, in den Pausen zwischen den Wörtern sind sie voll da.
- Messung: Anteil der Zeit-Frequenz-Punkte (0,8–5 kHz), in denen die Schreie lauter sind als alles andere:

  | Stelle | Anteil |
  |---|---|
  | Haken | 33 % |
  | Fahrer-Zeile | 31 % |
  | außen | 42 % |
  | Laras Zeile | 30 % |
  | Aufwachen | 34 % |

## 6. Fassung (Rückmeldung: „Schreie am Anfang hört man kaum“, „nochmal so einen Catcher“, „der Bus glitscht durch die Leitplanke“)

- **Zeitlupe im Haken** (`zeitlupe.py`):
  - Schrammen in Echtzeit, ab 0,3 s weich auf 0,4-fach: Der Bus kracht in Zeitlupe durchs Geländer und kippt über die
    Kante.
  - Ab 1,55 s weich auf 1,4-fach in den Sturz.
  - Der Haken bleibt 2,64 s lang, der Rest des Videos ist unverändert. `render_shot.py` rechnet die Bildzeit über
    `c.zeit` in die Animationszeit um.
- **Geländer:**
  - Vorher steckte die vordere rechte Ecke des Busses schon vor dem Aufprall bis zu 0,5 m in der Leitplanke, und die
    Abschnitte verschwanden einfach.
  - Jetzt schrammt die Ecke genau an der Leitplanke entlang (Rattern, Funken).
  - Beim Durchbruch werden die Abschnitte (Geländer + Leitplanke) nach außen gedrückt, reißen ab und stürzen mit
    (`abreissen()` in `shots.py`). Das gilt auch für die Außenansicht in der Vision (04d).
- **Ton im Haken:**
  - Die Schreie sind deutlich lauter: 60 % der Zeit-Frequenz-Punkte (0,8–5 kHz), vorher 33 %.
  - Drei einzelne, nahe Schreie: beim Schrammen, beim Aufprall und beim Sturz.
  - Die Reifen sind leiser, weil sie die Schreie verdeckt haben. Dazu schleifendes Metall.
  - Die Zeitlupe ist hörbar: Abwärts-Wusch, Aufprall 2,5-fach gedehnt und tiefer mit Hall, Aufwärts-Wusch in den Sturz.

## Prüfung

- 6. Fassung: neu gerendert sind nur der Haken (79 Bilder, 16 min) und 04d (32 Bilder). 87,7 s, −14,5 LUFS, Spitze
  −2,1 dBFS. Aussprache 19/21 exakt, dieselben zwei Abweichungen. Stimme überall ≥ 16,0 dB über dem Hintergrund.
- 5. Fassung: 87,7 s, −14,5 LUFS, Spitze −2,1 dBFS. Aussprache 19/21 exakt, dieselben zwei Abweichungen wie in der
  4. Fassung (r3 nur Schreibweise; v05 als „Ben? Nein! Nein!“). Stimme überall ≥ 16,0 dB über dem Hintergrund.
- 1080×1920, 87,7 s (4. Fassung: emotionale Takes, mehr Details, Riss über den ganzen Bildschirm); Lautheit nach
  `assemble.py` −15,9 LUFS, danach Verstärkung mit 4× überabgetastetem Begrenzer auf ca. −14,5 LUFS, Spitze ≤ −1,5 dBFS.
  Aussprache 19/21 exakt: r3 nur Schreibweise („3“/„Wolf“); v05 („Finn! Nein! Nein!“) wird im Endmix als „Ben?“
  gehört – der Schrei liegt im Crash-Lärm, einzeln erkennt Whisper ihn richtig, der Untertitel trägt den Namen.
- Aussprache im fertigen Video: 22/22 richtig (20 wörtlich; „50“ statt „fünfzig“, „Wolf“ statt „Wolff“ sind nur
  Schreibweisen)
- Stimme überall ≥ 15,6 dB über dem Hintergrund; Tonhöhe je Figur geprüft (Emils „Gurt locker“ gegen eine Aufnahme in
  Normallage getauscht)

## Ausgabe

- `out/vorahnung_teil1_tiktok.mp4` (nicht im Repo), `out/titelbild.png`, `out/beschreibung.txt`, `out/kommentar.txt`
