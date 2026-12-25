"""ALTE AKTEN · Fall 07: Fünf Kinder verschwinden in der Weihnachtsnacht (Fayetteville, West Virginia, 24./25. Dezember 1945).

Eigener Text, eigene Bilder. Von den Vorbildern übernommen sind nur Format und Stil: rote Tönung, große schmale Schrift,
Stempel, schwarze Balken, Schock in der ersten Sekunde.

Fakten (geprüft am 25.12.2026 über mehrere Quellen, Liste im README):
- Familie Sodder, zehn Kinder, neun davon in dieser Nacht zu Hause. Fünf dürfen länger aufbleiben, die älteste Schwester hat Spielzeug mitgebracht.
- Gegen halb eins ruft eine fremde Frau an und fragt nach einem unbekannten Namen, im Hintergrund Lachen und klirrende Gläser. Ermittler fanden sie
  später: Sie hatte sich verwählt. Das steht im Bild.
- Gegen eins knallt etwas aufs Dach und rollt. Eine halbe Stunde später riecht die Mutter Rauch.
- Eltern und vier Kinder kommen raus. Die Leiter fehlt (sie lag später rund 23 m weiter an einem Abhang). Beide Kohlelaster springen nicht an, am Tag
  davor liefen sie noch. Die Feuerwehr, 2,5 Meilen (4 km) entfernt, kommt gegen acht Uhr morgens.
- Der Feuerwehrchef sagt der Familie, er habe keine Überreste gefunden. Spätere Berichte über Funde widersprechen sich; vier Wirbel, die 1949
  ausgegraben wurden, waren unverbrannt und gehörten wohl zu jemand Älterem.
- Ein Telefontechniker: Die Leitung war durchgeschnitten, nicht verbrannt. Ein Dieb gab später zu, sie gekappt zu haben (er habe sie für ein Stromkabel
  gehalten), mit dem Feuer habe er nichts zu tun. Auch das steht im Bild.
- Oktober 1945: Ein abgewiesener Versicherungsvertreter droht dem Vater, das Haus werde in Rauch aufgehen und die Kinder würden vernichtet, wegen seiner
  Worte über Mussolini.
- Die Jury entscheidet: Unfall, defekte Leitung. Fünf Sterbeurkunden am 30.12.1945.
- Schild an der Straße mit fünf Bildern von den 1950ern bis kurz nach dem Tod der Mutter 1989; Belohnung erst 5.000, dann 10.000 Dollar.
- 1967 oder 1968 (je nach Quelle): Brief ohne Absender, abgestempelt in Kentucky, mit dem Foto eines Mannes in den Zwanzigern; auf der Rückseite der Name
  des Sohnes. Ein Detektiv fährt hin, die Familie hört nie wieder von ihm.

Bewusst weggelassen: Namen im Video, der Mafia-Verdacht (unbelegt), angebliche Sichtungen, die Kiste mit dem „Herz“. Offiziell gilt der Brand als Unfall,
das steht im Bild. Der Text legt sich nicht fest und fragt am Ende die Zuschauer.
say = Sprechtext (Zahlen ausgeschrieben).
"""

ERZAEHLER = "KugelAudio-0-Open (MIT-Lizenz), eigene künstliche Stimme B aus den Hörproben; drei Abschnitte, in einem Zug in Ton umgewandelt."

LINES = [
    ("l01", "Fünf Kinder verschwinden in der Weihnachtsnacht, und über zwanzig Jahre später liegt plötzlich dieses Foto im Briefkasten."),
    ("l02", "Weihnachten neunzehnhundertfünfundvierzig, eine Kleinstadt in den USA. Die Eltern gehen schlafen, und fünf ihrer Kinder dürfen noch aufbleiben, weil sie neues Spielzeug haben."),
    ("l03", "Um halb eins klingelt das Telefon. Eine fremde Frau fragt nach einem Namen, den hier keiner kennt, und im Hintergrund hört man Leute lachen."),
    ("l04", "Die Mutter legt auf und geht wieder ins Bett. Dann knallt irgendwas aufs Dach und rollt runter."),
    ("l05", "Eine halbe Stunde später steht das ganze Haus in Flammen."),
    ("l06", "Die Eltern und vier Kinder schaffen es raus, aber die anderen fünf fehlen."),
    ("l07", "Der Vater will oben durchs Fenster rein, aber die Leiter ist weg, und die steht sonst immer am Haus."),
    ("l08", "Dann will er mit seinem Laster ans Haus ranfahren. Er hat zwei davon, und beide springen nicht an, obwohl sie gestern noch liefen."),
    ("l09", "Die Feuerwehr ist nur vier Kilometer weit weg, und trotzdem kommt sie erst nach sieben Stunden."),
    ("l10", "Da ist vom Haus nur noch Asche übrig. Und jetzt kommt das, was bis heute keiner versteht: Von den fünf Kindern findet der Feuerwehrchef nichts, nicht mal Knochen."),
    ("l11", "Später sagt ein Techniker: Die Telefonleitung ist gar nicht verbrannt, die hat jemand durchgeschnitten."),
    ("l12", "Und im Herbst davor hat ein Mann dem Vater gedroht: Dein Haus geht in Rauch auf, und deine Kinder werden vernichtet."),
    ("l13", "Irgendwann glauben die Eltern nicht mehr, dass ihre Kinder tot sind. Sie stellen ein riesiges Schild an die Straße, fünf Fotos, zehntausend Dollar Belohnung, und das steht da fast vierzig Jahre."),
    ("l14", "Und dann kommt dieser Brief, ohne Absender. Drin ist das Foto von einem jungen Mann, und hinten drauf steht der Name von ihrem Sohn."),
    ("l15", "Sie schicken einen Detektiv los, und von dem hören sie nie wieder was."),
    ("l16", "Was glaubst du: Sind sie im Feuer gestorben, oder hat sie jemand mitgenommen? Folge für die nächste Akte."),
]
SAY = dict(LINES)
IDS = [i for i, _ in LINES]
ABSCHNITTE = {"G": ("l01", "l16")}                                     # am Ende eine durchgehende Spur
TEILE = (("l01", "l06"), ("l07", "l11"), ("l12", "l16"))               # so wurde gesprochen, jeder Teil frisch angesetzt
VORSATZ, NACHSATZ = "Okay, pass auf.", "Kein Witz."                    # werden mitgesprochen und wieder abgeschnitten (sauberer Anfang und Schluss)


def abschnitt(k):
    """Zeilen des Abschnitts k in Reihenfolge."""
    a, b = ABSCHNITTE[k]
    return IDS[IDS.index(a):IDS.index(b) + 1]


if __name__ == "__main__":
    import re
    n = sum(len(t.split()) for _, t in LINES)
    s = sum(len(re.findall(r"[aeiouyäöü]+", t.lower())) for _, t in LINES)
    print(n, "Wörter", s, "Silben (grob)", round(s / 6.5 + 4.5), "s geschätzt")
