"""WAS WÄRE, WENN … du an Silvester einfach nichts machst? Eigene Geschichte im Format der „Simulation“-Videos (Dezember 2026).
Eine Zeile = ein Gedanke. ZEILE ist, was der Zuschauer liest; SAY ist, was gesprochen wird (gleich, wenn nichts anderes dasteht)."""
ZEILE = {
    "l01": "Und, was machst du an Silvester?",
    "l02": "Du sagst: Nichts.",
    "l03": "Jens aus der Buchhaltung lässt seinen Kaffee fallen.",
    "l04": "Nichts? Gar nichts?",
    "l05": "Im Büro wird es still. Sogar der Drucker hört auf.",
    "l06": "Deine Chefin nimmt dich in den Arm, und das hat sie noch nie gemacht.",
    "l07": "Nach der Mittagspause steht auf deinem Platz eine Kerze. Und ein Foto von dir.",
    "l08": "Deine Mutter ruft an und weint. Sie hat es im Radio gehört.",
    "l09": "Du sagst, du willst wirklich nur auf die Couch. Decke drüber, um zehn ins Bett.",
    "l10": "Da weint auch der Notarzt.",
    "l11": "Abends kommt es in den Nachrichten: Mann hat an Silvester nichts vor.",
    "l12": "Dein Nachbar ist fassungslos: Er hat doch immer so nett gegrüßt!",
    "l13": "Der Bundestag legt eine Schweigeminute ein.",
    "l14": "Es gibt eine Spendengala. Kinder schlachten ihr Sparschwein. Am Ende sind es vier Millionen Euro und ein Raclettegrill.",
    "l15": "Du rufst an: Ich will doch nur schlafen! Der Moderator kann nicht mehr.",
    "l16": "Dann ist Silvester. Couch. Decke. Endlich Ruhe.",
    "l17": "Und durchs Fenster kommt das SEK.",
    "l18": "Sie haben jetzt was vor!",
    "l19": "Sie tragen dich raus, mitsamt der Couch.",
    "l20": "Draußen stehen achtzig Millionen Menschen. Alle mit Hütchen, alle nur wegen dir. Sogar die Züge waren pünktlich.",
    "l21": "Um Mitternacht zählt das ganze Land runter: Drei, zwei, eins!",
    "l22": "Und du? Du schläfst.",
    "l23": "Da ziehen achtzig Millionen Menschen ihre Schuhe aus und gehen auf Zehenspitzen nach Hause.",
    "l24": "Deine Mutter deckt dich zu. Und das SEK macht ganz leise den Mond aus.",
    "l25": "Es ist das schönste Silvester deines Lebens.",
    "l26": "Am Morgen wachst du auf. Neben dir sitzt Jens. Mit Kaffee.",
    "l27": "Und, was machst du an Ostern?",
}
SAY = dict(ZEILE)
IDS = sorted(ZEILE)
ABSCHNITTE = {"G": ("l01", "l27")}                                     # am Ende eine durchgehende Spur
TEILE = (("l01", "l09"), ("l10", "l18"), ("l19", "l27"))               # so wird gesprochen, jeder Teil frisch angesetzt
VORSATZ, NACHSATZ = "Okay, pass auf.", "Kein Witz."                    # wird weggeschnitten, gibt der Stimme Anlauf und Ausklang
