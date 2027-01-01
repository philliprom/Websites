"""Welche Sets und Figuren „Chef gefeuert“ braucht."""
import cast as C
import set_buero as S

BESETZUNG = {
    "boss": dict(C.ANZUG, skin="#edc3a0", hair="#8a8178", hair_style="glatze", brow="#6d645b", vollbart=None, glasses=None, bauch=0.10, top="#38415a", pants="#38415a", krawatte="#d8342f",
                 h=1.07, width=1.16, shoulder=0.54, beard="#8a8178"),
    # die Kollegin, die fragt (rote Locken, gelber Pulli, Brille)
    "koll_0": dict(C.MUTTER, skin="#f3cfb2", hair="#c4562a", hair_style="locken", top="#f0b43c", top_style="pulli", shirt="#f4efe6", pants="#33405a", brow="#8a3c1e", lips="#b04a4a", glasses="#2f6f86"),
    "koll_1": dict(C.ANZUG, skin="#8a5a3c", hair="#17120f", hair_style="kurz", brow="#17120f", top="#f4f6fa", top_style="pulli", shirt="#f4f6fa", krawatte="#3f8fe0", pants="#454e63", glasses=None, h=1.07),
    "koll_2": dict(C.MUTTER2, hair_style="dutt", top="#3fa08f", shirt="#f2efe8", pants="#2b2f3a"),
    "koll_3": dict(C.TYP_S2),
    "koll_4": dict(C.BERND, top="#c8484a", beard=None, glasses="#2a2a2a", bauch=0.08),
    "koll_5": dict(C.GABI, hair="#e8c56a", brow="#a8803a", hair_style="lang", top="#4a7fc8", pants="#2b2f3a"),
    "koll_6": dict(C.ANZUG, skin="#efc9a8", hair="#c98a3a", hair_style="kurz", brow="#9a6420", top="#58a05c", top_style="pulli", shirt="#ffffff", krawatte=None, pants="#4a5262", glasses="#1c1c20", h=1.03, beard="#c98a3a"),
    "koll_7": dict(C.MUTTER, skin="#5e3a28", hair="#151212", hair_style="bob", brow="#151212", top="#e2674a", shirt="#f4efe6", pants="#2b2f3a", lips="#8a3038"),
}
SETS = {"buero": dict(modul=S.Buero, figuren=[("Gamer", "gamer_s2", "stehen"), ("Gamer_s", "gamer_s2", "sitzen"), ("Boss", "boss", "stehen")]
                      + [(f"K{k}", f"koll_{k}", "stehen") for k in range(8)] + [(f"K{k}_s", f"koll_{k}", "sitzen") for k in (1, 2, 4, 5)])}
