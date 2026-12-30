"""DAS NEUE JAHR STEHT VOR DER TÜR: Comedy zum 31.12., wörtlich genommen. Du (Jonas) lässt 2027 nicht rein, und 2026 liegt noch auf der Couch.
Machart der Vorbilder, die gerade laufen: absurdes Bild in Sekunde 0, alle ein bis zwei Sekunden ein neues Bild, viel Dialog, derbe Sprache, und jedes Detail
vom Anfang zahlt sich am Ende aus (Auto → Lottogewinn, Uwes Böller → Ruß, „Der Alte bleibt“ → 2026 haut ab).
Eine Zeile = ein Gedanke. ZEILE ist, was der Zuschauer liest, SAY, was gesprochen wird."""
ZEILE = {
    "l01": "Das neue Jahr steht vor deiner Tür und kommt nicht an die Klingel.",
    "l02": "Also tritt es dagegen.",
    "l03": "Moin. Ich bin der Neue. Wo ist mein Zimmer?",
    "l04": "Auf deiner Couch liegt aber noch der Alte.",
    "l05": "Noch fünf Minuten.",
    "l06": "Der Neue fährt schon mal die Kisten rein.",
    "l07": "Was ist da drin?",
    "l08": "Zweiundfünfzig Mal Montag.",
    "l09": "Und da?",
    "l10": "Deine Nebenkostenabrechnung.",
    "l11": "Die kracht direkt durch bis in den Keller.",
    "l12": "Und die dritte Kiste klopft von innen.",
    "l13": "Wir müssen reden!",
    "l14": "Deine Ex. Die kommt im März wieder.",
    "l15": "Du schiebst das ganze Scheißjahr wieder raus und schließt ab.",
    "l16": "Der Alte bleibt!",
    "l17": "Das hat noch nie einer gesagt.",
    "l18": "Draußen zählen schon alle runter.",
    "l19": "Drei! Zwei! Eins!",
    "l20": "Eins? Eins!",
    "l21": "Die Raketen bleiben am Himmel hängen. Ohne neues Jahr geht's halt nicht weiter.",
    "l22": "Erst findest du das richtig geil. Nie wieder Montag!",
    "l23": "Nur deine Pizza braucht noch zwei Minuten. Für immer.",
    "l24": "Gefühlt drei Stunden später steht halb Deutschland vor deiner Tür.",
    "l25": "Ich werd morgen achtzehn, du Arsch!",
    "l26": "Und ich hab morgen Termin!",
    "l27": "Nur dein Nachbar Uwe will, dass du zulässt.",
    "l28": "Lass zu! Lass bloß zu!",
    "l29": "Uwe hat den Böller noch in der Hand.",
    "l30": "Du machst trotzdem auf. Aber der Neue ist weg. An der Tür klebt nur noch ein Zettel.",
    "l31": "Schade. Im Auto war noch dein Lottogewinn.",
    "l32": "Da hustet hinten einer.",
    "l33": "Halb Deutschland springt zur Seite. Genau eins fünfzig.",
    "l34": "Und da steht zwanzig zwanzig. Mit Klopapier.",
    "l35": "Moin. Ich spring ein.",
    "l36": "Sogar der Alte haut freiwillig ab.",
    "l37": "Und, wie lange bleibst du?",
    "l38": "Ach. Nur zwei Wochen.",
}
SAY = {**ZEILE, "l21": "Die Raketen bleiben am Himmel hängen. Ohne neues Jahr gehts halt nicht weiter."}     # ohne Apostroph: die Lautprüfung zählt sonst zwei Wörter
# was im Untertitel anders steht als gesprochen: {(Zeile, Wort): Text}; „“ = steht schon beim Wort davor
KURZ = {("l08", 0): "52", ("l33", 6): "1,50 m.", ("l33", 7): "", ("l34", 3): "2020.", ("l34", 4): "", ("l25", 3): "18,", ("l37", 0): "Und …"}
# wer spricht (alle anderen Zeilen: der Erzähler, Stimme B; er spricht auch deine Sätze, siehe DU)
WER = {**{z: "neu" for z in ("l03", "l08", "l10", "l14", "l31")}, **{z: "alt" for z in ("l05", "l17")}, "l13": "ex", "l19": "menge", "l20": "menge", "l25": "teen", "l26": "frau", "l28": "uwe", "l35": "zz", "l38": "zz"}
DU = ("l07", "l09", "l16", "l37")
FREMD = tuple(sorted(WER))
IDS = sorted(ZEILE)
ABSCHNITTE = {"1": ("l01", "l22"), "2": ("l23", "l38")}
PAUSE, ENG, NACHLAUF = .28, {("l03", 5): .13}, .70                                    # höchste Stille am Stück (s), engere Stellen {(Zeile, Wort): s}, Bild nach dem letzten Wort
SATZ, LUFT = .09, {}                                                   # Mindestluft am Satzende (s) und vor einzelnen Wörtern {(Zeile, Wort): s}
CHOR = ("l19", "l20")                                                 # gemeinsamer Ruf auf einem Takt: zeit.py schiebt hier keine Luft ein
