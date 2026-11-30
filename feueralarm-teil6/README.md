# DER FEUERALARM · TEIL 6 – DAS FINALE

Folge im Format „Unbekannte Nummer“ (Skill `unbekannte-nummer`). Fortsetzung von `feueralarm-teil5/`, letzte Folge
der Serie. Die Abstimmung unter Teil 5 (ZU POHL / NICHT ZU POHL) lief noch, als das Finale gebaut wurde. Deshalb gibt es
**zwei Fassungen**, die sich nur im Abstimmungs-Block (~15 s direkt nach „Eins.“) unterscheiden:

- `VARIANTE=A` → `out/feueralarm_finale_zu_pohl.mp4`
- `VARIANTE=B` → `out/feueralarm_finale_nicht_zu_pohl.mp4`

Gepostet wird die Fassung, die die Abstimmung gewonnen hat: **NICHT ZU POHL** (Fassung B), der angepinnte Kommentar
in `out/kommentar.txt` ist darauf zugeschnitten.

## Geschichte

1. **Catcher:** Noah flüstert „Einer lügt mich an. / Heute weiß ich, wer.“ – im Türfenster Sanders Gesicht (Ende Teil 5).
   Sander: „Noah. Ich zähle bis drei. Eins.“
2. **Abstimmungs-Block**
   - A (ZU POHL): „Wir gehen zu Pohl. Ich glaub der ersten Nachricht.“ – Regel 18: „Die Tür hinter dem Pult. Dann in den
     Keller.“ – Ben: „Wie beim ersten Mal. Los!“ (Fluchtweg aus Teil 1)
   - B (NICHT ZU POHL): „Ich glaub der zweiten Nachricht. Da steht Papa.“ – Regel 18: „Mach die Tür auf. Ich bin's.
     Papa.“ – Ben: „Aufmachen?! Da steht SIE! Das ist eine Falle!“ – „Du hast recht. Dann zu Pohl.“
3. Flucht durch die Tür hinter dem Pult. „Zwei. Ich warte, Noah.“ – „Drei. Ich komme rein.“ – die Klassentür fliegt auf,
   der Stuhl kippt, Sander kommt rein, Noah ist schon im dunklen Nebenraum.
4. **Keller K3:** der Schlüssel aus Teil 5 steckt im Schloss, Pohl öffnet: „Gott sei Dank. Schnell, rein!“ Hinten am
   Heizkessel steht jemand mit dem Rücken zu ihnen. „Hallo, Noah.“ – Ben: „Noch einer?!“
5. **Der Hunde-Test (Rückgriff auf Teil 4):** „Wie hieß unser Hund?“ – „Wir hatten nie einen Hund. Du wolltest immer einen.
   Jedes Jahr zum Geburtstag.“ – „Papa… du bist es wirklich.“ Umarmung.
6. **Auflösung:** Papa musste verschwinden („Sie durften nicht wissen, dass ich lebe“). Die Regeln kamen von ihm, aber
   Sander hat sein Handy gehackt: **jede Nachricht mit „Papa“ war von ihr** (Teil 1 Regel 5, Teil 3 Regel 8, Teil 5
   Regel 17 b). Ben: „Ich hab's dir doch gesagt!“ Pohl hat den Feueralarm gedrückt, weil er sie erkannt hat.
7. Die Klinke: „Gib mir das Handy. Dann passiert keinem was.“ – Noah: „Nein. Da ist alles drauf.“ (Abstimmung Teil 4:
   BEHALTEN). Sirenen, Blaulicht durchs Kellerfenster, Lina ruft die Polizei nach unten. Sander: „Das ist noch nicht
   vorbei, Noah.“ – sie rennt weg.
8. Lina in der Tür: „Ich hab die Polizei gerufen. Meine Mama ist in Sicherheit.“ – Ben: „Lina… du bist ja doch okay.“
9. **Letzte Nachricht** – Absender nicht mehr „Unbekannte Nummer“, sondern **PAPA**: „Keine Regeln mehr. Ab heute bin ich
   einfach da.“ Noah schaut hoch: Papa steckt sein Handy weg und lächelt. Endkarte: **ENDE** · „Neue Serie ab Mittwoch“.

## Neu gegenüber Teil 5

| Datei | Neu |
|---|---|
| `story.py` | `VARIANTE` (A/B), Zeilen aufgeteilt in `ANFANG`, `ZWEIG[A/B]`, `GEMEINSAM`; Regel mit `absender`/`titel` |
| `timeline.py` | Abstimmungs-Block in beiden Fassungen gleich lang: der gemeinsame Teil beginnt immer zur selben Zeit |
| `shots.py` | Zweig-Einstellungen je Fassung, alles andere gemeinsam |
| `cast.py` | der echte Papa (`papa_echt`: gleiches Gesicht wie der falsche, aber Brille, keine Kapuze, blaue Jacke) |
| `set_klasse.py` | `vorb_offen`: Tür hinter dem Pult beweglich, dunkler Vorbereitungsraum dahinter |
| `set_flur.py` | `keller(teil6=True)`: K3-Tür beweglich, Kellerflur davor, Schild außen, Kellerfenster; Schlüssel steckt im Schloss |
| `phone.py` | Absender „PAPA“ (blaues Symbol), Beweis-Bildschirm mit allen Nachrichten |
| `assemble.py` | Banner mit Absender/Titel („LETZTE NACHRICHT“), Endkarte „ENDE“ + Hinweis auf die neue Serie, Blaulicht im Keller |
| `sound.py` | Sander hinter Türen, Tür bricht auf, Stuhl kippt, Heizkessel, Martinshörner, warme C-Dur-Fläche, Schlussakkord |

## Prüfung

- beide Fassungen 1080×1920, 100,9 s (97 s Handlung + 4 s Endkarte), 19 Einstellungen je Fassung
- A (ZU POHL): −14,4 LUFS, Spitze −2,2 dBTP · B (NICHT ZU POHL): −14,5 LUFS, Spitze −2,3 dBTP
- Aussprache im Endmix: A 28/28 richtig (27 wörtlich, 1× „18“ statt „achtzehn“), B 28/28 (26 wörtlich, „18“ und
  „glaub/glaube“)
- Stimme überall ≥ 14,8 dB über Hintergrund (knappste Zeile v01 „Hallo, Noah.“), Tonhöhe je Figur ohne Ausreißer
- Gemeinsamer Teil identisch: Abstimmungs-Block in beiden Fassungen 5,81–21,05 s, danach gleiche Zeiten und Bilder

Überarbeitung nach Rückmeldung (nur Fassung B, die gepostet wird):
- Fluchtszene war zu hektisch (Blick zurück zu Sander, schnelle Schwenks): jetzt ruhig – die Kamera folgt Ben ohne
  Blick zurück, Ben öffnet die Tür hinter dem Pult langsam, wartet im dunklen Nebenraum und zieht die Tür leise zu.
  „Drei. Ich komme rein.“, das Auffliegen der Klassentür und ihre Schritte hört man nur noch dumpf hinter der Tür.
- Schild „VORBEREITUNG“ schwebte beim Öffnen in der Luft: Es hing an der alten festen Tür, jetzt hängt es am
  beweglichen Türblatt. Nebenraum mit Seitenwänden und dunkler Innenwand.
- `c.wackel` überschrieb eine gleichzeitige `c.dreh`-Bewegung (die Tür ging nie zu): Rütteln baut jetzt auf der
  Drehung im selben Bild auf.
- Stimmen-Check aller 28 Zeilen im fertigen Mix: alle verständlich (26 wörtlich, „18“ und „glaub/glaube“), kein
  abgeschnittener Anfang oder Schluss, Pegel je Figur ±2 dB, Stimmähnlichkeit 0,96–0,99, Abstand zum Hintergrund
  ≥ 15 dB. Fassung B: −14,5 LUFS, Spitze −2,3 dBTP.

Stolperfallen dieser Folge:
- Kamera lief am Ende von „Drei“ im dunklen Nebenraum in Ben hinein (schwarzes Bild): Ben weiter nach hinten, und
  zwar *durch* die Türöffnung laufen lassen (zwei `move`-Abschnitte), nicht quer durch die Wand.
- „Drei.“ und die Tür, die auffliegt, lagen ganz am Ende der Einstellung: Pause vor dem Keller-Schnitt auf 3,6 s
  verlängert, damit man Sander reinkommen sieht.
- Bei der Umarmung war die Kamera zu nah (Gesicht füllte das Bild): 0,7 m Abstand, Brennweite 22.

## Ausgabe

- `out/feueralarm_finale_zu_pohl.mp4`, `out/feueralarm_finale_nicht_zu_pohl.mp4` (nicht im Repo), `out/titelbild.png`
- `out/beschreibung.txt`, `out/kommentar.txt`
