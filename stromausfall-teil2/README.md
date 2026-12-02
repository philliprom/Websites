# DER STROMAUSFALL · TEIL 1

Erste Folge der neuen Serie im Format „Unbekannte Nummer“ (Skill `unbekannte-nummer`), nach dem Finale von DER
FEUERALARM. Gebaut nach dem Rezept unserer erfolgreichsten Folge (Feueralarm Teil 1: Haken in der ersten Sekunde) und
der Analyse eines erfolgreichen Kanals im selben Format (nur Tempo und Aufbau übernommen, Geschichte und Figuren sind
eigene):

- Sekunde 0 mitten in der Lage: Blitz, Donner, Licht aus, Mo schreit. Kein Titel, keine Hinweis-Pille, kein Catcher-Text.
- Regel 1 nach ~6 s, danach kurze Zeilen mit kurzen Pausen, alle 5–10 s eine Wendung, 5 Regeln.
- Am Ende stellt eine Figur die Entscheidungsfrage laut („Leon… wem glaubst du?“), dann die Endkarte.

## Geschichte

1. Gewitter, letzte Stunde, Klasse 8b. Blitz, das Licht geht aus. Mo: „Alter! Was ist mit dem Licht?!“ – Sophie: „Der
   Strom ist weg! Überall!“
2. Herr Kramer an der Tür: „Ruhe! Alle sitzen bleiben. Ich bin gleich zurück.“ Er geht raus, der Schlüssel dreht sich
   zweimal. Mo: „Hat der gerade abgeschlossen?!“
3. **Regel 1:** „Ihr seid 24. Gerade sitzen 25 im Raum.“ – „Keine Ahnung. Unbekannte Nummer.“ – Sophie: „Zähl doch nach!“
4. Mo zählt mit der Handylampe … „25. Ganz hinten.“ Auf dem Platz des kranken Jonas sitzt jemand mit Kapuze, den Kopf
   gesenkt. „Der war gerade noch leer.“ – „Der bewegt sich nicht mal.“
5. **Regel 2:** „Sprich ihn NICHT an. Er weiß noch nicht, dass ihr ihn seht.“ Mo tut es trotzdem: „Ey, du da hinten! Wer
   bist du?!“ Die Gestalt hebt den Kopf: weiße Augen. Blitz. Alle Handys gehen aus, im Dunkeln kippt ein Stuhl.
6. Das Licht flackert zurück: Mos Platz ist leer, der hinten auch. **Regel 3:** „Zähl noch mal.“ – „24. Ohne Mo.“ –
   „Dann ist er immer noch hier.“
7. **Regel 4:** „Er sieht jetzt aus wie einer von euch.“ – Sophie: „Leon… warum guckst du mich so an?“
8. Es klopft. Kramers Gesicht im Türfenster: „Leute! Macht auf! Ich hab die Taschenlampen!“ – Leon: „Er hat doch selbst
   abgeschlossen…“ – dann Mos Gesicht im Fenster: „Leon! Mach auf! Ich bin's, Mo! Ich bin hier draußen!“
9. **Regel 5:** „Mach NICHT auf. Das ist nicht Mo.“ – Mo: „Leon, bitte! Er ist direkt hinter mir!“ (hinter ihm steht
   Kramer) – Sophie: „Leon… wem glaubst du?“
10. Endkarte: **WAS TUST DU?** TÜR AUFMACHEN (Mo retten) / ZU LASSEN (Regel 5 folgen) · „Teil 2 entscheidet ihr.“

## Neu gegenüber dem Feueralarm

| Datei | Neu |
|---|---|
| `story.py` | neue Figuren (Leon = POV, Mo, Sophie, Herr Kramer, die Gestalt), `INTRO = None`, `CATCHER = []` |
| `cast.py` | Mo, Sophie, Kramer, die Gestalt (fast schwarze Haut, weiße Augen ohne Pupille, Kapuze) |
| `set_klasse.py`, `build_base.py` | Set „nacht“: Klasse mit 20 Mitschülern, Tür beweglich, Jonas' Platz in der letzten Reihe |
| `shots.py` | 19 Einstellungen; Leon steht auf, um über die Köpfe zur Tür zu sehen; Gesichter im Türfenster (Tele 110–125) |
| `timeline.py` | Blitze und Schwarzblende als Ereignisse in `timeline.json` (Bild und Ton lesen dieselben Zeiten) |
| `assemble.py` | Nacht-Look (dunkel, bläulich, Lichtkegel in der Bildmitte, Bildschirme und weiße Augen leuchten), Blitze, Schwarzblende, Flackern |
| `sound.py` | Gewitter (Regen, Wind, Donner zu jedem Blitz), Strom aus, Schlüssel, Nackenknacken, Handys gehen aus, Stuhl kippt, Klopfen, Rütteln, Stimmen hinter der Tür dumpf |
| `phone.py` | Datum „Mittwoch, 2. Dezember“ (Posting-Tag) |
| `make_cover.py` | „POV: STROMAUSFALL“, „IHR SEID 24. / HIER SITZEN 25.“, Teil-Badge direkt unter der Schlagzeile |

## Prüfung

- 1080×1920, 30 Bilder/s, 100,9 s (96,9 s Handlung + 4 s Endkarte), 19 Einstellungen, 31 Zeilen
- erste Zeile bei 0,12 s (mit Blitz und Donner), Regel 1 vibriert bei 8,6 s (Feueralarm Teil 1: 11,3 s);
  Regeln bei 8,6 / 36,2 / 56,2 / 67,2 / 86,5 s
- Lautheit −14,6 LUFS, Spitze −2,1 dBTP (Fassung mit echten CC0-Geräuschen, `assets/sfx/QUELLEN.md`)
- Aussprache im fertigen Video (`aussprache_endmix.py`): 31/31 richtig, Abweichungen nur Schreibweise (Ziffern bei
  Regel 1, „21… 24…“, „25 ganz hinten“, „24 Ohne Mo“; „sowas“, „nochmal“, „Moe“)
- Endkarte mit „Schreib's in die Kommentare!“ unter „Teil 2 entscheidet ihr.“
- Stimme überall ≥ 16,1 dB über dem Hintergrund, Stimmähnlichkeit 0,97–0,99,
  Tonhöhe je Figur ohne Ausreißer (drei Takes gegen gleich gute in Normallage getauscht)

Stolperfallen dieser Folge (alle behoben, Lösungen auch in der Skill-Vorlage):
- Sitzender POV: Lehrer an der Tür und Türfenster von den Mitschülern verdeckt → Leon springt halb auf / steht auf.
- Gesichter im Türfenster (0,28 × 0,6 m) aus 7 m: Tele 110–125, Figuren um den Blickwinkel versetzt und in der Höhe
  verschoben (die Tür verdeckt alles unter dem Fenster). Für „Er ist direkt hinter mir!“ Mo tiefer, Kramer darüber.
- Die Gestalt hielt den Kopf zu wenig gesenkt (weiße Augen schon beim Zählen sichtbar) → Blick auf den Tisch, 28° vor.
- 1-Bild-Sprung am Anfang einer Einstellung (erstes Bild vor `t0`, dort galt die Grundhaltung) → `render_shot.py`.
- Untertitel blinkten zwischen zwei Sätzen kurz aus → jeder bleibt bis zum nächsten stehen.
- Zwei Takes hart abgeschnitten (knacken) → jede Zeile 6 ms ein-/30 ms ausgeblendet; `voices2.py wahl` stuft solche
  Takes künftig ab.

## Ausgabe

- `out/stromausfall_teil1_tiktok.mp4` (nicht im Repo), `out/titelbild.png`
- `out/beschreibung.txt`, `out/kommentar.txt`
