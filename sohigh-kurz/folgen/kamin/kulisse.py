"""Welche Sets und Figuren „Familie aus den Flammen gerettet“ braucht."""
import cast as C
import set_kamin as S

_FW = dict(hair_style="kurz", head=1.06, top="#26324e", top_style="jacke", shirt="#26324e", pants="#26324e", shoes="#1d1d1d", sole="#0e0e0e",
           h=1.07, width=1.12, shoulder=0.54, gesicht=True, mouth="#5d2a24")
_HAUT = ("#e9c2a0", "#c98b62", "#f0cdb0", "#8a5a3c", "#e3b08c", "#d9a47c")
_HAAR = ("#3a2a20", "#1a1412", "#a8692f", "#17120f", "#7a6f66", "#4a3b30")
BESETZUNG = {"feuerwehr_chef": dict(_FW, skin="#e3b08c", hair="#8a8178", brow="#8a8178", beard="#8a8178", h=1.10, bauch=0.05),
             "papa_sofa": dict(C.PAPA, lider=True)}
for k in range(6):
    BESETZUNG[f"feuerwehr_{k}"] = dict(_FW, skin=_HAUT[k], hair=_HAAR[k], brow=_HAAR[k], h=1.02 + 0.03 * (k % 3), **({"beard": _HAAR[k]} if k in (1, 4) else {}))
SETS = {"haus": dict(modul=S.Haus, figuren=[("Gamer", "gamer_s2", "stehen"), ("Gamer_s", "gamer_s2", "sitzen"), ("Papa_s", "papa_sofa", "sitzen"), ("Oma_s", "oma_s2", "sitzen"),
                                            ("Chef", "feuerwehr_chef", "stehen")] + [(f"FW{k}", f"feuerwehr_{k % 6}", "stehen") for k in range(S.N_MANN - 1)])}
