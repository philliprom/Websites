"""ALTE AKTEN · Fall 02: Der Smog von London 1952 (Techno-Fassung).

Eigener Fall, eigene Texte und Bilder. Von den Vorbildern übernommen sind nur Format und Stil: 16:9-Bild mittig im
Hochformat, rote Tönung, große schmale Schrift, Stempel, schwarze Balken mit weißer Schrift, Fadenkreuz, Schock-Zahl
in der ersten Sekunde, Sprecher über einem durchgehenden Acid-Techno-Beat (158 BPM).

Fakten (geprüft am 21.12.2026, Quellen im README):
- 5.–9. Dezember 1952: kaltes, windstilles Hochdruckwetter, Inversion; Londoner verbrennen mehr Kohle als sonst,
  dazu Kraftwerke und Fabriken. Der Rauch bleibt in Bodennähe (Met Office, Wikipedia).
- Sicht stellenweise unter fünf Yards (ca. 4,5 m), manche sahen ihre Füße nicht (history.com, National Geographic).
- Verkehr steht still, nur die U-Bahn fährt; Polizisten leiten den Verkehr mit Fackeln (history.com, Smithsonian).
- Sadler's Wells: Oper (La Traviata) abgebrochen, das Publikum sah die Bühne nicht (Flashbak, Historic England).
- Als der Smog am 9.12. abzieht: rund 4.000 Tote (Regierungsangabe). Die Sterblichkeit bleibt monatelang erhöht; ein
  vorläufiger, nie fertiggestellter Bericht schiebt diese Toten auf eine Grippe (Wikipedia, National Archives).
- Spätere Studien: rund 12.000 zusätzliche Tote bis Februar 1953 (Bell/Davis/Fletcher 2004, London Museum).
- 2016 (PNAS, Texas A&M u. a.): In den Nebeltropfen bildete sich Schwefelsäure (Sulfat, mit NO2).
- 1956: Clean Air Act. Gilt als schlimmste Luftverschmutzung in der Geschichte Großbritanniens.

say = Sprechtext (aussprachefreundlich, Zahlen ausgeschrieben).
"""

ERZAEHLER = "Klon der Referenzstimme „kramer“ (tief, ruhig, Doku)."

LINES = [
    ("l01", "Zwölftausend Tote."),
    ("l02", "Keine Bombe. Kein Krieg. Keine Seuche."),
    ("l03", "Der Täter war Nebel."),
    ("l04", "Das ist die Akte London, neunzehnhundertzweiundfünfzig."),
    ("l05", "Aber wie kann Nebel töten?"),
    ("l06", "Dezember neunzehnhundertzweiundfünfzig. In London ist es bitterkalt."),
    ("l07", "Also heizen die Menschen mit Kohle. Mehr als sonst."),
    ("l08", "Dazu kommen die Schornsteine der Kraftwerke und Fabriken."),
    ("l09", "Am fünften Dezember: kein Wind. Warme Luft liegt wie ein Deckel über der Stadt."),
    ("l10", "Der Rauch kann nicht mehr abziehen."),
    ("l11", "Aus Nebel wird Smog."),
    ("l12", "Man sieht kaum fünf Meter weit. Manche sehen ihre eigenen Füße nicht mehr."),
    ("l13", "Autos und Busse bleiben stehen. Nur die U-Bahn fährt noch."),
    ("l14", "Polizisten leiten den Verkehr mit Fackeln."),
    ("l15", "Der Smog kriecht sogar in die Häuser."),
    ("l16", "In einem Theater wird eine Oper abgebrochen. Das Publikum sieht die Bühne nicht mehr."),
    ("l17", "Und überall husten die Menschen."),
    ("l18", "Am neunten Dezember schlägt das Wetter um. Der Smog zieht ab."),
    ("l19", "Bis dahin sind schon viertausend Menschen tot."),
    ("l20", "Aber das Sterben hört nicht auf."),
    ("l21", "Ein vorläufiger Bericht schiebt die Toten danach auf eine Grippe."),
    ("l22", "Doch später rechnen Forscher nach: Es waren rund zwölftausend."),
    ("l23", "Und erst zweitausendsechzehn klärt eine Studie, was im Nebel passiert ist."),
    ("l24", "In den Nebeltropfen hatte sich Schwefelsäure gebildet."),
    ("l25", "Vier Jahre nach dem Smog beschließt Großbritannien ein Gesetz für saubere Luft."),
    ("l26", "Bis heute gilt er als schlimmste Luftverschmutzung in der Geschichte des Landes."),
    ("l27", "Mehr alte Akten? Dann folge dem Kanal."),
]
SAY = dict(LINES)
IDS = [i for i, _ in LINES]
