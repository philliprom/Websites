# postingplan.py: schreibt POSTINGPLAN.md aus den Beschreibungen und Kommentaren der Folgen
import os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN = [("Sonntag, 3. Januar", "13:00", "schule", "In die Schule eingebrochen"), ("Sonntag, 3. Januar", "18:30", "kamin", "Familie aus den Flammen gerettet"),
        ("Montag, 4. Januar", "13:00", "chef", "Chef gefeuert"), ("Montag, 4. Januar", "18:30", "gassi", "Mit dem Staubsauger Gassi"),
        ("Dienstag, 5. Januar", "13:00", "paket", "Selbst verschickt"), ("Dienstag, 5. Januar", "18:30", "bank", "Bank überfallen"),
        ("Mittwoch, 6. Januar", "13:00", "koenige", "Drei Könige ausgeraubt"), ("Mittwoch, 6. Januar", "18:30", "baum", "Papa aus dem Fenster geworfen")]
z = ["# Postingplan 3. bis 6. Januar", "", "Bei jedem Video: „KI-generierte Inhalte“ einschalten, leisen TikTok-Sound darunterlegen, vorher einmal anhören.", ""]
for tag, uhr, f, titel in PLAN:
    t = lambda n: open(os.path.join(W, "folgen", f, "out", n), encoding="utf-8").read().strip()
    z += [f"## {tag}, {uhr} Uhr: {titel}", "", "Beschreibung:", "", "```", t("beschreibung.txt"), "```", "", "Kommentar zum Anpinnen:", "", "```", t("kommentar.txt"), "```", ""]
open(os.path.join(W, "POSTINGPLAN.md"), "w", encoding="utf-8").write("\n".join(z))
print(len(z), "Zeilen")
