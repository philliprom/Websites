"""WO WIRST DU GEBOREN? Deutschland: das Laken in den Rauhnächten. Eigene Geschichte im Format der „What if you were born in …“-Welle
(Dezember 2026). Echt ist die Regel (Volksglaube, regional verschieden), die Geschichte des Kindes ist erfunden.
Fassung 2 (29.12.): eine durchgehende Erzählung statt lauter Mini-Sätze. Eine Zeile = ein Gedanke (für Bilder und Untertitel), gesprochen wird
über die Zeilen hinweg. ZEILE ist, was der Zuschauer liest; SAY ist, was gesprochen wird (gleich, wenn nichts anderes dasteht)."""
ZEILE = {
    "l01": "Deine Mutter hängt gerade dein Todesurteil an die Wäscheleine,",
    "l02": "und du reichst ihr auch noch die Klammern.",
    "l03": "Du bist acht Jahre alt, geboren auf einem alten Hof in Deutschland,",
    "l04": "und für dich ist das einfach nur ein Bettlaken.",
    "l05": "Aber als deine Oma das sieht, lässt sie vor Schreck die Teller fallen",
    "l06": "und flüstert: Doch nicht in diesen Nächten!",
    "l07": "Mama lacht nur und sagt: Ist doch bloß Wäsche.",
    "l08": "Mitten in der Nacht hörst du draußen Hunde bellen, aber nicht unten im Hof, sondern oben über dem Dach.",
    "l09": "Und am nächsten Morgen ist das Laken weg. An der Leine hängen nur noch die zwei Klammern,",
    "l10": "und im Schnee ist keine einzige Spur.",
    "l11": "Oma deckt den Tisch für vier, und dann nimmt sie einen Teller wieder weg.",
    "l12": "Die bringen es zurück, sagt sie, als Leichentuch für einen aus diesem Haus.",
    "l13": "Elf Nächte lang passiert überhaupt nichts,",
    "l14": "aber am sechsten Januar hängt das Laken plötzlich wieder da, sauber und frisch gebügelt,",
    "l15": "nur ist es auf einmal viel kleiner.",
    "l16": "Oma hält es an Papa, zu kurz, dann an Mama, auch zu kurz,",
    "l17": "und dann drehen sich alle ganz langsam zu dir um.",
    "l18": "Und jetzt kommt das Schlimmste: Diese Regel gibt es wirklich.",
    "l19": "Zwischen Weihnachten und dem sechsten Januar hängen manche Familien in Deutschland bis heute keine Wäsche auf.",
    "l20": "Denn in diesen Nächten, so erzählt man sich, zieht die Wilde Jagd über die Dächer, ein ganzes Heer aus Toten,",
    "l21": "und wer da ein weißes Laken raushängt, der hängt ein Leichentuch auf.",
    "l22": "Wenn du mir nicht glaubst, such mal nach Rauhnächte und Wäsche.",
    "l23": "Aber schau vorher lieber nach, was bei dir gerade noch auf dem Balkon hängt.",
}
SAY = {**ZEILE, "l22": "Wenn du mir nicht glaubst, such mal nach Raunächte und Wäsche."}
IDS = sorted(ZEILE)
ABSCHNITTE = {"G": ("l01", "l23")}                                     # am Ende eine durchgehende Spur
TEILE = (("l01", "l08"), ("l09", "l17"), ("l18", "l23"))               # so wird gesprochen; Teil 2 und 3 beginnen mit dem Satz davor als Anlauf
VORSATZ, NACHSATZ = "Okay, pass auf.", "Kein Witz."                    # wird weggeschnitten, gibt der Stimme Anlauf und Ausklang
PAUSE, ENG, NACHLAUF = .36, {}, 1.0                                     # höchste Stille am Stück (s), engere Stellen {(Zeile, Wort): s}, Bild nach dem letzten Wort
SATZ, LUFT = .15, {("l08", 0): .20, ("l11", 0): .20, ("l13", 0): .22, ("l17", 0): .15, ("l18", 0): .26, ("l18", 5): .20, ("l22", 0): .22, ("l23", 0): .115}  # Mindestluft am Satzende (s) und vor einzelnen Wörtern {(Zeile, Wort): s}; nur wo das Modell zwei Sätze aneinanderklebt.
                       # Maß: die gelungenen Videos mit Stimme B lassen an Satzenden im Mittel 0,14 s (0,09 bis 0,20)
