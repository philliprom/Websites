"""ALTE AKTEN · Fall 06: Das Mädchen, das vom Himmel fiel (Heiligabend 1971, Peru).

Eigener Text, eigene Bilder. Von den Vorbildern übernommen sind nur Format und Stil: rote Tönung, große schmale Schrift,
Stempel, schwarze Balken, Schock in der ersten Sekunde.

Fakten (geprüft am 24.12.2026 über mehrere unabhängige Quellen, Liste im README):
- 24.12.1971: Lockheed L-188 Electra, Flug 508 von Lima nach Pucallpa (weiter nach Iquitos). 92 Menschen an Bord (86 Fluggäste,
  6 Besatzung), 91 tot. Einzige Überlebende: eine 17-Jährige, Tochter deutscher Zoologen, am Tag nach ihrer Abschlussfeier in Lima.
  Ihre Mutter saß neben ihr und starb.
- Der Vater hatte eindringlich abgeraten, mit dieser Fluglinie zu fliegen.
- Gewitter, Blitzeinschlag, die Maschine brach in etwa 3.000 Metern Höhe auseinander. Der amtliche Bericht nennt den Flug mitten in das
  gefährliche Wetter und die Überlastung der Maschine im Sturm; deshalb sagt der Text nicht „der Blitz riss das Flugzeug auseinander“.
- Letzte Worte der Mutter: „Jetzt ist alles aus“ (dpa bei web.de; andere Quellen geben sie ähnlich wieder).
- Sturz angeschnallt in der Sitzreihe, kopfüber, plötzlich nur noch Wind, der Dschungel drehte sich auf sie zu; dichtes Laub dämpfte den Aufprall.
- Am nächsten Morgen gegen 9 Uhr wach: Schlüsselbein gebrochen, tiefe Schnittwunden, Brille und ein Schuh weg, ärmelloses Minikleid, eine Tüte Bonbons.
- Suchflugzeuge sahen durch das dichte Blätterdach nichts.
- Rat des Vaters: fließendes Wasser suchen und ihm folgen, das führt zu Menschen.
- Nach rund zehn Tagen ein Boot und eine Hütte mit Benzin; damit behandelte sie die entzündete Wunde wie der Vater einst beim Hund der Familie.
- Am nächsten Tag kamen Waldarbeiter; sie hielten sie zuerst für eine Wassergöttin aus einer Legende (eigene Schilderung bei der BBC). Elf Tage insgesamt.
- Später Doktor der Biologie, Fledermausforscherin, seit 2000 Leiterin der Forschungsstation ihrer Eltern in genau diesem Regenwald.

Bewusst weggelassen: Namen (die Überlebende lebt), Maden in der Wunde, Tote am Boden, der berühmte Regisseur, der auch mitfliegen wollte (steht im
Kommentar), sowie unbelegte Einzelheiten (Geschenke in der Kabine, Piranhas, Kaimane, weitere Überlebende).
say = Sprechtext (Zahlen ausgeschrieben).
"""

ERZAEHLER = "KugelAudio-0-Open (MIT-Lizenz), eigene künstliche Stimme B aus den Hörproben; vier Abschnitte, in den Klangrahmen verbunden und in einem Zug umgewandelt."

LINES = [
    ("l01", "Dreitausend Meter fällt dieses Mädchen vom Himmel, ohne Fallschirm, und sie überlebt."),
    ("l02", "Heiligabend neunzehnhunderteinundsiebzig, Peru. Zweiundneunzig Menschen sitzen in diesem Flugzeug, und außer ihr überlebt das keiner."),
    ("l03", "Sie ist siebzehn, die Tochter deutscher Forscher. Gestern hat sie noch ihren Abschluss gefeiert, und jetzt sitzt sie am Fenster, neben ihrer Mutter."),
    ("l04", "Dabei hatte ihr Vater noch gewarnt: Nehmt jede andere Fluglinie, nur nicht diese!"),
    ("l05", "Dann fliegt die Maschine mitten in ein Gewitter. Ein Blitz schlägt ein. Ihre Mutter sagt noch: Jetzt ist alles aus. Und dann bricht das Flugzeug in der Luft auseinander."),
    ("l06", "Auf einmal ist alles still. Sie hängt kopfüber in ihrer Sitzreihe, immer noch angeschnallt, aber da ist kein Flugzeug mehr, nur noch Wind, und unter ihr dreht sich der Dschungel."),
    ("l07", "Als sie aufwacht, ist es der nächste Morgen. Das Schlüsselbein gebrochen, tiefe Schnittwunden, die Brille weg, ein Schuh weg, und rundherum nichts als Urwald."),
    ("l08", "Über ihr kreisen Suchflugzeuge, aber durch die Baumkronen kann sie keiner sehen."),
    ("l09", "Und dann fällt ihr ein, was ihr Vater ihr mal beigebracht hat: Wenn du dich verirrst, such dir einen Bach und folge ihm. Wasser führt dich irgendwann zu Menschen."),
    ("l10", "Also läuft sie los, tagelang, mit einem Schuh, einem dünnen Kleid und einer Tüte Bonbons."),
    ("l11", "Nach zehn Tagen liegt da plötzlich ein Boot am Ufer, und daneben steht eine Hütte. Dort findet sie Benzin, und damit behandelt sie ihre entzündete Wunde, so wie ihr Vater es mal beim Hund gemacht hat."),
    ("l12", "Am nächsten Tag kommen Waldarbeiter, und die halten sie im ersten Moment für eine Wassergöttin."),
    ("l13", "Nach elf Tagen allein im Dschungel ist sie gerettet."),
    ("l14", "Und weißt du, was das Verrückteste ist? Sie wird Biologin und geht zurück, genau in diesen Dschungel."),
    ("l15", "Jetzt mal ehrlich: Hättest du das geschafft? Folge für die nächste Akte."),
]
SAY = dict(LINES)
IDS = [i for i, _ in LINES]
ABSCHNITTE = {"G": ("l01", "l15")}                                     # am Ende eine durchgehende Spur
VORSATZ, NACHSATZ = "Okay, pass auf.", "Kein Witz."                    # werden mitgesprochen und wieder abgeschnitten (sauberer Anfang und Schluss)


def abschnitt(k):
    """Zeilen des Abschnitts k in Reihenfolge."""
    a, b = ABSCHNITTE[k]
    return IDS[IDS.index(a):IDS.index(b) + 1]


if __name__ == "__main__":
    import re
    n = sum(len(t.split()) for _, t in LINES)
    s = sum(len(re.findall(r"[aeiouyäöü]+", t.lower())) for _, t in LINES)
    print(n, "Wörter", s, "Silben (grob)", round(s / 6.0 + 1), "s geschätzt")
