# Neue Erzählstimmen für „ALTE AKTEN“ aus anderen Sprachmodellen (24.12.2026)

Die sieben Hörproben davor (`../erzaehler/`, alle mit ZONOS3 gesprochen) klangen dem Kanalinhaber zu sehr nach KI. Gewünscht war ein
**anderes Modell** mit **richtiger deutscher Aussprache**. Ergebnis: fünf Stimmen aus zwei neuen Modellen, alle mit demselben Text,
auf −15 LUFS, nur leicht bearbeitet.

> Vierzig Tatorte, überall dieselbe DNA, und keiner hat diese Frau jemals gesehen. Jahrelang jagt die Polizei ein Phantom: Einbrüche,
> Überfälle, sogar Mord, und immer wieder genau diese eine Spur. Bis jemand auf die Idee kommt, mal die Wattestäbchen zu testen. Und da war
> sie dann, die Täterin: eine Frau aus der Fabrik, die die Stäbchen verpackt hat.

(Der Text ist nur ein Sprechtest aus dem Gedächtnis. Vor einer Veröffentlichung die Fakten prüfen.)

| Probe | Datei | Modell und Stimme | Tonhöhe | Tempo | Melodie | Laut-Abweichungen | UTMOS |
|---|---|---|---|---|---|---|---|
| **A** Mann, klar | `stimme_a_mann_klar.m4a` | KugelAudio, vom Modell selbst gewählt (`km_5`) | 131 Hz | 5,8 Silben/s | 13,9 Halbtöne | **0** | 3,96 |
| **B** Mann, etwas tiefer | `stimme_b_mann_tiefer.m4a` | KugelAudio, vom Modell selbst gewählt (`km_3`) | 122 Hz | 6,0 | 13,6 | 2 | 3,73 |
| **C** Mann, jung, schnell | `stimme_c_mann_jung_schnell.m4a` | KugelAudio, vom Modell selbst gewählt (`km_2`) | 147 Hz | 6,5 | 13,8 | 3 | 3,80 |
| **D** Mann, sehr tief | `stimme_d_mann_sehr_tief.m4a` | Higgs TTS 2, nach Beschreibung (`hg_doku_v1`) | 92 Hz | 4,4 | 10,0 | 1 | 4,08 |
| **E** Frau, lebendig | `stimme_e_frau_lebendig.m4a` | KugelAudio, fertige Stimme `default` (`kg_default_b`) | 231 Hz | 6,0 | 21,7 | 0 | 2,7 |

Zum Vergleich: Die alten Proben lagen bei 4,7 bis 5,5 Silben/s.

## Was anders ist

- **KugelAudio-0-Open** (Projekt aus Deutschland, MIT-Lizenz, 7 Milliarden Parameter, laut Hersteller mit rund 200.000 Stunden europäischer
  Sprache trainiert): leichtes Raumgeräusch wie bei einer echten Aufnahme (41 bis 45 dB unter der Stimme) und natürlich verschliffene Wörter.
  **B, C und E atmen** zwischen den Sätzen (Atemzüge von 100 bis 250 ms, `atem.py`), A nur kurz und leise.
- **Higgs TTS 2** (Boson AI): sehr sauber und tief, aber ohne Atem und mit völlig stillen Pausen. `sanft.py` legt ein kaum hörbares Raumrauschen
  darunter.
- **Weniger Zischeln:** Die bisherige Stimme war ganz oben viel heller als ein Mensch. Die neuen liegen dort wie eine echte Aufnahme.
  Pegel der stimmhaften Stellen gegen 0,3–1 kHz (`klang.py`):

  | Aufnahme | 1–2 kHz | 2–4 kHz | 4–6 kHz | 6–8 kHz | 8–10 kHz |
  |---|---|---|---|---|---|
  | echter Mensch (Thorsten A, B) | −14, −14 | −25, −27 | −35, −36 | −42, −37 | −36, −43 |
  | **bisherige Stimme** | −14 | −19 | −27 | −29 | **−24** |
  | A | −8 | −12 | −26 | −32 | −34 |
  | B | −9 | −16 | −32 | −36 | −38 |
  | C | −12 | −21 | −35 | −39 | −39 |
  | D | −13 | −18 | −26 | −27 | −38 |
  | E | −14 | −25 | −35 | −40 | −44 |

  Am nächsten an einer echten Aufnahme sind **C und E**. A ist in der Mitte (1 bis 4 kHz) deutlich heller, also präsenter und schärfer.
- UTMOS (gerechnete Natürlichkeit) taugt hier wenig als Schiedsrichter: Es bewertet vermutlich Raumgeräusch und Atem schlecht, also genau das, was natürlich wirkt.
  Die abgelehnten Proben hatten Werte bis 4,15.

## Prüfung

- Whisper (medium) versteht in der fertigen Videodatei bei allen fünf Stimmen jedes Wort richtig.
- Laut-Erkenner: höchstens drei Abweichungen je Probe. Bei B und C meldete er in „überall“ ein „u“ statt „ü“. Nachgemessen (`umlaut.py`):
  zweiter Formant 1.832 und 1.733 Hz, also ein echtes „ü“ (ein „u“ läge bei etwa 700 bis 1.100 Hz).
- **Kommt dieselbe Stimme wieder?** Ein anderer Text mit den Stimmdateien von A, B und C: Ähnlichkeit 0,94 / 0,95 / 0,93 mit der ersten
  Aufnahme, verschiedene Stimmen kommen untereinander höchstens auf 0,70 (`gleich.py`). Auch dort stimmt jedes Wort.
- Lautheit im fertigen Video −15,0 bis −15,2 LUFS, Spitze −1,6 dBTP, Anfänge und Enden klingen sauber aus.
- **Offen:** Angehört hat die Proben vor der Lieferung niemand, alle Aussagen sind gemessen. Ob eine Stimme über einen ganzen Videotext
  (60 bis 90 s) gleich bleibt, ist noch nicht geprüft. Das kommt, sobald eine Stimme ausgesucht ist.

## Lizenzen und Regeln

- **KugelAudio:** MIT. Verboten sind laut Modellseite Täuschung, Nachahmen echter Personen ohne Erlaubnis und Betrug. Das Klonen aus echten
  Aufnahmen ist in der offenen Fassung nicht vorgesehen und wird hier nicht gemacht. Die Stimmen A bis C hat das Modell selbst erfunden, ihre
  Stimmdateien (`stimmen/eigen_km_*.pt`) stammen aus genau diesen künstlichen Aufnahmen.
- Jede Ausgabe von KugelAudio trägt das unhörbare Wasserzeichen AudioSeal, wie im Original (`siegel.py`). **Nie ohne ausliefern.**
- **Higgs TTS 2:** eigene Lizenz von Boson AI, gewerblich erlaubt bis 100.000 Nutzer im Jahr. Wer damit etwas veröffentlicht, soll sichtbar nennen:
  „Built with Higgs Materials licensed from Boson AI USA, Inc., Copyright Boson AI USA, Inc., All Rights Reserved and Meta Llama 3 licensed under
  the Meta Llama 3 Community License, Copyright Meta Platforms, Inc., All Right Reserved“. Bei Stimme D gehört das also in die Videobeschreibung.
- Bei jedem Video „KI-generierte Inhalte“ einschalten.

## Ausprobiert und verworfen

| Modell | Grund |
|---|---|
| Kyutai Pocket TTS (`juergen`) | richtiges Deutsch, aber dünner Klang |
| KugelAudio `english_male` | spricht Deutsch mit starkem englischem Akzent |
| KugelAudio `clear`, `km_1`, `km_4`, `km_6` | richtig gesprochen, aber dumpfer oder zu nah an den anderen |
| Higgs, weitere Fassungen | eine 1,6 s lange Pause oder leicht englisches „jemals“ |

## Dateien

| Ordner | Inhalt |
|---|---|
| `stimmen/` | Stimmdateien für A (`eigen_km_5.pt`), B (`eigen_km_3.pt`), C (`eigen_km_2.pt`), Vorlagen für Higgs (`higgs_*.flac`, eigene künstliche Aufnahmen) |
| `auftraege/` | Aufträge zu allen Aufnahmen, `{TEXT}` steht für den Probetext |
| `werkzeug/` | Programme, der ganze Ablauf steht in [`werkzeug/kette.md`](werkzeug/kette.md) |
