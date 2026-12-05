# DIE VORAHNUNG · TEIL 2

Fortsetzung von `vorahnung-teil1/` im Format „Unbekannte Nummer“ (Skill `unbekannte-nummer`). Abstimmung zu Teil 1:
**LISTE ZEIGEN** hat gewonnen. Eigene Geschichte und Figuren, kein Filmname, kein Blut: Der Aufprall in der Vision wird
weiß geschnitten.

Lehren aus Teil 1 (Rückmeldungen „catcht nicht“, „Stimmen emotionslos“, „sieht billo aus“, „ein paar Schreie“):
Sekunde 0 zeigt schon die Katastrophe, mit Catcher-Text, mehreren Schreien und den emotionalen Stimmen aus der
VoiceDesign-Auswahl. Die ersten 10 Sekunden sind in voller Auflösung mit 8×AA gerendert.

## Geschichte (110,5 s inkl. Endkarte)

0. **Haken = Vision (0–10,1 s).** Wolffs Auto steht auf dem Bahnübergang Kreuzbach, vorn blockiert ein gelber Kieslaster,
   hinten steht ein Transporter.
   - 00a, außen: Die Schranke knallt auf die Motorhaube (0,12 s), hinter dem Auto die Lichter des Zuges. Groß im Bild:
     „Er stirbt um 8:21…“ / „…und ich weiß, wie.“ (rot). Bis 2,64 s mit Bewegungsunschärfe, mehr Kontrast und Sättigung.
   - 00b, innen (Finn hinten rechts): Wolff hämmert auf die Hupe: „Der Laster muss weiter! Wir stehen auf den Gleisen!“
   - 00c: Emil: „Zurück! Fahren Sie zurück! Schnell!“ Rückwärtsgang, RUMMS in den Transporter (7,04 s).
   - 00d: Lara schreit „Herr Wolff! Da kommt ein Zug!“, Finn reißt den Kopf nach links: der Zug im Seitenfenster.
   - 00e: Zeitlupe außen, die Zugspitze füllt das Bild hinter dem Auto, weiß (10,06 s), Pfeifton.
1. **Wirklichkeit vor der Schule** (direkt nach Teil 1): Laras letzte Zeile aus Teil 1 (dieselbe Aufnahme), Pille
   „TEIL 2 · Ihr habt gewählt: LISTE ZEIGEN“. Finn zeigt allen die Liste: „Herr Wolff zuerst.“ Wolff glaubt ihm nicht,
   Emil hält zu Finn („Die Nummer wusste das mit dem Bus. Vorher!“).
2. **Regel 4:** „Herr Wolff stirbt um 8:21.“ – „Das ist in fünfzehn Minuten!“ Wolff will die drei heimfahren, Finn:
   „Nein! Ich hab gesehen, wie Sie sterben!“
3. **Regel 5:** „Setz dich nach vorn. Neben ihn.“ Lara will vorn sitzen („Hinten wird mir schlecht!“), Finn: „Heute
   nicht, Lara. Bitte.“ So sitzt diesmal Finn vorn – anders als in der Vision.
4. **Zeitsprung „08:18 · NOCH 3 MINUTEN“**, im Auto: Verkehrsfunk „Nach dem Busunglück bleibt die Talbrücke gesperrt.
   Umleitung über Kreuzbach.“ Finn: „Da ist der Bahnübergang!“ Vor dem Übergang steht der gelbe Laster aus der Vision.
5. **Regel 6:** „Wenn einer hupt: Handbremse.“ Der Transporter hupt (65,7 s), Wolff: „Der drängelt! Ich fahr jetzt
   rüber!“ Das Auto rollt an, die Lichter blinken, Finn reißt die Handbremse hoch (69,8 s), die Schranke senkt sich
   direkt vor der Haube. Zug 1 rast über die leere Stelle (dieselbe Perspektive wie im Haken), die Uhr springt auf 08:21.
6. Wolff: „Finn… du hattest recht.“ **Regel 7:** „Herr Wolff ist übersprungen. Jetzt ist Lara die Erste.“ Lara in
   Panik: „Ich bleib nicht in diesem Auto!“, stößt die Tür auf, rennt los, duckt sich unter der Schranke durch aufs Gleis
   und bleibt mit dem Schuh stecken. Die Schranke bleibt unten.
7. Signalhorn von rechts: „Da kommt noch ein Zug! Von rechts!“ **Regel 8:** „Lauf NICHT zu ihr. Ruf NICHT ihren
   Namen.“ Emil: „Finn! Mach was! Der Zug kommt!“ Lara dreht sich zu Finn um, Zug 2 kommt näher, das Bild friert ein.
8. Endkarte **WAS TUST DU?** ZU LARA RENNEN (Regel brechen) / STEHEN BLEIBEN (Regel befolgen) · „Teil 3 entscheidet
   ihr.“ · „Schreib's in die Kommentare!“

## Technik (neu)

| Datei | Neu |
|---|---|
| `set_bahn.py` | Bahnübergang Kreuzbach: zweigleisige Strecke mit Oberleitung, vier Schrankenbäume, Andreaskreuze mit Blinklicht und Läutewerk, Landstraße mit Baken und Leitpfosten, Felder, Dorf mit Kirche; Wolffs Kombi mit Innenraum (Handbremse, Uhr-Display, Duftbaum), gelber Kieslaster, weißer Transporter, zwei Züge |
| `tex_bahn.py` | Texturen: Baken, Gefahrzeichen, Ortsschild, Zugzielanzeige, Uhr im Auto, Laster-Heckklappe, Warnschilder |
| `fahrt.py` | Bewegungsplan (Auto, Laster, Transporter, Züge, Schranken, Lichter), alle Zeiten aus der Zeitleiste |
| `shots.py` | 34 Einstellungen; im Auto fahren Figuren und Kamera mit (`c.mitfahrer`, `c.pov_im_auto`); Lara mit Zerren am festen Fuß (`draussen()`) |
| `glanz.py` | Lichtschein im Schnitt: Zug-Spitzenlichter, rote Blinklichter, Schrankenlampen. `render_shot.py` schreibt je Bild die Lichter (verdeckte per Strahltest weg), `assemble.py` legt den Schein additiv drauf |
| `radio_stimme.py` | Radiosprecherin für den Verkehrsfunk (VoiceDesign, Whisper-geprüft); im Ton Bandpass + Sättigung + Rauschen |
| `pausen.py` | zu lange Pausen in Panik-Takes kürzen |
| `sound.py` | neu für den Bahnübergang (siehe unten) |
| `make_cover.py` | Titelbild aus Bild 302 (Vision, Zug hinter dem Auto) mit Lichtschein, Zug rot umkreist |

## Stimmen

- Figuren wie in Teil 1: Finn = Leon, Emil = Ben, Lara = Lina, Herr Wolff = Kramer (`tts_cache/refs/`), dazu die
  Radiosprecherin.
- `w00` ist Laras Aufnahme aus Teil 1 (dieselbe Zeile, nahtloser Anschluss).
- Emotionale Takes (`voices_emo.py`, je 6 VoiceDesign-Entwürfe, Auswahl: Text exakt, Sprecher nah an der Referenz,
  dann die angestrengteste Variante): v01, v02, w02, w06, w12, w13, w15, w18, w19. w14 („Finn… du hattest recht.“)
  von Hand gewählt (`tts_cache/emo/w14_e3.wav`, atemloser und leiser als der automatische Gewinner).
- v03 (Laras Schrei) und w16 bleiben Klon-Takes, weil die Auswahl exakt erkannten Text verlangt: Bei w16 hat Whisper
  den Namen in keinem Entwurf als „Lara“ gehört („Mara“, „Noah“, „Clara“), bei v03 nur „Herr Wolf“ oder „dein Zug“.
- Regeln trocken und leise wie ein Flüstern, Radio mit Bandpass 380–3400 Hz.
- Nach der Endmix-Prüfung getauscht:
  - w13 e3 → e1: e3 wurde als „Die Schlange geht unter“ gehört.
  - w19 e4 → e0: e4 wurde als „Hin!“ statt „Finn!“ gehört.
  - Ursache: Beide Takes waren grenzwertig. Roh wurden sie richtig erkannt, nach dem Trimmen (ohne Stille davor) und
    im Mix nicht.
  - Getestet wurde jeder Kandidat dreifach: einzeln getrimmt, mit 0,3 s Stille davor und im Mix-Umfeld (Rest = Mix
    ohne Stimme). Die neuen Takes bestehen alle drei Tests und liegen unter der Tonhöhengrenze der Figur (Finn 340 Hz,
    Emil 400 Hz).
  - In `timeline.json` sind nur diese zwei Zeilen geändert (gleicher Start, neue Dauer und Wortzeiten). Ereignisse und
    alle anderen Zeilen bleiben, also kein neues Rendern außer Shot 27 (Emils Mund zu w19).

## Ton

- Echte CC0-Aufnahmen (`assets/sfx/QUELLEN.md`, Abschnitt „Neu in Teil 2“): Läutewerk, Zug vorbei, Signalhorn, naher
  Zug (Bahnübergang in Oldenburg), Hupen, Handbremse, Reifen, Fahrgeräusch innen. Synthetisch: Motor nach Drehzahlkurve,
  Bremsenquietschen, Schienenrumpeln mit Stoßklacken, Schienensingen, Getriebe, Schrankenmotor, Funkrauschen, Vögel.
- Vision: eigener Puffer mit hartem Schnitt bei Weiß (nichts klingt in die Schule hinein). Hupen außen und innen,
  Läutewerk, Rumms, Bremsen, Zeitlupe (alles sackt ab, Signal tief und gedehnt), Pfeifton.
- Schreie (Rückmeldung aus Teil 1): mehrere einzelne Angstschreie (`assets/sfx/schreie/`, CC0) in der Vision, Finn
  (+1 und +2 Halbtöne) beim Rumms und vor dem Aufprall, ein Schrei kurz vor der Endkarte. Eigene schnelle Absenkung
  (25 ms Vorlauf): während der Wörter ≥ 15 dB unter der Stimme, in den Pausen voll da.
- Musik: Drone und hohe Flächen, Schläge an den Wendepunkten, Herzschlag (nach dem Weiß 118 → 84 Schläge/min; nach der
  Handbremse; draußen 96 → 150 bis zur Endkarte), Steigerung vor der Endkarte, dann harter Schnitt.
- Hintergrund 13,5 dB unter der Stimme (20 ms Anstieg, 300 ms Rückgang, 30 ms Vorlauf).

## Prüfung

- 1080×1920, 30 fps, 110,5 s, H.264 + AAC 192 kbit/s, 42 MB. 3316 Bilder, davon die ersten 302 (Haken) in voller
  Auflösung mit 8×AA.
- Lautheit −14,6 LUFS, echte Spitze −1,7 dBTP. Direkt aus `assemble.py` waren es −14,5 LUFS bei +0,1 dBTP (Gefahr
  des Übersteuerns beim Umwandeln), deshalb `lautheit.py` mit `build/mix.wav` als Quelle. Nebeneffekt: Der Ton liegt
  jetzt 5 ms früher und damit genau auf dem Mix; die 5 ms waren der Vorlauf von alimiter.
- Aussprache im fertigen Video (Whisper medium):
  - Erste Prüfung: 22/29 wörtlich, zwei echte Fehler (w13, w19; siehe Stimmen).
  - Nach dem Tausch: 29/29 inhaltlich richtig, 24 wörtlich. Die übrigen fünf weichen nur in der Schreibweise ab:
    „Wolf“ statt „Wolff“ (v03, w01, r4, r7), Ziffern statt Zahlwörter (r4, w04, r7) und „erste“ klein.
- Stimme gegen Hintergrund (10. Perzentil je Zeile):
  - ohne Schreie: ≥ 10,3 dB in allen Zeilen
  - mit Schreien: ≥ 8,9 dB in der Vision (v01, gewollt chaotisch), sonst ≥ 10,3 dB
- Kontaktbogen alle 3 s und Einzelbilder mit Einblendungen geprüft: Catcher, Pille „Ihr habt gewählt“, Regel-Banner
  4–8 mit Uhrzeit, Zeitsprung, Endkarte, alles in der Sicherheitszone.

## Ausgabe

- `out/vorahnung_teil2_tiktok.mp4` (nicht im Repo), `out/titelbild.png`, `out/beschreibung.txt`, `out/kommentar.txt`
- Befehle: `render_shot.py` (Einstellungen), `sound.py` → `build/mix.wav`, `assemble.py <bilderordner>` → Video,
  `make_cover.py <bild> <bilderordner> 302` → Titelbild
