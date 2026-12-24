# So entstehen die Aufnahmen

`WERKZEUG` ist der Arbeitsordner mit `models/` und den Python-Umgebungen (`zn` = transformers und torch, `vx` = Whisper und ffmpeg-Helfer).
Alles läuft ohne Grafikkarte auf 4 Kernen und 16 GB Speicher.

## KugelAudio-0-Open (deutsches Projekt, MIT-Lizenz)

1. Vier Teile von `huggingface.co/kugelaudio/kugelaudio-0-open` (18,7 GB) nach `models/kugel`, die Wortliste von `Qwen/Qwen2.5-7B` nach
   `models/kugel/tok`, die fertigen Stimmen (`voices/*.pt`) und die eigenen aus `../stimmen/eigen_*.pt` nach `models/kugel_stimmen`.
2. `WERKZEUG=… FAEDEN=4 zn/bin/python -W ignore kugel.py auftrag.json`. Ein Auftrag enthält mehrere Fassungen, die gleichzeitig gerechnet werden:

   ```json
   {"samen": 5, "schritte": 15, "cfg": 3.0, "max": 235,
    "stapel": [{"stimme": null, "samen": 5001, "text": "Hallo, hier ist Markus. Okay, pass auf. … Kein Witz.", "ziel": "fassung.wav"}]}
   ```

   - `stimme`: `default` oder `clear` (deutsche Frauenstimmen), `eigen_km_5`, `eigen_km_3`, `eigen_km_2` (Proben A, B, C) oder `null`, dann
     erfindet das Modell selbst eine Stimme. Ein Satz wie „Hallo, hier ist Markus.“ davor lenkt sie Richtung Mann.
   - `samen` je Fassung: gleiche Startzahl, gleiche Aufnahme. Nur `kugel_fertige_stimmen.json` (Probe E) entstand vor dieser Änderung mit einer
     gemeinsamen Zufallsfolge, dieselbe Startzahl ergibt dort heute eine andere Fassung mit derselben Stimme.
   - Rechenzeit: sechs Fassungen von 20 s in rund sechs Minuten, Laden eingerechnet.
   - Vorlauf und Schlusssatz gehören dazu und werden abgeschnitten: Ohne sie verschluckt das Modell das erste Wort und bricht beim letzten ab.
   - `kugel.py` setzt den veröffentlichten Ablauf mit den Bausteinen aus `transformers` um. Zwölf mittlere Schichten liegen als 8-Bit-Gewichte
     im Speicher, sonst reichen 16 GB nicht. **Daneben nichts Großes starten**, sonst beendet das System den Lauf.
3. `siegel.py fassung.wav` setzt das unhörbare Wasserzeichen des Projekts (AudioSeal). Das Original macht das immer, also bleibt es auch hier drin.

4. `stimme_merken.py <name> aufnahme.wav.pt <von> <bis>` macht aus einer solchen Aufnahme eine Stimmdatei, damit dieselbe künstliche Stimme den
   nächsten Text spricht. Nur aus eigenen Aufnahmen des Modells, nie aus Aufnahmen echter Menschen.
5. **Texte über rund 50 Sekunden:** Am Stück bricht das Modell nach etwa 55 Sekunden ab. Für ganze Videos deshalb in Abschnitten von höchstens
   20 bis 30 Sekunden sprechen lassen. Ein Abschnitt kann Sätze des vorigen als `vorspann` bekommen (die eigenen Klangrahmen des Modells,
   keine Tondatei) und spricht dann direkt dahinter weiter, mit derselben Stimme und demselben Schwung. **Der Schwung überträgt sich auch im
   Schlechten:** Nach hinten wird jeder Abschnitt schneller. Mit den letzten beiden Sätzen als Vorspann kam der nächste auf 7,3 statt
   6,1 Silben pro Sekunde. Also ruhige Sätze aus der Mitte nehmen oder frisch mit „Okay, pass auf.“ ansetzen, das klang genauso gleichmäßig.
   Am Ende werden alle Rahmen zusammen in einem Zug in Ton umgewandelt, es gibt also keine Klebestelle im Ton. Skripte und Ablauf:
   `../../../alte-akten-dschungel/stimme/werkzeug/` (`kugel.py` mit `vorspann`, `teil_pruefen.py`, `kombi.py`, `weiter.py`, `zusammen.py`).
   `kombi.py` sucht vor dem Verbinden die Fassungen aus, die am gleichmäßigsten zueinander passen.
6. **Klang je Zeile in der ganzen Aufnahme prüfen** (`satzfarbe.py`), nicht nur im Abschnitt: Zwei Fassungen, die für sich genommen passten,
   wichen in der fertigen Aufnahme um 0,5 bis 0,7 dB vom Rest ab.

## Higgs TTS 2 (Boson AI)

1. `bosonai/higgs-tts-2-3b-base` (11,5 GB) nach `models/higgs2`, der Tonteil nach `models/higgs2_ton`.
2. `WERKZEUG=… FAEDEN=4 zn/bin/python higgs.py auftrag.json`, wieder mehrere Fassungen gleichzeitig. Die Stimme entsteht aus einer Beschreibung
   (`szene`). Für gleiche Stimme und flottes Tempo dient die eigene beste Aufnahme als Vorlage (`vorlage`, `vorlagentext`), zugeschnitten mit `vorlage.py`.
3. Auch hier: Vorlauf „Okay, pass auf.“ und danach abschneiden.

## Danach

- `zuschneiden.py auftrag.json <zielordner>`: sucht Anfang und Ende des Probetextes und schneidet an der leisesten Stelle.
- `worte.py` (Whisper): Wortzeiten und Pausen, zum Schneiden und zur Kontrolle jedes Wortes.
- `messen.py`: Buchstaben- und Lauterkenner gegen `probetext.py`, Tonhöhe, Melodie, Tempo, Pausen.
- `umlaut.py`, `gleich.py`: klingt das „ü“ wie ein „ü“, und ist es noch dieselbe Stimme?
- `atem.py`, `klang.py`: wird geatmet, und wie nah ist der Klang an einer echten Aufnahme?
- `sanft.py`: bewusst leichte Bearbeitung. Kein Aufhellen, kein Entzischen, kaum Pegelausgleich, Pausen bis 0,45 s bleiben, −15 LUFS.
  `RAUM=52` gibt ein ganz leises Raumrauschen dazu (nur für Higgs nötig, dort sind die Pausen sonst völlig still).
- Video mit Buchstaben und Untertiteln: `../../erzaehler/werkzeug/ausrichten.py` (Wortzeiten) und `hoervideo.py` mit `ORDNER=…` und
  `TITEL="ALTE AKTEN · NEUE STIMMEN"`.
