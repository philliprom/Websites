"""Besetzung und Bühnen „Papa aus dem Fenster geworfen“."""
import cast as C
import set_baum as S

BESETZUNG = {"papa_baum": dict(C.PAPA), "muell2": dict(C.MUELLMANN3, skin="#8d5a3b", hair="#151212", brow="#151212", beard=None, width=1.02, h=1.04)}
SETS = {
    "wohnung": dict(modul=S.Wohnung, figuren=[("Gamer", "gamer_s2", "stehen"), ("Papa", "papa_baum", "stehen"), ("Mama", "mama_hl", "stehen")]),
    "strasse": dict(modul=S.Strasse, figuren=[("Gamer", "gamer_s2", "stehen"), ("Papa", "papa_baum", "stehen"), ("Papa_s", "papa_baum", "sitzen"), ("M1", "muellmann3", "stehen"), ("M2", "muell2", "stehen")]),
}
