# Kanäle – Überblick und Ablauf (Stand 16.11.2026)

**Stand 16.11. abends:** Mondmission pausiert (alle Folgen ~800 Aufrufe, Kanalinhaber: „zu langweilig, nicht aufwendig genug“). Kanal B startet mit **Monsterdöner** (aufwendiger: 5 Figuren, 5 Stimmen, viele Szenen).

Ziel: bis zu 3 TikTok-Kanäle gleichzeitig, ohne durcheinanderzukommen. Grundidee: **3 Kanäle = 3 Versuche.** Jeder Kanal
testet ein eigenes Konzept. Nach etwa 5 Folgen bekommt das Konzept mit den besten Zahlen die meiste Energie.

## Die Kanäle

| | Kanal A | Kanal B | Kanal C |
|---|---|---|---|
| Konto | @gruselwahl.de | neues Konto (aufgewärmt) | noch anlegen |
| Name im Profil | Omas Mondmission 🚀 (pausiert) | Monsterdöner 🧛🥙 | offen |
| Konzept | Oma Gisela holt Opa Heinz vom Mond, Kommentar = 1 Liter | Dönerbude für Monster, 1 Follower = 1 Kunde, Abstimmung wer kommt | eigenes, siehe unten |
| Projektordner | `omas-mondmission-*` | `monsterdoener-*` | eigenes Kürzel |
| Serien-Notizen | `omas-mondmission-serie/README.md` | `monsterdoener-serie/README.md` | `<kürzel>-serie/README.md` |
| Chat | dieser Chat | dieser Chat | eigener Chat |
| Postzeit | 12–13 Uhr | 16–17 Uhr | 19–20 Uhr |

## Regeln gegen Durcheinander

1. **Ein Chat pro Kanal.** Jeder Chat kennt nur seinen Kanal und arbeitet nur in seinen Ordnern. Bei Fragen zu einem Kanal
   immer im passenden Chat schreiben.
2. **Jede Datei zum Posten trägt den Kanal im Namen und in der ersten Zeile:** Video `out/<kürzel>_tagN.mp4`, in
   `beschreibung.txt` steht ganz oben `KANAL: … (@konto)`. Vor dem Posten kurz prüfen: richtiges Konto in der App?
3. **Feste Postzeiten** (Tabelle oben), damit sich die Kanäle nicht gegenseitig Zuschauer wegnehmen und der Tag planbar ist.
   TikTok kann Videos auch zeitgesteuert veröffentlichen (TikTok Studio im Browser), dann reicht einmal am Tag hochladen.
4. **Zahlen und Kommentare** jeden Morgen pro Kanal in den passenden Chat: Studio-Screenshots von gestern und
   Screenshots von Sticker-Kommentaren. Der Chat zählt dann selbst (Liter, Namen usw.).
5. **Kommentare beantworten, schlank:** alle liken, eine Sammelantwort pro Video, nur Fragen einzeln beantworten.
6. **Technik:** Die Engine (`engine/`) ist geteilt. Änderungen nur rückwärtskompatibel (neue Optionen standardmäßig aus).
   Jeder Chat arbeitet auf seinem eigenen Branch. Neue Engine-Bausteine aus diesem Branch holt ein anderer Chat mit
   `git fetch origin claude/gracious-hamilton-5kohce && git checkout origin/claude/gracious-hamilton-5kohce -- engine/`.
7. **Sichere Zonen:** Vor jedem Rendern `node engine/safe_check.cjs <projekt>` laufen lassen, bis „alles frei ✓“ kommt.
   Oben bis 260 px, rechts ab x 920 (y 800–1700) und unten ab 1660 px liegt TikTok-Oberfläche (siehe `engine/README.md`).
8. **Stimmen:** jede Hauptfigur bekommt eine eigene Qwen3-TTS-Stimme (Entwurf + Klon mit `"candidates": 4`), damit
   kein Kanal wie ein anderer klingt. Anleitung: `engine/README.md`, Abschnitt „Qwen3-TTS“.

## Was jeder neue Kanal aus Kanal A lernen sollte

- **Das erste Bild entscheidet.** Mondmission Tag 1: die meisten Zuschauer weg bei 0:01, Ø 9 von 37 s. Deshalb: Action im
  ersten Bild (kalter Einstieg), kurzer Text, starker erster Satz.
- **Kurz:** Hauptfolge höchstens 25 s, pro Satz eine Szene.
- **Geschichte mit offener Frage** (Rätsel, Gegenspieler, Frist) statt nur Namen und Zahlen. Wer dranbleibt, folgt
  (Tag 1: 12 neue Follower bei 746 Aufrufen).
- **Mitmachen mit sichtbarem Ziel** (Tank, Meter, Einwohner …), ehrlich zählen, Namen auf einer Tafel.

- **Stand 17.11.: Der Look selbst ist vermutlich die Grenze.** 13 Videos auf zwei Konten, vier Themen, immer dasselbe Bild:
  die meisten weg bei 0:01. Gezeichnete SVG-Figuren + KI-Stimme wirken neben dem, was sonst auf TikTok läuft, billig.
  Die Cloud-Umgebung hat keine Grafikkarte, deshalb geht hier nur dieser Stil. Besprochen: Produktion auf dem eigenen Rechner,
  falls dort eine NVIDIA-Grafikkarte steckt (freie Bild-/Video-Modelle wie Wan oder FLUX schnell, kostenlos, aber Rechenzeit).

- **17.11.: zwei Testvideos statt Zeichentrick-Geschichten:** `sim-bundeslaender-test/` (Physik-Simulation, keine Stimme,
  Mitmachen über Kommentare) und `techlupe-test/` (Informatik animiert erklärt, für den bestehenden Kanal Tech-Lupe des
  Kanalinhabers, der selbst Informatiker ist).

## Konzept-Ideen für B und C (müssen sich von A und voneinander unterscheiden)

| Idee | Haken im ersten Bild | Mitmachen | Rätsel/Gegenspieler |
|---|---|---|---|
| **Fietland** – Fiete gründet sein eigenes Land auf einer Sandbank | Welle schwappt über die Sandbank, Fiete klammert sich an den Fahnenmast | 1 Kommentar = 1 Sandsack gegen die Flut | Flaschenpost mit Schatzkarte, Nachbarinsel will die Sandbank |
| **Ritterburg aus Pappe** – Kurt (12) baut eine Burg im Hinterhof | Burgmauer kippt auf den Ritter | 1 Kommentar = 1 Stein | Raubritter vom Nachbarhof, geheimer Tunnel |
| **Wanderzirkus** – Zirkus Fiasko ist pleite | Elefant fällt durchs Zelt | 1 Kommentar = 1 Zuschauer | Konkurrenzzirkus, verschwundener Zauberer |

Vorschlag zur Reihenfolge: B startet, sobald das Konto aufgewärmt ist. C erst, wenn A oder B nach einer Woche zeigt,
welche Machart besser läuft. Drei Kanäle täglich kosten viel Nutzungs-Limit, für B und C reicht anfangs jeden zweiten Tag.

## Zweiter Kanal: neue Ideen (18.11.2026)

Kugel-Simulation verworfen (Kanalinhaber: „gibt es zu oft, zu eintönig“). Gezeichnete Geschichten mit KI-Stimme ebenfalls
gefloppt. Neue Richtung: Bewegtgrafik + echte Referenzstimme (wie Tech-Lupe), aber Themen für alle.

1. **Wo geht dein Geld hin? (gewählt 18.11., Folge 1 Döner fertig, siehe `geld-serie/README.md`)** – Alltagspreise aufgeschlüsselt: Döner, Tankfüllung, Kinoticket, Handyvertrag,
   Konzertkarte, Spotify-Stream. Preisschild zerfällt in Teile (Steuer, Miete, Personal, Gewinn …). Zahlen vorher
   recherchieren, als Beispielrechnung kennzeichnen. Diskussionen in den Kommentaren („bei uns kostet er 9 €“).
2. **Rätsel der Geschichte** – echte, gut belegte historische Rätsel (z. B. Kaspar Hauser), mehrteilig mit Cliffhanger.
   Karten, Zeitstrahl, gemeinfreie Bilder. Keine Fälle mit lebenden Beteiligten.
3. **Quiz zum Mitraten** – z. B. Bundesland am Umriss erkennen, Punkte in die Kommentare. Leicht zu machen, aber verbreitet.

## GTA-6-Highlight-Kanal (Idee 19.11.2026, `clips/`)

Clips bekannter deutscher Streamer als TikTok-Highlights, nur mit öffentlicher Erlaubnis (bisher Papaplatte, Regeln in
`clips/streamers.json`). Ablauf: Top-Clips über die offizielle Twitch-Schnittstelle (`clips/twitch_top.py`), Dateien lädt
der Kanalinhaber herunter, Schnitt automatisch (`clips/make_short.py`). Offene Hürden: Twitch-Entwicklerzugang + Freigabe
api.twitch.tv, Facecam-Bereich pro Streamer ausmessen, eigenes neutrales Konto (kein Name, der offiziell wirkt).


## Horror-Kanal „Nachtschicht – Du entscheidest“ (24.11.2026)
Interaktive Horror-Serie im Überwachungskamera-Stil, Format wie @playmalo.com (Du-Perspektive, Abstimmung A/B per
Kommentar), Geschichte eigen. Bilder mit Blender (Cycles CPU in der Cloud), Erzählerstimme Qwen3-TTS VoiceDesign
(tief, langsam; seit 25.11.), eigenes Sounddesign. Teil 1 fertig: `nachtschicht-teil1/` (README mit Ablauf).
Eigener neuer Kanal: Name, Bio und Profilbild in `nachtschicht-kanal/`. Posten abends 20–23 Uhr, „KI-generierte
Inhalte“ an. Wunsch für Teil 2: mehr Gefühl in der Stimme (an spannenden Stellen natürlich höher).

## SO HIGH auf @gruselwahl.de: öffentliche Zahlen (19.12.2026)

Das Konto @gruselwahl.de heißt auf TikTok inzwischen „Crazy.Shit“ (980 Follower, 39.300 Likes, 40 Videos). Dort laufen
die SO-HIGH-Folgen. Abruf ohne Login: `python3 -I engine/tiktok.py profil gruselwahl.de`. Das zeigt nur die letzten
10 Videos. Zuordnung über Datum und Länge; bei „Die Schlange“ meldet TikTok 70 s statt 62 s, dort also nicht ganz sicher.

| Gepostet | Folge | Aufrufe | Likes | Komm. | Shares |
|---|---|---|---|---|---|
| 09.12. | S1F4 Heiligabend | 152.600 | 11,4 % | 68 | 2.112 |
| 10.12. | S1F5 Der Baum | 28.300 | 12,4 % | 13 | 439 |
| 11.12. | S1F6 Weihnachtsmarkt | 3.487 | 11,8 % | 3 | 60 |
| 12.12. | S1F7 Die Schlange | 4.141 | 9,4 % | 1 | 53 |
| 13.12. (3. Advent) | S1F8 Der dritte Advent | 14.900 | 11,1 % | 11 | 170 |
| 14.12. | Krimi „Wer war's?“ | 2.089 | 4,3 % | 2 | 2 |
| 15.12. | S2F1 Der Tierarzt | 6.081 | 8,8 % | 9 | 61 |
| 16.12. | S2F2 Der Follower | 6.116 | 8,5 % | 4 | 24 |
| 17.12. | S2F3 Das Casting | 2.363 | 9,9 % | 2 | 22 |
| 19.12. | S2F4 Der Aufzug | 191 (nach ca. 15 min) | | 0 | 2 |

Gelernt:
- **Das Thema entscheidet über die Reichweite, nicht das Format.** Die drei besten sind Weihnachten mit Familie. Der dritte
  Advent kam genau am 3. Advent und lief nach zwei schwachen Folgen viermal so gut. Alltagsthemen (Staffel 2) blieben bei
  2.000–6.000, obwohl die Like-Rate (9–12 %) überall gut ist.
- **Weihnachtsvideos wachsen bis Weihnachten weiter.** Heiligabend hatte nach einem Tag 53.000, zehn Tage später 152.600.
  Nach dem 26.12. ist dieses Fenster zu.
- **Fast niemand kommentiert** (68 Kommentare auf 152.600 Aufrufe). Jedes Video braucht einen Grund zum Kommentieren
  (zählen, wählen, sich wiedererkennen).
- Der Krimi bleibt eine Sackgasse (4,3 % Likes, 2 Shares).
- Vergleich anderer Kanäle: „Typen von …“-Sketche laufen schwach (Rocket Beans „Arten von Kollegen auf der
  Weihnachtsfeier“: 6.100 Aufrufe bei 69.600 Followern), Weihnachts-Bingo funktioniert (UK-Creatorin: 608.000).

## Allgemeine TikTok-Trends (19.12.2026)

Recherche über die Websuche (Trend-Seiten sind in der Umgebung gesperrt) und öffentliche Profile ohne Login.

- **Die Trends der Woche brauchen fast alle echte Menschen vor der Kamera:** Lip-Sync-Memes, Pärchen-Montagen,
  „Jingle Bell Rock Brazil“-Tanz, Geschenkkörbe, Vlogmas. Trend des Jahres war Nostalgie („2026 is the new 2016“).
  Für Animation lässt sich davon kaum etwas übernehmen.
- **Weihnachten ist das große Thema:** laut TikTok #cozychristmas +170 %, #pinkchristmas +210 %. In Deutschland lagen
  Anfang Dezember #weihnachtsmarkt (97,8 Mio. Aufrufe) und #adventskalender vorn.
- **Bei KI-Animation sind Geschichten mit festen Figuren die größte Kategorie** (Auswertung von rund 77.000 TikToks:
  über 1 Mrd. Aufrufe). Am schnellsten wuchsen KI-Obst-Dramen. Größter Hit: „Fruit Love Island“ (Datingshow-Parodie mit
  Obst, täglich eine Folge, Zuschauer stimmen ab und schicken Ideen): 300 Mio. Aufrufe, 3 Mio. Follower in zwei Wochen.
- **Solche Wellen brechen schnell weg:** ein KI-Katzen-Kanal (4,3 Mio. Follower) hatte im Mai/Juni 2–20 Mio. Aufrufe
  pro Video, am 09.12. noch 20.500; FC Asche (KI-Fußball-Comedy) startete mit ca. 300.000 pro Folge und liegt jetzt
  trotz 53.000 Followern bei 1.200–8.200.

Gelernt:
- 2.000–6.000 Aufrufe sind in der Nische gerade normal, auch bei Kanälen mit 50.000 Followern.
- Die Ausreißer nach oben haben drei Dinge gemeinsam: etwas, das jeder sofort kennt (TV-Show, Weihnachten mit der
  Familie), die Zuschauer machen mit (abstimmen, Ideen schicken, mitzählen), und sie treffen eine aktuelle Welle.
- Daraus: Weihnachts-Bingo am 20.12. (alle drei Punkte), als Nächstes „Die Weihnachts-Datingshow“ (Oma lädt drei
  Kandidatinnen ein, die Zuschauer wählen), und jedes Video endet mit einer Frage, die zum Kommentieren einlädt.

Quellen: Revid „TikTok 2026 Year in Review“, The Decoder, DesignRush und Basic Thinking zu „Fruit Love Island“,
Social Media Today zu den TikTok-Weihnachtstrends 2026.

## Trend-Recherche mit TikToks eigenen Zahlen (20.12.2026)

Quellen: TikTok Creative Center (öffentlich, ohne Login, je Filter nur die Top 3), Region Deutschland, 16 Branchen ×
7/30/90 Tage, also 125 Hashtags mit Videos, Aufrufen und Verlauf. Dazu die USA zum Vergleich, die Gesamtzahlen von 31
Hashtags, öffentliche Profile von 22 Creatorn und 8 virale Clips, angesehen und abgehört. Werkzeuge: `engine/trends/`.

**Größte Welle in der Unterhaltung: „In this town …“** (3D-animierte Roblox-Geschichten mit Erzähler).
- In Deutschland 208 Mio. Aufrufe und 32.000 Videos in 90 Tagen. Gestartet Ende Oktober, seit Mitte November auf dem
  Höhepunkt (Kurve 95–100 bis 18.12.). Weltweit 6,3 Mrd. Aufrufe; die deutsche Form #indieserstadt hat 162 Mio.
- Die großen Creator kommen aus Deutschland und posten auf Englisch:
  - @synelite1: 27,1 Mio. Aufrufe, 771.000 Shares, 63 s
  - @husslarp: 11,3 Mio. Aufrufe, 511.000 Shares, 75 s
  - @urbanblueprint76 (Fortnite-Version): 9,3 Mio. Aufrufe, 61 s
- Alle Videos sind 60–110 s lang, also im Bereich der Creator Rewards.
- Aufbau:
  - eine absurde Stadtregel („In this town, if you …“ oder „everybody … except me“)
  - eine Kette von Beispielen: Oma, Postbote, Bürgermeister mitten in der Rede, 40 Omas vom Bingo-Club, ein Baby
  - „ich“ bin die Ausnahme, dann Duell, Wendung
  - Schluss: „Who won? Comment“
- Ein Ableger macht Kommentare zum Inhalt: Wer kommentiert, kommt mit Bild auf die Wand. Das bringt bis zu 46.000
  Kommentare auf 486.000 Aufrufe. Für uns ginge das nur mit Namen, ohne fremde Profilbilder.
- Nachahmer schwanken stark: 2.000 bis 850.000 Aufrufe beim selben Format, ein Kanal hatte einen Treffer mit 2,2 Mio.
  und sonst 2.000–3.000. Die Unter-Memes (Huss, Pirate Token) fallen schon wieder (Kurve auf 0 bis 32).

**Weitere steigende Trends in Deutschland (Stand 18.12.):**

| Trend | Zahl | Verlauf |
|---|---|---|
| #2026recap (Jahresrückblick) | 11,8 Mio. in 7 Tagen | Sprung am 18.12. |
| #spotifywrapped | 214 Mio. in 30 Tagen | fällt, aber jeder kennt das Format |
| #avengersdoomsday | 210 Mio. in 30 Tagen | Kinostart |
| #lastminutegeschenk | 3,4 Mio. in 7 Tagen | steigt bis Heiligabend |
| #weihnachtsfeier | 36,5 Mio. in 90 Tagen | – |
| #pdc (Darts-WM) | 45 Mio. in 90 Tagen | steigt |
| #vlogmas | 44 Mio. in 30 Tagen | – |
| #erkältung, #rauchstopp | – | steigen, die Vorsätze kommen |

Gesamtzahlen für die Zeit nach Weihnachten: #silvester 6,9 Mrd., #vorsätze 247 Mio., #neujahrsvorsätze 187 Mio.,
#wichteln 400 Mio., #dinnerforone 172 Mio.

Gelernt:
- Manche „Top-Creator“ bei Geschenk- und Rückblick-Hashtags sind bezahlte Werbung: Bei fast 1 Mio. Aufrufen haben sie
  unter 0,2 % Likes. Solche Zahlen sind kein Maßstab.
- Deutsche 3D-Kanäle mit 64-s-Videos liegen meist bei 1.000–50.000 Aufrufen. @angenommen_de hat 51.000 Follower,
  also eine ähnliche Liga wie wir.
- Ohne Login sperrt TikTok die Suche, die Videolisten der Hashtags und „Erkunden“ (Anmeldung oder Bot-Prüfung).
  Das Creative Center zeigt nur die Top 3 je Filter.

## USA: was dort läuft und auf Deutsch fehlt (20.12.2026)

Gleiche Methode wie für Deutschland: Creative Center US (alle 16 Branchen × 7/30/90 Tage), dazu Profile der
Top-Creator, Clips mit Kontaktbogen und die Gesamtzahlen der englischen und deutschen Hashtags (weltweit, laut
TikTok-Hashtagseite).

**„In this …“-Geschichten: das größte Format, auf Deutsch fast leer:**

| Englisch | Aufrufe / Videos | Deutsch | Aufrufe / Videos |
|---|---|---|---|
| #inthistown | 6,3 Mrd. / 495.736 | #indieserstadt | 162 Mio. / 7.416 |
| #inthisworld | 577 Mio. / 36.413 | #indieserwelt | 33 Mio. / 819 |
| #inthishouse | 139 Mio. / 16.968 | #indiesemhaus | 4.421 / 9 |
| #inthiscountry | 5,6 Mio. / 344 | #indiesemland | 5,2 Mio. / 31 |
| #inthisschool | 878.000 / 247 | #indieserschule | 88.700 / 5 |

- Erfinder @larpniverse (1,1 Mio. Follower): 115 Mio. (13.11.) und 66 Mio. (17.11.), im Dezember nur noch
  100.000–640.000 je Video (88–101 s). Die Welle reift.
- @neyroblox23: 17–18 Mio. Ende November, im Dezember 37.000–1,5 Mio. (64–91 s).
- @bellhollow.stories (155.000 Follower, „neue Geschichte jeden Tag“): jetzt 173-s-Videos (36.000–190.000) und
  8-Minuten-Fassungen „alle 3 Teile“ als Grusel (482 s: 524.000, 476 s: 379.000). Die US-Version wird länger und
  düsterer.
- #3rdofdecember (946 Mio. / 71.606): Ableger als Weihnachts-Sound, kurze echte Clips (5–18 s), keine Geschichte.

**Wrapped-Parodien:** #travelwrapped 179 Mio. / 35.562 Videos und steigend; #reisewrapped 0, #gamerwrapped 3,
#sleepwrapped 7 Videos.

**Groß in den USA, aber nichts für uns:**
- #musteatinmycity (32 Mrd.), #citytastetest (15 Mrd.), #lunchinmycity (4,5 Mrd.): TikTok-Wettbewerbe mit
  Gutscheinen bis 1.000 $, nur USA. Deutsch #essenindeinerstadt: 2 Videos, das Format kennt hier keiner.
- #humordegatos (1,7 Mrd.): zusammengeschnittene fremde Katzenclips mit Shop-Links.
- #relatablepain, #oralstory, #dentalscam: 5–12-s-Clips, Werbung für Zahnprodukte.
- #friendsmas (Samsung-Aktion), #discoveryourgift und #theyearinentertainment (TikTok-Kampagnen).
- #silverpalace (Spiel, 891 Mio.), #gilla (Gorilla Tag, 2,5 Mrd.), #piratetoken (Fortnite), Avengers- und
  Panem-Memes, #fruitloveisland (2 Mrd., KI-Obst-Show unter fremder Marke): fremde Spiele, Filme, Marken.

Gelernt: Die Top-3-Creator im Creative Center sind oft zufällige Konten, die den Hashtag benutzt haben. Erst das
Profil zeigt, ob es Geschichte, Werbung oder Reupload ist.

## Was gerade viral geht (26.12.2026)

Gelesen auf öffentlichen Themenseiten und Videoseiten, ohne Konto. Fünf Themenseiten zeigten eine Bot-Prüfung, als mehrere
Abfragen zugleich liefen; danach nur noch einzelne Seiten.

| Video | Follower | Aufrufe | Likes | Geteilt | Länge | Datum |
|---|---|---|---|---|---|---|
| @what_if567 „Danke, gleichfalls“ (3D-Komödie, „Was wäre, wenn …“) | 332 | 120.100 | 15.000 | 6.369 | 56 s | 24.12. |
| @elclassicano „100.000 Euro, wenn dich 30 Leute nicht finden“ | 15.800 | 479.900 in etwa 13 h | 13.300 | 117 | 102 s | 26.12. |
| @warmap.de „Deutschland greift die Schweiz an“ | 2.655 | 471.900 | 13.700 | 672 | 61 s | 24.12. |
| @kunstkamera.tt.de „mit einem echten Russen zusammen“ | 16.700 | 769.900 | 70.300 | 10.800 | 108 s | 20.12. |
| @turbobeagle_de „jedes Auto wird zum LKW“ | 3.312 | 107.100 | 7.550 | 1.404 | 62 s | 16.12. |
| @moldinho7 Familien-Sketch | 11.100 | 392.500 | 39.900 | 8.641 | 47 s | 25.12. |
| @comicalstories_ „thinks he's Brazilian“ (USA, 3D-Trickfilm) | 70.600 | 8,1 Mio. | 1,5 Mio. | 270.500 | 81 s | 21.12. |
| @bizzarehistory.tv „Radium Girls“ (USA, animierte Geschichte) | 460.300 | 14,7 Mio. | 2,0 Mio. | 154.400 | 67 s | 10.12. |

Nachgelesen am 27.12., 04:44 UTC: @what_if567 123.200 Aufrufe (354 Follower), @elclassicano 523.900, @warmap.de 476.200,
@kunstkamera.tt.de 771.500, @comicalstories_ 8,2 Mio. Alle fünf laufen also weiter.

**Der wichtigste Fund:** @what_if567 kommt mit 332 Followern auf 120.100 Aufrufe. Andere Videos dort: 220 bis 14.900, der
Stoff entscheidet also stark. Gemessen am Treffer:
- 226 Wörter in 56 s (242 je Minute), 68 Bilder, im Mittel alle 0,82 s ein Schnitt, fast keine Pausen, leise Musik.
- Zweite Person, ein Erzähler spricht alle Rollen. Einstieg mitten in einer Peinlichkeit, die jeder kennt.
- Jeder Schritt nimmt den vorigen wörtlich und dreht ihn weiter. Früh gezeigte Dinge kehren am Ende zurück.
- Letztes Drittel gespielt rührend, die Schlusspointe führt alles zusammen. Kein Aufruf zum Folgen.

@comicalstories_ (8,1 Mio.) hat 245 Wörter in 81 s, 26 Bilder und **gar keine Musik**; der letzte Satz greift ein frühes Wort auf.

Die großen deutschen Hashtags der Woche waren heiligabend, merrychristmas, ferien und vierteradvent. Die laufenden Memes
(„In my hood“, „Harry“) brauchen echte Menschen vor der Kamera.

**Daraus gebaut:** `waswaerewenn-raclette/` („Was wäre, wenn du beim Raclette das falsche Pfännchen nimmst?“). Aufbau und Tempo
wie bei den Treffern, Geschichte, Figuren und Bilder sind eigene.

**Eigene Zahlen (26.12., 23:31 UTC):** 1.006 Follower, 40.500 Likes, 45 Videos. Nach der Länge zugeordnet: SO HIGH Staffel 2
2.562 bis 6.432 Aufrufe, die letzten zwei Folgen dieser Art aber nur 611 und 1.098. Die roten Akten 706 bis 855.
Bester Wert bleibt S1F4 „Heiligabend“ mit 152.600: Das Thema passte genau zum Tag.

**Zweites Video im selben Format:** `waswaerewenn-silvester/` („Was wäre, wenn du an Silvester einfach nichts machst?“). Figuren,
Requisiten und Skripte stammen aus dem Raclette-Projekt, neu sind Text, sieben Kulissen und die Einstellungen.

**Stand 27.12.:** Beide Videos sind fertig, geprüft und übergeben. Raclette ist für den 27.12. gedacht, Silvester für 28. bis 30.12.
Texte zum Posten stehen in den beiden README-Dateien.

**Weitere eigene Ideen in diesem Format (noch nicht gebaut):**
- „… du Oma ehrlich sagst, dass dir der Pulli nicht gefällt?“ (27. bis 30.12., Umtauschzeit)
- „… du am 1. Januar ins Fitnessstudio gehst?“ (1. bis 5.1., Vorsätze; alle anderen hatten dieselbe Idee)
- „… du am 20. Januar noch ‚Frohes Neues‘ sagst?“ (Mitte Januar)
- „Guten Rutsch“, und dann gehen beide in dieselbe Richtung (30. und 31.12.)

**Bauplan für die Texte:** Peinlichkeit, die jeder kennt → jemand nimmt sie viel zu ernst → Polizei, Nachrichten, Gericht oder
Bundestag → Zeitsprung → gespielt rührendes Wiedersehen → Pointe, die alles zusammenführt und in den ersten Satz zurückläuft.
Rund 250 Wörter, 60 Einstellungen, eine früh gezeigte Sache kommt mindestens zweimal wieder.
