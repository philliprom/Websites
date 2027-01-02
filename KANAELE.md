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
- ~~„… du am 1. Januar ins Fitnessstudio gehst?“~~ (27.12. abgelehnt: zu langweilig, nicht wieder vorschlagen)
- „… du am 20. Januar noch ‚Frohes Neues‘ sagst?“ (Mitte Januar)
- „Guten Rutsch“, und dann gehen beide in dieselbe Richtung (30. und 31.12.)

**Bauplan für die Texte:** Peinlichkeit, die jeder kennt → jemand nimmt sie viel zu ernst → Polizei, Nachrichten, Gericht oder
Bundestag → Zeitsprung → gespielt rührendes Wiedersehen → Pointe, die alles zusammenführt und in den ersten Satz zurückläuft.
Rund 250 Wörter, 60 Einstellungen, eine früh gezeigte Sache kommt mindestens zweimal wieder.

## Englischer Raum gegen deutschen Raum: Nischen zum Übersetzen (27.12.2026, abends)

Auftrag: genauer suchen, Englisch mit Deutsch vergleichen, Nischen finden, die auf Deutsch fehlen. Alle Zahlen stammen von
öffentlichen Videoseiten, gelesen am 27.12. zwischen 21:10 und 21:35 UTC. **Gebaut wird erst nach der Auswahl.**

### 1. „Wo wirst du geboren?“ (düstere wahre Orte, Du-Form, Trickfilm): auf Deutsch nicht gefunden

| Video | Follower | Aufrufe | Likes | nach |
|---|---|---|---|---|
| @gnosisexplains Türkei | 1.648 | 347.800 | 33.700 | 6,5 h |
| @worstspawn Nagoro (Puppendorf) | 2.416 | 236.800 | 22.600 | 9 h |
| @random_spawn1 Äthiopien | 26.300 | 226.000 | 17.700 | 42 h |
| @worstspawn Nordkorea | 2.416 | 132.100 | 12.900 | 4,8 h |
| @histoirederue__ Madagaskar | 870 | 56.400 | 5.477 | 9,3 h |
| @gnosisexplains Italien / Bulgarien / Japan | 1.649 | 53.900 / 27.800 / 23.900 | 5.055 / 2.430 / 2.426 | 1,8 bis 3,3 h |

- Welle läuft erst seit 23.12. @worstspawn hat überhaupt nur zwei Videos.
- Aufbau: Weltkugel dreht sich, Nadel fällt („Where will you be born this time?“) → Land → Alter und Schock im selben Satz →
  Rätsel mit Hinweisen → Wendung → „Und das Schlimmste: Das ist echt.“ → wahre Zahlen → „Such selbst danach“. 63 bis 86 s,
  rund 250 Wörter, neues Bild alle 1,5 bis 3 s, fast schwarz-weiß mit einer Farbe, große starre Augen.
- Schon verbraucht (nicht nacherzählen): Krebsdorf Türkei, Nagoro, Sinhung, Lippenteller Äthiopien, Buenos Aires, Madagaskar,
  Italien, Bulgarien, Japan.
- Deutsche Fassung: mehrere Suchen ohne Treffer. Das ist ein Hinweis, kein Beweis. Ein Konto @so.geboren ist nicht abrufbar.
- **Eigene Folgen** (Fakten bisher nur aus Suchauszügen, die Quellseiten waren von hier nicht lesbar; vor dem Bau absichern): Rüterberg an der Elbe (ringsum eingezäuntes DDR-Dorf, Tor um 23 Uhr zu, wer zu spät kam, schlief draußen; am 8.11.1989 zur
  „Dorfrepublik“ erklärt, einen Tag vor dem Mauerfall; Quellen bpb, taz, planet-wissen). Centralia, USA (Kohlebrand unter der Stadt
  seit 1962, 1981 bricht ein Zwölfjähriger im Garten der Großmutter ein; keinen Namen nennen). Longyearbyen (kein Verbot, aber
  Schwangere müssen zur Geburt aufs Festland, Beerdigungen gehen wegen Permafrost nicht).

### 2. Sagen-Monster (Volkssagen als Horror-Trickfilm): Nachfrage auf Deutsch belegt, deutsche Monster fehlen

- Englisch: @dreadarchives1 El Silbón **35,3 Mio.** Aufrufe (20.12.). Zwölf gemessene Folgen: 143.300 (nach 5,5 h) bis 35,3 Mio.,
  Mitte rund 1 Mio. @sontungmck4 (42.900 Follower) 4,6 Mio. mit Krampus und El Silbón.
- Deutsch: @bestienarchiv hat El Silbón Szene für Szene nachgebaut, **1,0 Mio. Aufrufe mit 3.840 Followern** (22.12.). Seine nächsten
  Folgen: 17.400 und 5.113 (nach knapp 4 h). Spätere deutsche El-Silbón-Videos anderer Konten: 354 und 1.371. Schnell sein zählt.
- @scarrylab (6.805 Follower): „Bin ich schön?“ 391.500; Aberglaube „Tu das NIEMALS“ 102.300, 79.700, 17.300, 11.700, 7.078, 2.457.
- @nightmarewhisper2 (36.200 Follower), Rauhnacht-Geschichten mit stehenden KI-Fotos: 1.202 bis 4.324 (ein älteres Video 124.900).
- Aufbau des Treffers: Regel in den ersten 12 s („klingt er weit weg, steht er hinter dir“) → Steckbrief mit Gefahrenstufe → drei
  Gegenstände an der Tür → Vorgeschichte als Schattenspiel → die Nacht → letzte Zeile bringt die Gefahr zurück.
- **Eigene Folgen** (Sagen ebenfalls nur aus Suchauszügen, vor dem Bau absichern):
  - „Häng zwischen den Jahren NIEMALS Wäsche auf.“ Wilde Jagd, läuft bis 6.1. Der Volksglaube sagt, das Laken wird zum Leichentuch.
    Belegter Spruch aus der Sammlung von Emil Sommer: „Hast du geholfen jagen, mußt du auch helfen nagen.“
  - „Geh um Mitternacht NIEMALS in den Stall.“ Die Tiere sprechen; Kärntner Sage: der Bauer lauscht, am Morgen liegt er tot da.
  - „Gib ihm NIEMALS die Hand.“ Der Gonger von Sylt und Amrum, die Hand wird schwarz und fällt ab (Landesportal Schleswig-Holstein).
  - Der Aufhocker: springt nachts auf den Rücken und wird mit jedem Schritt schwerer, bis Glocken oder Licht ihn vertreiben.

### 3. Überlebens-Simulation aus der Ich-Sicht (3D)

- Englisch: @simulator_universe Kreuzfahrtschiff 31,4 Mio., @blocky.animations2 4,1 Mio., @thewhatifstudio 2,6 Mio.,
  @whatif.physics3d 2,1 Mio., @butwhatwouldhappen Aufzug 1,5 Mio., @whatif.thishappenes 165.000 mit 135 Followern.
- Deutsch gibt es Anfänge: @wasdannpassiert4 ICE mit 1.000 km/h 18.900 (118 Follower), @stelldirvordu_ 9.717.
- Haken: Der größte Treffer hat kein gesprochenes Wort und lebt vom Ton. Wir bauen zurzeit ohne Geräusche.
- Eigene Folge: „Du brichst auf einem zugefrorenen See ein“ mit laufender Uhr und Puls. Die Zeiten noch belegen.

### 4. Verrückt, aber wahr (Geschichte als greller Trickfilm)

- Englisch: @mountainsageoffical, elf gemessene Videos vom 15. bis 27.12., **alle über 150.000**, Spitze 6,8 Mio. (Tanzwut) und
  5,3 Mio. Fast nur Text und Musik. @bizzarehistory.tv Radium Girls 15,4 Mio.
- Deutsch: @horror.jackpot (19.800 Follower) Schlafdorf in Kasachstan 199.100, ebenfalls fast nur Text.
- Unsere roten Akten erzählen auch Wahres und lagen bei 706 bis 855: Das Thema allein trägt nicht, es braucht den grellen Look.
- Eigene Folge: Erfurt 1237, Kinder tanzen aus der Stadt bis nach Arnstadt (Überlieferung, u. a. Bechstein).

### Aussortiert

Monster-Roulette (auf Deutsch schon @scarrylab und zwei YouTube-Kanäle), Versteck-Challenge (@elclassicano, 716.600; ein englisches
Original war nicht zu finden), Roblox-Geschichten (damals als „abgegrast“ notiert; **das war falsch**, siehe 29.12. abends), wortlose Alltagsclips (nichts zu übersetzen),
Geschichten von vier bis fünf Minuten.

**Reihenfolge der Empfehlung:** erst „Wo wirst du geboren?“ mit Rüterberg, weil dort das Tempo zählt, direkt danach die Wilde Jagd
(Thema passt bis 6.1. zum Tag, wie bei unserem besten Video „Heiligabend“ mit 152.600).

**Nachgelesen am 28.12., 00:02 UTC (2,5 h später):** „Wo wirst du geboren?“ zieht weiter an: Türkei 516.100 (vorher 347.800), Nagoro
311.900 (236.800), Nordkorea 194.400 (132.100), Italien 129.700 (53.900). @bestienarchiv steht dagegen: El Silbón 1,0 Mio., danach
17.600 und 5.325. Reine Monster-Geschichten sind auf Deutsch also wackliger, als die Million vermuten lässt.

**Empfehlung danach (28.12.):** beides verbinden. Rahmen von „Wo wirst du geboren?“ (Weltkugel, Du-Form, Kind, „such selbst danach“),
Stoff ist das Wäscheverbot der Rauhnächte. Einstieg: „Wo wirst du geboren? Deutschland. Und deine Mutter hängt gerade dein
Todesurteil auf.“ Schluss: „Was hängt gerade bei dir?“ Echt ist das Verbot, die Geister bleiben erkennbar Volksglaube. Muss vor
Silvester raus. Rüterberg wird Folge 2.

**Zum Lesen der Zahlen:** Themenseiten (`/discover/`, `/tag/`) zeigen eine Bot-Prüfung, nicht mehr aufrufen. Einzelne Videoseiten
nacheinander gehen. Die Einbett-Seiten von Profilen antworten nach etwa sechs Abrufen mit Fehler 429, dann Pause machen.

## Fund des Nutzers: „Horror mit guter Geschichte“ (28.12.2026)

[„Er vergiftet seine eigene Suppe. Drei Tropfen“](https://www.tiktok.com/@storiesde.du/video/7722981827547254049) von @storiesde.du
(19.900 Follower), gepostet am 24.12.: **863.200 Aufrufe**, 39.600 Likes, 58 Kommentare, 4.025 mal geteilt, 3.446 mal gespeichert, 72 s.

- **Einstieg:** Der erste Satz ist zugleich Schock und Plan. Danach zwei Sätze Erklärung, dann läuft der Plan.
- **Erzählweise:** innerer Monolog, 124 Wörter (rund 103 je Minute), Sätze aus drei bis acht Wörtern, alle 5 bis 10 s kippt die Lage.
- **Bild:** 3D mit dicken Tuschelinien und harten Schatten, eine kräftige Farbe je Ort, extreme Blickwinkel, Nahaufnahmen, neues Bild
  alle 1,5 bis 5 s. Zwei Figuren, wenige Orte. Runde fette Untertitel mit zwei bis vier Wörtern und farbigem Schlüsselwort.
- **Kommentare:** nur 58, die Reichweite kommt vom Anschauen und Teilen, nicht vom Streiten.
- **Ton:** 12 Pausen über 0,45 s, zusammen 28 s von 72 s, und darin liegen leise, tiefe Töne (vor allem 60 bis 300 Hz) knapp unter Sprachpegel:
  dunkle Musik trägt die Pausen. Unsere beiden Videos haben nur Stimme. **Gelernt am 29.12.:** Ohne Musik wirkt jede Pause wie ein Loch; Mini-Sätze mit Pausen dazwischen
  lassen sich nur mit Musikteppich nachbauen. Reine Stimme braucht eine durchgehende Erzählung (siehe unten).

### Vergleichstest A gegen B

| | A „Wo wirst du geboren? Deutschland“ | B „Der Mann auf dem Dachboden“ |
|---|---|---|
| Ordner | `geboren-deutschland/` | `horror-dachboden/` |
| Idee | Vorschlag aus dem Nischenvergleich: echte Regel der Rauhnächte | eigener Stoff in der Machart des Fundes |
| Bild | fast schwarz-weiß wie ein alter Stich, nur Rot leuchtet | kräftige Farben, Haus im Querschnitt |
| Frist | vor Silvester, spätestens bis 6.1. | keine |

**Rückmeldung des Nutzers zu Fassung 1 (29.12.):** A „eine Vollkatastrophe von den Pausen her“, B „ganz in Ordnung vom Videostil her, aber
trotzdem nicht so das, was mich begeistert“, bei beiden: „vor allem achte auf die Sprache“. Nachgemessen (Stille ab 0,12 s im fertigen Ton):

| | Stille | längste | Pausen über 0,45 s | Wörter je Minute |
|---|---|---|---|---|
| Rote Akten mit Stimme B (gefielen) | 1–5 % | 0,16–0,25 s | 0 | 212–247 |
| Raclette, Silvester | 6–10 % | 0,31–0,34 s | 0 | 228–234 |
| A, Fassung 1 | 17 % | 0,78 s | 6 | 209 |
| B, Fassung 1 | 23 % | 0,76 s | 5 | 207 |
| A, Fassung 2 | 3,0 % | 0,32 s | 0 | 246 |
| B, Fassung 2 | 3,6 % | 0,23 s | 0 | 242 |

Fassung 2 beider Videos: neuer, durchgehend erzählter Text; eine kurze Atempause (mindestens 0,15 s) kommt nur dort dazu, wo die Stimme zwei Sätze
aneinandergeklebt hat; bei B nur noch eine Stimme und eine neue, bösere Geschichte.
Die Pausen gehören seitdem zur Endkontrolle: höchstens 7 % Stille, kein Loch über 0,40 s, mindestens 220 Wörter je Minute.
Ohne die künstlichen Pausen sprach das Modell stellenweise gehetzt (bis 12 Silben je Sekunde). Die Videos, die gefielen, liegen im Mittel bei 6,7 bis 6,8 Silben je
Sekunde, und nur etwa jedes zwanzigste Stück ist schneller als 8; schnellere Sätze werden seitdem beruhigt (`dehn_satz.py`). Auch die Tonhöhe je Zeile gehört
zur Kontrolle (`tonlage.py`): Wörtliche Rede spricht das Modell gern verstellt, in den Videos, die gefielen, springt die Stimme höchstens für zwei Wörter so hoch.
Dazu hört die Spracherkennung jede Zeile einzeln und ohne Zusammenhang: Was sie falsch versteht, versteht auch jemand, der nur halb zuhört. So fielen
„reichst dir“ statt „reichst ihr“ und „verschreckt“ statt „vor Schreck“ auf. Und kein Satz darf mitten im Laut abbrechen (`ausklang.py`, `deutlicher.py`).

Beim Bild prüfe ich seitdem jede Sekunde des fertigen Videos statt nur drei Stichproben je Einstellung: So fiel erst am Ende auf, dass bei „Da tut er mir
fast ein bisschen leid“ der Kopf abgeschnitten war. Bilder müssen zum gesprochenen Wort passen („kreidebleich“ heißt: Das Gesicht wird blass).

Fair vergleichen heißt: gleiche Uhrzeit an zwei Tagen hintereinander, beide mit „KI-generierte Inhalte“, Zahlen jeweils nach 24 h ablesen.
Wichtiger als die Aufrufe sind dabei die durchschnittliche Wiedergabezeit und der Anteil, der ganz zu Ende schaut.

## Was gerade läuft (29.12.2026, abends)

Anlass: „die ganzen neuen Videos, die performen nicht“, dazu die Frage, ob der Roblox-Stil noch aktuell ist. Alle Zahlen von öffentlichen
Seiten, gelesen am 29.12. zwischen 18:26 und 18:48 UTC. Gebaut wird erst nach der Auswahl.

### Eigener Kanal

- „Wäscheleine“ (29.12., 13:01 Uhr): 838 Aufrufe nach 6,4 h, 843 nach 6,8 h, steht also. 7,0 % Likes, 0,24 % geteilt, 0,83 % gespeichert.
- Diese Quoten sind so gut wie bei den Treffern der anderen („Taxi“: 6,2 / 0,12 / 0,67 %). Wer es sieht, mag es, es sehen nur zu wenige. Vorsicht: kleine
  Zahl, und Follower liken lieber. Entscheidend wäre die Wiedergabezeit, die steht nur im Studio.
- Seit 20.12. endet jedes Video bei 600 bis 1.100, egal ob SO HIGH, rot oder schwarz-weiß. Davor 2.569 bis 6.452, bestes 152.600.
- „Dachboden“, Raclette und Silvester sind öffentlich nicht zu sehen; „Dachboden“ ist für den 30.12. geplant.

### Roblox / „In this town“: aktuell, aber fast nur auf Englisch groß

- TikTok Creative Center, Deutschland: #inthistown steht am 26. und 27.12. auf dem Höchstwert 100. In 90 Tagen 49.529 Videos und 288,4 Mio. Aufrufe, am
  20.12. waren es 32.354 und 208,3 Mio. Das sind im Schnitt rund 4.700 Aufrufe je neuem Video.
- Englisch: @synelite1 (sitzt in Deutschland) 744.400 nach 24 h, @husslarp 1,1 Mio., @talesbyyoshi 1,8 Mio. Der Erfinder @larpniverse fällt von 122,4 Mio.
  auf 37.000 bis 76.000 je Video.
- Düstere Fassung: @bellhollow.stories (Konto seit 20.11., 168.000 Follower), täglich eine Horrorgeschichte von rund acht Minuten, 259 Wörter je
  Minute. Die letzten zehn: 29.800 bis 804.700.
- Deutsch: @weltohnelogik einmal 131.300 (düstere Engel-Geschichte), sonst 1.390 bis 21.700. @storyhausen (21.200 Follower) 309 und 304.

### Auf Deutsch stark

| Format | Kanal | Aufrufe | Konto |
|---|---|---|---|
| Thriller mit Wendung | @storiesde.du | 941.200 · 908.300 (nach 9 h) · 364.300, ein Flop mit 14.500 | seit 16.11., 15 Videos, 22.000 Follower |
| Weltall („Was passiert, wenn …“) | @weltallalarm | 1,9 Mio. · 636.800 · 567.300, sonst 3.600 bis 151.200 | seit 29.11., 48.000 Follower |
| Autos und Dorfdisko, gleicher 3D-Look wie SO HIGH | @turbobeagle_de | 162.800 · 147.200 · 133.600 · 113.800 | seit 18.03., 3.434 Follower |
| Alltags-Simulation | @what_if567 | 123.200 (27.12.) · 79.900 · 70.100, sonst 200 bis 14.900 | seit 16.12., 607 Follower |

- **Auf Werbung prüfen:** Vier der zehn letzten Videos von @turbobeagle_de sind als Werbung markiert (darunter 244.300 und 135.900), oben stehen nur die
  anderen. Bei den übrigen geprüften Treffern fehlt die Markierung. `engine/trends/zahlen.py` zeigt sie jetzt an.
- **Gemeinsam ist den Kanälen genau ein Format**, nicht das Alter: Viele sind wenige Wochen alt, @angenommen_de ist aber von 2020.
- @storiesde.du arbeitet laut Profiltext mit Claude. Vor dem ersten Treffer standen dort nur vier Videos. Teil 1 trägt die Reichweite, jeder weitere Teil verliert.
- **Ein neues Konto allein hilft nicht:** Unsere „Nachtschicht“ (langsam, ohne Wendung) hatte im November 61 Aufrufe auf @monsterdoener und 275 hier.

### Machart der Treffer, gemessen

| | Länge | Wörter je Minute | Schnitt alle | Klang in den Pausen, unter der Stimme |
|---|---|---|---|---|
| „Taxi“ | 97 s | 127 | 1,7 s | 12 dB leiser, dunkle Musik |
| „Tatort“ | 91 s | 112 | 1,7 s | 9 dB leiser, dunkle Musik |
| „Dorfdisko 2006“ | 63 s | 172 | 1,6 s | 5 dB leiser |
| „Kratzer in der Felge“ (Werbung) | 63 s | 187 | 1,5 s | 9 dB leiser |
| „Flache Erde“ (@weltallalarm) | 88 s | 151 | eine Kamerafahrt | 8 dB leiser |
| Huss (englisch) | 60 s | 277 | 1,1 s | 8 dB leiser |
| Bell Hollow (englisch) | 478 s | 259 | 1,6 s | 15 dB leiser |
| unser „Dachboden“ | 75 s | 242 | 1,7 s | **still**, nur Stimme |

- **In allen sieben Treffern liegt Musik oder Atmosphäre unter der Stimme, bei uns ist es still.** Das ist ein Muster, kein Beweis. „Taxi“ und „Tatort“ haben außerdem
  mehrere Stimmen im Dialog.
- Gemeinsam: Die Idee passt in einen Satz mit einem Widerspruch („Ich putze einen Tatort. Tatzeit: morgen.“) und ist in den ersten Sekunden zu sehen. Dann falsche
  Fährte, Wendung im letzten Viertel, harter letzter Satz.
- Leise Musik und eine zweite Stimme brauchen das Ja des Nutzers („erstmal ohne beat“).
- „Dorfdisko“: Uhrzeiten als Gerüst, jede Station lauter als die vorige, der Nörgler gewinnt am Ende, letzte Zeile ist eine Frage zum Mitreden.

### Vorschlag: „Allein im Nachtdienst, und eine Zahl stimmt nicht“

Abgeschlossene Thriller, der Titel ist immer die Zahl, die es nicht geben darf. Eigene Ideen; je eine Websuche fand keine gleiche Geschichte.

1. **Nummer 41** (Wachsfigurenkabinett): „Ich zähle jede Nacht vierzig Wachsfiguren. Heute sind es einundvierzig.“ Die Neue atmet und flüstert: „Zähl weiter. Nummer
   sieben atmet auch.“ Er zählt weiter bis zur Tür und schließt von außen ab. Letzter Satz: „Die Polizei zählt nach. Vierzig. Neununddreißig davon sind aus Wachs.“
   Zuerst bauen: Die Figuren stehen still, dafür viele Details, und man kann zurückspulen und sehen, dass Nummer sieben sich von Anfang an bewegt. Keine echten
   Personen als Figuren.
2. **Zimmer 12** (Nachtportier): „Um drei ruft Zimmer zwölf an. Wir haben nur elf.“ Am Telefon ist der Vorgänger, eingesperrt hinter dem Schrank von Zimmer elf.
   Letzter Satz: „Jetzt sind wir zu zweit in Zimmer zwölf.“
3. **Gondel 23** (Seilbahn, Winter): „Zweiundzwanzig Gondeln fahren hoch, dreiundzwanzig kommen runter. In der letzten sitzt mein Kollege. Der steht seit zehn Minuten
   neben mir.“ Neben ihm steht einer mit Schal und Skibrille, der noch kein Wort gesagt hat.

Nicht aus „Taxi“ übernehmen: „nicht umdrehen“, „der hinter Ihnen“, Verdächtiger als Beschützer.

**Entscheidungsregel:** erst die 24-Stunden-Zahlen von „Dachboden“ abwarten. Bleibt auch der bei rund 800, kommt der nächste Thriller auf ein frisches Konto nur für dieses
Format. Läuft er, bleibt es bei diesem Konto.

### Rückmeldung des Nutzers (29.12., abends): „zu langweilig, die Story … keine Action dahinter“

Nachgesehen: Im „Dachboden“ passiert die ersten 31 Sekunden nichts live, der Alte fasst drei Wochen zusammen und ist selbst nie in Gefahr. Bei „Taxi“ steckt die Frau
ab dem ersten Satz in der Klemme, alles läuft in Echtzeit. „Nummer 41“ hätte denselben Fehler, „Dachboden“ und „Nummer 41“ sind damit raus.

**Regel für jede Geschichte ab jetzt:** Sie läuft live. Gefahr im ersten Satz. Eine Uhr tickt. Ein Gegner handelt. Alle fünf bis acht Sekunden passiert etwas, das man sieht.
Die Frage vom Anfang beantwortet der letzte Satz.

1. **Wer fährt?** (Zug, empfohlen): Der Zugbegleiter erzählt. Der Zug rast mit zweihundert, der Lokführer steht neben ihm und holt sich Kaffee. „Und wer fährt dann?“ Die Tür
   vorne sei zugefallen, niemand sitze dort. Beide rennen durch acht Wagen. Der Mann verhindert den Anruf nach vorne („Wen willst du denn anrufen? Mich?“) und die Notbremse
   („Nicht im Tunnel!“). Der Zugbegleiter schließt auf: Vorne fährt ein Mann im Hemd, ganz ruhig. „Hat einer von euch meine Jacke gesehen?“ Hinter ihnen klickt das Schloss:
   „Danke. Ab hier fahre ich.“ Spuren zum Zurückspulen: Jacke zu groß, fremdes Namensschild, Anruf und Notbremse verhindert, und der Zug bremst nicht von allein, obwohl er das
   ohne Fahrer müsste (Sicherheitsfahrschaltung). Kein Bahnunternehmen nennen, keine Waffen.
2. **Achterbahn:** „Ich wache nachts in einer Achterbahn auf. Sie fährt schon. Und da vorne fehlt ein Stück Schiene.“ Drei Runden, drei Fragen aus dem Lautsprecher, bei jeder
   Lüge geht der Bügel ein Stück auf. Er hat die Bahn geprüft und trotz kaputter Schraube unterschrieben. Schluss: Hinter ihm wacht sein Chef auf.
3. **Achtzig Meter:** Eine Gondel bleibt nachts hängen, auf dem Dach läuft einer. Am Nottelefon sagt die Bergstation: „Bloß nicht aufmachen!“ Da brüllt der auf dem Dach:
   „Die Bergstation bin ich!“

Zu „Wer fährt?“ fand eine Websuche keine gleiche Geschichte.

### „Wer fährt?“ (gebaut 29./30.12., Ordner `thriller-wer-faehrt`)

Vom Nutzer ausgesucht („das mit dem Zug klingt nicht schlecht. Mach das einfach mal, dann schauen wir mal“). Damit sind für dieses Video leise, treibende Musik und zwei eigene
Stimmen für die beiden anderen Männer freigegeben. Erster Versuch nach der neuen Regel: läuft live, Uhr im Bild, Gegner handelt, 51 Einstellungen in 66 s.

- **Womit vergleichen:** „Wäscheleine“ hatte nach 6,8 Stunden 843 Aufrufe. Im Studio zählt zuerst die durchschnittliche Wiedergabezeit, dann wie viele es ganz ansehen.
- **Danach entscheiden:** Bleibt auch dieses bei rund 800, kommt der nächste Thriller auf ein eigenes Konto nur für dieses Format.

## „brauchen was neues“ (30.12.2026, abends)

Anlass: „Das Video bekommt auch kaum Aufrufe brauchen was neues.“ Öffentliche Zahlen, gelesen am 30.12. zwischen 18:25 und 18:30 UTC.

### Eigener Kanal (1.008 Follower)

| Gepostet | Video | Aufrufe | Likes | Geteilt | Gespeichert |
|---|---|---|---|---|---|
| 30.12., 13:26 | Wer fährt? (nach 6 h) | 680 | 10 (1,5 %) | 0 | 3 |
| 29.12. | Wäscheleine | 1.002 | 65 (6,5 %) | 2 | 8 |
| 25.12. | rot: Dschungel | 792 | 22 (2,8 %) | 0 | 1 |
| 23.12. | rot: Luanda | 710 | 13 (1,8 %) | 0 | 0 |
| 22.12. | rot: Gelsenkirchen | 867 | 36 (4,2 %) | 1 | 4 |
| 21.12. | SO HIGH: Last-Minute-Geschenk | 1.103 | 63 (5,7 %) | 5 | 9 |
| 20.12. | „In dieser Stadt darf niemand schlafen“ | 617 | 39 (6,3 %) | 6 | 4 |
| 19.12. | SO HIGH: Aufzug | 5.655 | 490 (8,7 %) | 42 | 45 |
| 17.12. | SO HIGH: Casting | 2.574 | 264 (10,3 %) | 24 | 31 |
| 16.12. | SO HIGH: Follower | 6.454 | 538 (8,3 %) | 24 | 48 |

- Die Comedy mit Jonas lag bei 2.600 bis 6.500 mit 8 bis 10 % Likes. Seit sechs verschiedene Formate in zehn Tagen kamen, bleibt alles bei 600 bis 1.100.
- **Wahrscheinliche Ursache, nicht bewiesen:** Follower und Testpublikum kommen aus der Comedy und wischen Thriller und Doku weg. „Wer fährt?“ hat die schlechteste
  Like-Quote von allen. Klären würde es ein Bild aus dem Studio: durchschnittliche Wiedergabezeit, wie viele es ganz ansehen, Anteil „Für dich“.

### Andere

- **@what_if567** (709 Follower, seit 16.12., 3D-Comedy in der Du-Form): 100.000 („Würdest du dem die Tür aufhalten?“, 36 s), 81.500 („Niemals mit Warnweste ins Stadion“,
  47 s, 1.930-mal geteilt), davor 123.200, 79.900 und 70.100. Die übrigen acht der letzten zehn: 1.864 bis 7.189. Ein kleines Konto reicht also, aber auch dort trifft nur etwa jedes fünfte.
- **@storiesde.du** (24.300 Follower, Thriller): die letzten zehn 18.500 bis 2,4 Mio. Das Format läuft, nur nicht auf diesem Konto.
- **Machart der beiden Treffer, gemessen:** 241 bis 266 Wörter je Minute, Schnitt alle 0,7 bis 1,0 s, so gut wie keine Musik, absurdes Bild in Sekunde 0, derbe Sprache, kurze
  Dialoge, jedes frühe Detail zahlt sich aus, fiese Pointe als letzter Satz.

### Entscheidung

1. Dieses Konto: **nur noch Comedy mit Jonas**, im neuen schnellen Format (eine Redewendung oder Alltagsfrage wörtlich genommen, mehrere Stimmen, 58 Einstellungen in gut einer Minute).
   Erstes Video: `neujahr-vor-der-tuer` zum 31.12. („Das neue Jahr steht vor der Tür“, wörtlich).
2. Thriller auf ein eigenes frisches Konto. „Wer fährt?“, „Nachtschicht“ und „Dachboden“ sind fertig und dort ein kostenloser Test, Anfang leicht geändert.
3. Nächste Ideen in derselben Machart: „Dein innerer Schweinehund hat gekündigt“ (1. bis 3.1., ohne Fitnessstudio), „Guten Rutsch“ wörtlich.
- **Womit vergleichen:** Aufzug (5.655) und Follower (6.454), nicht mit den Doku-Videos. Im Studio zählt zuerst, wie viele nach drei Sekunden noch da sind.

## Zurück zur Serie SO HIGH? (31.12.2026, mittags)

Anlass: „Vielleicht sollten wir auch einfach diese Videos die gut liefen weiter produzieren“. Verglichen sind alle Folgen, deren öffentliche Zahlen vorliegen.

- **Zehn Folgen im alten Rezept:** vier Treffer (Heiligabend 152.600, Hose fast 60.000, Baum 28.300, 3. Advent 14.900), sechs zwischen 2.574 und 6.454. Alles seit dem
  20.12. liegt bei 617 bis 1.103. Die schwächste Folge hatte also mehr als doppelt so viel wie das beste Video danach.
- **Einmal ging die Rückkehr schon gut:** Krimi 2.089 (14.12.), danach wieder SO HIGH „Tierarzt“ 6.343 (15.12.).
- **Das Geschenk-Video vom 21.12. (1.103) war nicht das alte Rezept:** kein „Du bist so fucking high. Tag N ohne Schlaf.“ in Sekunde 0, kein Irrtum, keine Auflösung. Das alte
  Rezept lief zuletzt am 19.12. (Aufzug 5.655). Dass es tot ist, zeigt also keine Zahl.
- **Zwei Unterschiede zwischen Staffel 1 und 2:**
  1. Thema: Heiligabend, Baum und Advent hatte an dem Tag jeder im Kopf. Tierarzt, Kontrolleur, Casting und Aufzug nicht.
  2. Der Aufruf „Folgt ihm“ am Ende. Geteilt je 1.000 Aufrufe: ohne Aufruf 10,6 bis 17,2 (sechs Folgen), mit Aufruf 3,7 bis 9,7 (fünf Folgen). Kann auch am Thema liegen.
- **Gute Quoten garantieren nichts:** Der Weihnachtsmarkt wurde öfter geteilt als Heiligabend (17,2 gegen 13,8 je 1.000) und blieb trotzdem bei 3.487.

**Empfehlung:** vier Folgen am Stück, jeden Tag eine, nichts anderes dazwischen. Altes Rezept, Thema vom Tag, kein Aufruf am Ende, jede Folge steht für sich.
Themen: 1.1. Neujahrsmorgen („Weltuntergang“), 2.1. Geschenke umtauschen, danach gute Vorsätze (ohne Fitnessstudio), 6.1. Sternsinger.
Auswertung: 2.500 bis 6.500 ist normal. Bleiben alle vier darunter, liegt es eher am Konto als an der Serie. Dann dieselbe Serie auf einem frischen Konto.

### Stand am Abend des 31.12.2026 und Entscheidung

| Video | Alter beim Ablesen | Aufrufe | Likes | Geteilt | Gespeichert |
|---|---|---|---|---|---|
| Das neue Jahr steht vor der Tür (31.12.) | 7,6 h | 1.648 | 49 (3,0 %) | 0 | 4 |
| Wer fährt? (30.12.) | 6 h: 680, 31 h: 706 | 706 | 11 | 0 | 3 |
| Wäscheleine (29.12.) | 6,4 h: 838, 56 h: 1.010 | 1.010 | 65 | 2 | 8 |

- Der Nutzer: „Bis jetzt läuft das Video auf jeden Fall schon mal etwas besser als die anderen“. Stimmt: gut das Doppelte im gleichen Alter. Der Unterschied ist das
  Thema des Tages. Der Haken: Niemand hat es geteilt.
- Rechnung: Das Tagesthema holt die Leute, das alte Rezept bringt sie zum Teilen (alte Folgen ohne Aufruf 10,6 bis 17,2 je 1.000 Aufrufe).
- **Entscheidung:** SO HIGH geht am 1.1. weiter, Folge „Neujahrsmorgen“ (`sohigh-neujahrsmorgen/`): alter Look, alte Erzählstimme, Thema vom Tag, kein Aufruf zum Folgen.
- **Nachtrag 31.12., 22:25 UTC:** „Das neue Jahr steht vor der Tür“ steht nach 10,4 h bei 1.680 Aufrufen, 50 Likes, 0-mal geteilt. In den letzten knapp drei Stunden
  kamen nur 32 dazu, es ist also fast stehen geblieben.
- **Neujahrsmorgen ist fertig** (78,4 s, ohne Musik, Titelbild „1. JANUAR: ZOMBIES“). Vergleichen mit Aufzug (5.655) und Follower (6.454); wichtig sind Teilen und Kommentare.
- Nächste Folge nach Plan: 2.1. „Geschenke umtauschen“.

## Kürzer, in der Nische, zwei am Tag (1.1.2027, abends)

Anlass: „Wir müssen die Videos aktuell noch gar nicht über 1 Minute machen … nur so 20, 30 Sekunden … in der Nische bleiben und vielleicht auch so 2 Videos mal am Tag
posten“. Ab 10.000 Followern soll es wieder auf gut eine Minute gehen.

### Zahlen vom 1.1.2027 (öffentliche Seiten, 16:20 UTC)

| Video | Länge | Alter beim Ablesen | Aufrufe | Likes | Geteilt | Gespeichert |
|---|---|---|---|---|---|---|
| SO HIGH: Neujahrsmorgen (1.1., 12:03 UTC) | 78 s | 4,3 h | 2.295 | 184 (8,0 %) | 11 | 11 |
| Das neue Jahr steht vor der Tür (31.12.) | 66 s | 28 h | 1.807 | 54 (3,0 %) | 0 | 6 |
| SO HIGH: Last-Minute-Geschenk (21.12.) | 76 s | 11 Tage | 1.112 | 64 (5,8 %) | 5 | 9 |

- Die Rückkehr zu SO HIGH zahlt sich aus: nach 4,3 h schon mehr als das Silvester-Video nach 28 h, und es wird wieder geteilt (4,8 je 1.000 Aufrufe).
- Nachgelesen um 17:50 UTC: „Neujahrsmorgen“ steht nach knapp sechs Stunden bei 2.351 Aufrufen und 189 Likes, das Silvester-Video bei 1.809. Der erste
  Schub scheint durch zu sein, in den letzten anderthalb Stunden kamen nur noch rund 60 Aufrufe dazu.
- Das Profil zeigt die Videos vom 22. bis 30.12. nicht mehr. Der Kanal ist damit wieder reine Comedy mit Jonas.

### Was die eigenen Zahlen zur Länge sagen

| Länge | Ganz angesehen | Neue Follower | Aufrufe |
|---|---|---|---|
| 26 s (12.11., mittags) | 11,8 % | 1 | 800 |
| 34 s (12.11., nachmittags) | 3,3 % | 7 | 775 |
| 45 s | 3,9 % | 36 | rund 1.000 |
| 56 s | 5,6 % | 26 | 1.128 |
| 57 s | 2,8 % | 34 | 1.548 |
| 130 s (Feueralarm 1) | 17,5 % | 101 | rund 9.000 |

- Kurz hilft beim Zu-Ende-Schauen, ist aber kein Selbstläufer: Die vier stärksten SO-HIGH-Folgen waren 64 bis 75 s lang. Andere Serie, wenige Werte, also nur ein Hinweis.
- Zwei an einem Tag haben sich am 12.11. nicht gegenseitig die Aufrufe genommen (800 und 775).

### Entscheidung: eine Woche testen

- SO HIGH, 25 bis 30 s, **eine** Idee, **eine** fiese Pointe, zwei am Tag mit mindestens fünf Stunden Abstand (13 Uhr und gegen 18:30 Uhr).
- Werkzeugkasten `sohigh-kurz/` mit einem Ordner je Folge. Start am 2.1.: „Oma umgetauscht“ (mittags), „Einem Fremden das Leben gerettet“ (abends).
  Beide sind seit dem 1.1. abends fertig und geliefert (je 29 s).
- Vergleichen nach jeweils 24 h: Aufrufe, Anteil ganz angesehen, geteilt und vor allem **neue Follower**, denn das Ziel sind 10.000.
- Lieber ein starkes Video als zwei schwache. Fällt der Schnitt je Video deutlich unter „Neujahrsmorgen“, zurück auf gut eine Minute.
- Auftrag vom 1.1. abends: „produziere einfach mal irgendwie für die nächsten Tage einfach schon mal vor“. Plan, je 25 bis 30 s:

| Tag | 13 Uhr | gegen 18:30 Uhr |
|---|---|---|
| So, 3.1. | In die Schule eingebrochen | Familie aus den Flammen gerettet |
| Mo, 4.1. | Chef gefeuert | Mit dem Staubsauger Gassi |
| Di, 5.1. | Selbst verschickt | Bank aus Versehen überfallen |
| Mi, 6.1. | Drei Könige ausgeraubt | Papa aus dem Fenster geworfen |

- Stand 2.1.2027, 14:30 Uhr: alle acht Folgen sind fertig, geprüft (Tabelle in `sohigh-kurz/README.md`) und geliefert, 22,8 bis 27,0 s lang.
  Beschreibungen und Kommentare stehen in `sohigh-kurz/POSTINGPLAN.md`.
- Vergleichswert für den Test: „Neujahrsmorgen“ (78 s) hatte nach 25 Stunden 2.628 Aufrufe, 215 Likes (8,2 %), 2 Kommentare, 20-mal geteilt,
  12-mal gespeichert; das Konto zeigte dabei 1.002 Follower.
- Ideen für danach: Handy als gestohlen gemeldet (der Dieb ist im Haus), im Möbelhaus eingezogen, das falsche Auto freigekratzt (du hast gar keins),
  Hundesalon statt Friseur.
