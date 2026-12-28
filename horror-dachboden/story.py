"""DER MANN AUF DEM DACHBODEN: eigene Horrorgeschichte, erzählt vom Hausbesitzer (Stimme B); fünf kurze Sätze spricht der Fremde.
Eine Zeile = ein Gedanke. ZEILE ist, was der Zuschauer liest; SAY ist, was gesprochen wird; WER = wer spricht (sonst der Erzähler)."""
ZEILE = {
    "l01": "Auf meinem Dachboden wohnt seit drei Wochen ein fremder Mann.",
    "l02": "Er glaubt, ich weiß es nicht.",
    "l03": "Durch die Ritze schaut er mir beim Essen zu.",
    "l04": "Nachts schleicht er in meine Küche und klaut Brot. Ich höre jede Stufe.",
    "l05": "Andere würden die Polizei rufen. Ich koche.",
    "l06": "Jeden Abend stelle ich ihm was hin. Suppe. Klöße. Torte.",
    "l07": "Und jeden Morgen ist der Teller leer.",
    "l08": "Am Anfang war er dünn wie ein Besen. Jetzt knarrt die Leiter, wenn er kommt.",
    "l09": "Sein Gürtel hat schon zwei neue Löcher.",
    "l10": "In der Zeitung steht nichts. Niemand sucht ihn. Das beruhigt mich.",
    "l11": "Aber heute Nacht steht er plötzlich an meinem Bett.",
    "l12": "Wachen Sie auf! Sie müssen hier raus!",
    "l13": "In Ihrem Keller ist jemand! Es kratzt an der Tür. Jede Nacht.",
    "l14": "Und heute kamen Finger unter der Tür durch!",
    "l15": "Er zittert. Er hätte längst abhauen können. Aber er wollte mich retten.",
    "l16": "Ach, Junge, sage ich. Das ist doch nur meine Frau.",
    "l17": "Vierzig Jahre sind wir verheiratet. Nur beim Essen ist sie schwierig.",
    "l18": "Seit drei Wochen hat sie nichts gegessen. Der Letzte war ihr zu dünn.",
    "l19": "Er schaut zur Haustür. Abgeschlossen.",
    "l20": "Er schaut auf seinen Bauch.",
    "l21": "Und dann versteht er die Torte. Kluger Junge.",
    "l22": "Ich schiebe die drei Riegel auf.",
    "l23": "Schatz? Essen ist fertig!",
    "l24": "Der Dachboden ist übrigens wieder frei.",
    "l25": "Isst du gern Torte?",
}
SAY = dict(ZEILE)
WER = {"l12": "fremder", "l13": "fremder", "l14": "fremder"}
FREMD = tuple(WER)
IDS = sorted(ZEILE)
ABSCHNITTE = {"G": ("l01", "l25")}
TEILE = (("l01", "l11"), ("l15", "l25"))                               # Erzähler; der Fremde wird für sich gesprochen
VORSATZ, NACHSATZ = "Okay, pass auf.", "Kein Witz."                    # wird weggeschnitten, gibt der Stimme Anlauf und Ausklang
