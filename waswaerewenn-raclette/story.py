"""WAS WÄRE, WENN … du beim Raclette das falsche Pfännchen nimmst? Eigene Geschichte im Format der „Simulation“-Videos (Dezember 2026).
Eine Zeile = ein Gedanke. ZEILE ist, was der Zuschauer liest; SAY ist, was gesprochen wird (gleich, wenn nichts anderes dasteht)."""
ZEILE = {
    "l01": "Das war nicht dein Pfännchen.",
    "l02": "Am Tisch wird es still. Oma legt die Gabel hin.",
    "l03": "Das war Bernds!",
    "l04": "Onkel Bernd sagt gar nichts. Er guckt nur auf deinen Mund. Elf Minuten hat er auf diesen Käse gewartet.",
    "l05": "Du willst es zurückstellen, aber du kaust schon.",
    "l06": "Tante Gabi hat längst die Polizei dran: Ja, er kaut noch.",
    "l07": "Zwei Minuten später kommt das SEK durchs Fenster.",
    "l08": "Hände weg vom Käse!",
    "l09": "Das Pfännchen kommt in eine Tüte. Du auch.",
    "l10": "Im Verhör wollen sie nur eins wissen: Was war da drauf?",
    "l11": "Käse. Und? Mais. Und? Ananas.",
    "l12": "Der Kommissar muss kurz an die frische Luft.",
    "l13": "In den Nachrichten bist du verpixelt. Das Pfännchen auch.",
    "l14": "Vor dem Gericht demonstriert halb Deutschland gegen Ananas, und die andere Hälfte dafür.",
    "l15": "Drinnen zeigt Oma mit dem Finger auf dich: Der kaut ja immer noch!",
    "l16": "Du schluckst. Zwölf Jahre.",
    "l17": "Dein Zellennachbar hat drei Banken ausgeraubt. Und du? Falsches Pfännchen.",
    "l18": "Er will sofort in eine andere Zelle.",
    "l19": "Zwölf Jahre lang schreibt dir nur Bernd. Jedes Silvester eine Karte, und da steht immer nur ein Wort drauf: Warum?",
    "l20": "Dann geht das Tor auf. Es schneit, und draußen steht Bernd mit dem Grill.",
    "l21": "Ich hab dir eins warm gehalten. Seit zwölf Jahren.",
    "l22": "Es ist komplett schwarz. Du isst es trotzdem.",
    "l23": "Ihr umarmt euch elf Minuten lang.",
    "l24": "Und an Silvester sitzen alle wieder an einem Tisch: Oma, das SEK, der Bankräuber, sogar die Richterin.",
    "l25": "Ihr zählt zusammen runter: Drei, zwei, eins! Du ziehst dein Pfännchen raus und beißt rein.",
    "l26": "Die Richterin legt die Gabel hin.",
}
SAY = dict(ZEILE)
IDS = sorted(ZEILE)
ABSCHNITTE = {"G": ("l01", "l26")}                                     # am Ende eine durchgehende Spur
TEILE = (("l01", "l09"), ("l10", "l18"), ("l19", "l26"))               # so wurde gesprochen, jeder Teil frisch angesetzt
VORSATZ, NACHSATZ = "Okay, pass auf.", "Kein Witz."                    # wird weggeschnitten, gibt der Stimme Anlauf und Ausklang
