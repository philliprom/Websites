"""Alle Einstellungen in Reihenfolge: (Name, Welt, Zeile, Wort) = beginnt mit diesem Wort. Ein bis zwei Sekunden je Bild, wie bei den Vorbildern."""
PLAN = (
    # 2027 vor der Tür
    ("a01", "tuer", "l01", 0), ("a02", "tuer", "l01", 8), ("a03", "tuer", "l02", 0),
    ("b01", "wohn", "l03", 0), ("b02", "wohn", "l03", 1), ("b03", "wohn", "l03", 5),
    # der Alte
    ("c01", "wohn", "l04", 0), ("c02", "wohn", "l04", 6), ("c03", "wohn", "l05", 0),
    # die Kisten
    ("d01", "wohn", "l06", 0), ("d02", "wohn", "l07", 0), ("d03", "wohn", "l08", 0), ("d05", "wohn", "l09", 0), ("d06", "wohn", "l10", 0), ("d07", "wohn", "l11", 0), ("d08", "wohn", "l11", 4),
    ("e01", "wohn", "l12", 0), ("e02", "wohn", "l12", 5), ("e03", "wohn", "l13", 0), ("e04", "wohn", "l14", 0),
    # raus damit
    ("f01", "wohn", "l15", 0), ("f02", "wohn", "l15", 7), ("f03", "wohn", "l16", 0), ("f04", "wohn", "l17", 0),
    # Mitternacht hängt
    ("g01", "platz", "l18", 0), ("g02", "platz", "l19", 0), ("g03", "platz", "l19", 1), ("g04", "platz", "l19", 2), ("g05", "platz", "l20", 0), ("g06", "platz", "l20", 1), ("g07", "platz", "l21", 0), ("g08", "tuer", "l21", 6),
    ("h01", "wohn", "l22", 0), ("h02", "wohn", "l22", 6), ("h03", "ofen", "l23", 0), ("h04", "ofen", "l23", 7),
    # halb Deutschland
    ("i01", "tuer", "l24", 0), ("i02", "wohn", "l24", 7), ("i03", "platz", "l25", 0), ("i04", "platz", "l26", 0), ("i05", "platz", "l27", 0), ("i06", "platz", "l28", 0), ("i07", "platz", "l29", 0),
    # der Zettel
    ("j01", "wohn", "l30", 0), ("j02", "tuer", "l30", 4), ("j03", "tuer", "l30", 9), ("j04", "tuer", "l31", 0), ("j05", "platz", "l31", 1),
    # 2020
    ("k01", "platz", "l32", 0), ("k02", "platz", "l33", 0), ("k02b", "platz", "l33", 5), ("k03", "platz", "l34", 0), ("k04", "platz", "l34", 5), ("k05", "wohn", "l35", 0), ("k06", "wohn", "l36", 0), ("k07", "tuer", "l37", 0), ("k08", "wohn", "l38", 0), ("k09", "wohn", "l38", 1),
)
