"""Einstellungen für „Chef gefeuert“.

Bildidee: Direkt neben dem Chefbüro hängt von Anfang an ein riesiges WC-Schild. Erst der letzte Satz erklärt es: Du bist gar kein Kollege,
du wolltest nur aufs Klo. Der Chef trägt ab dem Stempel „GEFEUERT“ auf der Stirn.
"""
from regie import *
from regie import SHOTS                                     # noqa: F401
import set_buero as S

SPRECHER.update({"chef": ("Boss",), "kollegin": ("K0",)})
SEEDS = {"Boss": 5, "K0": 2}
SETLOOK = {"buero": dict(bg="#a9d2f2", light=(0.45, -0.5, 0.75), shadow=0.26, licht="kamera")}
SX, SY = S.SESSEL
Z = S.SITZ
WCX = (S.WC[0] + S.WC[1]) / 2
AN.ARM.update({"turm_l": (-33, -11, -5, -33), "turm_r": (-33, -11, -5, -33), "stoss": (-104, 20, -20, -3), "stempel_rauf": (-159, -15, -27, -9)})


def raum(c, sessel=True, wc=0.0, lift=0.0, wimpel=(0.0, 0.0)):
    """Was immer da ist: leerer Chefsessel, WC-Tür (wc = Grad offen), Aufzugtüren (lift = 0 zu … 1 offen), Wimpelketten (Verschiebung in y, None = weg)."""
    for k, dy in enumerate(wimpel):
        if dy is not None:
            c.schieb(f"wimpel_{k}", [(c.t0, (0.0, dy, 0.0))])
    if sessel:
        c.schieb("sessel", [(c.t0, (SX, SY, 0))])
        c.dreh("sessel", 2, [(c.t0, 0)])
    c.dreh("wc_tuer", 2, [(c.t0, 180 - wc)])
    for n, s_ in (("l", -1), ("r", 1)):
        c.schieb(f"lift_{n}", [(c.t0, (s_ * (0.37 + 0.72 * lift), S.Y0 - 0.02, 0))])


def thron(c, pos=(SX, SY), rot=0.0, z=0.0, v=0.0, **kw):
    """Chefsessel, auf dem du sitzt (Füße baumeln)."""
    d = vorn(rot)
    c.dreh("sessel", 2, [(c.t0, rot)])
    if v:
        gleiten(c, "sessel", (pos[0], pos[1], z), rot, v)
    else:
        c.schieb("sessel", [(c.t0, (pos[0], pos[1], z))])
    q = V((pos[0], pos[1], 0)) + d * 0.06
    kw.setdefault("schwank", 2.0)
    g = figur(c, "Gamer_s", (q.x, q.y), rot, z=z + Z, **kw)
    if v:
        mit(c, g, rot, v)
    return g


def boss(c, pos, rot, stempel=True, pflanze=False, **kw):
    f = figur(c, "Boss", pos, rot, **kw)
    if stempel:
        c.halte("Boss", "kopf", "objekt", name="abdruck", loc=(0, 0, 0.159), rot=(0, 0, 0))
    if pflanze:
        c.halte("Boss", "torso", "objekt", name="pflanze", loc=(0.17, -0.34, -0.02), rot=(0, 0, 40))
    return f


def regen(c, art, n, t0, kasten, v=1.6, seed=3, dreh=240, hoch=3.0, mitte_frei=0.0):
    """Zettel, Scheine, Konfetti segeln von oben durchs Bild (kasten = x0, x1, y0, y1); mitte_frei: halbe Breite der Gasse vor dem Gesicht."""
    rnd = random.Random(seed)
    x0, x1, y0, y1 = kasten
    for k in range(n):
        x, y, z, w = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(0.9, hoch), rnd.uniform(0.7, 1.25) * v
        if abs(x) < mitte_frei:
            x = math.copysign(mitte_frei + 0.5 * abs(x), x)
        keys = []
        for j in range(int((c.t1 - t0) / 0.1) + 3):
            u = 0.1 * j
            keys.append((t0 + u, (x + 0.16 * math.sin(3.1 * u + k), y + 0.10 * math.cos(2.3 * u + k), max(0.03, z - w * u))))
        c.schieb(f"{art}_{k}", keys, "linear")
        for ax in (0, 2):
            c.dreh(f"{art}_{k}", ax, [(t0, rnd.uniform(0, 360)), (c.t1 + 0.3, rnd.uniform(0, 360) + rnd.choice((-1, 1)) * dreh * (c.t1 - t0 + 0.3))], "linear")


def wirbel(c, n, t0, mitte, v=(0.8, 2.6), seed=5):
    """Zettel fliegen von einem Punkt weg in die Luft."""
    rnd = random.Random(seed)
    for k in range(n):
        a = rnd.uniform(0, 6.28)
        w = V((math.cos(a), math.sin(a), 0)) * rnd.uniform(*v) + V((0, 0, rnd.uniform(1.2, 3.0)))
        keys = [(t0 + 0.1 * j, tuple(V(mitte) + w * (0.1 * j) + V((0, 0, -1.7 * (0.1 * j) ** 2)))) for j in range(14)]
        c.schieb(f"zettel_{k}", [(t, (p[0], p[1], max(0.03, p[2]))) for t, p in keys], "linear")
        c.skal(f"zettel_{k}", [(t0 - 0.02, 0.001), (t0, 1.0)], "linear")
        for ax in (0, 1, 2):
            c.dreh(f"zettel_{k}", ax, [(t0, rnd.uniform(0, 360)), (t0 + 1.4, rnd.uniform(-400, 700))], "linear")


def kollegen(c, plan, **kw):
    """plan: (Nummer, x, y, rot, …) -> Figuren"""
    out = []
    for k, x, y, r in plan:
        out.append(figur(c, f"K{k}", (x, y), r, **dict(dict(augen="wach", mund="normal", schwank=2), **kw)))
    return out


# ================================================================ Refrain: BAMM, gestempelt
STAND = (0.14, 2.92)                                       # du stehst auf dem Sessel


@shot("01a_high", "buero", lambda T: 0.0, fx=["refrain"], hq=True)
def s01a(c):
    """Bild eins: Der Stempel kracht dem Chef auf die Stirn."""
    raum(c, sessel=False)
    c.schieb("sessel", [(c.t0, (STAND[0] + 0.12, STAND[1], 0))])
    c.dreh("sessel", 2, [(c.t0, -90)])
    c.wackel("sessel", 1, c.t0, c.t1, 2.2, 2.6)
    t_b = c.t0 + 0.08
    g = figur(c, "Gamer", STAND, -90, z=0.72, look=(-0.75, 2.92, 1.62), arm=("stempel_zu", "huefte"), mund="schock", augen="riesig", braue="boese")
    g.blink_off = True
    c.halte("Gamer", "l", "objekt", name="stempel", loc=(0, -0.02, -0.07), rot=(0, 0, 0))
    g.bend(t_b - 0.30, (6, 0), 0.01)
    g.bend(t_b - 0.18, (34, 0), 0.18)
    g.arm(t_b - 0.30, "l", "stempel_hoch", 0.01)
    g.arm(t_b - 0.18, "l", "stempel_zu", 0.18)
    g.arm(t_b + 0.30, "l", "zeigzettel", 0.22)                # danach Stempel vor die Brust, Gesicht bleibt frei
    g.arm(t_b + 0.30, "r", "jubel", 0.22)
    g.bend(t_b + 0.30, (2, 0), 0.25)
    g.look(c.W("p01", 3), "cam", 0.2)
    refrain_schlag(c, g, c.W("p01", 4))
    g.mund(c.W("p01", 4), "grinsen", 0.1)
    f = boss(c, (-0.62, 2.54), 90, stempel=True, look=(0.3, 2.7, 2.2), arm="verschraenkt", mund="normal", augen="wach", braue="boese")
    f.blink_off = True
    c.skal("abdruck", [(t_b - 0.01, 0.001), (t_b + 0.01, 1.0)], "linear")
    f.arm(t_b, "beide", "steif", 0.10)
    f.mund(t_b, "schock", 0.06)
    f.eyes(t_b, "riesig", 0.05)
    f.brow(t_b, "schreck", 0.08)
    f.bend(t_b, (-14, 0), 0.10)
    f.bend(t_b + 0.3, (0, 0), 0.3)
    f.look(t_b + 0.36, "cam", 0.28)
    c.pov.stoss(t_b, 0.05, 0.35)
    wirbel(c, 12, t_b, (-0.3, 3.05, 1.5))
    c.pov.at(c.t0, (-0.30, 0.90, 1.72), (-0.24, 2.95, 1.70), 0.01, lens=23)
    c.pov.at(c.t0, (-0.34, 1.10, 1.74), (-0.26, 2.95, 1.74), c.t1 - c.t0)


@shot("01b_chef", "buero", lambda T: T.W("p01", 5) - 0.04, fx=["punch"], hq=True)
def s01b(c):
    """Sein Gesicht mit dem Abdruck, hinter der Glasfront starrt die Belegschaft."""
    raum(c, sessel=False)
    f = boss(c, (-0.62, 1.55), 180, look=(-0.56, 2.85, 1.34), arm=("stehen", "stehen"), augen="riesig", braue="schreck", mund="normal")      # Kopf leicht gesenkt: die Stirn zeigt zur Kamera
    f.blink_off = True
    t = c.W("p01", 10)
    f.mund(t - 0.05, "schock", 0.1)
    f.arm(t - 0.05, "beide", "kopf_schutz", 0.22)
    kollegen(c, ((1, -1.45, -0.35, 176), (0, -0.55, -0.75, 180), (4, 0.25, -0.30, 186), (5, 1.0, -0.7, 192)), look="cam", mund="schock", augen="riesig", braue="schreck", arm="stehen")
    c.pov.at(c.t0, (-0.54, 3.00, 1.94), (-0.60, 1.5, 1.56), 0.01, lens=28)
    c.pov.at(c.t0, (-0.55, 2.58, 1.94), (-0.60, 1.5, 1.60), c.t1 - c.t0)


# ================================================================ Tag 35
@shot("02a_tag35", "buero", lambda T: T.S("p02") - 0.05, hq=True)
def s02a(c):
    """Die Aufzugtüren gehen auf: du."""
    raum(c)
    for n, s_ in (("l", -1), ("r", 1)):
        c.schieb(f"lift_{n}", [(c.t0 - 0.1, (s_ * 0.52, S.Y0 - 0.02, 0)), (c.t0 + 0.42, (s_ * 1.09, S.Y0 - 0.02, 0))])
    g = figur(c, "Gamer", (0.0, S.Y0 - 0.75), 180, look="cam", arm="stehen", augen="halb", mund="normal", braue="neutral")
    g.blink_off = True
    t = c.W("p02", 1)
    g.zwinker += [(t + 0.25, t + 0.5, 0), (t + 0.7, t + 0.95, 1)]
    g.eyes(c.W("p02", 3), "riesig", 0.1)
    p = auge(c, "Gamer")
    c.pov.at(c.t0, (0.16, p.y + 1.42, p.z + 0.03), (0.0, p.y, p.z - 0.10), 0.01, lens=28)
    c.pov.at(c.t0, (0.12, p.y + 1.12, p.z + 0.03), (0.0, p.y, p.z - 0.095), c.t1 - c.t0)
    c.pov.tilt(c.t0, -4, 0.01)
    c.pov.tilt(c.t0, 3, c.t1 - c.t0)


@shot("02b_buero", "buero", lambda T: T.W("p02", 4) - 0.04, hq=True)
def s02b(c):
    """Quer durchs Büro, alle Köpfe drehen sich."""
    raum(c)
    v, y0 = 2.0, -5.3
    g = figur(c, "Gamer", (0.05, y0), 180, look="cam", arm="stehen", augen="halb", mund="normal")
    lauf(c, g, v, 1.05)
    fahrt(c, 180, v)
    for k, x, y, r in ((0, -1.62, -3.3, 120), (6, 1.60, -2.6, -110), (7, -1.55, -0.9, 110), (3, 1.55, -0.7, -120)):
        f = figur(c, f"K{k}", (x, y), r, arm=("huefte", "becher") if k in (0, 3) else "stehen", augen="wach", braue="skeptisch", mund="normal", look=(0.05, y0, 1.6))
        f.look(c.t0 + 0.1, (0.05, y0 + v * (c.t1 - c.t0), 1.6), c.t1 - c.t0)
    c.pov.at(c.t0, (0.42, y0 + 2.55, 1.35), (0.02, y0, 1.18), 0.01, lens=23)
    c.pov.at(c.t0, (0.36, y0 + 2.15, 1.35), (0.02, y0, 1.22), c.t1 - c.t0)


@shot("02c_stuhl", "buero", lambda T: T.W("p02", 6) - 0.04, fx=["punch"])
def s02c(c):
    """Der dickste Stuhl der Firma. Du davor, ganz klein."""
    raum(c)
    g = figur(c, "Gamer", (SX - 1.02, SY + 0.05), 62, look=(SX - 0.2, SY + 0.2, 1.9), arm="stehen", augen="riesig", mund="schock", braue="schreck")
    g.blink_off = True
    g.look(c.W("p02", 8), "cam", 0.18)
    g.mund(c.W("p02", 8), "grinsen", 0.15)
    g.look(c.W("p02", 10), (SX, SY, 1.3), 0.18)
    g.arm(c.W("p02", 9), "beide", "jubel", 0.25)
    c.pov.at(c.t0, (0.95, 0.74, 1.62), (1.14, 3.1, 1.36), 0.01, lens=21)
    c.pov.at(c.t0, (1.02, 1.00, 1.58), (1.16, 3.1, 1.38), c.t1 - c.t0)


@shot("02d_dreht", "buero", lambda T: T.W("p02", 11) - 0.04, hq=True)
def s02d(c):
    """Karussell auf dem Chefsessel."""
    raum(c, sessel=False)
    g = thron(c, arm="jubel", augen="riesig", mund="grinsen", look=None)
    d = c.t1 - c.t0
    ende = c.t1 - 0.35
    def w(t):
        u = max(0.0, min(1.0, (t - c.t0) / (ende - c.t0)))
        return -720 * (1 - (1 - u) ** 1.7)
    g.drehen = w
    c.dreh("sessel", 2, [(c.t0 + 0.05 * j, w(c.t0 + 0.05 * j)) for j in range(int(d / 0.05) + 3)], "linear")
    g.follow = lambda t: V((-math.sin(math.radians(w(t))) * -0.06 * 0, 0, 0))
    g.arm(ende - 0.05, "beide", "verschraenkt", 0.25)
    g.look(ende - 0.1, "cam", 0.15)
    wirbel(c, 10, c.t0 + 0.1, (SX, SY - 0.7, 0.95), v=(0.6, 1.8), seed=8)
    c.pov.at(c.t0, (SX - 0.05, 0.72, 1.62), (SX, SY, 1.18), 0.01, lens=23)
    c.pov.at(c.t0, (SX, 0.98, 1.58), (SX, SY, 1.22), d)


# ================================================================ „Sie sind zu spät!“
@shot("03_spaet", "buero", lambda T: T.S("c01") - 0.07, fx=["punch"], hq=True)
def s03(c):
    raum(c, sessel=False)
    f = boss(c, (-0.60, 1.12), 158, stempel=False, look="cam", arm=("uhr_halten", "uhr_tippen"), augen="wach", braue="boese", mund="normal")
    c.wackel("Boss_ellbogen_r", 0, c.t0, c.t1, 9, 5.0)
    f.bend(c.t0, (6, 0), 0.01)
    kollegen(c, ((1, -1.55, -0.55, 168), (5, 0.35, -0.65, 178)), look=(-0.6, 1.1, 1.6), arm="kopf_schutz", augen="riesig", braue="schreck")
    c.pov.at(c.t0, (0.28, 3.00, 1.56), (-0.80, 1.0, 1.54), 0.01, lens=27)     # er steht links, rechts ist Platz für die Blase
    c.pov.at(c.t0, (0.16, 2.70, 1.56), (-0.78, 1.0, 1.56), c.t1 - c.t0)


# ================================================================ „Und du sagst: Sie sind gefeuert.“
@shot("04a_sagst", "buero", lambda T: T.S("p03") - 0.05, hq=True)
def s04a(c):
    raum(c, sessel=False)
    g = thron(c, look="cam", arm=("bauch", "zeigzettel"), augen="halb", braue="boese", mund="normal")
    c.halte("Gamer_s", "r", "objekt", name="stempel", loc=(0, -0.03, -0.06), rot=(150, 0, 0))
    g.mund(c.W("p03", 2), "grinsen", 0.15)
    c.pov.at(c.t0, (SX + 0.10, 1.22, 1.45), (SX, SY, 1.26), 0.01, lens=25)
    c.pov.at(c.t0, (SX + 0.06, 1.42, 1.42), (SX, SY, 1.28), c.t1 - c.t0)


@shot("04b_stempel", "buero", lambda T: T.W("p03", 3) - 0.04, fx=["punch"], hq=True)
def s04b(c):
    """Mit den Augen des Chefs: Der Stempel kommt."""
    raum(c, sessel=False)
    x, y = 0.55, 2.95
    c.schieb("sessel", [(c.t0, (x + 0.10, y, 0))])
    c.dreh("sessel", 2, [(c.t0, -90)])
    g = figur(c, "Gamer", (x, y), -90, z=0.72, look="cam", arm=("huefte", "stempel_rauf"), mund="grinsen", augen="riesig", braue="boese")
    g.blink_off = True
    t = c.W("p03", 5)                                       # „gefeuert“: Schlag
    c.halte("Gamer", "r", "objekt", name="stempel_v", welt=dict(vorn="kamera", griff=(0, 0.17, 0), t=t + 0.08))
    g.arm(t - 0.08, "r", "stoss", 0.16)
    g.bend(t - 0.08, (26, 0), 0.16)
    c.pov.at(c.t0, (x - 1.32, y - 0.02, 1.80), (x, y - 0.02, 2.24), 0.01, lens=23)
    c.pov.at(c.t0, (x - 1.26, y - 0.02, 1.80), (x, y - 0.02, 2.22), max(0.1, t - c.t0))
    c.pov.at(t - 0.02, (-0.86, 3.120, 1.93), (0.60, 3.120, 1.93), 0.10)      # die Stempelplatte füllt genau die Bildmitte
    c.pov.at(t + 0.09, (-0.78, 3.120, 1.93), (0.60, 3.120, 1.93), 0.06)
    g.arm(t + 0.17, "r", "stempel_rauf", 0.20)               # zurückziehen: Der rote Abdruck (Schnitt) bleibt auf dem Bild
    g.bend(t + 0.17, (4, 0), 0.20)
    c.pov.at(t + 0.17, (x - 1.16, y - 0.02, 1.84), (x, y - 0.02, 2.24), 0.20)


# ================================================================ Er geht, alle klatschen
@shot("05a_pflanze", "buero", lambda T: T.S("p04") - 0.05, hq=True)
def s05a(c):
    raum(c)
    v, y0 = 0.95, -0.75
    f = boss(c, (0.05, y0), 0, pflanze=True, look="cam", arm="dosen_tragen", augen="hundeblick", braue="schreck", mund="normal")
    lauf(c, f, v, 0.8)
    arm_ruhig(f, "l")
    arm_ruhig(f, "r")
    fahrt(c, 0, v)
    for k, x, yy, r in ((1, -1.45, -0.55, 60), (5, 1.45, -0.45, -60), (4, -1.5, -2.2, 90), (6, 1.5, -2.1, -90)):
        h = figur(c, f"K{k}", (x, yy), r, arm="stehen", augen="riesig", mund="schock", braue="schreck", look=(0.05, y0, 1.6))
        h.look(c.t0 + 0.05, (0.05, y0 - v * (c.t1 - c.t0), 1.6), c.t1 - c.t0)
    c.pov.at(c.t0, (-0.30, y0 - 2.25, 1.42), (0.0, y0, 1.30), 0.01, lens=24)
    c.pov.at(c.t0, (-0.26, y0 - 1.95, 1.42), (0.0, y0, 1.32), c.t1 - c.t0)


@shot("05b_geht", "buero", lambda T: T.W("p04", 4) - 0.04)
def s05b(c):
    """Im Aufzug: Die Türen gehen zu, die Pflanze guckt noch raus."""
    raum(c)
    f = boss(c, (0.0, S.Y0 - 0.72), 180, pflanze=True, look="cam", arm="dosen_tragen", augen="hundeblick", braue="schreck", mund="normal")
    for n, s_ in (("l", -1), ("r", 1)):
        c.schieb(f"lift_{n}", [(c.t0 + 0.05, (s_ * 0.98, S.Y0 - 0.02, 0)), (c.t1 - 0.04, (s_ * 0.44, S.Y0 - 0.02, 0))], "linear")
    c.pov.at(c.t0, (0.10, S.Y0 + 2.15, 1.42), (0.0, S.Y0 - 0.7, 1.34), 0.01, lens=26)
    c.pov.at(c.t0, (0.08, S.Y0 + 2.0, 1.42), (0.0, S.Y0 - 0.7, 1.36), c.t1 - c.t0)


REIHE = ((0, -1.25, -2.35, -12), (1, -0.45, -2.75, -4), (2, 0.45, -2.70, 6), (4, 1.25, -2.30, 14), (5, -1.0, -1.35, -8), (6, 1.0, -1.35, 8), (7, -1.85, -1.75, -20), (3, 1.85, -1.75, 20))


@shot("05c_still", "buero", lambda T: T.W("p04", 6) - 0.04)
def s05c(c):
    """Stille. Alle schauen sich an."""
    raum(c)
    fs = kollegen(c, REIHE, look="cam", arm="stehen", augen="wach", braue="skeptisch")
    for j, f in enumerate(fs):
        x, y = REIHE[j][1:3]
        f.look(c.t0 + 0.12 + 0.05 * (j % 3), (x + (1.4 if j % 2 else -1.4), y - 0.5, 1.6), 0.2)
    fs[1].look(c.t0 + 0.55, "cam", 0.2)
    c.pov.at(c.t0, (0.0, -5.95, 1.50), (0.0, -1.8, 1.22), 0.01, lens=23)
    c.pov.at(c.t0, (0.0, -5.70, 1.50), (0.0, -1.8, 1.22), c.t1 - c.t0)


@shot("05d_klatschen", "buero", lambda T: T.W("p04", 10) - 0.04, fx=["punch"], hq=True)
def s05d(c):
    """Dann der Jubel."""
    raum(c)
    fs = kollegen(c, REIHE, look="cam", mund="grinsen", augen="wach", braue="neutral")
    for j, f in enumerate(fs):
        klatscht(f, c.t0, c.t1, takt=0.25 + 0.012 * (j % 3), phase=0.03 * j)
        if j in (1, 3, 6):
            f.arm(c.t0 + 0.75, "beide", "jubel", 0.2)
        c.huepf(f"K{REIHE[j][0]}_root", c.t0, c.t1, 0.05 + 0.02 * (j % 3), 1.9 + 0.1 * j)
    regen(c, "konfetti", S.N_KONFETTI, c.t0 - 0.4, (-1.8, 1.8, -3.9, -1.2), v=1.1, hoch=3.1)
    c.pov.at(c.t0, (0.0, -5.70, 1.46), (0.0, -1.8, 1.22), 0.01, lens=23)
    c.pov.at(c.t0, (0.0, -5.25, 1.44), (0.0, -1.8, 1.24), c.t1 - c.t0)
    c.pov.shake = 1.3


# ================================================================ Urlaub, Geld, Pizza
@shot("06a_urlaub", "buero", lambda T: T.S("p05") - 0.05, fx=["punch"], hq=True)
def s06a(c):
    raum(c)
    plan = ((1, -0.62, -2.9, -6), (5, 0.12, -3.15, 0), (4, 0.84, -2.85, 8), (7, -1.25, -2.2, -10), (2, 1.45, -2.1, 14))
    fs = kollegen(c, plan, look="cam", mund="grinsen", arm="jubel", augen="wach")
    for j in range(4):
        k = plan[j][0]
        c.halte(f"K{k}", "kopf", "objekt", name=f"hut_{j}", loc=(0, 0.01, 0.285), rot=(-8, 4 * (-1) ** j, 0))
    for j in range(2):
        k = plan[(0, 2)[j]][0]
        c.halte(f"K{k}", "torso", "objekt", name=f"ring_{j}", loc=(0, -0.01, 0.10), rot=(6, 0, 30))
    fs[1].arm(c.t0, "beide", "posen", 0.01)
    for j, f in enumerate(fs):
        c.huepf(f"K{plan[j][0]}_root", c.t0, c.t1, 0.09, 2.0 + 0.13 * j)
    c.pov.at(c.t0, (0.10, -5.05, 1.30), (0.10, -2.4, 1.32), 0.01, lens=23)
    c.pov.at(c.t0, (0.10, -4.75, 1.28), (0.10, -2.4, 1.34), c.t1 - c.t0)


@shot("06b_geld", "buero", lambda T: T.WE("p05", 3) + 0.08, hq=True)
def s06b(c):
    """Geldregen vom Chefsessel."""
    raum(c, sessel=False)
    x, y = SX, SY
    c.schieb("sessel", [(c.t0, (x, y + 0.08, 0))])
    g = figur(c, "Gamer", (x, y - 0.02), 0, z=0.72, look="cam", arm="jubel", mund="grinsen", augen="riesig")
    c.huepf("Gamer_root", c.t0, c.t1, 0.06, 2.2)
    regen(c, "geld", S.N_GELD, c.t0 - 0.5, (x - 1.0, x + 1.0, y - 1.5, y + 0.1), v=1.5, hoch=3.4, seed=6)
    c.pov.at(c.t0, (x - 0.10, 0.80, 1.35), (x, y, 1.72), 0.01, lens=21)
    c.pov.at(c.t0, (x - 0.06, 0.95, 1.32), (x, y, 1.74), c.t1 - c.t0)


@shot("06c_pizza", "buero", lambda T: T.W("p05", 7) - 0.06, fx=["punch"], hq=True)
def s06c(c):
    """Ein Pizzaturm auf zwei Armen wächst, bis vom Kollegen nur noch die Haare zu sehen sind. Dann lugt er vorbei."""
    raum(c)
    px, py = 0.05, -3.25
    f = figur(c, "K4", (px, py + 0.44), 0, look="cam", arm=("turm_l", "turm_r"), mund="grinsen", augen="riesig", braue="schreck", schwank=0)
    for k in range(S.N_PIZZA):
        t = c.t0 - 0.42 + 0.078 * k
        z, dx = 1.055 + 0.0625 * k, 0.016 * ((k * 7) % 5 - 2)
        c.schieb(f"pizza_{k}", [(t, (px + dx, py, z + 1.9)), (t + 0.18, (px + dx, py, z))], "in")
        c.dreh(f"pizza_{k}", 2, [(c.t0, (-9, 6, -3, 11, -6, 3, 8, -11, 2, -7, 5, -4)[k])])
        c.skal(f"pizza_{k}", [(c.t0 - 1, 1.14)])
    t = c.t0 - 0.42 + 0.078 * 11 + 0.24
    f.bend(t, (2, 15), 0.16)
    for k, x, y, r in ((0, 0.86, -2.75, -34), (1, -0.80, -2.70, 34)):
        h = figur(c, f"K{k}", (x, y), r, look=(px, py, 1.5), arm="jubel", mund="grinsen", augen="riesig")
        c.huepf(f"K{k}_root", c.t0, c.t1, 0.07, 2.1 + 0.2 * k)
    c.pov.at(c.t0, (0.05, -5.20, 1.42), (0.05, -3.0, 1.34), 0.01, lens=25)
    c.pov.at(c.t0, (0.05, -4.98, 1.40), (0.05, -3.0, 1.36), c.t1 - c.t0)


def getragen(c, y0, v, **kw):
    """Vier Kollegen tragen den Sessel mit dir über den Köpfen den Gang entlang (Blick −Y)."""
    h = 1.50
    kw.setdefault("arm", "jubel")
    g = thron(c, pos=(0.0, y0), rot=0, z=h, v=v, **kw)
    c.wackel("sessel", 1, c.t0 - 1, c.t1 + 1, 2.0, 1.1)
    fs = []
    for k, dx, dy in ((1, -0.47, -0.42), (4, 0.47, -0.42), (6, -0.47, 0.42), (3, 0.47, 0.42)):
        f = figur(c, f"K{k}", (dx, y0 + dy), 0, look="cam", arm="pokal", mund="grinsen", augen="wach")
        if v:
            lauf(c, f, v, 0.9)
            arm_ruhig(f, "l")
            arm_ruhig(f, "r")
        fs.append(f)
    return g, fs


@shot("06d_tragen", "buero", lambda T: T.W("p05", 10) - 0.04, fx=["punch"], hq=True)
def s06d(c):
    raum(c, sessel=False, wimpel=(1.3, None))
    v, y0 = 1.0, -1.5
    g, fs = getragen(c, y0, v, look="cam", mund="grinsen", augen="riesig")
    for j, (k, x, y, r) in enumerate(((0, -1.55, -2.5, 60), (5, 1.55, -2.3, -60), (7, -1.6, -3.9, 70), (2, 1.6, -3.9, -70))):
        f = figur(c, f"K{k}", (x, y), r, look=(0, y - 0.3, 2.2), mund="grinsen", augen="wach")
        klatscht(f, c.t0, c.t1, phase=0.05 * j)
    regen(c, "konfetti", S.N_KONFETTI, c.t0 - 0.5, (-1.5, 1.5, -5.0, -1.8), v=0.9, hoch=3.1, seed=12, mitte_frei=0.55)
    fahrt(c, 0, v)
    c.pov.at(c.t0, (-0.35, y0 - 3.05, 1.05), (0.0, y0, 1.74), 0.01, lens=22)
    c.pov.at(c.t0, (0.32, y0 - 2.95, 1.05), (0.0, y0, 1.76), c.t1 - c.t0)


# ================================================================ „Wer ist das eigentlich?“
@shot("07_wer", "buero", lambda T: T.S("k01") - 0.07, hq=True)
def s07(c):
    """Vorn flüstert eine Kollegin, hinten schwebst du durchs Bild."""
    raum(c, sessel=False, wimpel=(1.35, None))
    getragen(c, -0.9, 0.0, look="cam", mund="grinsen", augen="riesig")
    a = figur(c, "K0", (-0.26, -3.55), 28, look="cam", arm=("stehen", "fluestern"), augen="wach", braue="skeptisch", mund="normal")
    b = figur(c, "K5", (0.56, -3.35), -14, look=(-0.3, -3.5, 1.6), augen="wach", braue="neutral", mund="grinsen")
    klatscht(b, c.t0, c.W("k01", 2))
    b.look(c.W("k01", 2), "cam", 0.2)
    b.brow(c.W("k01", 2), "schreck", 0.15)
    b.mund(c.W("k01", 2), "normal", 0.12)
    c.pov.at(c.t0, (0.10, -5.25, 1.52), (0.05, -3.2, 1.50), 0.01, lens=27)
    c.pov.at(c.t0, (0.08, -5.05, 1.52), (0.05, -3.2, 1.51), c.t1 - c.t0)


# ================================================================ „Gute Frage …“
@shot("08a_frage", "buero", lambda T: T.S("p06") - 0.05, hq=True)
def s08a(c):
    raum(c, sessel=False)
    g = thron(c, pos=(0.0, -2.2), rot=0, z=0.0, look="cam", arm="jubel", augen="riesig", mund="grinsen", braue="neutral", schwank=0)
    g.blink_off = True
    t = c.t0 + 0.30
    g.mund(t, "normal", 0.12)
    g.brow(t, "skeptisch", 0.12)
    g.arm(t, "beide", "sitzen", 0.35)
    c.pov.at(c.t0, (0.05, -4.05, 1.58), (0.0, -2.2, 1.44), 0.01, lens=30)
    c.pov.at(c.t0, (0.03, -3.65, 1.56), (0.0, -2.2, 1.45), c.t1 - c.t0)


@shot("08b_nicht", "buero", lambda T: T.W("p06", 2) - 0.04, hq=True)
def s08b(c):
    """Alle hören auf zu klatschen und starren dich an."""
    raum(c, sessel=False)
    g = thron(c, pos=(0.0, -1.7), rot=0, z=0.0, look="cam", arm="sitzen", augen="wach", mund="normal", braue="skeptisch", schwank=1)
    t = c.W("p06", 6)
    plan = ((1, -0.98, -2.15, 60), (4, 1.00, -2.15, -60), (0, -1.15, -1.25, 75), (6, 1.18, -1.25, -75), (5, -0.72, -0.62, 20), (7, 0.74, -0.62, -20))
    for j, (k, x, y, r) in enumerate(plan):
        f = figur(c, f"K{k}", (x, y), r, look=(0, -1.75, 1.45), mund="normal", augen="wach", braue="skeptisch")
        klatscht(f, c.t0, c.t0 + 0.35, phase=0.03 * j)
        f.arm(c.t0 + 0.55 + 0.03 * j, "beide", "stehen" if j % 2 else "huefte", 0.25)
    g.look(c.W("p06", 4), (-1.2, -2.4, 1.6), 0.2)
    g.look(c.W("p06", 5), (1.2, -2.4, 1.6), 0.2)
    g.look(t, "cam", 0.2)
    c.pov.at(c.t0, (0.0, -4.55, 1.50), (0.0, -1.6, 1.22), 0.01, lens=23)
    c.pov.at(c.t0, (0.0, -4.25, 1.50), (0.0, -1.6, 1.24), c.t1 - c.t0)


@shot("08c_klo", "buero", lambda T: T.W("p06", 7) - 0.04, fx=["punch"], hq=True)
def s08c(c):
    """Direkt neben dem Chefbüro: das WC. Alle klatschen wieder."""
    raum(c, sessel=True, wc=88)
    t = c.W("p06", 10)
    x = WCX
    g = figur(c, "Gamer", (x + 0.62, -0.60), 207, look=(x, 3, 1.5), arm="bauch", augen="riesig", mund="normal", braue="schreck")
    weg = V((-0.62, 1.02, 0))
    d = max(0.3, t - 0.10 - c.t0)
    g.gang = 1.3
    g.move(c.t0 - 0.5, c.t0 + d, g.base_pos, walk=True)
    g.follow = lambda s: weg * AN.smooth(c.t0 - 0.15, c.t0 + d, s)
    g.look(t - 0.20, "cam", 0.18)
    g.drehen = lambda s: 125 * AN.smooth(t - 0.20, t + 0.06, s)
    g.mund(t - 0.05, "grinsen", 0.12)
    g.brow(t - 0.05, "neutral", 0.12)
    g.arm(t - 0.05, "beide", "jubel", 0.2)
    for j, (k, xx, y, r) in enumerate(((0, -3.95, -0.45, 120), (1, -1.28, -0.62, 205), (5, -0.62, -0.35, 225), (4, -4.25, 0.05, 110))):
        f = figur(c, f"K{k}", (xx, y), r, look=(x, 0.2, 1.5), mund="grinsen", augen="wach")
        klatscht(f, c.t0, c.t1, phase=0.05 * j)
    regen(c, "konfetti", 30, c.t0 - 0.5, (x - 1.0, x + 1.8, -1.2, 0.4), v=0.9, hoch=3.0, seed=4)
    c.pov.at(c.t0, (-1.05, -3.25, 1.52), (-2.42, 0.6, 1.55), 0.01, lens=21)
    c.pov.at(c.t0, (-1.18, -2.90, 1.52), (-2.48, 0.6, 1.57), c.t1 - c.t0)
