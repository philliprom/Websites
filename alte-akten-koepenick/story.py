"""ALTE AKTEN · Fall 01: Köpenick (Testvideo im Stil roter True-Crime-Akten).

Eigener Fall, eigene Texte und Bilder. Vom Vorbild übernommen sind nur Format und Stil: 16:9-Bild mittig im Hochformat,
rote Tönung, große schmale Schrift, Stempel, Sprecher über einem Beat (145 BPM).

Fakten (geprüft am 21.12.2026, Quellen im README):
- 16.10.1906: Wilhelm Voigt (57, Schuhmacher, vielfach vorbestraft, zuletzt 15 Jahre Zuchthaus nach dem Einbruch in die
  Gerichtskasse Wongrowitz) besetzt in einer beim Trödler zusammengekauften Hauptmannsuniform mit einem Trupp Soldaten das
  Rathaus Köpenick, lässt Bürgermeister Langerhans verhaften und die Stadtkasse aushändigen.
- Betrag: Quellen nennen 3.557,45 Mark (Bezirk, taz) bzw. 4.002,37 Mark (Wikipedia) → „über 3.500 Mark“.
- Quittung mit falschem Namen („v. Malzahn“, Wikisource). Köpenick hatte kein Passamt (taz).
- Zehn Tage später gefasst; 1.12.1906 Landgericht Berlin II: vier Jahre Gefängnis (LTO, Berliner Zeitung).
- 16.08.1908 vorzeitig aus Tegel entlassen, vom Kaiser begnadigt. Seit 1996 Bronzefigur vor dem Rathaus Köpenick.

say = Sprechtext (aussprachefreundlich, Zahlen ausgeschrieben), text = Referenz für die Prüfung.
"""

ERZAEHLER = ("A German male documentary narrator in his forties. Native German speaker with clear standard German "
             "pronunciation, no accent. Deep, calm, slightly gravelly voice, low pitch, close to the microphone. "
             "Serious true-crime storytelling with a measured pace and short dramatic pauses.")

LINES = [
    ("l01", "Ein Schuster. Vorbestraft. Ohne Geld, ohne Papiere."),
    ("l02", "Und trotzdem nimmt er an einem einzigen Tag ein ganzes Rathaus ein."),
    ("l03", "Mit einer Uniform vom Trödler."),
    ("l04", "Das ist der Fall Köpenick."),
    ("l05", "Berlin, neunzehnhundertsechs. Wilhelm Voigt ist siebenundfünfzig Jahre alt."),
    ("l06", "Für einen Einbruch saß er fünfzehn Jahre im Zuchthaus."),
    ("l07", "Jetzt ist er frei. Und will neu anfangen."),
    ("l08", "Aber ohne Papiere gibt es keine Arbeit. Und ohne Arbeit keine Papiere."),
    ("l09", "Also kauft er sich bei Trödlern eine Hauptmannsuniform zusammen. Stück für Stück."),
    ("l10", "Am sechzehnten Oktober stellt er sich einem Trupp Soldaten in den Weg."),
    ("l11", "Er gibt Befehle. Und die Soldaten folgen ihm."),
    ("l12", "Keiner fragt nach. Er trägt ja Uniform."),
    ("l13", "Sie fahren nach Köpenick. Er besetzt das Rathaus."),
    ("l14", "Den Bürgermeister lässt er verhaften."),
    ("l15", "Dann beschlagnahmt er die Stadtkasse. Über dreieinhalbtausend Mark."),
    ("l16", "Er schreibt sogar eine Quittung. Mit falschem Namen."),
    ("l17", "Später sagt er: Eigentlich wollte er nur einen Pass."),
    ("l18", "Nur: Köpenick hatte gar kein Passamt."),
    ("l19", "Zehn Tage später wird er gefasst."),
    ("l20", "Das Urteil: vier Jahre Gefängnis."),
    ("l21", "Doch die Welt lacht. Über ein Land, das jeder Uniform gehorcht."),
    ("l22", "Nach nicht einmal zwei Jahren wird er begnadigt. Vom Kaiser."),
    ("l23", "Heute steht er in Bronze vor dem Rathaus Köpenick."),
    ("l24", "Und sein Trick hat einen eigenen Namen: die Köpenickiade."),
    ("l25", "Mehr alte Akten? Dann folge dem Kanal."),
]

SAY = dict(LINES)
IDS = [k for k, _ in LINES]
