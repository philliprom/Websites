# Stimmen und Aussprache

Die wichtigste Rückmeldung zur ersten Fassung war: „Wörter falsch ausgesprochen, klingt unnatürlich.“ Die Ursachen
und das Verfahren, das sie behoben hat:

## Verfahren (Qwen3-TTS, alles lokal auf CPU, `QWEN_DTYPE=bf16`)

1. **Stimmentwurf** (`voices.py gen <VoiceDesign> 2`): je Zeile 2 Varianten aus Figurenbeschreibung (`VOICES` in
   `story.py`, Englisch) + Emotion (`emo`). Etwa 8-fache Echtzeit.
2. **Referenz je Figur** (`voices2.py refs`): 1–3 der deutlichsten Entwurfs-Aufnahmen einer Figur (Whisper-Mindestsicherheit
   ≥ 0,8) aneinandergehängt, 5–10 s. Welche, steht in `REFS` in `voices2.py`: nach Runde 1 anhand der Werte anpassen.
3. **Klon** (`voices2.py klon <Base> 2`): jede Zeile 2-mal als Klon der Referenz. Etwa 5-fache Echtzeit. Gleiche Stimme
   in jeder Zeile und stabilere Aussprache als reine Entwürfe.
4. **Auswahl** (`voices2.py wahl <Base> <whisper-medium>`): alle Varianten (Entwürfe + Klone) mit Whisper prüfen.
   Punkte = mittlere Wortsicherheit + 0,8 × schwächstes Wort − 2 × Wortfehlerrate + Stimmähnlichkeit. Bericht:
   `tts_cache/wahl2.json`, Auswahl: `tts_cache/auswahl2.json`.
5. **Nachbessern**: Zeilen mit schwächstem Wort < 0,7 → 2 weitere Klone (`klon … 4 <id,id>`) und `wahl … <id,id>`.
6. **Stimmlage prüfen** (Praat-Median je Zeile): weicht eine Zeile weit von der Figur ab (z. B. 203 Hz statt 90 Hz beim
   Hausmeister), die passendere Variante von Hand in `auswahl2.json` eintragen und nach `tts_cache/<id>.wav` kopieren.
7. **Zeitleiste** (`QA_WHISPER=… timeline.py`): schneidet Stille, kürzt nur sehr lange Pausen (> 0,45 s), holt
   Wortzeiten für die Untertitel. **Kein Tempo-Stretching** (machte die Regeln unnatürlich).
8. **Endmix prüfen** (`scripts/aussprache_endmix.py`): jede Zeile im fertigen Video mit allen Effekten. Ziel: alle exakt.

## Was schiefging und was half

| Problem | Ursache | Lösung |
|---|---|---|
| „Crank. Sozo.“ statt „Krank. Soso.“ | Entwurfsmodell, seltenes Wort | Sprechtext „Krank. So, so.“ + Klone + Auswahl |
| „Rige drei“, „Ruben ist eine Frau“ (Oben…), „unten“ unverständlich | Entwürfe mit Emotion (Flüstern/Panik) instabil | Klone einer klaren Referenz, Whisper-Auswahl; Satzanfang „Da oben …“ |
| „Lauf!“ als „Ui, huuuh“ / „WAUF! FÜLF!“ | Einwortruf | „Lauf! Lauf!“ |
| Regeln klangen gepresst | Praat-Tempo 0,86 | entfernt |
| Noah liest „Ich bin's. Papa.“ → klingt, als wäre Noah der Papa | Regeln immer in Noahs Stimme | Noah liest nur „Regel fünf.“, Rest in eigener **Vater-Stimme** (tief, warm, wenig Hall) |
| Durchsage klang wie ein Kind (360 Hz) | Entwurf „loud, urgent“ | Beschreibung „deep, low pitch … without shouting“, Variante mit 209 Hz |
| Im Endmix: „Warum“ → „Baron“ | Lautsprecher-Filter zu hart | Band 260–4800 Hz, wenig Verzerrung, Hall 0,18 |
| „Noah?!“ aus der Ferne → „Norbert“ | Flur-Hall 0,55 | Hall 0,28, Tiefpass 5,5 kHz |
| „Papa…?“ → „Baba“ | kurz, unter Herzschlag, mit Hall | trocken, +3 dB, Herzschlag setzt dort aus |
| Sprache zu leise neben der Alarmklingel | Klingel mit hohen Anteilen | Seitenketten-Absenkung: Hintergrund ≥ 12 dB unter der Stimme; Klingel tiefpassgefiltert |
| „Hier ist Pohl“ / „Hausmeister Pohl“ → „Paul“ (alle Takes, schon bei leichtem Hall) | Name an Vornamen-Stelle, Whisper-Sprachmodell erwartet „Paul“ | „Hier spricht **Herr Pohl, der Hausmeister**“: 4/4 Takes auch mit Lautsprecher-Effekt richtig; Takes vorab durch die Effektkette prüfen (`feueralarm-teil5/durchsage_check.py`) |
| Ben in einer Zeile 191 Hz statt ~280 Hz | Klon-Variante in tieferer Lage, Whisper-Auswahl merkt das nicht | Tonhöhe je Figur nach der Auswahl prüfen (parselmouth, ±30 %), Variante in Normallage nehmen, Pause danach um die Längendifferenz kürzen |
| Take mit hart abgeschnittenem Anfang/Ende (Sprache schon im ersten bzw. noch im letzten 20-ms-Stück, z. B. „Der bewegt sich nicht mal.“ −20 dB am Anfang) | Klon bricht mitten im Laut ab; Whisper hört trotzdem alles | `voices2.py wahl` stuft solche Takes ab (Spalte `rand` > −40 dB → −0,3); `sound.py` blendet jede Zeile 6 ms ein und 30 ms aus (kein Knacken). Beim Tausch wegen Tonhöhe die Ränder mitprüfen |
| Panikschreie klangen „halb Deutsch, halb Englisch“ (Vorahnung Teil 3) | VoiceDesign-Takes mit englischer Emotionsangabe schreien mit englischem Akzent; Whisper ohne Sprachvorgabe: p(en) bis 0,83 | Klone einer geschrienen **deutschen** Referenz derselben Figur (`vorahnung-teil3/stimmen_deutsch.py`), Auswahl nach p(de) ≥ 0,85. Jeden emotionalen Take mit der Whisper-Spracherkennung prüfen |
| Panikruf „Emil! … Der Draht!“ klang abgehackt | Klon setzt zwischen zwei Ausrufen 0,46 s ab | Pause je Zeile begrenzen (`PAUSE` in `vorahnung-teil3/timeline.py`, Panikrufe ≤ 0,2 s) |
| Im Endmix: Refrain „… so fucking high“ → „heil“, ohne Musik „halb“ (SO HIGH Folge 3); Stimme allein und Mischung vor der Lautheit: „high“ | Drop (Bass-Schlag, Beat, Riser) setzt auf dem kurzen Wort ein: nach dem „ai“ brummt Tiefbass weiter, Whisper hört ein „l“. Die dynamische Lautheitsanpassung (`loudnorm` in einem Durchgang) kippt es endgültig | Drop wie im Meme-Schnitt: Musik und Riser enden auf dem Wort, Drop und Schlag am Wortende (`verstrahlt-folge3/sound.py`, `HIGH_ENDE`). Den Tiefbass-Boom des Schlags zur Musik legen, nicht zu den Geräuschen: Auch direkt nach dem Wort machte er in der Fassung ohne Musik noch „heil“ (leiser: „heif“, weich eingeblendet: weiter „heil“). Danach in beiden Fassungen „high“. Spektrogramm um das Wort zeigt es sofort |
| Im Endmix: „Du starrst auf sein Brötchen“ → „aufs Brötchen“ (SO HIGH S2F3); die Stimmdatei allein: richtig | Kunstpause (`PAUSE_NACH`) mitten in der Wortgruppe „auf | sein“; nach Hall und Umrechnung in `sound.py` verschmilzt das „s“ vermutlich mit „auf“ | Pausen nur an Satzgrenzen einfügen. Verschieben innerhalb derselben Zeile (gleiche Länge) ändert keine Schnitte, also kein neues Rendern: nur `timeline.py`, `sound.py`, `assemble.py`. Wortzeiten der Erkennung liegen bis 0,2 s neben der Stimme: Geräusche in Pausen nach der Stimmspur setzen (`luecke()` in `sohigh-s2-folge3/sound.py`) |

Zahlen nach dem Verfahren (Feueralarm): alle 37 Zeilen trocken exakt erkannt; im Endmix 36 von 37 (verbliebener Rest:
„dem/den“ beim Rennen).

## Stimmen der Feueralarm-Besetzung (Referenzen liegen im Folgenordner `tts_cache/refs/`)

| Figur | Beschreibung (Kurz) | Tonhöhe |
|---|---|---|
| Noah (POV) | 15, Stimme gerade gebrochen, leicht rau | ~135 Hz |
| Ben (Freund) | 14, hell, schnell, frech | ~280 Hz |
| Lina | 15, klar, selbstbewusst | ~345 Hz |
| Frau Sander (Täterin) | Mitte 40, tief, glatt, kalt-höflich | ~170 Hz |
| Hausmeister Pohl | ~60, tief, rau, warm | ~90 Hz |
| Schulleiter (Durchsage) | Ende 50, tief, bestimmt | ~210 Hz |
| Vater (Regel 5) | Mitte 40, warm, tief, leise | ~88 Hz |

Für eine Fortsetzung dieselben Referenzen nehmen (Ordner kopieren), dann klingen die Figuren gleich.

## Rechenzeit (4 CPU-Kerne)

Entwurf ~8×, Klon ~5× Echtzeit. 37 Zeilen: Entwürfe ~35 min, Klone ~25 min, Auswahl ~10 min. Währenddessen
können Szenen gebaut und Testbilder gerendert werden (mit `nice`).
