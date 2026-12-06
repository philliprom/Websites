# DIE VORAHNUNG · TEIL 3

Fortsetzung von `vorahnung-teil2/` im Format „Unbekannte Nummer“ (Skill `unbekannte-nummer`). Die Abstimmung zu Teil 2
(**ZU LARA RENNEN** oder **STEHEN BLEIBEN**) steht noch aus, deshalb sind **beide Zweige** vorbereitet:
`ZWEIG=A` = ZU LARA RENNEN, `ZWEIG=B` = STEHEN BLEIBEN. Eigene Geschichte, kein Filmname, kein Blut: Die Vision wird vor
der Berührung weiß geschnitten. Die Staffel ist kurz geplant (3, höchstens 4 Teile); Teil 3 endet mit der Entscheidung
fürs Finale.

## Geschichte (Zweig A 58,6 s, Zweig B 60,3 s)

0. **Haken = Vision (0–5,3 s, für beide Zweige gleich, drei Schreie hintereinander).** Zug 2 bremst mit Funken durch den Bahnübergang, am
   Stromabnehmer flackert ein Lichtbogen, der Fahrdraht reißt (Blitz) und peitscht herunter auf den linken
   Schrankenbaum, an dem sich Emil mit beiden Händen festhält. Funken laufen über den Baum, die Lampen platzen.
   Lara: „Emil! Der Draht!“ – Emil: „Finn! Hilf mir!“ – Finn: „Emil! Nein!“ – weiß. Catcher: „Lara hat überlebt…“ /
   „…aber jetzt ist Emil dran.“ (rot). Lara trägt in der Vision schon nur noch eine Socke am linken Fuß.
1. **Wirklichkeit, direkt nach Teil 2:** Lara steckt mit dem Schuh im Gleis, Zug 2 kommt.
   - **A:** Finn bricht Regel 8: „Lara! Halt still! Ich komme!“, rennt, Lara: „Mein Fuß steckt fest!“, Finn: „Raus aus
     dem Schuh! Jetzt!“ Beide werfen sich auf die Straßenseite, der Zug donnert vorbei, der Schuh bleibt im Gleis.
     **Regel 9:** „Du hast Regel 8 gebrochen. Dafür zahlt Emil.“
   - **B:** Finn bleibt stehen: „Ich darf nicht. Ich darf nicht zu ihr.“ Emil: „Dann geh ich!“, rennt an ihm vorbei und
     rettet Lara („Raus aus dem Schuh! Jetzt!“). **Regel 9:** „Emil hat für dich die Regel gebrochen. Jetzt ist er dran.“
2. Der Zug kommt hinter dem Übergang zum Stehen. Lara: „Ich lebe noch…“. Über der Schranke hängt der beschädigte
   Fahrdraht durch und knistert, Emil lehnt erschöpft mit beiden Händen auf der Schranke. Finn: „Der Draht… genau das hab
   ich gesehen!“ **Regel 10:** „Wenn der Draht reißt: Fass NICHTS aus Metall an.“
3. Finn: „Emil! Lass die Schranke los!“ – Emil: „Was ist los?“ – Finn reißt ihn an der Kapuze zurück, der Draht reißt,
   schlägt auf die Schranke (Funken, die Lampen platzen) und das andere Ende fällt quer über Wolffs Motorhaube.
   Emil: „Alter… das war knapp.“ Wolff: „Kinder! Seid ihr verletzt?“ Finn: „Bleiben Sie im Auto! Der Draht liegt auf der
   Haube!“
4. **Regel 11:** „Emil ist übersprungen. Jetzt bist DU dran.“ Dann klingelt Finns Handy: **UNBEKANNTE NUMMER** ruft an.
   Emil: „Finn… die Nummer ruft dich an.“
5. Endkarte **RANGEHEN** / **WEGDRÜCKEN** · „Das Finale entscheidet ihr.“

## Technik (neu in Teil 3)

| Datei | Neu |
|---|---|
| `draht.py` | Fahrdraht als Verlet-Seil (20 Teilschritte je Bild, Rot-Schwarz-Gauß-Seidel): durchhängen, knistern, reißen; die Enden fliegen auf Bezierbahnen auf ihr Ziel (Schrankenbaum, Motorhaube) und federn nach; Kollision mit Boden, Schrankenbäumen, Haube und Zugdach. `REAL` und `VISION` sind die beiden Abläufe |
| `funken.py` | Funken als Teilchen (vorab berechnet, feste Zufallszahlen, Vorrat von 300 Objekten), Lichtbögen als springende Zickzack-Linien, Lichtscheine. Am Boden springen Funken kurz und verlöschen |
| `effekte.py` | setzt in Blender je Bild die Schlüsselbilder für Draht, Funken (Farbe nach Alter: weiß → gelb → orange → rot) und Lichtbögen; meldet die Lichtscheine an `glanz.py` |
| `fahrt.py` | Bewegungsplan Teil 3: Zug 2 (zwei Wagen, Stromabnehmer hinten) in Vision und Wirklichkeit, Bremsfunken an den Rädern, alle Funken-/Bogen-/Blitz-Ereignisse, `ton_ereignisse()` für den Ton |
| `set_bahn.py` | Fahrdraht über dem Übergang geteilt (Lücke für den fallenden Draht), Effekt-Objekte (`effekte()`), Schuh im Gleis |
| `glanz.py` | neue Scheinarten `bogen`, `funke`, `blitz`, `funkchen` |
| `shots.py` | 19 Einstellungen (A) bzw. passend für B; der Dekorator `shot(..., zweig=…)` legt Einstellungen nur für ihren Zweig an |
| `phone.py` | Regelbilder r9 (a03/b04), r10, r11 und der Anrufbildschirm `assets/handy_anruf.png` |

Die Hakenbilder (00a–00c) werden in voller Auflösung mit 8×AA gerendert.

## Ton (`sound.py`)

- Zeiten aus `timeline.json` und `build/ton.json` (schreibt `render_shot.py liste`: Riss, Aufschläge, Knistern, Lampen,
  Überschlag am Stromabnehmer, alles aus `fahrt.Plan.ton_ereignisse()`).
- Synthetisch: Lichtbogen/Hochspannung (`brummen`: rauer 100-Hz-Ton, flackernd, Knackser), Überschlag (`zapp`),
  Peitschenknall mit singender Leitung (`peitsche`), Funkensprühen (`knistern`), platzende Lampe mit Glas (`plopp`),
  Klingelton, Kleiderrascheln, Sturz auf Asphalt. Echt (CC0): Läutewerk, Zug vorbei/nah, Signalhorn, Metallschlag
  (`rohr`), Türgriff, Vibration, Schreie.
- Vision: eigener Puffer, harter Schnitt beim Weiß (Entladung, Pfeifton, Herzschlag). Wirklichkeit: Horn, Notbremsung,
  Druckwelle, Schritte (A: Finn selbst, B: Emil läuft vorbei), Sprung, Schreie; Draht brummt und knistert lauter bis
  zum Riss; nach dem Aufschlag einzelne Überschläge bis zur Endkarte.
- Das Handy klingelt ab dem Anruf **bis in die Endkarte hinein** (leiser), während RANGEHEN / WEGDRÜCKEN steht.
- Mischung in `mischung.py`. Wirklichkeit: Hintergrund ≥ 13,5 dB unter dem gehaltenen Silbenpegel. Vision: je Zeile
  abgesenkt (nicht je Wort), nur das Sprachband voll (20 dB), Bässe zu 30 %, in den Lücken schnell zurück; Riss-Knall
  und Aufschlag liegen auf einer eigenen Akzent-Spur (nur unter Silben kurz abgesenkt). Werte testen ohne
  Neuberechnung: `VORMISCH=<datei.npz>` beim Tonlauf, dann `MISCH='{"vis_abst": 18}'`.

## Schnitt (`assemble.py`)

- Catcher 0–2,6 s (einzeilig, 78 px), Pille „TEIL 3 · Ihr habt gewählt: …“ direkt nach dem Weiß (start_r),
  Regel-Banner 9–11 mit Uhrzeit, Vision bis zum Weiß kühler und mit Bewegungsunschärfe, Weißblende beim Event `weiss`.
- Endkarte: WAS TUST DU? · grüner Hörer RANGEHEN / roter Hörer WEGDRÜCKEN · „Das Finale entscheidet ihr.“
- Ausgabe `out/vorahnung_teil3_<ZWEIG>_tiktok.mp4`; Texte: `out/beschreibung_A.txt` bzw. `_B.txt`, `out/kommentar.txt`.

## Stand (5. Dezember, abends)

- **Beide Zweige fertig:** `out/vorahnung_teil3_A_tiktok.mp4` (58,6 s) und `out/vorahnung_teil3_B_tiktok.mp4` (60,3 s),
  je −14,6 LUFS, Spitze unter −1,5 dBTP. Kontaktbögen `build/kontakt_A.png`, `build/kontakt_B.png` geprüft. Die Videos
  liegen nicht im Repo (`out/*.mp4` ignoriert); nach einem Neustart mit `ablauf.sh` neu erzeugen (ca. 1 h für beide).
- **Aussprache im Endmix:** A 15/17, B 16/18 exakt, alle drei Vision-Rufe dabei; die übrigen zwei (Regel 10, Regel 11)
  sind nur Schreibweisen („10“/„zehn“, „fasst“/„fass“).
- **Vision flüssig** (Rückmeldung 2: „klingt abgehackt, so unflüssig“). Ursache war die Mischung: Mit gehaltener
  Absenkung und 22 dB Abstand lag die ganze Kulisse der Vision bei etwa −40 dB, zwischen den Rufen war fast Stille,
  der Draht-Knall ging unter. Jetzt (`mischung.py`, Endvideo A): Rufe −13 bis −14 dB, Lücken −12 bis −17 dB,
  leiseste Stelle −29 dB, Knall und Aufschlag hörbar. Außerdem: „Emil! Der Draht!“ mit 0,2 statt 0,46 s Pause
  (Lara beginnt bei 0,6 s, Ende und Riss wie bisher); „Finn! Hilf mir!“ als deutscher Klon n0, 0,3 s nach dem Knall,
  der Aufschlag fällt in die Pause vor „Hilf mir!“; Musik-Schläge der Vision halb so laut. Neu gerendert wurden nur
  00a–00c (Mundbewegung), alles nach dem Weiß ist unverändert.
- **Vision deutsch neu vertont** (Rückmeldung: „halb Deutsch, halb Englisch“): Whisper ohne Sprachvorgabe hielt
  v01/v02/v03 für Englisch (p(en) 0,80/0,83/0,44). `stimmen_deutsch.py` erzeugt Klone einer geschrienen deutschen
  Referenz derselben Figur und wählt nach p(de); jetzt v01 n2 (p(de) 0,94), v02 n0 (0,99), v03 k5 (0,77, bei zwei
  Wörtern das Höchste aller Takes). **Künftig jeden emotionalen Take mit p(de) prüfen.**
- **Stimmen:** 13 Zeilen mit emotionalen Takes (`tts_cache/emo/wahl.json`, Gewinner nach `tts_cache/<id>.wav`, alte Takes in
  `tts_cache/alt/`). Von Hand: a01 neu und deutlicher
  geschrien (e7), w00 e4. Grund für a01/w00: im Endmix wurde „Halt still“ zu „Hatsch dir“ und „steckt fest“ zu
  „steckt fast“/„deckt fest“. `takes_pruefen.py` prüft Takes jetzt sauber, im echten Mix, mit Begrenzer und nach AAC.
- **Nach der Abstimmung:** Gewinner-Video, `out/titelbild.png`, `out/beschreibung_<ZWEIG>.txt` und `out/kommentar.txt`
  abgeben.

## Weitermachen

```bash
export S=<scratchpad>     # Ordner mit bl/, vx/, qw/, models/ (scripts/setup.sh des Skills)
cd vorahnung-teil3
# Set neu bauen, falls build/ fehlt (build/ ist nicht im Repo)
LP_NUM_THREADS=2 EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py bahn build/bahn.blend
# Alles für einen oder beide Zweige: Zeitleiste mit echten Wortzeiten, Handybilder, Einstellungsliste + build/ton.json,
# Rendern in zwei Prozessen (die Vision wird aus frames_A übernommen, wenn ihre Zeiten gleich sind), Ton, Schnitt,
# Lautheit, Kontaktbogen, Aussprache-Prüfung im Endmix. Protokolle in build/logs/.
bash ablauf.sh A B
# Nur einzelne Einstellungen neu (z. B. die Vision nach einem Stimmtausch, Ende der Zeile gleich lassen): Zeitleiste und
# `render_shot.py liste` für A und B (shots/ton müssen gleich bleiben), dann rendern, Bilder samt glanz_<id>.json
# nach build/frames_B kopieren und nur Ton, Schnitt, Prüfung neu:
LP_NUM_THREADS=4 EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py 00a_zug,00b_riss,00c_baum build build/frames_A
NUR_TON=1 bash ablauf.sh A B
# Einzelne Takes gegen den echten Mix prüfen (nach einem Durchlauf, braucht die Stems)
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python takes_pruefen.py a01 w00
```
