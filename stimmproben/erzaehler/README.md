# Erzählstimmen für „ALTE AKTEN“ (24.12.2026)

Der Kanalinhaber ist mit der bisherigen Stimme (Wolfgang) nicht ganz zufrieden und wollte Hörproben. Sieben Proben mit demselben
Text, gleiche Bearbeitung wie in den fertigen Videos, alle auf −15 LUFS (Spitze −1,7 dBTP):

> Hunderttausend Menschen. Kein Strom. Keine Heizung. Kein Internet. Eine Million Euro Belohnung. Und bis heute keine Festnahme.
> Stell dir das mal vor: Dein Handy hat noch zwanzig Prozent. Und jede Steckdose ist tot.

| Nr. | Datei | Quelle | Aufnahme | Tonhöhe | Tempo | Natürlichkeit (UTMOS) |
|---|---|---|---|---|---|---|
| 0 bisher | `stimme_0_bisher.m4a` | ZONOS3-Stimme Wolfgang | Tempo 20, Startwert 12 | 115 Hz | 4,7 Silben/s | 4,01 |
| 1 tief, dunkel | `stimme_1_tief_dunkel.m4a` | eigener Entwurf, Vorlage `../horror/entwurf_1.wav` | Tempo 24, Startwert 21, danach ×1,16 schneller | 96 Hz | 4,8 | 3,91 |
| 2 klar, natürlich | `stimme_2_klar_natuerlich.m4a` | ZONOS3-Stimme Rodrigo | Tempo 20, Startwert 1 | 123 Hz | 4,9 | 4,15 |
| 3 rau, düster | `stimme_3_rau_duester.m4a` | eigener Entwurf, Vorlage `../horror/entwurf_0.wav` | Tempo 20, Startwert 13 | 98 Hz | 4,9 | 3,35 |
| 4 schnell, drängend | `stimme_4_schnell_draengend.m4a` | eigener Entwurf, Vorlage `vorlage_jung.flac` | Tempo 24, Startwert 23 | 107 Hz | 5,5 | 3,54 |
| 5 ruhig, sachlich | `stimme_5_ruhig_sachlich.m4a` | ZONOS3-Stimme Cillian | Tempo 20, Startwert 13 | 113 Hz | 5,3 | 3,76 |
| 6 Frauenstimme | `stimme_6_frauenstimme.m4a` | ZONOS3-Stimme Liesel | Tempo 20, Startwert 14 | 220 Hz | 4,8 | 4,04 |

Alle Stimmen sind künstlich: eingebaute Stimmen des Modells ZONOS3-Mini (Apache-2.0) oder selbst per Beschreibung entworfen
(Qwen3-TTS VoiceDesign, VoxCPM2, beide Apache-2.0). Keine Person wurde nachgeahmt.
`vorlage_jung.flac` entstand mit VoxCPM2 aus „A German male storyteller in his early thirties, clear dark voice, engaging and urgent like a
viral news video, fast pace, natural intonation“.

## Prüfung

- Whisper (medium) versteht in allen sieben Proben jedes Wort richtig.
- Der Buchstaben-Erkenner ohne Sprachmodell findet in den sieben Proben zusammen drei abweichende Buchstaben, keinen falschen Sinn.
- Aussortiert: Stimmen, bei denen der Laut-Erkenner englische Laute meldet (Rupert, Wyatt, Thaddeus, Savannah), deren R im
  Spektrogramm nach gerolltem R aussieht (Thiago, Lorenzo) oder die Text verschlucken (Fassungen nur mit Klangfarbe, `:e`), außerdem Thorsten A, weil er dem Kanalinhaber zu fröhlich klang.
- Beschleunigen nur mit `atempo`: `rubberband` drückte die Natürlichkeit der dunklen Stimme von 4,2 auf 3,1, `atempo` nur auf 4,0.
- Die Zahlen stammen von Messprogrammen, angehört hat die Proben vor der Lieferung niemand. Ob eine Stimme über einen ganzen Text
  gleich bleibt, ist hier noch nicht geprüft.

## Nachbauen

`WERKZEUG` ist der Ordner mit den Python-Umgebungen und Modellen, die Zwischenstände liegen in `$WERKZEUG/hoerproben`.

```bash
cd werkzeug; export WERKZEUG=<ordner> HF_HUB_OFFLINE=1; H=$WERKZEUG/hoerproben
SEEDS=1 $WERKZEUG/zn/bin/python sprechen.py Rodrigo                       # eingebaute Stimme -> $H/roh
SEEDS=21 TEMPO=24 $WERKZEUG/zn/bin/python sprechen.py Dunkel=../../horror/entwurf_1.wav   # eigene Vorlage
$WERKZEUG/zn/bin/python waehlen.py $H/roh/Rodrigo_1.wav                   # Opfersatz am Ende abschneiden, messen -> $H/schnitt
$WERKZEUG/vx/bin/python fein.py 2:rodrigo:1:$H/schnitt/Rodrigo_1.wav      # Bearbeitung, Pausen, Lautheit -> $H/fertig
```

Der letzte Satz („Doch wer sagt die Wahrheit?“) wird nur mitgesprochen, damit das Ende davor sauber ausklingt.
Speicher: höchstens zwei Sprachprozesse gleichzeitig, jeder braucht beim Laden rund 10 GB.
