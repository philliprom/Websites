"""Einstellungen für „Oma umgetauscht“ (21 Schnitte in knapp 30 Sekunden).

Bildidee: Alles ist ein stinknormaler Umtausch. Nur dass in dem Pullover Oma steckt. Der Zuschauer sieht das im ersten Bild, die
Verkäuferin bearbeitet den Fall völlig ungerührt. Im Regal „ZURÜCKGEGEBEN“ stehen neben Oma noch ein EX und ein ONKEL.
"""
from regie import *
from regie import SHOTS                                     # noqa: F401  (render_shot.py liest shots.SHOTS)
import set_kaufhaus as K

SPRECHER.update({"oma": ("Oma", "Oma_s"), "verkaeuferin": ("Verk",)})
SEEDS = {"Oma_s": 2, "Verk": 5, "Ex": 7, "Onkel": 9, "Opa": 11, "Typ": 6, "Mutter": 8, "Kind1": 4}
SETLOOK = {"kaufhaus": dict(bg="#f7eddc", light=(0.25, -0.5, 0.8), shadow=0.26)}
SET = "kaufhaus"
OX, OY = K.OMA_SITZ
OZ = K.OMA_SITZ_Z


def oma_theke(c, **kw):
    kw.setdefault("arm", "steif")                       # die viel zu langen Ärmel stehen ab, das Rentier bleibt frei
    return figur(c, "Oma_s", (OX, OY), kw.pop("rot", 0), z=OZ, **kw)


def verk(c, rot=-38, **kw):
    kw.setdefault("arm", ("tisch", "tisch"))
    return figur(c, "Verk", kw.pop("pos", K.VERK), rot, **kw)


def scanner(c, seite="r"):
    c.halte("Verk", seite, "objekt", name="scanner", loc=(0.0, -0.035, -0.055), rot=(90, 0, 0))


def du(c, pos=None, rot=0, **kw):
    kw.setdefault("schwank", 2.0)
    return figur(c, "Gamer", pos or K.DU, rot, **kw)


def schlange(c, blick=None):
    """Die Leute hinter dir, jeder mit seinem Umtausch in der Hand."""
    namen = ("Typ", "Mutter", "Kind1")
    plaetze = [K.SCHLANGE[0], K.SCHLANGE[1], (K.SCHLANGE[1][0] - 0.42, K.SCHLANGE[1][1] + 0.02)]
    for nm, p in zip(namen, plaetze):
        f = figur(c, nm, p, heading(p, (0.0, 1.3)), look=blick or (OX, OY, 1.6), arm="dosen_tragen" if nm != "Kind1" else "stehen",
                  augen="wach")
        f.idle = 1.3
    c.halte("Typ", "r", "geschenk", loc=(0.16, -0.16, -0.05), rot=(0, 0, 0))
    c.halte("Mutter", "r", "geschenk", loc=(0.16, -0.16, -0.05), rot=(0, 0, 0))


def kartons(c, oma=True, **kw):
    """Im Regal: EX (schaut aufs Handy), OMA mit Preisschild, ONKEL (erzählt seinen Witz)."""
    z = K.SOCKEL + 0.2
    e = figur(c, "Ex", (K.KARTON_X + 0.02, K.KARTON_Y["ex"]), 90, z=z, look=None, augen="halb", braue="neutral", arm=("stehen", "handy_schauen"))
    e.bend(c.t0, (4, 0), 0.01)
    c.halte("Ex", "r", "handy", rot=(-20, 0, 0))
    o2 = figur(c, "Onkel", (K.KARTON_X + 0.02, K.KARTON_Y["onkel"]), 90, z=z, look="cam", mund="grinsen", augen="wach", arm=("posen", "zeigen"))
    o2.bend(c.t0, (3, 0), 0.01)
    plappern(o2, c.t0 - 0.3, c.t1 + 0.3, 9)
    if oma:
        kw.setdefault("arm", "puppe")                   # wie eine Puppe im Karton
        kw.setdefault("braue", "boese")
        o = figur(c, "Oma", (K.KARTON_X + 0.04, K.KARTON_Y["oma"]), 90, z=z, **kw)
        c.halte("Oma", "torso", "zettel", tex="preis_oma.png", groesse=(0.25, 0.278), loc=(0.0, -0.235, -0.07), rot=(-4, 0, 0))
        return o


# ================================================================ Refrain: Oma liegt schon auf der Theke
@shot("01a_high", SET, lambda T: 0.0, fx=["refrain"], hq=True)
def s01a(c):
    g = du(c, rot=14, arm=("zeigen_seite", "posen"), mund="grinsen")
    refrain_schlag(c, g, c.W("p01", 4))
    o = oma_theke(c, braue="skeptisch", augen="wach")
    o.look(c.W("p01", 2), (K.DU[0], K.DU[1] - 0.1, 1.66), 0.25)   # schaut dich an, das Gesicht bleibt im Bild
    o.look(c.W("p01", 4), "cam", 0.2)
    verk(c, rot=-52, pos=(0.98, 2.02), arm=("scannen", "tisch"), look=(OX, OY, 1.5), bend=(8, 0))
    scanner(c, "l")
    schlange(c)
    c.pov.at(c.t0, (-0.24, -1.40, 1.66), (-0.25, 1.3, 1.53), 0.01, lens=25)
    c.pov.at(c.W("p01", 3) - 0.05, (-0.36, -0.98, 1.66), (-0.38, 1.2, 1.53), 0.42)


@shot("01b_piep", SET, lambda T: T.W("p01", 5) - 0.04, hq=True)
def s01b(c):
    t = c.W("p01", 9)
    o = oma_theke(c, look=(OX, OY - 0.55, 1.2), braue="schreck", augen="riesig")
    o.look(t, "cam", 0.2)
    o.brow(t + 0.1, "skeptisch", 0.2)
    v = verk(c, rot=-52, pos=(0.98, 2.02), arm=("scannen", "tisch"), look=(OX, OY - 0.2, 1.3), bend=(8, 0))
    v.mouth_closed = 0.12
    scanner(c, "l")
    du(c, pos=(-1.0, 0.75), rot=30, arm=("zeigen_seite", "posen"), mund="grinsen")
    c.pov.at(c.t0, (0.42, -0.62, 1.74), (0.22, 1.6, 1.5), 0.01, lens=29)
    c.pov.at(c.t0, (0.30, -0.30, 1.74), (0.20, 1.6, 1.51), c.t1 - c.t0 + 0.3)
    c.schieb("strahl", [(c.t0, (OX + 0.02, OY - 0.225, 1.36)), (t, (OX + 0.02, OY - 0.225, 1.2)), (c.t1, (OX + 0.02, OY - 0.225, 1.38))], "linear")
    c.skal("strahl", [(c.t0, (0.34, 1, 1)), (t, (0.38, 1, 1)), (c.t1, (0.30, 1, 1))])


@shot("02a_tag33", SET, lambda T: T.S("p02") - 0.05, hq=True)
def s02a(c):
    g = du(c, rot=0, augen="riesig")
    g.blink_off = True
    t = c.W("p02", 1)
    g.zwinker += [(t + 0.15, t + 0.37, 0), (t + 0.5, t + 0.7, 0), (c.W("p02", 3), c.W("p02", 3) + 0.3, 1)]
    g.eyes(c.W("p02", 3), "leer", 0.3)
    p = auge(c, "Gamer")
    oma_theke(c, look=(-0.9, 0.9, 1.5))
    c.pov.at(c.t0, (p.x + 0.12, p.y - 0.74, p.z + 0.02), (p.x, p.y, p.z - 0.075), 0.01, lens=32)       # Mund über dem Untertitel
    c.pov.at(c.t0, (p.x + 0.04, p.y - 0.63, p.z + 0.03), (p.x, p.y, p.z - 0.078), c.t1 - c.t0)
    c.pov.tilt(c.t0, 5, 0.01)
    c.pov.tilt(c.t0, -5, c.t1 - c.t0)


@shot("02b_schleppen", SET, lambda T: T.W("p02", 4) - 0.04)
def s02b(c):
    """Du trägst den „Pullover“ in den Laden: Oma quer vor dem Bauch, steif wie ein Teppich."""
    v, x0, y0 = 1.5, -0.35, -3.9
    g = du(c, pos=(x0, y0), rot=180, arm="tragen", mund="normal", augen="leer", schwank=4)
    lauf(c, g, v, 1.1)
    o = figur(c, "Oma", (x0 + 0.80, y0 + 0.36), 180, z=1.06, look=None, arm="verschraenkt", braue="boese", augen="wach")
    o.kipp(c.t0, (0, 90), 0.01)
    mit(c, o, 180, v)
    plappern(o, c.t0, c.t1, 3)
    schlange(c, blick=(x0, y0 + 1.5, 1.2))
    fahrt(c, 180, v)
    c.pov.at(c.t0, (x0 - 0.34, y0 + 2.85, 1.50), (x0 - 0.17, y0, 1.08), 0.01, lens=23)          # nah, Oma liegt über dem Untertitel
    c.pov.at(c.t0, (x0 - 0.08, y0 + 2.50, 1.46), (x0 - 0.17, y0, 1.10), c.t1 - c.t0)
    c.pov.shake = 0.4


@shot("02c_rentier", SET, lambda T: T.W("p02", 10) - 0.04)
def s02c(c):
    o = oma_theke(c, look="cam", braue="skeptisch", augen="wach")
    o.look(c.W("p02", 12), (OX, OY - 0.5, 1.2), 0.25)                       # schaut selbst auf das Rentier runter
    verk(c, look=(OX, OY, 1.4))
    c.pov.at(c.t0, (OX - 0.1, OY - 1.3, 1.52), (OX, OY, 1.42), 0.01, lens=31)
    c.pov.at(c.W("p02", 12) - 0.05, (OX + 0.03, OY - 0.92, 1.44), (OX, OY, 1.37), 0.3)
    c.pov.tilt(c.W("p02", 12), -7, 0.35)


# ================================================================ „Was stimmt denn damit nicht?“
@shot("03a_frage", SET, lambda T: T.S("v01") - 0.06)
def s03a(c):
    v = verk(c, rot=-30, arm=("bauch", "tisch"), look=(OX, OY - 0.2, 1.35), braue="skeptisch", bend=(10, 0))
    v.look(c.W("v01", 3), (-0.9, 0.9, 1.65), 0.25)
    oma_theke(c, look="cam", braue="neutral", augen="wach")
    c.pov.at(c.t0, (0.74, -0.05, 1.72), (0.42, 1.9, 1.54), 0.01, lens=29)
    c.pov.at(c.t0, (0.70, 0.18, 1.70), (0.44, 1.9, 1.55), c.t1 - c.t0)


@shot("03b_kratzt", SET, lambda T: T.S("p03") - 0.05)
def s03b(c):
    g = du(c, rot=6, arm=("kreuz_gegen", "headset"), augen="zu", braue="sorge", mund="schock")
    g.bend(c.t0, (-4, 0, 7), 0.01)
    for s, f in (("l", 8.0), ("r", 9.0)):
        c.wackel(f"Gamer_ellbogen_{s}", 0, c.t0 - 1, c.t1 + 1, 15, f)
    oma_theke(c, look=(-0.9, 0.9, 1.5), braue="boese")
    c.pov.at(c.t0, (-0.72, -0.35, 1.62), (-0.82, 0.95, 1.5), 0.01, lens=30)
    c.pov.at(c.t0, (-0.78, -0.2, 1.62), (-0.84, 0.95, 1.52), c.t1 - c.t0)


@shot("03c_gross", SET, lambda T: T.W("p03", 1) - 0.04)
def s03c(c):
    o = oma_theke(c, arm="zombie", look=(OX, OY - 1.0, 1.2), braue="sorge", augen="wach")
    t = c.W("p03", 3)
    for s, d in (("l", 0.0), ("r", 0.07)):
        c.skal(f"Oma_s_hand_{s}", [(c.t0, (1, 1, 1)), (c.t0 + 0.1 + d, (1, 1, 1)), (c.t0 + 0.4 + d, (1.05, 1.05, 3.0))], "out")
        c.wackel(f"Oma_s_schulter_{s}", 0, t - 0.25, c.t1 + 0.6, 7, 2.6)
    o.look(t, "cam", 0.2)
    verk(c, look=(OX, OY - 0.6, 1.3), braue="skeptisch")
    c.pov.at(c.t0, (0.42, -0.42, 1.86), (OX + 0.04, OY - 0.1, 1.44), 0.01, lens=27)
    c.pov.at(c.t0, (0.26, -0.56, 1.84), (OX + 0.04, OY - 0.1, 1.42), c.t1 - c.t0)


@shot("03d_redet", SET, lambda T: T.W("p03", 4) - 0.04, fx=["bla"])
def s03d(c):
    o = oma_theke(c, arm=("geben", "tisch"), look=(-0.95, 0.5, 1.6), braue="neutral", augen="wach")
    plappern(o, c.t0 - 0.2, c.t1 + 0.2, 2, 1.1)
    for s, f in (("l", 2.3), ("r", 2.9)):
        c.wackel(f"Oma_s_ellbogen_{s}", 0, c.t0 - 1, c.t1 + 1, 24, f)
    g = du(c, rot=-4, arm="headset", augen="zu", braue="sorge", bend=(5, 0))
    g.eyes(c.W("p03", 7), "leer", 0.15)
    g.look(c.W("p03", 7), "cam", 0.2)
    c.pov.at(c.t0, (-0.52, -0.95, 1.7), (-0.45, 1.2, 1.5), 0.01, lens=29)
    c.pov.at(c.t0, (-0.47, -0.75, 1.72), (-0.44, 1.2, 1.53), c.t1 - c.t0)


@shot("04_kratze", SET, lambda T: T.S("o01") - 0.06)
def s04(c):
    o = oma_theke(c, arm="posen", look=(-0.95, 0.5, 1.6), braue="boese", augen="wach")
    o.look(c.W("o01", 2) - 0.05, "cam", 0.18)
    o.bend(c.W("o01", 1), (9, 0), 0.2)
    p = auge(c, "Oma_s")
    verk(c, look=(OX, OY, 1.7))
    c.pov.at(c.t0, (p.x + 0.26, p.y - 1.15, p.z + 0.05), (p.x, p.y, p.z - 0.11), 0.01, lens=30)
    c.pov.at(c.t0, (p.x + 0.18, p.y - 0.98, p.z + 0.04), (p.x, p.y, p.z - 0.11), c.t1 - c.t0)


@shot("05_bon", SET, lambda T: T.S("v02") - 0.06)
def s05(c):
    v = verk(c, rot=-4, arm="tisch", look="cam", braue="neutral", augen="halb")
    v.blink_off = True
    v.zwinker += [(c.WE("v02", 3) + 0.02, c.WE("v02", 3) + 0.2, 0), (c.WE("v02", 3) + 0.02, c.WE("v02", 3) + 0.2, 1)]
    p = auge(c, "Verk")
    c.pov.at(c.t0, (p.x + 0.02, p.y - 1.5, p.z + 0.02), (p.x + 0.12, p.y, p.z - 0.1), 0.01, lens=33)
    c.pov.at(c.t0, (p.x + 0.02, p.y - 1.25, p.z + 0.02), (p.x + 0.12, p.y, p.z - 0.09), c.t1 - c.t0)


# ================================================================ Gutschein
@shot("06a_hastdu", SET, lambda T: T.S("p04") - 0.05)
def s06a(c):
    du(c, rot=0, arm=("posen", "zettel_tief"), mund="grinsen", augen="wach", braue="neutral")
    c.halte("Gamer", "r", "zettel", tex="kassenzettel.png", groesse=(0.25, 0.42), welt=dict(vorn="kamera", griff=(0.0, 0.0, -0.165)))
    oma_theke(c, look=(-0.9, 0.9, 1.5), braue="schreck")
    c.pov.at(c.t0, (-1.02, -0.46, 1.62), (-1.08, 0.95, 1.53), 0.01, lens=28)
    c.pov.at(c.t0, (-1.02, -0.36, 1.62), (-1.08, 0.95, 1.54), c.t1 - c.t0)


@shot("06b_gutschein", SET, lambda T: T.W("p04", 2) - 0.03, fx=["punch"])
def s06b(c):
    g = du(c, rot=0, arm="gutschein", mund="grinsen", augen="riesig")
    g.look(c.W("p04", 3), (-0.86, -0.2, 1.1), 0.2)
    g.look(c.W("p04", 5), "cam", 0.2)
    c.halte("Gamer", "r", "zettel", tex="gutschein.png", groesse=(0.52, 0.312), welt=dict(vorn="kamera", griff=(-0.17, 0.0, -0.165)))
    o = oma_theke(c, arm="jubel", look=(-0.9, 0.9, 1.5), braue="schreck", augen="riesig", mund="schock")
    t = c.W("p04", 2)
    d = V((1.0, 0, 0))
    o.follow = lambda s: d * (1.9 * AN.smooth(t, c.t1 + 0.1, s))               # Oma rutscht auf der Theke davon
    f = verk(c, rot=-60, arm="schieben", look=(OX, OY, 1.5))
    f.follow = lambda s: d * (1.5 * AN.smooth(t, c.t1 + 0.1, s))
    c.pov.at(c.t0, (-0.60, -0.62, 1.66), (-0.56, 1.2, 1.46), 0.01, lens=28)
    c.pov.at(c.t0 + 0.15, (-0.80, -0.42, 1.64), (-0.80, 1.2, 1.46), c.t1 - c.t0)


# ================================================================ Oma im Regal
@shot("07a_umdrehen", SET, lambda T: T.S("p05") - 0.05)
def s07a(c):
    g = du(c, pos=(-1.75, -1.0), rot=-90, look=None, arm=("stehen", "zeigzettel"), mund="grinsen")
    t = c.W("p05", 1)
    g.drehen = lambda s: 150 * (1 - AN.smooth(t - 0.05, t + 0.34, s))
    g.look(t + 0.3, "cam", 0.1)
    g.mund(t + 0.34, "schock", 0.08)
    g.eyes(t + 0.34, "riesig", 0.08)
    g.brow(t + 0.34, "schreck", 0.08)
    schlange(c, blick=(-1.7, -1.0, 1.6))
    c.pov.at(c.t0, (-3.35, -1.1, 1.66), (-1.75, -1.0, 1.52), 0.01, lens=28)
    c.pov.at(t + 0.2, (-3.0, -1.05, 1.66), (-1.75, -1.0, 1.58), 0.3)


@shot("07b_regal", SET, lambda T: T.W("p05", 4) - 0.04, hq=True)
def s07b(c):
    o = kartons(c, look="cam")
    c.pov.at(c.t0, (-0.42, -1.0, 1.72), (-4.4, -1.0, 1.70), 0.01, lens=22)
    c.pov.at(c.W("p05", 6) - 0.05, (-1.75, -1.0, 1.68), (-4.4, -1.0, 1.66), 0.55)


@shot("07c_rabatt", SET, lambda T: T.W("p05", 9) - 0.04)
def s07c(c):
    o = kartons(c, look="cam")
    o.brow(c.W("p05", 11), "skeptisch", 0.15)
    o.look(c.W("p05", 10), (-3.0, -0.3, 2.3), 0.2)
    o.look(c.W("p05", 11), "cam", 0.2)
    c.pov.at(c.t0, (-2.50, -0.80, 1.66), (-4.3, -0.93, 1.86), 0.01, lens=27)
    c.pov.at(c.t0, (-2.66, -0.88, 1.62), (-4.3, -0.95, 1.80), c.t1 - c.t0)


@shot("08a_rechnen", SET, lambda T: T.S("p06") - 0.05)
def s08a(c):
    g = du(c, pos=(-1.75, -1.0), rot=-90, augen="riesig", braue="schreck", arm=("stehen", "stehen"))
    p = auge(c, "Gamer")
    g.look(c.t0, (-4.0, -1.0, 1.6), 0.01)
    g.look(c.W("p06", 1), "cam", 0.15)
    g.mund(c.W("p06", 1) + 0.05, "grinsen", 0.12)
    g.brow(c.W("p06", 1) + 0.05, "boese", 0.15)
    schlange(c, blick=(-1.7, -1.0, 1.6))
    c.pov.at(c.t0, (p.x - 0.95, p.y + 0.1, p.z + 0.00), (p.x, p.y, p.z - 0.095), 0.01, lens=30)      # Mund über dem Untertitel
    c.pov.at(c.t0, (p.x - 0.74, p.y + 0.04, p.z + 0.01), (p.x, p.y, p.z - 0.085), c.t1 - c.t0)


def im_wagen(c, x, y, v, rot=180, **kw):
    """Oma sitzt im Einkaufswagen, du schiebst: alle drei gleiten gleich schnell in Blickrichtung rot."""
    d = vorn(rot)
    c.dreh("wagen", 2, [(c.t0, rot)])
    gleiten(c, "wagen", (x, y, 0), rot, v)
    o = figur(c, "Oma_s", (x - 0.03 * d.x, y - 0.03 * d.y), rot, z=0.14, **kw)
    mit(c, o, rot, v)
    return o


@shot("08b_wagen", SET, lambda T: T.W("p06", 2) - 0.04)
def s08b(c):
    v, x, y = 2.5, -0.35, -4.9
    im_wagen(c, x, y, v, arm=("jubel", "stehen"), mund="grinsen", augen="wach", braue="neutral")
    g = du(c, pos=(x, y - 0.98), rot=180, arm="schranke", augen="riesig", braue="boese", mund="grinsen")
    g.bend(c.t0, (16, 0), 0.01)
    lauf(c, g, v, 1.8)
    c.wackel("wagen", 0, c.t0 - 1, c.t1 + 1, 1.6, 7.0)
    schlange(c, blick=(x, y + 3.0, 1.3))
    kartons(c, oma=False)
    fahrt(c, 180, v)
    c.pov.at(c.t0, (x + 1.05, y + 2.35, 1.28), (x + 0.05, y - 0.42, 1.28), 0.01, lens=24)
    c.pov.at(c.t0, (x + 0.85, y + 1.75, 1.36), (x + 0.05, y - 0.42, 1.30), c.t1 - c.t0)
    c.pov.shake = 1.2


@shot("08c_gewinn", SET, lambda T: T.W("p06", 7) - 0.04, fx=["punch"])
def s08c(c):
    x, y = -0.35, -0.75
    im_wagen(c, x, y, 0.0, arm=("jubel", "stehen"), mund="grinsen", augen="wach")
    g = du(c, pos=(x, y - 0.98), rot=180, arm="jubel", augen="riesig", mund="grinsen", schwank=6)
    rnd = random.Random(5)
    for k in range(K.N_MUENZEN):                                     # Münzregen zwischen Kamera und Wagen
        t = c.t0 - 0.5 + 0.075 * k
        px, py = x + rnd.uniform(-0.55, 0.95), y + rnd.uniform(-0.5, 1.15)
        c.schieb(f"muenze_{k}", [(t, (px, py, 2.45)), (t + 0.95, (px + rnd.uniform(-0.1, 0.1), py, 0.05))], "in")
        for ax in (0, 1):
            c.dreh(f"muenze_{k}", ax, [(t, rnd.uniform(0, 360)), (t + 0.95, rnd.uniform(500, 1000))], "linear")
    c.pov.at(c.t0, (x + 1.0, y + 1.85, 1.3), (x + 0.03, y - 0.42, 1.36), 0.01, lens=24)
    c.pov.at(c.t0, (x + 0.86, y + 1.55, 1.34), (x + 0.03, y - 0.42, 1.38), c.t1 - c.t0)


# ================================================================ „Und Montag bringen wir Opa!“
OPA = (1.7, -3.9)


@shot("09a_montag", SET, lambda T: T.S("o02") - 0.06)
def s09a(c):
    x, y = -0.35, -0.75
    o = im_wagen(c, x, y, 0.0, arm=("stehen", "tisch"), augen="wach", braue="skeptisch", mund="normal", look="cam")
    o.arm(c.W("o02", 2) - 0.1, "r", "drueber_zeigen", 0.25)
    g = du(c, pos=(x - 0.1, y - 0.98), rot=180, arm="schranke", augen="halb", mund="normal")
    g.mund(c.W("o02", 2), "grinsen", 0.15)
    figur(c, "Opa", OPA, heading(OPA, (x, y)), look="cam", arm="stehen", augen="wach")
    c.halte("Opa", "torso", "zettel", tex="zettel_montag.png", groesse=(0.3, 0.18), loc=(0.0, -0.245, 0.25), rot=(-4, 0, 0))
    c.pov.at(c.t0, (x - 0.42, y + 1.5, 1.55), (x + 0.14, y - 0.3, 1.38), 0.01, lens=27)
    c.pov.at(c.t0, (x - 0.38, y + 1.32, 1.55), (x + 0.14, y - 0.3, 1.40), c.t1 - c.t0)


@shot("09b_opa", SET, lambda T: T.W("o02", 4) - 0.05)
def s09b(c):
    o = figur(c, "Opa", OPA, 180, look="cam", arm="stehen", augen="wach")
    o.eyes(c.t0 + 0.12, "riesig", 0.08)
    o.brow(c.t0 + 0.12, "schreck", 0.08)
    o.mund(c.t0 + 0.14, "schock", 0.08)
    o.arm(c.t0 + 0.12, "beide", "headset", 0.2)
    c.halte("Opa", "torso", "zettel", tex="zettel_montag.png", groesse=(0.3, 0.18), loc=(0.0, -0.245, 0.25), rot=(-4, 0, 4))
    p = auge(c, "Opa")
    c.pov.at(c.t0, (p.x - 0.12, p.y + 1.7, p.z - 0.05), (p.x, p.y, p.z - 0.18), 0.01, lens=30)
    c.pov.at(c.t0 + 0.08, (p.x - 0.05, p.y + 1.1, p.z - 0.02), (p.x, p.y, p.z - 0.16), 0.3)
