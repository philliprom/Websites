"""WO WIRST DU DIESMAL GEBOREN? Deutschland: das Laken in den Rauhnächten. Eigene Geschichte im Format der „What if you were born in …“-Welle
(Dezember 2026). Echt ist die Regel (Volksglaube, regional verschieden), die Geschichte des Kindes ist erfunden.
Eine Zeile = ein Gedanke. ZEILE ist, was der Zuschauer liest; SAY ist, was gesprochen wird (gleich, wenn nichts anderes dasteht)."""
ZEILE = {
    "l01": "Wo wirst du diesmal geboren?",
    "l02": "Deutschland. Ein Hof am Waldrand.",
    "l03": "Du bist acht. Und deine Mutter hängt gerade dein Todesurteil auf.",
    "l04": "Es ist ein Bettlaken.",
    "l05": "Oma sieht es und lässt die Teller fallen.",
    "l06": "Nicht in diesen Nächten, flüstert sie.",
    "l07": "Mama lacht. Ist doch nur Wäsche.",
    "l08": "In der Nacht bellen Hunde. Aber nicht im Hof. Über dem Dach.",
    "l09": "Am Morgen ist das Laken weg. Nur die zwei Klammern hängen noch.",
    "l10": "Und im Schnee ist keine einzige Spur.",
    "l11": "Oma deckt den Tisch. Vier Teller. Dann nimmt sie einen wieder weg.",
    "l12": "Die bringen es wieder, sagt sie. Als Leichentuch. Für einen aus diesem Haus.",
    "l13": "Papa hustet. Alle sehen ihn an.",
    "l14": "Elf Nächte passiert nichts.",
    "l15": "Dann, am sechsten Januar, hängt das Laken wieder da. Sauber. Gebügelt.",
    "l16": "Aber es ist kleiner geworden.",
    "l17": "Oma hält es an Papa. Zu kurz. Sie hält es an Mama. Zu kurz.",
    "l18": "Dann drehen sich alle zu dir um.",
    "l19": "Und das Schlimmste? Die Regel gibt es wirklich.",
    "l20": "Zwischen Weihnachten und dem sechsten Januar hängen manche Familien bis heute keine Wäsche auf.",
    "l21": "Denn in diesen Nächten, heißt es, zieht die Wilde Jagd über die Dächer. Ein Heer aus Toten.",
    "l22": "Und wer Weißes raushängt, hängt ein Leichentuch auf.",
    "l23": "Glaubst du nicht? Such nach Rauhnächte und Wäsche.",
    "l24": "Aber vorher geh nachsehen, was bei dir noch hängt.",
}
SAY = {**ZEILE, "l23": "Glaubst du nicht? Such nach Raunächte und Wäsche."}
IDS = sorted(ZEILE)
ABSCHNITTE = {"G": ("l01", "l24")}                                     # am Ende eine durchgehende Spur
TEILE = (("l01", "l08"), ("l09", "l17"), ("l18", "l24"))               # so wird gesprochen, jeder Teil frisch angesetzt
VORSATZ, NACHSATZ = "Okay, pass auf.", "Kein Witz."                    # wird weggeschnitten, gibt der Stimme Anlauf und Ausklang
