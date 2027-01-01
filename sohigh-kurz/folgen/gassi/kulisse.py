"""Besetzung und Bühnen „Mit dem Staubsauger Gassi“."""
import cast as C
import set_gassi as S

BESETZUNG = {
    # die Frau mit dem Pudel: rosa Jacke, blonder Dutt (so lockig wie ihr Hund)
    "frau": dict(C.MUTTER2, skin="#efbf9a", hair="#f3dfae", hair_style="dutt", top="#e0568f", shirt="#fdf6f0", pants="#4a3a5c", lips="#c43a52", brow="#b08a4a"),
}
SETS = {
    "park": dict(modul=S.Park, figuren=[("Gamer", "gamer_s2", "stehen"), ("Frau", "frau", "stehen"), ("Oma", "oma3", "stehen"), ("Opa", "opa", "stehen"), ("Kind", "kind1", "stehen"), ("Kind2", "kind3", "stehen")]),
    "flur": dict(modul=S.Flur, figuren=[("Gamer", "gamer_s2", "stehen"), ("Mama", "mama_hl", "stehen")]),
}
