"""Besetzung und Bühnen „Selbst verschickt“."""
import cast as C
import set_paket as S

_TEAM = dict(top="#ff8a2a", shirt="#3a2e6e", cap="#3a2e6e", pants="#3a4258")
BESETZUNG = {
    "werfer1": dict(C.TYP, **_TEAM),
    "werfer2": dict(C.BERND, **dict(_TEAM, top_style="jacke")),
    "bote": dict(C.MUTTER2, **dict(_TEAM, hair_style="zopf", band="#ff8a2a", lips=None)),
    # der Nachbar: Strickjacke, dicke Backen, freut sich über jedes Paket
    "hamster": dict(C.PAPA, hair="#b5652f", hair_style="locken", beard=None, brow="#8a4a22", top="#8a9a3f", shirt="#f6efe2", pants="#6a5040", bauch=0.05, width=1.12),
}
_GROSS = [("Gamer", "gamer_s2", "stehen"), ("W1", "werfer1", "stehen"), ("W2", "werfer2", "stehen"), ("W3", "bote", "stehen")]
SETS = {
    "laden": dict(modul=S.Laden, figuren=[("Gamer", "gamer_s2", "stehen"), ("F1", "mutter", "stehen"), ("F2", "opa", "stehen")]),
    "zentrum": dict(modul=S.Zentrum, figuren=_GROSS),
    "haus": dict(modul=S.Haus, figuren=[("Gamer", "gamer_s2", "stehen"), ("Bote", "bote", "stehen"), ("Nachbar", "hamster", "stehen"), ("Oma", "oma3", "stehen")]),
}
