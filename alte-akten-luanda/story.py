"""ALTE AKTEN · Fall 04: Das gestohlene Passagierflugzeug von Luanda (Angola, 25. Mai 2003, bis heute verschwunden).

Eigener Text, eigene Bilder. Von den Vorbildern übernommen sind nur Format und Stil: rote Tönung, große schmale Schrift,
Stempel, schwarze Balken, Fadenkreuz, Schock in der ersten Sekunde.

Fakten (Stand 22.12.2026, Quellen im README):
- 25.5.2003, ein Sonntag, kurz vor Sonnenuntergang, Flughafen Quatro de Fevereiro, Luanda.
- Dreistrahliges Passagierflugzeug, Baujahr 1975, Kennung N844AA, 46,7 m lang, leer rund 45 t.
- Stand seit März 2002 rund 14 Monate in Luanda; offene Flughafengebühren über 50.000 US-Dollar
  (andere Quellen nennen bis zu 4 Mio.; gesprochen wird deshalb keine Summe).
- Die meisten Sitze ausgebaut, zehn Tanks in der Kabine (sollte Diesel zu Diamantenminen fliegen).
- Zwei Männer stiegen ein: ein Flugingenieur aus den USA und ein Mechaniker aus dem Kongo. Keiner von beiden war für
  das Muster zugelassen; vorgeschrieben sind drei ausgebildete Leute im Cockpit.
- Rollte und startete ohne Funkkontakt, ohne Freigabe, ohne Licht und ohne Transponder nach Südwesten; der Tower fragte nach.
- Betankt mit etwa 53.000 Litern, Reichweite rund 2.400 km (Pressezahlen).
- FBI, CIA, das US-Außenministerium und mehrere afrikanische Staaten suchten; Sorge vor einem Anschlag.
- Juni/Juli 2003: angebliche Sichtung in Conakry (Guinea), nie bestätigt, wohl Verwechslung mit einer anderen Maschine
  (web.de). Luanda–Conakry sind 3.610 km Luftlinie (eigene Rechnung), weit außerhalb der genannten Reichweite.
- 2005 Ende der Ermittlungen, ungelöst. Keine Trümmer gefunden. Januar 2018: aus dem US-Register gestrichen.
- „eins der größten Flugzeuge, die je spurlos verschwunden sind“: web.de.
- Theorien: Absturz im Meer; Landung und Zerlegung für Ersatzteile; Familie des Ingenieurs glaubt an eine Entführung.

Keine Namen, keine Marken. say = Sprechtext (Zahlen ausgeschrieben).
"""

ERZAEHLER = "ZONOS3-Mini, Stimme „Wolfgang“ (Apache-2.0), dieselbe Einstellung wie Fall 03."

LINES = [
    ("l01", "Ein ganzes Passagierflugzeug. Geklaut!"),
    ("l02", "Kein Funkspruch. Kein Licht. Und bis heute keine Spur."),
    ("l03", "Das ist die Akte Luanda."),
    ("l04", "Angola, Mai zweitausenddrei. Am Flughafen steht eine alte Maschine, siebenundvierzig Meter lang."),
    ("l05", "Seit vierzehn Monaten steht sie nur herum, die Gebühren zahlt niemand."),
    ("l06", "Die Sitze sind raus. In der Kabine stehen stattdessen zehn große Tanks."),
    ("l07", "Sonntag, kurz vor Sonnenuntergang: Zwei Männer steigen ein."),
    ("l08", "Ein Flugingenieur und ein Mechaniker. Keiner von beiden darf dieses Flugzeug fliegen."),
    ("l09", "Dafür braucht man eigentlich drei Profis im Cockpit."),
    ("l10", "Trotzdem laufen plötzlich die Triebwerke an."),
    ("l11", "Die Maschine rollt los. Ohne Freigabe. Ohne Licht. Ohne ein Wort."),
    ("l12", "Der Tower ruft sie. Keine Antwort."),
    ("l13", "Dann biegt sie auf die Startbahn, gibt Vollgas. Und hebt ab!"),
    ("l14", "Sie fliegt hinaus auf den Atlantik. Und verschwindet."),
    ("l15", "Der Sprit an Bord reicht für zweitausendvierhundert Kilometer."),
    ("l16", "Zwanzig Monate nach dem elften September ist die Angst groß: Wird das Flugzeug zur Waffe?"),
    ("l17", "Das FBI sucht. Die CIA sucht. Mehrere Länder in Afrika suchen mit."),
    ("l18", "Im Sommer meldet jemand: Sie steht in Guinea! Doch das war wohl eine Verwechslung."),
    ("l19", "Kein Wrack. Keine Trümmer. Kein Lebenszeichen."),
    ("l20", "Zwei Jahre später schließt das FBI den Fall. Ungelöst."),
    ("l21", "Theorie eins: Sie liegt auf dem Grund des Atlantiks."),
    ("l22", "Theorie zwei: Sie ist heimlich gelandet und wurde in Einzelteile zerlegt."),
    ("l23", "Und die zwei Männer? Diebe oder Opfer? Eine Familie glaubt an eine Entführung."),
    ("l24", "Es ist eins der größten Flugzeuge, die je spurlos verschwunden sind."),
    ("l25", "Was glaubst du: abgestürzt oder versteckt?"),
    ("l26", "Folge für die nächste Akte."),
]
SAY = dict(LINES)
IDS = [i for i, _ in LINES]
ABSCHNITTE = {"A": ("l01", "l08"), "B": ("l09", "l14"), "C": ("l15", "l20"), "D": ("l21", "l26")}


def abschnitt(k):
    """Zeilen des Abschnitts k in Reihenfolge."""
    a, b = ABSCHNITTE[k]
    return IDS[IDS.index(a):IDS.index(b) + 1]


if __name__ == "__main__":
    n = sum(len(t.split()) for _, t in LINES)
    print(n, "Wörter")
    for k in ABSCHNITTE:
        print(k, sum(len(SAY[i]) for i in abschnitt(k)), "Zeichen")
