"""Welche Sets und Figuren „In die Schule eingebrochen“ braucht."""
import cast as C
import set_schule as S

BESETZUNG = {
    "gamer_schule": dict(C.GAMER_S2, ranzen="#2f7fe0"),
    # Hausmeister: Bademantel über dem Schlafanzug, Arbeitskappe, Schnurrbart (es ist Sonntagmorgen in den Ferien)
    "hausmeister": dict(C.OPA, skin="#e6b692", hair="#8a8178", hair_style="kurz", top="#4f8f6a", top_style="bademantel", bademantel="#4f8f6a",
                        schlafanzug="#dfe8f4", pants="#dfe8f4", shoes="#8a4a2a", sole="#4a2a18", cap="#2f4b8e", beard="#8a8178", brow="#6e665e",
                        glasses=None, bauch=0.06, lider=True, augenringe="#a8909a", h=1.08, width=1.14),
}
SETS = {
    "klasse": dict(modul=S.Klasse, figuren=[("Gamer", "gamer_schule", "stehen"), ("Gamer_s", "gamer_schule", "sitzen"), ("Wart", "hausmeister", "stehen")]),
    "hof": dict(modul=S.Hof, figuren=[("Gamer", "gamer_schule", "stehen"), ("Gamer_s", "gamer_schule", "sitzen"), ("Wart", "hausmeister", "stehen")]),
}
