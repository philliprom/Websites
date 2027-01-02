"""Einstellungen für „Aus Versehen eine Bank überfallen“.

Bildidee: Die Strickmütze ist das Bunteste und Niedlichste im ganzen Raum: Bommel, Zöpfchen, Schneeflocken. Trotzdem liegt sofort die
halbe Stadt auf dem Boden. Du merkst bis zum Schluss nichts. Keine Waffen, niemand tut jemandem etwas.
"""
from regie import *
from regie import SHOTS                                     # noqa: F401
import set_bank as S

SPRECHER.update({"bankfrau": ("Frau",)})
SEEDS = {"GamerM": 1, "GamerM_s": 1, "Frau": 5, "Opa": 3, "Oma": 8, "Mutter": 4, "Typ": 6, "Herr": 2, "Kind": 9, "Pol_s": 7}
SETLOOK = {"bank": dict(bg="#e9dfc6", light=(0.45, -0.5, 0.75), shadow=0.26, licht="kamera"),
           "strasse": dict(bg="#4c8ede", light=(0.45, -0.5, 0.75), shadow=0.26, licht="kamera")}
AN.ARM.update({"bauch_vor": (-33, -11, -5, -33), "vorhalten": (-93, 29, 17, -61), "rand": (-79, 30, 15, -137)})


def liegen(c, nm, pos, rot, t=None, bauch=True, z=0.17, arm="kopf_schutz", dauer=0.34, mund="normal", augen="riesig"):
    """Figur liegt (oder kippt ab t wie ein Brett um): bauch = Gesicht nach unten, Körper zeigt in Blickrichtung."""
    f = figur(c, nm, pos, rot, look=None, arm="stehen" if t else arm, mund=mund, augen=augen, schwank=0)
    w = 90 if bauch else -90
    if t is None:
        f.kipp(c.t0 - 1, (w, 0), 0.01)
        f.follow = lambda s: V((0, 0, z))
    else:
        f.kipp(c.t0 - 1, (0, 0), 0.01)
        f.kipp(t, (w, 0), dauer)
        f.arm(t - 0.06, "beide", arm, 0.22)
        f.mund(t - 0.10, "schock", 0.06)
        f.follow = lambda s: V((0, 0, z * AN.smooth(t, t + dauer, s)))
    return f


def geldregen(c, x=(-1.4, 1.4), y=(-0.9, 1.1), z1=3.3, v=0.85, n=None, seed=4, frei=None):
    """Scheine segeln herunter. frei = (x, y, r): Dort fällt keiner zwischen Gesicht und Kamera."""
    rnd = random.Random(seed)
    d = c.t1 - c.t0
    for k in range(n or S.N_GELD):
        while True:
            px, py = rnd.uniform(*x), rnd.uniform(*y)
            if not frei or abs(px - frei[0]) > frei[2] or py > frei[1]:
                break
        w, z, ph = v * rnd.uniform(0.7, 1.25), rnd.uniform(0.25, z1) + v * d * 0.6, rnd.uniform(0, 6.28)
        c.schieb(f"geld_{k}", [(c.t0 - 0.1 + 0.1 * j, (px + 0.12 * math.sin(4.2 * 0.1 * j + ph), py + 0.06 * math.cos(3.1 * 0.1 * j + ph), max(0.04, z - w * (0.1 * j - 0.1)))) for j in range(int(d / 0.1) + 4)], "linear")
        c.dreh(f"geld_{k}", 0, [(c.t0 - 0.1 + 0.1 * j, 62 * math.sin(4.2 * 0.1 * j + ph + 1.1)) for j in range(int(d / 0.1) + 4)], "linear")
        a = rnd.uniform(0, 360)
        c.dreh(f"geld_{k}", 2, [(c.t0 - 0.1, a), (c.t1 + 0.1, a + rnd.choice((-1, 1)) * rnd.uniform(80, 220) * d)], "linear")


def alarm(c, pos=(-2.0, 3.28, 2.95)):
    """Rote Lampe an der Wand pulsiert."""
    c.schieb("alarm", [(c.t0, pos)])
    c.skal("alarm", [(c.t0 - 0.2 + 0.25 * j, 1.0 if j % 2 else 0.62) for j in range(int((c.t1 - c.t0) / 0.25) + 4)])


def sack(c, pos, rot=0):
    c.schieb("sack", [(c.t0, pos)])
    c.dreh("sack", 2, [(c.t0, rot)])


def zettel(c, g, seite="r", **kw):
    """Dein Auszahlungsschein „10 €“, immer zur Kamera."""
    c.halte(g, seite, "zettel", tex="beleg.png", groesse=(0.30, 0.194), welt=dict(vorn="kamera", griff=(0.0, -0.02, -0.075)), **kw)


# ================================================================ Refrain: die Mütze, die Scheine, alle am Boden
@shot("01a_high", "bank", lambda T: 0.0, fx=["refrain"], hq=True)
def s01a(c):
    g = figur(c, "GamerM", (0.0, 0.20), 0, look="cam", arm="posen", mund="grinsen", augen="riesig")
    g.blink_off = True
    refrain_schlag(c, g, c.W("p01", 4))
    g.arm(c.W("p01", 3), "beide", "jubel", 0.25)
    f = figur(c, "Frau", (-0.72, 2.45), 0, look=(0, 0.2, 1.6), arm="jubel", mund="schock", augen="riesig", braue="schreck")
    liegen(c, "Opa", (-0.98, 1.05), -8)
    liegen(c, "Typ", (1.02, 1.12), 10)
    liegen(c, "Oma", (-1.75, 0.55), -30)
    liegen(c, "Herr", (1.95, 0.60), 32)
    sack(c, (0.62, 0.42, 0.0), 8)
    geldregen(c, frei=(0.0, 0.05, 0.42))
    alarm(c)
    c.pov.at(c.t0, (0.05, -1.95, 1.34), (0.0, 0.6, 1.20), 0.01, lens=24)
    c.pov.at(c.t0, (0.02, -1.45, 1.38), (0.0, 0.6, 1.26), c.t1 - c.t0)


@shot("01b_bank", "bank", lambda T: T.W("p01", 5) - 0.04, hq=True)
def s01b(c):
    """Blick vom Schalter: Du stehst winkend zwischen lauter Leuten, die flach auf dem Boden liegen."""
    g = figur(c, "GamerM", (0.05, -0.95), 176, look="cam", arm=("winken", "stehen"), mund="grinsen", augen="riesig")
    c.wackel("GamerM_ellbogen_l", 0, c.t0, c.t1, 18, 2.4)
    zettel(c, "GamerM", "r")
    g.arm(c.t0, "r", "zeigzettel", 0.3)
    liegen(c, "Opa", (-0.95, -1.55), 150)
    liegen(c, "Typ", (1.10, -1.35), 205)
    liegen(c, "Oma", (-1.95, -0.25), 120)
    liegen(c, "Herr", (2.05, 0.05), 235)
    liegen(c, "Mutter", (-0.40, 0.75), 268)
    liegen(c, "Kind", (1.40, 0.55), 100, z=0.14)
    f = figur(c, "Frau", (0.92, 2.30), 20, look=(0, -0.9, 1.5), arm="jubel", mund="schock", augen="riesig", braue="schreck")
    c.pov.at(c.t0, (-0.18, 2.10, 2.06), (0.05, -0.9, 0.98), 0.01, lens=22)
    c.pov.at(c.t0, (-0.12, 1.74, 2.00), (0.05, -0.9, 1.00), c.t1 - c.t0)


@shot("01c_versehen", "bank", lambda T: T.W("p01", 11) - 0.05, fx=["punch"], hq=True)
def s01c(c):
    g = figur(c, "GamerM", (0.0, 0.20), 0, look="cam", arm="abwehr", mund="normal", augen="hundeblick")
    g.blink_off = True
    t = c.W("p01", 12)
    g.zwinker += [(t + 0.10, t + 0.22, 0), (t + 0.10, t + 0.22, 1), (t + 0.38, t + 0.50, 0), (t + 0.38, t + 0.50, 1)]
    f = figur(c, "Frau", (-0.72, 2.45), 0, look=(0, 0.2, 1.6), arm="jubel", mund="schock", augen="riesig", braue="schreck")
    geldregen(c, n=14, seed=7, frei=(0.0, 0.05, 0.5), v=0.6)
    alarm(c)
    p = auge(c, "GamerM")
    c.pov.at(c.t0, (p.x + 0.10, p.y - 1.22, p.z - 0.02), (p.x, p.y, p.z - 0.05), 0.01, lens=28)
    c.pov.at(c.t0, (p.x + 0.05, p.y - 1.02, p.z), (p.x, p.y, p.z - 0.04), c.t1 - c.t0)
    c.pov.tilt(c.t0, -3, 0.01)
    c.pov.tilt(c.t0, 5, c.t1 - c.t0)


# ================================================================ Tag 36: minus zwölf Grad
def frieren(c, nm, amp=1.5):
    for n, ax, a, f in (("torso", 1, amp, 13.0), ("kopf", 1, amp * 1.3, 15.5), ("schulter_l", 1, amp * 1.6, 14.0), ("schulter_r", 1, amp * 1.6, 14.7)):
        c.wackel(f"{nm}_{n}", ax, c.t0 - 0.2, c.t1 + 0.1, a, f)


def hauch(c, ort, richtung=(0.0, -1.0, 0.10), takt=0.85, t0=None, gr=0.5):
    """Atemwolken: entstehen am Mund, wachsen, lösen sich auf."""
    t0 = c.t0 - 0.35 if t0 is None else t0
    d = V(richtung)
    for k in range(S.N_HAUCH):
        a = t0 + 0.07 * k + takt * (k // 3) * 0
        c.schieb(f"hauch_{k}", [(a + 0.05 * j, tuple(V(ort) + d * (0.06 + 0.52 * (1 - math.exp(-2.4 * 0.05 * j))) + V((0.03 * math.sin(k * 2.1), 0, 0.10 * 0.05 * j + 0.02 * k)))) for j in range(20)], "linear")
        c.skal(f"hauch_{k}", [(a - 0.01, 0.001), (a + 0.20, 0.55 * gr), (a + 0.50, 0.85 * gr), (a + 0.92, 0.001)], "linear")


def schneefall(c, mitte, r=1.6, v=0.55, seed=3):
    rnd = random.Random(seed)
    for k in range(S.N_FLOCKE):
        p = V((mitte[0] + rnd.uniform(-r, r), mitte[1] + rnd.uniform(-r, r), mitte[2] + rnd.uniform(-0.9, 1.5)))
        w, ph = v * rnd.uniform(0.7, 1.3), rnd.uniform(0, 6.28)
        c.schieb(f"flocke_{k}", [(c.t0 - 0.1 + 0.2 * j, (p.x + 0.08 * math.sin(1.4 * 0.2 * j + ph), p.y, p.z - w * (0.2 * j - 0.1))) for j in range(int((c.t1 - c.t0) / 0.2) + 4)], "linear")


TX, TY = 2.05, 1.55                                        # hier stehst du: unter dem Thermometer neben dem Eingang


@shot("02a_tag36", "strasse", lambda T: T.S("p02") - 0.05, hq=True)
def s02a(c):
    g = figur(c, "Gamer", (TX - 0.2, TY), 10, look="cam", arm="kreuz_l" if "kreuz_l" in AN.ARM else "verschraenkt", augen="halb", mund="normal", braue="schreck")
    g.blink_off = True
    frieren(c, "Gamer", 1.2)
    t = c.W("p02", 1)
    g.zwinker += [(t + 0.25, t + 0.5, 0), (t + 0.7, t + 0.95, 1)]
    c.halte("Gamer", "kopf", "objekt", name="nase_eis", loc=(0, -0.163, 0.118), rot=(0, 0, 0))
    p = auge(c, "Gamer")
    hauch(c, (p.x - 0.03, p.y - 0.02, p.z - 0.15), (-0.85, -0.40, -0.06), t0=c.t0 + 0.05)
    schneefall(c, (TX - 0.2, TY - 0.3, 1.5))
    c.pov.at(c.t0, (p.x + 0.12, p.y - 1.40, p.z - 0.01), (p.x - 0.02, p.y, p.z - 0.07), 0.01, lens=28)
    c.pov.at(c.t0, (p.x + 0.08, p.y - 1.08, p.z), (p.x - 0.01, p.y, p.z - 0.06), c.t1 - c.t0)
    c.pov.tilt(c.t0, -4, 0.01)
    c.pov.tilt(c.t0, 3, c.t1 - c.t0)


@shot("02b_minus", "strasse", lambda T: T.W("p02", 4) - 0.04, hq=True)
def s02b(c):
    """Zähneklappern unterm Thermometer."""
    g = figur(c, "Gamer", (TX - 0.62, TY + 0.55), -18, look=(2.3, 2.6, 1.95), arm="verschraenkt", augen="wach", mund="normal", braue="schreck")
    g.look(c.W("p02", 5) + 0.18, "cam", 0.2)
    g.eyes(c.W("p02", 5) + 0.1, "riesig", 0.1)
    frieren(c, "Gamer", 2.2)
    f = figur(c, "Oma", (TX + 2.3, TY + 0.1), -90, look=None, arm=("stehen", "stehen"), mund="normal", augen="wach")
    c.halte("Oma", "l", "handtasche")
    lauf(c, f, 1.1, 1.15)
    schneefall(c, (TX - 0.2, TY - 0.2, 1.7), seed=5)
    c.pov.at(c.t0, (1.55, -0.55, 1.50), (1.88, 2.95, 1.58), 0.01, lens=29)
    c.pov.at(c.t0, (1.58, -0.20, 1.50), (1.90, 2.95, 1.60), c.t1 - c.t0)


@shot("02c_muetze", "strasse", lambda T: T.W("p02", 7) - 0.04, hq=True)
def s02c(c):
    """Du ziehst sie aus der Tasche, hältst sie hoch und ziehst sie dir bis zum Kinn."""
    g = figur(c, "Gamer", (TX - 0.35, TY), 0, look="cam", arm="bauch_vor", augen="wach", mund="grinsen", braue="neutral", schwank=0)
    t, zu = c.W("p02", 11), min(c.W("p02", 12) + 0.05, c.t1 - 0.38)
    g.arm(c.t0 + 0.02, "beide", "vorhalten", 0.24)
    g.arm(zu, "beide", "rand", 0.26)
    g.eyes(t, "riesig", 0.1)
    frieren(c, "Gamer", 0.8)
    x, y = TX - 0.35, TY
    c.schieb("muetze_los", [(c.t0 - 0.05, (x, y - 0.40, 1.02)), (c.t0 + 0.24, (x, y - 0.40, 1.42)), (zu, (x, y - 0.40, 1.44)), (zu + 0.14, (x, y - 0.06, 1.80)), (zu + 0.28, (x, y, 1.47))], "inout")
    c.dreh("muetze_los", 1, [(c.t0, -7), (t, 7), (zu, 0)])
    schneefall(c, (TX - 0.2, TY - 0.3, 1.5), seed=8)
    c.pov.at(c.t0, (TX - 0.24, TY - 2.25, 1.50), (TX - 0.35, TY, 1.50), 0.01, lens=25)
    c.pov.at(c.t0, (TX - 0.28, TY - 1.95, 1.50), (TX - 0.35, TY, 1.54), c.t1 - c.t0)


@shot("02d_ganz", "strasse", lambda T: T.W("p02", 13) - 0.04, fx=["punch"], hq=True)
def s02d(c):
    """Die ganz warme. Neben dem Schild „Mützen bitte abnehmen!“."""
    g = figur(c, "GamerM", (-0.72, TY + 0.10), 6, look="cam", arm="posen", augen="riesig", mund="grinsen", braue="neutral")
    g.blink_off = True
    t = c.W("p02", 14)
    c.huepf("GamerM", t - 0.02, t + 0.30, 0.07, 3.2)
    f = figur(c, "Typ", (0.62, TY + 0.55), 55, look=(-0.72, TY, 1.6), arm="stehen", mund="schock", augen="riesig", braue="schreck")
    f.arm(t, "beide", "kopf_schutz", 0.25)
    schneefall(c, (-0.6, TY - 0.3, 1.5), seed=9)
    c.pov.at(c.t0, (-0.62, TY - 2.05, 1.42), (-0.70, TY + 0.1, 1.42), 0.01, lens=25)
    c.pov.at(c.t0, (-0.66, TY - 1.62, 1.44), (-0.72, TY + 0.1, 1.46), c.t1 - c.t0)


# ================================================================ „… da legen sich alle auf den Boden“
@shot("03a_zehn", "bank", lambda T: T.S("p03") - 0.05, hq=True)
def s03a(c):
    """Du kommst rein, winkst, wedelst mit dem Zettel: 10 Euro."""
    g = figur(c, "GamerM", (0.0, -3.9), 180, look="cam", arm=("winken", "zeigzettel"), mund="grinsen", augen="wach")
    c.wackel("GamerM_ellbogen_l", 0, c.t0, c.t1, 18, 2.6)
    zettel(c, "GamerM", "r")
    lauf(c, g, 1.35, 1.1)
    for nm, x, y, r in (("Opa", -0.74, -1.45, 8), ("Mutter", 0.78, -1.05, -12)):
        f = figur(c, nm, (x, y), r, look=(0, 2, 1.5), arm="stehen", mund="normal", augen="wach")
        f.look(c.W("p03", 3) + (0.0 if nm == "Opa" else 0.25), (0.0, -2.6, 1.6), 0.25)
        f.mund(c.W("p03", 3) + 0.25, "schock", 0.1)
        f.eyes(c.W("p03", 3) + 0.2, "riesig", 0.1)
    c.pov.at(c.t0, (0.12, 0.05, 1.56), (0.02, -3.6, 1.42), 0.01, lens=28)
    c.pov.at(c.t0, (0.08, 0.30, 1.54), (0.02, -2.6, 1.42), c.t1 - c.t0)


@shot("03b_boden", "bank", lambda T: T.W("p03", 6) - 0.04, hq=True)
def s03b(c):
    """Einer nach dem anderen kippt um wie ein Brett. Du guckst hinterher."""
    t = c.W("p03", 7)
    g = figur(c, "GamerM", (0.05, -0.75), 180, look=(-1.0, 0.4, 1.0), arm=("stehen", "zeigzettel"), mund="normal", augen="riesig")
    zettel(c, "GamerM", "r")
    plan = (("Opa", (-1.00, -1.25), 168, 0.00), ("Mutter", (0.92, -1.15), 196, 0.16), ("Typ", (-1.90, -1.70), 150, 0.30), ("Herr", (1.95, -1.55), 212, 0.42), ("Oma", (-0.95, -2.9), 175, 0.56), ("Kind", (1.15, -2.7), 190, 0.70))
    for nm, p, r, d in plan:
        liegen(c, nm, p, r, t=t - 0.10 + d, z=0.14 if nm == "Kind" else 0.17)
    g.look(t + 0.05, (1.2, 0.3, 0.6), 0.16)
    g.look(t + 0.42, (-1.6, 0.2, 0.5), 0.18)
    g.look(c.W("p03", 12) - 0.05, "cam", 0.16)
    f = figur(c, "Frau", (-0.85, 2.32), -14, look=(0, -0.8, 1.5), arm="stehen", mund="normal", augen="wach")
    f.arm(t + 0.5, "beide", "jubel", 0.22)
    c.pov.at(c.t0, (0.14, 2.06, 2.06), (0.03, -1.1, 0.96), 0.01, lens=21)
    c.pov.at(c.t0, (0.10, 1.78, 2.02), (0.03, -1.1, 0.98), c.t1 - c.t0)


# ================================================================ „Gute Idee, denkst du, und legst dich dazu“
@shot("04a_idee", "bank", lambda T: T.S("p04") - 0.05, hq=True)
def s04a(c):
    g = figur(c, "GamerM", (0.05, -0.75), 180, look=(-1.0, 0.6, 0.3), arm=("huefte", "fluestern") if "fluestern" in AN.ARM else "huefte", mund="normal", augen="wach")
    g.blink_off = True
    g.look(c.W("p04", 1) - 0.04, "cam", 0.2)
    g.eyes(c.W("p04", 1), "riesig", 0.08)
    g.mund(c.W("p04", 1), "grinsen", 0.1)
    liegen(c, "Opa", (-0.95, -1.35), 158)
    liegen(c, "Mutter", (1.05, -1.25), 205)
    p = auge(c, "GamerM")
    c.pov.at(c.t0, (p.x - 0.10, p.y + 1.55, p.z + 0.02), (p.x, p.y, p.z - 0.10), 0.01, lens=27)
    c.pov.at(c.t0, (p.x - 0.06, p.y + 1.28, p.z + 0.02), (p.x, p.y, p.z - 0.09), c.t1 - c.t0)


@shot("04b_dazu", "bank", lambda T: T.W("p04", 4) - 0.04, hq=True)
def s04b(c):
    """Von oben: links und rechts Zitternde, in der Mitte du, gemütlich auf dem Rücken."""
    t = c.W("p04", 5)
    g = liegen(c, "GamerM", (0.0, -1.55), 0, t=t - 0.12, bauch=False, z=0.18, arm="kopf_schutz", dauer=0.36, mund="grinsen", augen="riesig")
    g.mund(t - 0.10, "grinsen", 0.05)
    g.eyes(c.W("p04", 7), "zu", 0.15)
    for nm, x, r in (("Opa", -0.72, 180), ("Mutter", 0.70, 180), ("Typ", -1.45, 176), ("Oma", 1.42, 184)):
        f = liegen(c, nm, (x, -1.75), r, bauch=True)
        for n_, a, w in (("torso", 0.9, 15.0), ("kopf", 1.6, 17.0)):
            c.wackel(f"{nm}_{n_}", 1, c.t0 - 0.2, c.t1 + 0.1, a, w)
    c.pov.at(c.t0, (0.05, -1.10, 3.25), (0.0, -0.62, 0.1), 0.01, lens=24)
    c.pov.at(c.t0, (0.03, -1.00, 3.00), (0.0, -0.60, 0.1), c.t1 - c.t0)


# ================================================================ „Hier, nehmen Sie alles!“
@shot("05_alles", "bank", lambda T: T.S("b01") - 0.08, hq=True)
def s05(c):
    """Über deine Bommel hinweg: Die Bankfrau schiebt dir den Sack hin."""
    f = figur(c, "Frau", (-0.42, 2.28), 0, look=(0.15, 0.4, 1.6), arm="schieben", mund="normal", augen="riesig", braue="schreck", bend=(8, 0))
    t = c.W("b01", 3)
    f.arm(t + 0.08, "beide", "jubel", 0.2)
    f.bend(t + 0.08, (-4, 0), 0.2)
    c.schieb("sack", [(c.t0 - 0.1, (0.42, S.THEKE + 0.42, S.TH_Z)), (t - 0.05, (0.42, S.THEKE + 0.42, S.TH_Z)), (t + 0.14, (0.40, S.THEKE + 0.16, S.TH_Z))], "inout")
    c.dreh("sack", 1, [(t - 0.06, 0), (t + 0.06, -7), (t + 0.22, 3), (t + 0.34, 0)])
    g = figur(c, "GamerM", (0.62, 0.05), 176, look=(-0.3, 2.2, 1.5), arm="stehen")
    alarm(c, (-1.95, 3.28, 2.05))
    c.pov.at(c.t0, (0.02, -1.00, 1.66), (0.02, 2.2, 1.46), 0.01, lens=25)
    c.pov.at(c.t0, (0.00, -0.70, 1.64), (0.00, 2.2, 1.46), c.t1 - c.t0)


# ================================================================ Eine Million. In einem Sack.
@shot("06a_million", "bank", lambda T: T.S("p05") - 0.05, fx=["punch"], hq=True)
def s06a(c):
    """Blick von der Kasse: vorn der Sack mit dem Schild, dahinter deine Augen."""
    g = figur(c, "GamerM", (-0.24, 0.78), 180, look=(0.30, 1.6, 1.55), arm="stehen", mund="normal", augen="wach")
    t = c.W("p05", 1)
    g.eyes(t, "riesig", 0.08)
    g.mund(t, "schock", 0.08)
    sack(c, (0.26, S.THEKE + 0.30, S.TH_Z), 6)
    liegen(c, "Opa", (-0.95, -1.35), 158)
    liegen(c, "Mutter", (1.25, -1.25), 205)
    c.pov.at(c.t0, (0.09, 3.14, 1.68), (0.07, 0.9, 1.52), 0.01, lens=25)
    c.pov.at(c.t0, (0.08, 2.98, 1.66), (0.06, 0.9, 1.52), c.t1 - c.t0)


@shot("06b_sack", "bank", lambda T: T.W("p05", 2) - 0.04, hq=True)
def s06b(c):
    """Du nimmst ihn hoch. Der Sack gewinnt."""
    g = figur(c, "GamerM", (0.0, 0.35), 6, look=(0, -0.5, 0.9), arm="umarmen", mund="normal", augen="riesig", braue="schreck")
    t = c.W("p05", 4)
    g.look(t, "cam", 0.14)
    g.mund(t, "schock", 0.08)
    c.halte("GamerM", "torso", "objekt", name="sack", loc=(0, -0.44, -0.16), rot=(0, 0, 0))
    c.skal("sack", [(c.t0, 0.92)])
    sink = lambda s: V((0, 0, -0.42 * AN.smooth(t - 0.10, t + 0.14, s)))
    g.follow = sink
    g.bend(t - 0.10, (14, 0), 0.2)
    liegen(c, "Typ", (1.02, 1.12), 10)
    f = figur(c, "Frau", (-0.72, 2.45), 0, look=(0, 0.2, 1.6), arm="jubel", mund="schock", augen="riesig", braue="schreck")
    c.pov.at(c.t0, (0.10, -2.05, 1.38), (0.0, 0.4, 1.14), 0.01, lens=25)
    c.pov.at(c.t0, (0.08, -1.78, 1.32), (0.0, 0.4, 1.04), c.t1 - c.t0)
    c.pov.stoss(t + 0.12, 0.04, 0.3)


@shot("06c_fragst", "bank", lambda T: T.W("p05", 5) - 0.04, hq=True)
def s06c(c):
    """Du hältst ihr deinen Zettel hin: 10 Euro. Bitte."""
    g = figur(c, "GamerM", (0.26, 0.78), 180, look="cam", arm=("stehen", "zeigzettel"), mund="normal", augen="hundeblick")
    zettel(c, "GamerM", "r")
    g.look(c.t0 + 0.05, "cam", 0.1)
    sack(c, (0.98, S.THEKE + 0.30, S.TH_Z), 10)
    liegen(c, "Opa", (-0.95, -1.35), 158)
    c.pov.at(c.t0, (0.06, 2.92, 1.62), (0.14, 0.8, 1.48), 0.01, lens=27)
    c.pov.at(c.t0, (0.08, 2.70, 1.60), (0.14, 0.8, 1.48), c.t1 - c.t0)


@shot("06d_kleiner", "bank", lambda T: T.W("p05", 9) - 0.04, hq=True)
def s06d(c):
    """Die Bankfrau versteht die Welt nicht mehr."""
    f = figur(c, "Frau", (-0.02, 2.30), 0, look="cam", arm="jubel", mund="schock", augen="riesig", braue="schreck")
    t = c.W("p05", 11)
    f.arm(t - 0.12, "beide", "stehen", 0.3)
    f.mund(t, "normal", 0.1)
    f.brow(t, "skeptisch", 0.12)
    f.eyes(t, "wach", 0.1)
    f.zwinker += [(t + 0.20, t + 0.30, 0), (t + 0.20, t + 0.30, 1), (t + 0.42, t + 0.52, 0), (t + 0.42, t + 0.52, 1)]
    sack(c, (0.62, S.THEKE + 0.30, S.TH_Z), -8)
    alarm(c, (-1.95, 3.28, 2.05))
    c.pov.at(c.t0, (0.16, 0.42, 1.60), (0.10, 2.3, 1.50), 0.01, lens=26)
    c.pov.at(c.t0, (0.14, 0.72, 1.58), (0.06, 2.3, 1.50), c.t1 - c.t0)


# ================================================================ Dein Taxi. Mit Blaulicht.
def blaulicht(c, f=2.2):
    """Die beiden Lampen im Wechsel."""
    for k in (0, 1):
        c.skal(f"taxi_blau_{k}", [(c.t0 - 0.3 + 0.5 / f * j, 1.0 if (j + k) % 2 else 0.001) for j in range(int((c.t1 - c.t0) * 2 * f) + 6)], "step" if False else "linear")


@shot("07a_draussen", "strasse", lambda T: T.S("p06") - 0.05, hq=True)
def s07a(c):
    """Aus der Bank, Sack im Arm, und der Streifenwagen rollt vor."""
    g = figur(c, "GamerM", (-0.35, 1.75), 8, look=(3.0, -0.6, 1.4), arm=("winken", "stehen"), mund="grinsen", augen="riesig")
    c.wackel("GamerM_ellbogen_l", 0, c.t0, c.t1, 18, 2.4)
    sack(c, (-1.02, 1.55, 0.0), 6)
    v = 2.6
    c.schieb("taxi", [(c.t0 - 0.1, (4.9 + 0.1 * v, -0.95, -0.05)), (c.t1 + 0.1, (4.9 - v * (c.t1 + 0.1 - c.t0), -0.95, -0.05))], "linear")
    blaulicht(c)
    g.look(c.W("p06", 4), "cam", 0.25)
    c.pov.at(c.t0, (-0.30, -4.35, 2.30), (-0.10, 1.6, 1.34), 0.01, lens=27)
    c.pov.at(c.t0, (-0.20, -4.05, 2.25), (0.02, 1.6, 1.24), c.t1 - c.t0)


@shot("07b_taxi", "strasse", lambda T: T.W("p06", 5) - 0.04, fx=["punch"], hq=True)
def s07b(c):
    """Da steht es. In Weiß und Blau."""
    c.schieb("taxi", [(c.t0 - 0.1, (0.95, -1.15, -0.05)), (c.t0 + 0.30, (0.72, -1.15, -0.05))], "out")
    blaulicht(c)
    g = figur(c, "GamerM", (-0.10, 1.15), 150, look="cam", arm=("jubel", "drueber_zeigen"), mund="grinsen", augen="riesig")
    g.blink_off = True
    sack(c, (0.62, 1.05, 0.0), 180)
    c.pov.at(c.t0, (-0.55, 3.00, 1.72), (0.25, -0.9, 1.28), 0.01, lens=22)
    c.pov.at(c.t0, (-0.50, 2.72, 1.70), (0.25, -0.9, 1.28), c.t1 - c.t0)


@shot("07c_blaulicht", "strasse", lambda T: T.W("p06", 7) - 0.04, hq=True)
def s07c(c):
    """Du sitzt hinten, angeschnallt und bester Laune. Vorn guckt die Polizistin in den Spiegel."""
    v, x0 = 1.5, 5.0
    c.schieb("taxi", [(c.t0 - 0.1, (x0 + 0.1 * v, -1.2, -0.05)), (c.t1 + 0.1, (x0 - v * (c.t1 + 0.1 - c.t0), -1.2, -0.05))], "linear")
    blaulicht(c)
    g = figur(c, "GamerM_s", (x0 + 0.62, -1.52), -90, z=0.20, look="cam", arm=("winken", "sitzen"), mund="grinsen", augen="riesig", schwank=0)
    c.wackel("GamerM_s_ellbogen_l", 0, c.t0, c.t1, 16, 2.4)
    mit(c, g, -90, v)
    f = figur(c, "Pol_s", (x0 - 0.62, -1.52), -90, z=0.20, look=(x0 - 1.6, -2.6, 1.6), arm="tisch", mund="normal", augen="wach", braue="skeptisch", schwank=0)
    mit(c, f, -90, v)
    f.look(c.W("p06", 8), "cam", 0.25)
    fahrt(c, -90, v)
    c.pov.at(c.t0, (x0 - 0.05, -4.25, 1.55), (x0 + 0.05, -1.3, 1.46), 0.01, lens=24)
    c.pov.at(c.t0, (x0 + 0.12, -3.95, 1.52), (x0 + 0.22, -1.3, 1.48), c.t1 - c.t0)
