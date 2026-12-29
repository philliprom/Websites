"""WER FÄHRT?: eigener Zug-Thriller, läuft live, eine Uhr tickt mit. Erzählt vom Schaffner (Stimme B); der Mann mit dem Kaffee und der echte Lokführer sprechen selbst.
Regel aus der Rückmeldung vom 29.12.: Gefahr im ersten Satz, ein Gegner handelt, alle fünf bis acht Sekunden passiert etwas Sichtbares, der letzte Satz beantwortet die Frage vom Anfang.
Wendung: Der Mann in der viel zu großen Lokführerjacke ist nicht der Lokführer. Der Zug war nie führerlos; er brauchte nur jemanden mit Schlüssel.
Eine Zeile = ein Gedanke. ZEILE ist, was der Zuschauer liest, SAY, was gesprochen wird."""
ZEILE = {
    "l01": "Unser Zug rast mit zweihundert durch die Nacht,",
    "l02": "und der Lokführer steht neben mir und holt sich einen Kaffee.",
    "l03": "„Und wer fährt dann?“, frage ich.",
    "l04": "Da fällt ihm der Becher aus der Hand.",
    "l05": "Nein, nein, nein! Die Tür ist hinter mir zugefallen! Da vorne sitzt keiner!",
    "l06": "Ich will sofort vorne anrufen, da brüllt er mich an:",
    "l07": "Wen willst du denn anrufen? Mich?",
    "l08": "In einer Minute kommt die Kurve! Lauf!",
    "l09": "Also rennen wir los, acht Wagen bis ganz nach vorne.",
    "l10": "Koffer fliegen zur Seite, Leute schreien,",
    "l11": "zwischen den Wagen reißt es uns fast von den Füßen,",
    "l12": "und mitten im Gang steht auch noch der Getränkewagen. Er springt einfach drüber.",
    "l13": "Ich rufe: „Aber der bremst doch von allein, wenn keiner fährt!“",
    "l14": "Und? Bremst er?",
    "l15": "Dann kommt der Tunnel, und auf einmal ist das Licht weg.",
    "l16": "Eine Frau greift nach der Notbremse, aber er reißt ihr die Hand weg.",
    "l17": "Nicht im Tunnel!",
    "l18": "Noch dreißig Sekunden.",
    "l19": "Die letzte Tür klemmt, ich trete sie auf,",
    "l20": "und genau in dem Moment donnert neben uns ein Gegenzug vorbei.",
    "l21": "Dann stehen wir endlich vorne.",
    "l22": "Dein Schlüssel! Los, mach auf!",
    "l23": "Ich zittere so sehr, dass mir der Schlüssel runterfällt.",
    "l24": "Er hebt ihn auf, und seine Hand zittert kein bisschen.",
    "l25": "Noch fünfzehn Sekunden.",
    "l26": "Dann geht die Tür auf, und da sitzt ein Mann im Hemd und fährt, ganz ruhig.",
    "l27": "Er dreht sich um und fragt:",
    "l28": "Hat einer von euch meine Jacke gesehen?",
    "l29": "Dem mit dem Kaffee ist die drei Nummern zu groß.",
    "l30": "Und hinter uns klickt das Schloss.",
    "l31": "Danke. Ab hier fahre ich.",
}
SAY = {k: v.replace("„", "").replace("“", "") for k, v in ZEILE.items()}
WER = {**{z: "er" for z in ("l05", "l07", "l08", "l14", "l17", "l22", "l31")}, "l28": "huber"}      # alle anderen Zeilen: der Erzähler
FREMD = tuple(sorted(WER))
IDS = sorted(ZEILE)
ABSCHNITTE = {"G": ("l01", "l31")}
UHR = dict(ab=("l08", 0), dreissig="l18", fuenfzehn="l25")                     # die Leuchtanzeige muss zu diesen Sätzen passen; 0:00 steht erst in den letzten Bildern
PAUSE, ENG, NACHLAUF = .34, {}, .55                                    # höchste Stille am Stück (s), engere Stellen {(Zeile, Wort): s}, Bild nach dem letzten Wort
SATZ, LUFT = .10, {("l13", 2): 0., ("l26", 5): .20, ("l31", 1): .30}    # Mindestluft am Satzende (s) und vor einzelnen Wörtern {(Zeile, Wort): s}
