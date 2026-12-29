"""DER MANN AUF DEM DACHBODEN: eigene Horrorgeschichte, von Anfang bis Ende erzählt vom Hausbesitzer (Stimme B), auch die Worte des Fremden.
Fassung 2 (29.12.): eine durchgehende Erzählung statt lauter Mini-Sätze, die Kellertür kommt früh ins Spiel, das Ende führt zurück zum Anfang.
Eine Zeile = ein Gedanke (für Bilder und Untertitel), gesprochen wird über die Zeilen hinweg. ZEILE ist, was der Zuschauer liest; SAY, was gesprochen wird."""
ZEILE = {
    "l01": "Auf meinem Dachboden wohnt seit drei Wochen ein fremder Mann,",
    "l02": "und er glaubt wirklich, ich hätte das noch nicht gemerkt.",
    "l03": "Nachts schleicht er die Leiter runter und isst in der Küche meine Reste auf.",
    "l04": "Nur um die Kellertür macht er einen großen Bogen, und das ist auch besser so.",
    "l05": "Einmal stand er sogar an meinem Bett und wollte sehen, ob ich schlafe.",
    "l06": "Also habe ich einfach ein bisschen geschnarcht.",
    "l07": "Jeder andere hätte längst die Polizei gerufen. Aber ich, ich habe ihm lieber eine Torte gebacken.",
    "l08": "Seitdem koche ich jeden Abend ein bisschen mehr,",
    "l09": "und mittlerweile stöhnt schon die Leiter, wenn er runterkommt.",
    "l10": "Ich habe sogar in der Zeitung nachgesehen, ob ihn jemand vermisst.",
    "l11": "Aber da steht nichts, und das beruhigt mich sehr.",
    "l12": "Und dann rüttelt er mich mitten in der Nacht plötzlich wach, ist kreidebleich und flüstert:",
    "l13": "Sie müssen hier sofort raus. In Ihrem Keller ist jemand, da kratzt es jede Nacht an der Tür,",
    "l14": "und gerade eben kamen unten Finger durch!",
    "l15": "Der arme Kerl hätte einfach abhauen können, aber er will mich retten.",
    "l16": "Da tut er mir fast ein bisschen leid.",
    "l17": "Ach, Junge, sage ich, das ist doch nur meine Frau.",
    "l18": "Wir sind seit vierzig Jahren verheiratet, und sie ist wirklich eine ganz Liebe.",
    "l19": "Nur beim Essen ist sie furchtbar wählerisch. Der Letzte war ihr zum Beispiel zu dünn.",
    "l20": "Da rennt er zur Haustür, aber die habe ich natürlich abgeschlossen.",
    "l21": "Und dann schaut er ganz langsam an sich runter, auf seinen dicken Bauch,",
    "l22": "und auf einmal versteht er die Sache mit der Torte.",
    "l23": "Also schiebe ich an der Kellertür die drei Riegel auf und rufe runter: Schatz, Essen ist fertig!",
    "l24": "Jetzt ist es auf dem Dachboden wieder schön ruhig.",
    "l25": "Nur gestern Nacht, da hat die Leiter wieder geknarrt.",
    "l26": "Ich glaube, ich backe mal eine Torte.",
}
SAY = dict(ZEILE)
WER, FREMD = {}, ()                                                    # niemand sonst spricht
IDS = sorted(ZEILE)
ABSCHNITTE = {"G": ("l01", "l26")}
TEILE = (("l01", "l09"), ("l10", "l17"), ("l18", "l26"))               # so wird gesprochen; Teil 2 und 3 beginnen mit dem Satz davor als Anlauf
VORSATZ, NACHSATZ = "Setz dich erst mal hin. Ich erzähle dir das jetzt ganz in Ruhe.", "Kein Witz."   # wird weggeschnitten; der ruhige Anlauf bremst die Stimme von 7,3 auf 6,2 bis 6,5 Silben je Sekunde
PAUSE, ENG, NACHLAUF = .36, {}, 1.0                                     # höchste Stille am Stück (s), engere Stellen {(Zeile, Wort): s}, Bild nach dem letzten Wort
SATZ, LUFT = .15, {("l12", 0): .22, ("l17", 0): .22, ("l17", 4): .14, ("l20", 0): .20, ("l23", 0): .20, ("l24", 0): .26, ("l26", 0): .22}  # Mindestluft am Satzende (s) und vor einzelnen Wörtern {(Zeile, Wort): s}; nur wo das Modell zwei Sätze aneinanderklebt.
                       # Maß: die gelungenen Videos mit Stimme B lassen an Satzenden im Mittel 0,14 s (0,09 bis 0,20)
