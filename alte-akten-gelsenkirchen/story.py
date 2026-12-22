"""ALTE AKTEN · Fall 03: Der Tresor-Coup von Gelsenkirchen (Weihnachten 2025, bis heute ungelöst).

Eigener Text, eigene Bilder. Von den Vorbildern übernommen sind nur Format und Stil: rote Tönung, große schmale Schrift,
Stempel, schwarze Balken, Fadenkreuz, Schock-Zahl in der ersten Sekunde, Sprecher über durchgehendem Techno-Beat.

Fakten (Stand 22.12.2026, Quellen im README):
- Schaden laut Polizei möglicherweise über 150 Mio. €, nach Angaben von über 3.000 Geschädigten (dpa, 7.12.2026).
- Keine Festnahme öffentlich bekannt.
- Zugang über die Tiefgarage; Tür manipuliert, Bewegungsmelder abgeklebt (Innenminister im Landtag, APr 18/1110).
- Loch etwa 40 cm breit, vom Archivraum in den Tresorraum.
- Samstag, 27.12.2025, kurz nach 6 Uhr: Feueralarm; Feuerwehr und Polizei kontrollieren den Vorraum und finden nichts.
  Die Täter waren da wohl schon nebenan (Aussage des Ministers, deshalb „wohl“).
- Erstes Fach laut Protokoll 10:45 Uhr, letztes 14:44 Uhr. 3.256 Fächer, mehr als 95 % aufgebrochen.
  Rechnung: 239 min × 60 / 3.256 = 4,4 s; mit 3.100 Fächern 4,6 s, also „alle viereinhalb Sekunden eins“.
- Rund 500.000 Gegenstände bleiben liegen.
- Nacht auf Sonntag: Zeugen sehen Männer mit großen Taschen im Treppenhaus des Parkhauses.
- Montag, 29.12., früh: schwarzer Kombi verlässt die Garage, Insassen maskiert, Kennzeichen falsch (je nach Quelle
  gestohlen oder Dublette). 3:58 Uhr zweiter Alarm, das Loch wird entdeckt.
- 30.12.: rund 200 Menschen vor der Bank. Versichert bzw. gezahlt: 10.300 € je Fach.
- Gutachten: keine eigene Einbruchmeldetechnik im Tresorraum. Die Bank hält ihre Sicherung für ausreichend.
- Rund 650 Hinweise, rund 300 Spuren. 9.12.2026: neue Fotos, am Fluchtwagen rote Sicherheitsgurte.

Keine Namen, keine Marken, „eine Bank in Gelsenkirchen“. say = Sprechtext (Zahlen ausgeschrieben).
"""

ERZAEHLER = "ZONOS3-Mini, Stimme „Wolfgang“ (Apache-2.0), vier Abschnitte am Stück gesprochen."

LINES = [
    ("l01", "Hundertfünfzig Millionen Euro. Weg!"),
    ("l02", "Kein Schuss. Keine Geiseln. Und bis heute keine Festnahme."),
    ("l03", "Das ist die Akte Gelsenkirchen."),
    ("l04", "Weihnachten vor einem Jahr. Die Stadt feiert, die Bank ist zu."),
    ("l05", "Durch die Tiefgarage kommen die Täter ins Gebäude."),
    ("l06", "Sie manipulieren eine Tür und kleben einen Bewegungsmelder ab."),
    ("l07", "Dann bohren sie ein Loch in die Betonwand, nur vierzig Zentimeter breit."),
    ("l08", "Dahinter liegt der Tresorraum."),
    ("l09", "Samstag, kurz nach sechs: Feueralarm!"),
    ("l10", "Feuerwehr und Polizei schauen nach. Kein Rauch, kein Feuer, also Fehlalarm."),
    ("l11", "Was keiner ahnt: Die Täter sind wohl direkt nebenan."),
    ("l12", "Um Viertel vor elf geht das erste Schließfach auf. Um Viertel vor drei das letzte."),
    ("l13", "Über dreitausend Fächer in vier Stunden. Das ist alle viereinhalb Sekunden eins!"),
    ("l14", "Was sie nicht wollen, bleibt liegen: eine halbe Million Gegenstände."),
    ("l15", "In der Nacht sehen Zeugen Männer mit großen Taschen im Treppenhaus."),
    ("l16", "Montag früh rollt ein schwarzer Kombi aus der Garage. Die Insassen maskiert, das Kennzeichen falsch."),
    ("l17", "Kurz vor vier der nächste Alarm. Und diesmal finden sie das Loch."),
    ("l18", "Vor der Bank stehen zweihundert Menschen. Bargeld, Gold, Erbstücke: alles weg."),
    ("l19", "Versichert war jedes Fach nur bis rund zehntausend Euro."),
    ("l20", "Laut einem Gutachten hatte der Tresorraum keine eigene Alarmanlage gegen Einbrecher."),
    ("l21", "Die Bank sagt, sie war ausreichend gesichert."),
    ("l22", "Sechshundertfünfzig Hinweise, dreihundert Spuren. Festnahmen: null."),
    ("l23", "Vor zwei Wochen zeigt die Polizei neue Fotos. Der Fluchtwagen hat knallrote Sicherheitsgurte."),
    ("l24", "Und die Täter? Feiern vielleicht gerade wieder Weihnachten."),
    ("l25", "Glaubst du, man kriegt sie noch?"),
    ("l26", "Folge für die nächste Akte."),
]
SAY = dict(LINES)
IDS = [i for i, _ in LINES]
ABSCHNITTE = {"A": ("l01", "l08"), "B": ("l09", "l14"), "C": ("l15", "l21"), "D": ("l22", "l26")}


def abschnitt(k):
    a, b = (IDS.index(x) for x in ABSCHNITTE[k])
    return IDS[a:b + 1]
