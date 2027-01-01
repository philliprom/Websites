"""Besetzung und Bühne „Drei Könige ausgeraubt“: drei Kinder in Königskostümen (Mantel mit Pelz, Pappkrone), nur verkleidet, nicht geschminkt."""
import cast as C
import set_koenige as S

BESETZUNG = {
    "koenig1": dict(C.KIND1, mantel="#c8323e", top="#c8323e", pelz="#fbf4e2", umhang=None, pants="#7a1f2c", shoes="#3a2c28", band="#f0c64a"),
    "koenig2": dict(C.KIND5, mantel="#3c5fc4", top="#3c5fc4", pelz="#fbf4e2", pants="#26408f", shoes="#3a2c28"),
    "koenig3": dict(C.KIND6, skin="#e6b48a", hair="#1f1a18", hair_style="locken", brow="#1f1a18", lashes=False, band=None, mantel="#2f9a5f", top="#2f9a5f", pelz="#fbf4e2", pants="#1f6a44", shoes="#3a2c28"),
}
SETS = {
    "tuer": dict(modul=S.Haustuer, figuren=[("Gamer", "gamer_s2", "stehen"), ("K1", "koenig1", "stehen"), ("K2", "koenig2", "stehen"), ("K3", "koenig3", "stehen")]),
}
