"""ALTE AKTEN · Fall 05: Der Blackout von Berlin (3. bis 7. Januar 2026, bis heute keine Festnahme bekannt).

Eigener Text, eigene Bilder. Von den Vorbildern übernommen sind nur Format und Stil: rote Tönung, große schmale Schrift,
Stempel, schwarze Balken, Fadenkreuz, Schock in der ersten Sekunde.

Fakten (Stand 23.12.2026, Quellen im README):
- Samstag, 3.1.2026, gegen 6 Uhr: Feuer an einer Kabelbrücke über den Teltowkanal in Lichterfelde (Brandstiftung).
- Rund 45.400 Haushalte und 2.200 Betriebe ohne Strom (Stromnetz Berlin), rund 100.000 Menschen (THW, t-online).
- Schnee und Frost; ohne Strom fielen auch Heizungen und Internet aus, teils das Handynetz, Ampeln; Geschäfte zu.
- Noch am Samstag nannte der Netzbetreiber Donnerstagnachmittag als Ziel. Tatsächlich hatten am Mittwoch, 7.1., alle wieder Strom
  (gegen 14:10 Uhr, das sind rund 104 Stunden, eigene Rechnung; der Tagesspiegel schreibt von hundert Stunden).
- Notunterkünfte auch in Turnhallen, Pflegeheime teils geräumt, Kliniken mit Notstrom, Bundeswehr betankte Aggregate.
- Längster Stromausfall in Berlin seit Kriegsende (dpa, THW).
- Bekennerschreiben einer linksextremen Gruppe, die Polizei hält es für echt. Am 7.1. ein weiteres Schreiben unter demselben
  Gruppennamen: Man habe mit den Anschlägen der letzten Jahre nichts zu tun. Ob es echt ist, ist unklar.
- 6.1.: Die Bundesanwaltschaft übernimmt. 27.1. bis 24.2.: bis zu 1 Mio. Euro Belohnung, viele Hinweise.
- Juli 2026: Medien berichten von Verdächtigen, amtlich nicht bestätigt. Festnahme oder Anklage zu diesem Fall nicht bekannt.
- 5.10.2026: Feuer unter einer Kabelbrücke in Marzahn, 19 Betriebe betroffen, keine Haushalte, Verdacht auf Brandstiftung.

Bewusst weggelassen: Namen, der Name der Gruppe, wie das Feuer gelegt wurde, politische Bewertung, der Tod einer Frau (Ursache ungeklärt).
say = Sprechtext (Zahlen ausgeschrieben).
"""

ERZAEHLER = "Stimme B aus den Hörproben: KugelAudio-0-Open (MIT-Lizenz), künstliche Stimme „eigen_km_3“, dieselbe wie in Fall 06."
VORSATZ, NACHSATZ = "Okay, pass auf.", "Kein Witz."              # spricht die Stimme mit, wird abgeschnitten

LINES = [
    ("l01", "Hunderttausend Menschen. Kein Strom. Keine Heizung. Kein Internet."),
    ("l02", "Nicht irgendwo: in Berlin. Mitten im Winter. Vier Tage lang."),
    ("l03", "Eine Million Euro Belohnung. Und bis heute keine Festnahme."),
    ("l04", "Das ist die Akte Blackout."),
    ("l05", "Samstag, dritter Januar, sechs Uhr morgens. Draußen liegt Schnee."),
    ("l06", "An einer Brücke voller Stromkabel bricht ein Feuer aus."),
    ("l07", "Kurz darauf ist der Südwesten von Berlin stockdunkel."),
    ("l08", "Fünfundvierzigtausend Haushalte. Zweitausendzweihundert Betriebe. Alles aus."),
    ("l09", "Heizungen fallen aus. Ampeln fallen aus. Supermärkte machen dicht."),
    ("l10", "Dann sagt der Netzbetreiber: Das dauert bis Donnerstag!"),
    ("l11", "Stell dir das mal vor: Dein Handy hat noch zwanzig Prozent. Und jede Steckdose ist tot."),
    ("l12", "Pflegeheime werden geräumt. Krankenhäuser laufen auf Notstrom."),
    ("l13", "Menschen schlafen in Turnhallen. Soldaten bringen Diesel."),
    ("l14", "Erst nach über hundert Stunden haben alle wieder Strom."),
    ("l15", "Es ist der längste Stromausfall in Berlin seit dem Krieg."),
    ("l16", "Und es war kein Unfall. Es war Brandstiftung!"),
    ("l17", "Im Internet taucht ein Bekennerschreiben auf. Absender: eine linksextreme Gruppe. Die Polizei hält es für echt."),
    ("l18", "Doch dann kommt noch ein Schreiben. Gleicher Gruppenname. Und darin steht: Damit haben wir nichts zu tun."),
    ("l19", "Wer sagt die Wahrheit?"),
    ("l20", "Deutschlands oberste Ankläger übernehmen den Fall. Eine Million Euro Belohnung. Vier Wochen lang."),
    ("l21", "Viele Hinweise. Medien berichten sogar von Verdächtigen. Doch festgenommen ist bis heute niemand."),
    ("l22", "Und im Oktober? Da brennt es wieder. Wieder an einer Kabelbrücke in Berlin."),
    ("l23", "Am dritten Januar ist das Ganze ein Jahr her."),
    ("l24", "Jetzt mal ehrlich: Wie lange hältst du ohne Strom durch?"),
    ("l25", "Folge für die nächste Akte."),
]
SAY = dict(LINES)
IDS = [i for i, _ in LINES]
# Für die Stimme: dieselben Wörter, aber Aufzählungen mit Komma statt Punkt. So bleibt sie im Fluss, statt nach jedem Bruchstück abzusetzen.
SPRICH = dict(SAY,
              l01="Hunderttausend Menschen, kein Strom, keine Heizung, kein Internet.",
              l02="Nicht irgendwo: in Berlin. Mitten im Winter, vier Tage lang.",
              l03="Eine Million Euro Belohnung, und bis heute keine Festnahme.",
              l08="Fünfundvierzigtausend Haushalte, zweitausendzweihundert Betriebe, alles aus.",
              l09="Heizungen fallen aus, Ampeln fallen aus, Supermärkte machen dicht.",
              l11="Stell dir das mal vor: Dein Handy hat noch zwanzig Prozent, und jede Steckdose ist tot.",
              l12="Pflegeheime werden geräumt, Krankenhäuser laufen auf Notstrom.",
              l13="Menschen schlafen in Turnhallen, Soldaten bringen Diesel.",
              l18="Doch dann kommt noch ein Schreiben, gleicher Gruppenname, und darin steht: Damit haben wir nichts zu tun.",
              l20="Deutschlands oberste Ankläger übernehmen den Fall. Eine Million Euro Belohnung, vier Wochen lang.",
              l21="Viele Hinweise. Medien berichten sogar von Verdächtigen, doch festgenommen ist bis heute niemand.",
              l22="Und im Oktober? Da brennt es wieder, wieder an einer Kabelbrücke in Berlin.")
assert all([w.strip(".,:!?").lower() for w in SAY[i].split()] == [w.strip(".,:!?").lower() for w in SPRICH[i].split()] for i in IDS)
ABSCHNITTE = {"G": ("l01", "l25")}                                     # alles in einer einzigen Aufnahme


def abschnitt(k):
    """Zeilen des Abschnitts k in Reihenfolge."""
    a, b = ABSCHNITTE[k]
    return IDS[IDS.index(a):IDS.index(b) + 1]


if __name__ == "__main__":
    import re
    n = sum(len(t.split()) for _, t in LINES)
    s = sum(len(re.findall(r"[aeiouyäöü]+", t.lower())) for _, t in LINES)
    print(n, "Wörter", s, "Silben (grob)", round(s / 5.15 + 9), "s geschätzt")
