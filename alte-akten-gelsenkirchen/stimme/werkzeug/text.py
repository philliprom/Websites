"""Fall 03: Absätze für den Stimmvergleich (Sprechtext)."""
ABS = {
 "p1": "Hundertfünfzig Millionen Euro. Weg! Kein Schuss. Keine Geiseln. Und bis heute keine Festnahme. Das ist die Akte Gelsenkirchen.",
 "p2": "Weihnachten vor einem Jahr. Die Stadt feiert, die Bank ist zu. Durch die Tiefgarage kommen die Täter ins Gebäude. Sie manipulieren eine Tür und kleben einen Bewegungsmelder ab. Dann bohren sie ein Loch in die Betonwand, nur vierzig Zentimeter breit. Dahinter liegt der Tresorraum.",
 "p3": "Um Viertel vor elf geht das erste Schließfach auf. Um Viertel vor drei das letzte. Über dreitausend Fächer in vier Stunden. Das ist alle viereinhalb Sekunden eins!",
}
ABS["a1"] = ABS["p1"] + " " + ABS["p2"]
ABS["a2"] = ("Samstag, kurz nach sechs: Feueralarm! Feuerwehr und Polizei schauen nach. Kein Rauch, kein Feuer, also Fehlalarm. "
             "Was keiner ahnt: Die Täter sind wohl direkt nebenan. ") + ABS["p3"]
# Fertiger Text, vier Abschnitte (je in einem Zug gesprochen)
ABS["A"] = ("Hundertfünfzig Millionen Euro. Weg! Kein Schuss. Keine Geiseln. Und bis heute keine Festnahme. Das ist die Akte Gelsenkirchen. "
            "Weihnachten vor einem Jahr. Die Stadt feiert, die Bank ist zu. Durch die Tiefgarage kommen die Täter ins Gebäude. "
            "Sie manipulieren eine Tür und kleben einen Bewegungsmelder ab. Dann bohren sie ein Loch in die Betonwand, nur vierzig Zentimeter breit. "
            "Dahinter liegt der Tresorraum.")
ABS["B"] = ("Samstag, kurz nach sechs: Feueralarm! Feuerwehr und Polizei schauen nach. Kein Rauch, kein Feuer, also Fehlalarm. "
            "Was keiner ahnt: Die Täter sind wohl direkt nebenan. Um Viertel vor elf geht das erste Schließfach auf. Um Viertel vor drei das letzte. "
            "Über dreitausend Fächer in vier Stunden. Das ist alle viereinhalb Sekunden eins! Was sie nicht wollen, bleibt liegen: eine halbe Million Gegenstände.")
ABS["C"] = ("In der Nacht sehen Zeugen Männer mit großen Taschen im Treppenhaus. Montag früh rollt ein schwarzer Kombi aus der Garage. "
            "Die Insassen maskiert, das Kennzeichen falsch. Kurz vor vier der nächste Alarm. Und diesmal finden sie das Loch. "
            "Vor der Bank stehen zweihundert Menschen. Bargeld, Gold, Erbstücke: alles weg. Versichert war jedes Fach nur bis rund zehntausend Euro. "
            "Laut einem Gutachten hatte der Tresorraum keine eigene Alarmanlage gegen Einbrecher. Die Bank sagt, sie war ausreichend gesichert.")
ABS["D"] = ("Sechshundertfünfzig Hinweise, dreihundert Spuren. Festnahmen: null. Vor zwei Wochen zeigt die Polizei neue Fotos. "
            "Der Fluchtwagen hat knallrote Sicherheitsgurte. Und die Täter? Feiern vielleicht gerade wieder Weihnachten. "
            "Glaubst du, man kriegt sie noch? Folge für die nächste Akte.")
# Mit Nachsatz „Ende.“ (wird abgeschnitten): so klingt das letzte Wort des Abschnitts voll aus
for _k in "ABCD":
    ABS[_k + "e"] = ABS[_k] + " Ende."
