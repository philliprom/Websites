"""Besetzung und Bühnen „Aus Versehen eine Bank überfallen“."""
import cast as C
import set_bank as S

BESETZUNG = {
    "gamer_warm": dict(C.GAMER_S2, lider=False),             # du mit der ganz warmen Mütze (Strickhaube in set_bank.py)
    "bankfrau": dict(C.EMPFANG, top="#1f6e74", top_style="blazer", shirt="#f6efe2", pants="#26303c", hair="#a8642e", hair_style="bob", band=None, brow="#7a4420", glasses="#8a2f4a"),
    "herr_grau": dict(C.BERND, top="#4a5a7a", top_style="jacke", bauch=0.03, hair_style="glatze", beard=None, vollbart="#6a5a4a"),
}
SETS = {
    "bank": dict(modul=S.Bank, figuren=[("GamerM", "gamer_warm", "stehen"), ("Frau", "bankfrau", "stehen"), ("Opa", "opa", "stehen"), ("Oma", "oma3", "stehen"),
                                         ("Mutter", "mutter2", "stehen"), ("Typ", "typ", "stehen"), ("Herr", "herr_grau", "stehen"), ("Kind", "kind1", "stehen")]),
    "strasse": dict(modul=S.Strasse, figuren=[("Gamer", "gamer_s2", "stehen"), ("GamerM", "gamer_warm", "stehen"), ("GamerM_s", "gamer_warm", "sitzen"), ("Pol_s", "polizistin", "sitzen"),
                                               ("Oma", "oma3", "stehen"), ("Typ", "typ", "stehen")]),
}
