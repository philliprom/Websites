# SO HIGH · Staffel 2, Folge 1 („Der Tierarzt“)

Erste Folge der zweiten Staffel, zurück beim Format, das am besten lief (Folge 3 „Die Hose“: 113K Aufrufe): Ein
Erzähler spricht dich direkt an („Du …“), jeder Satz hat einen eigenen Schnitt, die Untertitel laufen Wort für Wort,
der Refrain **„Du bist so fucking high.“** kommt viermal (Anfang, Mitte, beim Leckerli, Schluss) mit Ranzoom und
gelbem HIGH. Format und Stil sind von einem TikTok-Vorbild inspiriert. Geschichte, Figuren, Bilder und Geräusche sind
eigen. **Diese Folge gibt es nur ohne Musik:** den Sound legt der Kanal in TikTok darunter.

**Inhalt:** Tag fünfzehn ohne Schlaf. Deine Augen sind so rot, Mama hat dir einen Arzttermin gemacht. Doktor Krause.
Das Schild war halb zugeschneit (man liest nur „ARZT“). Egal, Arzt ist Arzt. Im Wartezimmer riecht es nach nassem
Hund, du riechst an deinem Hoodie: könnte hinkommen. Eine Oma hat eine Box mit Luftlöchern dabei. Die Box miaut, du
miaust zurück, sie bekreuzigt sich. „Bello, bitte!“ Ein Typ steht auf, der heißt Bello (krasse fucking Eltern). Dann
du. Die Frau am Empfang guckt nicht mal hoch: „Wie alt ist er denn?“ Sechsundzwanzig. „Ist er geimpft?“ Gegen alles.
„Und stubenrein?“ Meistens. Im Behandlungszimmer Poster: Zecken, Flöhe, Würmer. Der Doktor guckt dich sehr lange
an: „Sitz.“ Du sitzt. „Braver Junge.“ Er gibt dir ein Leckerli, schmeckt nach Rind. „Und… wo ist denn der Hund?“ Du
hast keinen Hund. „Junge… ich bin Tierarzt.“ Du gehst heim, mit Zeckenhalsband, hält sechs Monate. Hinter dir rutscht
der Schnee vom Schild: TIERARZT.

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel und den Energydrinks.

## Rezept

- **Ohne Vorwissen verständlich:** keine Fortsetzung, keine Figuren aus früheren Folgen nötig. Refrain ab Sekunde 0,
  Uhr-Schild „360 STUNDEN“, rote Augen ganz nah.
- **Der Witz geht auf dich, die Zuschauer wissen es früher:** das halb zugeschneite Schild, das Wartezimmer voller
  Tiere, „Bello“, die Fragen am Empfang, die Poster. Du merkst es bis zum Schluss nicht.
- **In fast jedem Satz ein Gag**, Pointe spät („Junge… ich bin Tierarzt.“), zweite Pointe danach (Zeckenhalsband,
  der Schnee rutscht vom Schild).
- **Länge über 60 s** (Creator Rewards), kurze Pausen auf den Pointen statt mehr Text.
- **Beschreibung mit „Markier jemanden“-Aufruf** und angepinntem Kommentar als Auswahlfrage („Ab wann wusstest du es?“).

## Ergebnis

| Datei | Inhalt |
|---|---|
| `out/so_high_s2_folge1_ohne_musik.mp4` | fertiges Video, Ton nur Stimmen und Geräusche (nicht im Repo) |
| `out/titelbild.png` | Titelbild („ER MERKT NIX.“, verrät die Wendung nicht) |
| `out/beschreibung.txt` | Beschreibung mit „Markier jemanden“-Aufruf und Hashtags |
| `out/kommentar.txt` | angepinnter Kommentar als Auswahlfrage |

- 65,0 s, 1080×1920, 30 fps, H.264 und AAC. 34 Einstellungen, 1.951 Einzelbilder.
- Lautheit −14,8 LUFS, Spitze −1,6 dBTP.
- Whisper-Endkontrolle (`aussprache_endmix.py`): **23 von 23 Zeilen exakt**.
- Maskierungsprüfung: 167 Wörter, kein kritisches. Der rutschende Schnee am Schluss lag zuerst auf „Hält“ und ist
  deshalb leiser (−35 dB).
- Kontaktbogen alle 2,5 s geprüft: Untertitel lassen Gesichter, Schild, Poster und Katzenbox frei (eigene Höhe je
  Einstellung), alles im sicheren Bereich y 288–1248. Untertitel wechseln genau auf dem Schnitt (kein Ein-Bild-Sprung).
- Stimmen: Die Empfangsfrau fragt **„Und stubenrein?“** statt „Ist er stubenrein?“, weil jeder Take von „Ist er“ wie
  „Ist der“ klang. Für s01 und t04 sind Takes in der Tonhöhe der übrigen Zeilen fest gewählt (`FEST` in `stimmen.py`).

## Ablauf (Befehle aus diesem Ordner)

`S` ist der Ordner mit den Werkzeugen aus `.claude/skills/unbekannte-nummer/scripts/setup.sh`.

```
python3 tex_s2f1.py                                                       # Praxisschild, Poster, Schilder, Leckerli-Glas
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py messen
REF=erzaehler_11 QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python timeline.py
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py praxis build/praxis.blend
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py liste build build/test
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py <ids> build build/frames   # zwei Prozesse
$S/vx/bin/python sound.py                                                 # build/mix_ohne_musik.wav
python3 assemble.py build/frames                                          # out/so_high_s2_folge1_ohne_musik.mp4
python3 make_cover.py <bildnummer>                                        # out/titelbild.png
```

## Dateien, die sich gegenüber Folge 8 geändert haben

- `story.py`: 23 Zeilen (15 Erzähler, 4 Empfangsfrau, 4 Tierarzt), Schilder (360 STUNDEN, SNIFF, MIAU, MIAU!, MAMPF),
  gelbe Wörter, Refrain viermal.
- `stimmen.py`: Empfangsfrau als Klon der Radiostimme, Tierarzt als Klon der tiefen Stimme aus „Vorahnung“.
  `asr.py`: Zahlen 26 und 360, „Dr.“ als „Doktor“. `FEST` legt die Takes für s01, s03 und t04 fest.
- `tex_s2f1.py`: Praxisschild „Dr. Krause · TIERARZT“, Poster (Zecken, Flöhe, Würmer, Impfen, Zeckenhalsband),
  Schilder „Anmeldung“ und „Bitte Hunde anleinen“, Leckerli-Glas, Tür zum Behandlungszimmer.
- `set_praxis.py` (neu): Wartezimmer mit Stuhlreihe, Theke mit Monitor, Regalen und Leckerli-Schale;
  Behandlungszimmer mit Stahltisch, Postern, Schrank und Lampe; Straße vor der Praxis mit Schnee, Schild mit
  Schneehaufen auf „TIER“; Dackel, Katzenbox mit leuchtenden Augen, Türen.
- `figur.py`, `cast.py`, `build_base.py`: Arztkittel mit Krawatte, Namensschild und Stethoskop; Empfangsfrau,
  Tierarzt, Typ, Oma; Set `praxis`.
- `anim.py`: Pose „kreuz_gegen2“ (Bekreuzigen bei der breiten Oma); `render_shot.py`: Leckerli in der Hand,
  Zeckenhalsband am Hals.
- `shots.py`: 34 Einstellungen.
- `timeline.py`: Pausen nach „miaut“, „Meistens“, „Rind“, „Junge…“ und „Monate“.
- `sound.py`: Empfangsfrau und Tierarzt mit Zimmerhall; Miauen, Kläffen und Knuspern als CC0-Aufnahmen
  (`assets/sfx/QUELLEN.md`), dazu synthetisch Schnuppern, Schnee-Schritte, Aufruf-Gong, Tastatur mit Pling und
  Fehler-Summer, Tätscheln, Plattenkratzer, Blech, Türglocke, Hundemarke, rutschender Schnee; drinnen Raumton und
  Wanduhr, im Behandlungszimmer Neonröhre, draußen Wind.
- `assemble.py`: Untertitelhöhen je Einstellung, Empfangsfrau türkis, Tierarzt hellblau, Praxis klar und leicht kühl,
  draußen kalter Wintertag.
- Skill-Skript `aussprache_endmix.py`: Ein Wort, das Whisper getrennt schreibt („Stuben rein“), zählt als
  Schreibweise und nicht als Fehler.
