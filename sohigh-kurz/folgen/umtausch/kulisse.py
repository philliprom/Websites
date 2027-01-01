"""Welche Sets und Figuren „Oma umgetauscht“ braucht."""
import cast as C
import set_kaufhaus as S

BESETZUNG = {
    # Oma wie am Neujahrsmorgen (Dutt oben, Perlen), der Rentierpullover kommt in set_kaufhaus.anziehen dazu
    "oma_um": dict(C.OMA_NJ, top="#cf202e", top_style="pulli", shirt="#cf202e"),
    "verkaeuferin": dict(C.EMPFANG, top="#17868c", top_style="blazer", pants="#22315a", hair="#5a2f1c", hair_style="dutt", brow="#4a2616",
                         glasses="#d8232e", shoes="#22252e", sole="#151515", lips="#c23b4a", dutt_oben="#ffd21f"),
    "ex": dict(C.TYP, cap=None, hair="#2a1f1a", hair_style="stachel", top="#3b424f", top_style="hoodie", pants="#2c3444", beard=None, brow="#2a1f1a"),
    "onkel": dict(C.BERND, top="#2f5d4a", glasses=None),
    "opa_um": dict(C.OPA, top="#c9a25e", top_style="jacke", shirt="#f4efe6", cap=None),
}
SETS = {
    "kaufhaus": dict(modul=S, figuren=[
        ("Gamer", "gamer_s2", "stehen"), ("Oma", "oma_um", "stehen"), ("Oma_s", "oma_um", "sitzen"), ("Verk", "verkaeuferin", "stehen"),
        ("Ex", "ex", "stehen"), ("Onkel", "onkel", "stehen"), ("Opa", "opa_um", "stehen"), ("Typ", "typ", "stehen"),
        ("Mutter", "mutter", "stehen"), ("Kind1", "kind1", "stehen")]),
}
