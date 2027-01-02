"""Einstellungen für „Mit dem Staubsauger Gassi“.

Bildidee: Du führst den Saugroboter wie einen Hund aus, und er benimmt sich auch so: zieht an der Leine, frisst alles, macht ein Häufchen.
Der echte Dackel sitzt zu Hause zufrieden auf der Ladestation.
"""
from regie import *
from regie import SHOTS                                     # noqa: F401
import set_gassi as S

SPRECHER.update({"frau": ("Frau",), "mama": ("Mama",)})
SEEDS = {"Frau": 4, "Mama": 6, "Oma": 2, "Opa": 9, "Kind": 7, "Kind2": 11}
SETLOOK = {"park": dict(bg="#4c8ede", light=(0.45, -0.5, 0.75), shadow=0.24, licht="kamera"),
           "flur": dict(bg="#d9c9a8", light=(0.45, -0.5, 0.75), shadow=0.26, licht="kamera")}
BX, BY = S.BAUM


# ---------------------------------------------------------------- Der „Hund“
def takt(c):
    t, out = c.t0 - 1 / 30, []
    while t <= c.t1 + 2 / 30:
        out.append(t)
        t += 1 / 30
    return out


def hund(c, pos, rot, zittern=0.7):
    """Saugroboter fährt: pos(t) -> (x, y[, z]), rot = Grad oder fn(t). Gibt den Leinenpunkt hinten am Halsband zurück."""
    r = rot if callable(rot) else (lambda t: rot)
    p = lambda t: V((pos(t)[0], pos(t)[1], pos(t)[2] if len(pos(t)) > 2 else 0.015))
    c.schieb("sauger", [(t, tuple(p(t))) for t in takt(c)], "linear")
    c.dreh("sauger", 2, [(t, r(t)) for t in takt(c)], "linear")
    c.dreh("sauger_buerste", 2, [(c.t0 - 0.1, 0), (c.t1 + 0.1, 2400 * (c.t1 - c.t0 + 0.2))], "linear")
    if zittern:
        c.wackel("sauger", 1, c.t0 - 1, c.t1 + 1, zittern, 14.5)
    return lambda t: p(t) - vorn(r(t)) * 0.225 + V((0, 0, 0.085))


def an_der_leine(c, g, punkt, seite="r", durchhang=0.03):
    """Leine von deiner Hand zum Halsband (erst aufrufen, wenn du fertig gestellt bist)."""
    seil(c, "leine", lambda t: hand_ort(g, seite, t), punkt, n=S.N_LEINE, durchhang=durchhang)


def pudel(c, pos, rot, hand=None):
    c.schieb("pudel", [(c.t0, (pos[0], pos[1], 0.015))])
    c.dreh("pudel", 2, [(c.t0, rot)])
    c.wackel("pudel_schwanz", 1, c.t0 - 1, c.t1 + 1, 26, 4.0)
    if hand:
        hals = V((pos[0], pos[1], 0.0)) + vorn(rot) * 0.19 + V((0, 0, 0.49))
        seil(c, "pleine", hand, lambda t: hals, n=S.N_PLEINE, durchhang=0.10)


def frau(c, pos, rot, mit_hund=None, **kw):
    kw.setdefault("arm", ("huefte", "geben"))
    f = figur(c, "Frau", pos, rot, **kw)
    if mit_hund:
        pudel(c, mit_hund[:2], mit_hund[2], hand=lambda t: hand_ort(f, "r", t))
    return f


def gischt(c, punkt, n=S.N_SCHNEE, v=2.2, seed=5, zurueck=0.0, hoch=1.6):
    """Schnee spritzt an einem bewegten Punkt hoch: jedes Stück fliegt 0,4 s, dann von vorn."""
    rnd = random.Random(seed)
    d = 0.42
    for k in range(n):
        keys, t = [], c.t0 - d * (k / n) - 0.05
        while t < c.t1 + 0.1:
            p0 = V(punkt(t))
            w = V((rnd.uniform(-0.7, 0.7) * v * 0.5 - zurueck, rnd.uniform(-0.9, 0.5) * v * 0.6, rnd.uniform(0.5, 1.0) * hoch))
            for j in range(5):
                u = d * j / 4.001
                q = p0 + w * u + V((0, 0, -5.0 * u * u))
                keys.append((t + u, (q.x, q.y, max(-0.05, q.z))))
            t += d
        c.schieb(f"schnee_{k}", keys, "linear")


def park(c):
    c.gezeigt.add("rammbaum")


def gaffer(c, plan):
    """Spaziergänger am Rand: (Name, x, y, rot, Arme)"""
    for nm, x, y, r, arm in plan:
        figur(c, nm, (x, y), r, look="cam", arm=arm, mund="schock", augen="riesig", braue="schreck", schwank=1.0)


# ================================================================ Refrain: Er zieht an der Leine
@shot("01a_high", "park", lambda T: 0.0, fx=["refrain"], hq=True)
def s01a(c):
    park(c)
    v, xs = 1.7, -3.2
    g = figur(c, "Gamer", (xs - 1.75, 0.04), 90, look="cam", arm=("huefte", "leine"), mund="grinsen", augen="riesig", braue="neutral", bend=(-12, 0))
    g.blink_off = True
    lauf(c, g, v, 1.7)
    arm_ruhig(g, "l")
    arm_ruhig(g, "r")
    refrain_schlag(c, g, c.W("p01", 4))
    schlenker = lambda t: 0.10 * math.sin(2 * math.pi * 0.9 * (t - c.t0))
    hals = hund(c, lambda t: (xs + v * (t - c.t0), 0.02 + schlenker(t)), lambda t: 90 + 9 * math.cos(2 * math.pi * 0.9 * (t - c.t0)), zittern=1.2)
    an_der_leine(c, g, hals)
    figur(c, "Oma", (-3.5, 1.02), 20, look=(xs, 0, 0.1), arm="kopf_schutz", mund="schock", augen="riesig", braue="schreck")
    figur(c, "Kind", (-4.6, 1.02), 30, look=(xs, 0, 0.1), arm=("stehen", "zeigen"), mund="grinsen", augen="riesig")
    figur(c, "Opa", (-4.3, -1.15), 160, look=(xs, 0, 0.1), arm="huefte", mund="schock", augen="riesig", braue="skeptisch")
    fahrt(c, 90, v)
    c.pov.at(c.t0, (xs + 1.24, -0.34, 0.46), (xs - 0.9, 0.05, 0.36), 0.01, lens=22)
    c.pov.at(c.t0, (xs + 1.06, -0.28, 0.44), (xs - 0.9, 0.05, 0.42), c.t1 - c.t0)
    c.pov.shake = 1.2


@shot("01b_gassi", "park", lambda T: T.W("p01", 5) - 0.04, fx=["punch"], hq=True)
def s01b(c):
    """Von der Seite: Er zieht dich wie ein Schlittenhund über den Weg, die Badelatschen rutschen."""
    park(c)
    v, x0 = 3.1, -5.9
    g = figur(c, "Gamer", (x0, 0.0), 90, look="cam", arm="leine", mund="schock", augen="riesig", braue="schreck", schwank=3)
    g.kipp(c.t0 - 1, (-21, 0), 0.01)
    mit(c, g, 90, v)
    hals = hund(c, lambda t: (x0 + 1.62 + v * (t - c.t0), 0.05 * math.sin(7 * t)), 90, zittern=1.6)
    an_der_leine(c, g, hals, durchhang=0.01)
    gischt(c, lambda t: (x0 + 0.05 + v * (t - c.t0), -0.05, 0.05), zurueck=1.4)
    frau(c, (-3.6, 1.05), 10, look=(x0 + 2, 0, 0.9), arm="kopf_schutz", mund="schock", augen="riesig", braue="schreck")
    figur(c, "Opa", (1.4, 1.05), -20, look=(x0 + 2, 0, 0.9), arm=("stehen", "zeigen"), mund="schock", augen="riesig", braue="schreck")
    figur(c, "Kind2", (-1.3, 1.0), 0, look=(x0 + 2, 0, 0.6), arm="jubel", mund="grinsen", augen="riesig")
    fahrt(c, 90, v)
    c.pov.at(c.t0, (x0 + 0.62, -4.20, 0.98), (x0 + 0.60, 0.2, 0.62), 0.01, lens=24)
    c.pov.at(c.t0, (x0 + 0.66, -3.90, 0.94), (x0 + 0.62, 0.2, 0.66), c.t1 - c.t0)
    c.pov.shake = 1.5


# ================================================================ Tag 35
@shot("02a_tag35", "park", lambda T: T.S("p02") - 0.05, hq=True)
def s02a(c):
    park(c)
    g = figur(c, "Gamer", (-2.0, 0.1), 0, look="cam", augen="halb", mund="normal", arm=("stehen", "leine"))
    t = c.W("p02", 1)
    g.zwinker += [(t + 0.25, t + 0.47, 0), (t + 0.65, t + 0.87, 1)]
    g.eyes(c.W("p02", 3), "wach", 0.10)
    g.mund(c.W("p02", 3), "grinsen", 0.15)
    p = auge(c, "Gamer")
    c.pov.at(c.t0, (p.x + 0.20, p.y - 1.00, p.z + 0.02), (p.x, p.y, p.z - 0.085), 0.01, lens=30)
    c.pov.at(c.t0, (p.x + 0.15, p.y - 0.84, p.z + 0.03), (p.x, p.y, p.z - 0.085), c.t1 - c.t0)
    c.pov.tilt(c.t0, -4, 0.01)
    c.pov.tilt(c.t0, 4, c.t1 - c.t0)


def auf_dem_arm(c, g, x, y, zittern):
    """Du hältst ihn wie einen Welpen waagerecht vor dir: Von vorn sieht man, wie flach er ist."""
    c.schieb("sauger", [(c.t0, (x, y - 0.62, 1.10))])
    c.dreh("sauger", 2, [(c.t0, 0)])
    c.dreh("sauger_buerste", 2, [(c.t0 - 0.1, 0), (c.t1 + 0.1, 1500 * (c.t1 - c.t0 + 0.2))], "linear")
    if zittern:
        for nm, achse, amp, f in (("sauger", 1, 4.5, 14.5), ("sauger", 0, 3.0, 12.3), ("Gamer_ellbogen_l", 0, 2.6, 14.5), ("Gamer_ellbogen_r", 0, 2.6, 13.7), ("Gamer_torso", 1, 1.3, 14.1), ("Gamer_kopf", 1, 2.4, 13.1)):
            c.wackel(nm, achse, zittern, c.t1 + 1, amp, f)


@shot("02b_flach", "park", lambda T: T.W("p02", 4) - 0.04, hq=True)
def s02b(c):
    """Auf Augenhöhe: so flach wie ein Pfannkuchen, mit Halsband."""
    park(c)
    x, y = -1.6, 0.25
    g = figur(c, "Gamer", (x, y), 0, look=(x, y - 0.62, 1.15), arm="teller", augen="wach", mund="grinsen", braue="neutral", schwank=0)
    g.look(c.W("p02", 8), "cam", 0.2)
    g.mund(c.W("p02", 8), "normal", 0.12)
    g.brow(c.W("p02", 8), "skeptisch", 0.12)
    auf_dem_arm(c, g, x, y, None)
    c.wackel("Gamer_kopf", 1, c.W("p02", 8), c.t1 + 1, 9, 0.9)
    c.pov.at(c.t0, (x + 0.16, y - 2.35, 1.16), (x, y, 1.14), 0.01, lens=31)
    c.pov.at(c.t0, (x + 0.12, y - 2.05, 1.14), (x, y, 1.18), c.t1 - c.t0)


@shot("02c_brummt", "park", lambda T: T.W("p02", 10) - 0.04, fx=["punch"], hq=True)
def s02c(c):
    """Er brummt, und du brummst mit: Alles zittert, sogar die Locken."""
    park(c)
    x, y = -1.6, 0.25
    g = figur(c, "Gamer", (x, y), 0, look="cam", arm="teller", augen="wach", mund="normal", braue="neutral", schwank=0)
    t = c.W("p02", 12)
    auf_dem_arm(c, g, x, y, c.W("p02", 11))
    g.eyes(t, "riesig", 0.06)
    g.mund(t, "schock", 0.06)
    g.brow(t, "schreck", 0.06)
    c.pov.at(c.t0, (x - 0.16, y - 1.85, 1.16), (x, y, 1.26), 0.01, lens=28)
    c.pov.at(c.t0, (x - 0.12, y - 1.62, 1.14), (x, y, 1.28), c.t1 - c.t0)
    c.pov.shake = 1.5


# ================================================================ „Was ist das denn für eine Rasse?“
@shot("03_rasse", "park", lambda T: T.S("f01") - 0.07, hq=True)
def s03(c):
    park(c)
    f = frau(c, (-1.62, 0.30), 38, mit_hund=(-0.92, -0.42, 88), look=(-0.35, -0.35, 0.1), augen="riesig", braue="skeptisch", mund="normal", bend=(8, 0))
    f.look(c.W("f01", 4), (0.5, 0.2, 1.6), 0.2)
    g = figur(c, "Gamer", (0.55, 0.22), -48, look=(-1.5, 0.2, 1.55), arm=("huefte", "leine"), augen="halb", mund="grinsen")
    hals = hund(c, lambda t: (-0.28, -0.42), -92, zittern=0.9)
    an_der_leine(c, g, hals, durchhang=0.16)
    c.wackel("pudel_kopf", 0, c.t0 - 1, c.t1 + 1, 9, 3.1)
    c.dreh("pudel_kopf", 0, [(c.t0, 34)])
    c.pov.at(c.t0, (-0.56, -3.10, 1.10), (-0.53, 0.2, 0.92), 0.01, lens=25)
    c.pov.at(c.t0, (-0.58, -2.80, 1.08), (-0.55, 0.2, 0.94), c.t1 - c.t0)


# ================================================================ Er frisst alles
@shot("04a_keine", "park", lambda T: T.S("p03") - 0.05, hq=True)
def s04a(c):
    park(c)
    x = 0.55
    g = figur(c, "Gamer", (x, 0.2), -14, look="cam", arm=("zucken", "zucken"), augen="wach", braue="skeptisch", mund="normal")
    t = c.W("p03", 1)
    g.arm(t, "beide", "posen", 0.25)
    g.mund(t, "grinsen", 0.15)
    c.huepf("Gamer_torso", c.t0, c.t0 + 0.45, 0.03, 1.1)
    c.pov.at(c.t0, (x - 0.35, -1.65, 1.42), (x - 0.02, 0.2, 1.26), 0.01, lens=27)
    c.pov.at(c.t0, (x - 0.30, -1.45, 1.42), (x - 0.02, 0.2, 1.30), c.t1 - c.t0)


def futter(c, art, n, bahn, x0, x1, streu, seed=2, dreh=True):
    """Liegt auf dem Weg, bis der Sauger da ist; dann saugt er es ein (bahn(t) -> x des Saugers)."""
    rnd = random.Random(seed)
    for k in range(n):
        x, y = x0 + (x1 - x0) * (k + 0.5) / n + rnd.uniform(-0.05, 0.05), rnd.uniform(-streu, streu)
        t = c.t0
        while t < c.t1 + 0.4 and bahn(t) + 0.24 < x:
            t += 1 / 60
        c.schieb(f"{art}_{k}", [(c.t0 - 0.1, (x, y, 0.035)), (t - 0.13, (x, y, 0.035)), (t - 0.05, (x - 0.05, y * 0.7, 0.10)), (t, (bahn(t) + 0.12, y * 0.35, 0.05))], "linear")
        c.skal(f"{art}_{k}", [(t - 0.05, 1.0), (t + 0.01, 0.001)], "linear")
        if dreh:
            c.dreh(f"{art}_{k}", 2, [(c.t0, rnd.uniform(0, 360)), (t, rnd.uniform(400, 900))], "linear")


@shot("04b_blaetter", "park", lambda T: T.W("p03", 3) - 0.04, fx=["punch"])
def s04b(c):
    park(c)
    v, x0 = 1.9, -0.4
    bahn = lambda t: x0 + v * (t - c.t0)
    hals = hund(c, lambda t: (bahn(t), 0.0), 90, zittern=1.2)
    futter(c, "blatt", S.N_BLATT, bahn, x0 + 0.30, x0 + 0.1 + v * (c.t1 - c.t0), 0.17)
    g = figur(c, "Gamer", (x0 - 1.55, 0.15), 90, look=(x0 + 1, 0, 0.1), arm=("stehen", "leine"), augen="wach", mund="grinsen")
    lauf(c, g, v, 1.8)
    arm_ruhig(g, "r")
    an_der_leine(c, g, hals)
    fahrt(c, 90, v)
    c.pov.at(c.t0, (x0 + 1.25, -1.20, 0.60), (x0 + 0.18, 0.1, 0.14), 0.01, lens=23)
    c.pov.at(c.t0, (x0 + 1.15, -1.05, 0.54), (x0 + 0.20, 0.1, 0.13), c.t1 - c.t0)
    c.pov.shake = 1.2


@shot("04c_boeller", "park", lambda T: T.W("p03", 7) - 0.04, fx=["punch"])
def s04c(c):
    """Die Reste von Silvester: eingesaugt, kurz danach macht es Poff."""
    park(c)
    v, x0 = 1.5, -5.6
    bahn = lambda t: x0 + v * (t - c.t0)
    t_p = c.t0 + 0.24
    hops = lambda t: 0.16 * math.sin(math.pi * min(1.0, max(0.0, (t - t_p) / 0.24)))
    hund(c, lambda t: (bahn(t), 0.0, 0.015 + hops(t)), lambda t: 90 + 14 * math.sin(math.pi * min(1.0, max(0.0, (t - t_p) / 0.24))), zittern=1.2)
    futter(c, "boeller", S.N_BOELLER, bahn, x0 + 0.28, x0 + 0.95, 0.15)
    rnd = random.Random(6)
    for k in range(S.N_STAUB):
        a = 2 * math.pi * k / S.N_STAUB
        keys = [(t_p + 0.08 * j, (bahn(t_p + 0.08 * j) + 0.45 * math.cos(a) * 0.08 * j * 2.2, 0.45 * math.sin(a) * 0.08 * j * 2.2, 0.22 + 0.9 * 0.08 * j + 0.05 * k % 0.1)) for j in range(7)]
        c.schieb(f"staub_{k}", keys, "linear")
        c.skal(f"staub_{k}", [(t_p - 0.02, 0.001), (t_p + 0.06, 0.9), (t_p + 0.35, 1.5), (t_p + 0.6, 0.2)], "linear")
    fahrt(c, 90, v)
    c.pov.at(c.t0, (x0 + 1.25, -0.55, 0.50), (x0 + 0.1, 0.0, 0.16), 0.01, lens=23)
    c.pov.at(c.t0, (x0 + 1.15, -0.50, 0.46), (x0 + 0.1, 0.0, 0.18), c.t1 - c.t0)
    c.pov.stoss(t_p, 0.03, 0.3)


@shot("04d_handschuh", "park", lambda T: T.W("p03", 9) - 0.04, fx=["punch"], hq=True)
def s04d(c):
    """Der halbe Handschuh hängt vorn heraus wie eine Zunge."""
    park(c)
    x, y = 0.2, -0.05
    zieh = lambda t: 0.02 * math.sin(2 * math.pi * 3.2 * (t - c.t0))
    hund(c, lambda t: (x, y + zieh(t)), lambda t: 8 + 5 * math.sin(2 * math.pi * 1.6 * (t - c.t0)), zittern=1.6)
    c.schieb("handschuh", [(t, (x - 0.03, y - 0.235 + zieh(t), 0.012)) for t in takt(c)], "linear")
    c.dreh("handschuh", 2, [(c.t0, 6)])
    c.wackel("handschuh", 2, c.t0 - 1, c.t1 + 1, 11, 3.2)
    g = figur(c, "Gamer", (x - 0.25, y + 1.0), 8, look=(x, y - 0.2, 0.1), arm="huefte", augen="riesig", mund="grinsen", braue="neutral")
    g.look(c.W("p03", 10), "cam", 0.18)
    c.pov.at(c.t0, (x + 0.25, y - 1.55, 0.62), (x - 0.04, y + 0.3, 0.52), 0.01, lens=20)
    c.pov.at(c.t0, (x + 0.20, y - 1.30, 0.56), (x - 0.04, y + 0.3, 0.52), c.t1 - c.t0)


# ================================================================ Das Häufchen
HX, HY = 1.35, -0.15


@shot("05a_haeufchen", "park", lambda T: T.S("p04") - 0.05, hq=True)
def s05a(c):
    """Er wird langsam, wackelt, und fährt weiter. Du schaust so lange diskret in die Luft."""
    park(c)
    t_h = c.W("p04", 4) - 0.02
    def x(t):
        return HX - 0.02 + 0.85 * AN.smooth(t_h, t_h + 0.55, t)
    hals = hund(c, lambda t: (x(t), HY, 0.015), lambda t: 90 + (0 if t > t_h else 7 * math.sin(2 * math.pi * 4.5 * t)), zittern=1.0)
    c.schieb("haeufchen", [(c.t0, (HX - 0.05, HY, 0.015))])
    c.skal("haeufchen", [(t_h - 0.05, 0.001), (t_h + 0.02, 0.55), (t_h + 0.16, 1.25), (t_h + 0.26, 1.0)], "linear")
    g = figur(c, "Gamer", (HX - 0.95, HY + 0.45), 40, look=(HX - 1.6, -2.0, 3.0), arm=("huefte", "leine"), augen="wach", mund="normal", braue="neutral")
    g.look(t_h + 0.18, (HX, HY, 0.1), 0.2)
    g.mund(t_h + 0.25, "schock", 0.12)
    g.eyes(t_h + 0.25, "riesig", 0.1)
    an_der_leine(c, g, hals, durchhang=0.12)
    c.pov.at(c.t0, (HX - 0.05, -3.05, 1.02), (HX - 0.22, 0.1, 0.84), 0.01, lens=25)
    c.pov.at(c.t0, (HX - 0.02, -2.70, 0.96), (HX - 0.22, 0.1, 0.78), c.t1 - c.t0)


@shot("05b_grau", "park", lambda T: T.W("p04", 6) - 0.04, fx=["punch"], hq=True)
def s05b(c):
    """Nahaufnahme: grau, flauschig, staubt noch."""
    park(c)
    c.schieb("haeufchen", [(c.t0, (HX, HY, 0.015))])
    c.skal("haeufchen", [(c.t0, 1.15)])
    for k in range(S.N_STAUB):
        a = 2 * math.pi * k / S.N_STAUB
        c.schieb(f"staub_{k}", [(c.t0 - 0.1, (HX + 0.16 * math.cos(a), HY + 0.10 * math.sin(a), 0.06)), (c.t1 + 0.1, (HX + 0.42 * math.cos(a), HY + 0.3 * math.sin(a), 0.20 + 0.05 * (k % 3)))], "linear")
        c.skal(f"staub_{k}", [(c.t0 - 0.1, 0.25), (c.t0 + 0.3, 0.5), (c.t1 + 0.1, 0.12)])
    g = figur(c, "Gamer", (HX - 0.02, HY + 0.66), 0, look=(HX + 0.04, HY - 0.75, 0.42), arm="stehen", augen="riesig", mund="normal", braue="skeptisch", schwank=0)
    knien(g)
    g.bend(c.t0 - 1, (24, 0), 0.01)
    c.pov.at(c.t0, (HX + 0.12, HY - 1.34, 0.50), (HX, HY + 0.24, 0.66), 0.01, lens=27)
    c.pov.at(c.t0, (HX + 0.07, HY - 1.12, 0.47), (HX, HY + 0.24, 0.66), c.t1 - c.t0)


@shot("05c_weg", "park", lambda T: T.W("p04", 8) - 0.04, hq=True)
def s05c(c):
    """Tüte drüber, wie sich das gehört. Der Hund wartet an der Leine."""
    park(c)
    t = c.W("p04", 11)
    c.schieb("haeufchen", [(c.t0, (HX, HY, 0.015))])
    c.skal("haeufchen", [(c.t0, 1.0), (t - 0.05, 1.0), (t + 0.05, 0.001)], "linear")
    g = figur(c, "Gamer", (HX - 0.58, HY + 0.28), 62, look=(HX, HY, 0.1), arm=("stehen", "streicheln"), augen="wach", mund="normal", braue="neutral", bend=(34, 0))
    knien(g)
    c.halte("Gamer", "r", "objekt", name="tuetchen", loc=(0, -0.02, -0.07), rot=(0, 0, 0))
    g.bend(t - 0.25, (44, 0), 0.2)
    g.bend(t + 0.08, (14, 0), 0.25)
    g.arm(t + 0.08, "r", "zeigzettel", 0.25)
    g.look(t + 0.1, "cam", 0.2)
    g.mund(t + 0.1, "grinsen", 0.15)
    hund(c, lambda s: (HX + 0.62, HY + 0.25), lambda s: -60 + 8 * math.sin(4 * s), zittern=0.9)
    c.pov.at(c.t0, (HX + 0.42, -2.55, 0.86), (HX - 0.10, 0.1, 0.62), 0.01, lens=25)
    c.pov.at(c.t0, (HX + 0.36, -2.25, 0.84), (HX - 0.12, 0.1, 0.66), c.t1 - c.t0)


@shot("05d_gehoert", "park", lambda T: T.W("p04", 12) - 0.04, fx=["punch"], hq=True)
def s05d(c):
    """Stolz mit der Tüte am Eimer, die Frau klatscht."""
    park(c)
    x = -0.75
    g = figur(c, "Gamer", (x + 0.28, 0.85), 6, look="cam", arm=("huefte", "zeigzettel"), augen="wach", mund="grinsen", braue="neutral")
    c.halte("Gamer", "r", "objekt", name="tuetchen", loc=(0, -0.03, -0.07), rot=(180, 0, 0))
    c.wackel("Gamer_ellbogen_r", 0, c.t0 - 1, c.t1 + 1, 6, 2.0)
    f = frau(c, (x - 0.72, 0.95), 24, look=(x + 0.3, 0.8, 1.5), mund="grinsen", augen="wach")
    klatscht(f, c.t0, c.t1)
    pudel(c, (x - 0.98, 0.15), 30)
    c.pov.at(c.t0, (x + 0.12, -2.15, 1.30), (x - 0.12, 0.9, 1.16), 0.01, lens=25)
    c.pov.at(c.t0, (x + 0.12, -1.90, 1.30), (x - 0.12, 0.9, 1.20), c.t1 - c.t0)


# ================================================================ Die rammt er
def am_baum(c, abstand):
    """Sauger auf dem Weg zum Baum: Abstand vor dem Stamm in m (fn(t))."""
    r = heading((BX - 0.85, BY - 1.25), (BX, BY))
    d = vorn(r)
    return hund(c, lambda t: tuple((V((BX, BY, 0.02)) - d * abstand(t))[:2]), r, zittern=1.6), d, r


@shot("06a_baeume", "park", lambda T: T.S("p05") - 0.05, hq=True)
def s06a(c):
    """Auge in Auge mit dem Baum."""
    park(c)
    t = c.W("p05", 4)
    hals, d, r = am_baum(c, lambda s: 0.98 + 0.10 * AN.smooth(t - 0.3, t + 0.1, s))
    g = figur(c, "Gamer", (BX - 1.38, BY - 1.08), 48, look=(BX, BY, 1.0), arm=("huefte", "leine"), augen="halb", mund="normal", braue="skeptisch")
    an_der_leine(c, g, hals, durchhang=0.05)
    g.look(c.W("p05", 3), "cam", 0.2)
    c.pov.at(c.t0, (BX + 0.34, BY - 3.95, 0.86), (BX - 0.84, BY - 0.5, 0.92), 0.01, lens=25)
    c.pov.at(c.t0, (BX + 0.26, BY - 3.62, 0.82), (BX - 0.84, BY - 0.5, 0.94), c.t1 - c.t0)


@shot("06b_rammt", "park", lambda T: T.W("p05", 5) - 0.04, fx=["punch"], hq=True)
def s06b(c):
    """Bonk. Bonk. Bonk. Und dann kommt der Schnee runter."""
    park(c)
    takte = [c.t0 + 0.13 + 0.30 * k for k in range(8)]
    def abstand(s):
        ph = ((s - takte[0]) / 0.30) % 1.0
        return 0.34 + 0.36 * math.sin(math.pi * ph) ** 0.9
    hals, d, r = am_baum(c, abstand)
    for tb in takte:
        c.wackel("rammbaum", 0, tb, tb + 0.26, 2.4, 8)
    gx, gy = BX - 1.02, BY - 0.92
    g = figur(c, "Gamer", (gx, gy), 42, look=(BX, BY, 0.4), arm=("huefte", "leine"), augen="riesig", mund="schock", braue="schreck")
    t_s = takte[1] + 0.10
    t_an = t_s + 0.34
    rnd = random.Random(9)
    for k in range(S.N_SCHNEE):
        a, dx, dy = rnd.uniform(0, 0.28), rnd.gauss(0, 0.20), rnd.gauss(0, 0.20)
        t0 = t_s + a * 0.6
        keys = [(t0 + 0.05 * j, (gx + dx, gy + dy, max(0.04, 3.3 - 9.0 * (0.05 * j) ** 2 * 0.9 - 1.6 * 0.05 * j))) for j in range(14)]
        c.schieb(f"schnee_{k}", [(c.t0, keys[0][1])] + keys, "linear")
        c.skal(f"schnee_{k}", [(c.t0, 1.5)])
    c.halte("Gamer", "kopf", "objekt", name="haube_kopf", loc=(0, 0.01, 0.285), rot=(0, 0, 0))
    c.skal("haube_kopf", [(t_an - 0.02, 0.001), (t_an + 0.05, 1.15), (t_an + 0.16, 1.0)], "linear")
    g.look(t_an - 0.18, "cam", 0.14)
    g.eyes(t_an, "zu", 0.05)
    g.eyes(t_an + 0.22, "leer", 0.1)
    g.mund(t_an + 0.02, "normal", 0.08)
    g.brow(t_an + 0.1, "neutral", 0.1)
    an_der_leine(c, g, hals, durchhang=0.05)
    c.pov.at(c.t0, (BX + 0.45, BY - 3.45, 1.08), (BX - 0.52, BY - 0.5, 1.10), 0.01, lens=23)
    c.pov.at(c.t0, (BX + 0.36, BY - 3.10, 1.10), (BX - 0.60, BY - 0.5, 1.16), c.t1 - c.t0)
    c.pov.shake = 1.3


# ================================================================ Zu Hause
@shot("07_wo", "flur", lambda T: T.S("m01") - 0.07, hq=True)
def s07(c):
    m = figur(c, "Mama", (-0.42, 2.30), 14, look=(0.75, 1.6, 1.5), arm="huefte", augen="wach", braue="skeptisch", mund="normal")
    m.look(c.W("m01", 3), (0.9, 1.5, 0.95), 0.2)
    g = figur(c, "Gamer", (0.92, 1.72), 218, look=(-0.4, 2.3, 1.5), arm="teller", augen="leer", mund="normal")
    c.halte("Gamer", "kopf", "objekt", name="haube_kopf", loc=(0, 0.01, 0.285), rot=(0, 0, 0))
    d = vorn(218)
    c.schieb("sauger", [(c.t0, (0.92 + d.x * 0.62, 1.72 + d.y * 0.62, 1.10))])
    c.dreh("sauger", 2, [(c.t0, 218)])
    c.dreh("sauger_buerste", 2, [(c.t0, 0), (c.t1, 900)], "linear")
    c.pov.at(c.t0, (0.10, -0.75, 1.42), (0.14, 2.3, 1.24), 0.01, lens=24)
    c.pov.at(c.t0, (0.08, -0.45, 1.42), (0.12, 2.3, 1.26), c.t1 - c.t0)


@shot("08a_station", "flur", lambda T: T.S("p06") - 0.05, fx=["punch"], hq=True)
def s08a(c):
    """Schwenk nach unten: Auf der Ladestation sitzt der Dackel und wedelt."""
    dx, dy = S.DOCK
    c.schieb("dackel", [(c.t0, (dx, dy - 0.06, 0.03))])
    c.dreh("dackel", 2, [(c.t0, 38)])
    c.dreh("dackel", 0, [(c.t0, -14)])
    c.wackel("dackel_schwanz", 2, c.t0 - 1, c.t1 + 1, 34, 5)
    c.wackel("dackel_kopf", 1, c.t0 - 1, c.t1 + 1, 9, 1.3)
    m = figur(c, "Mama", (-0.62, 2.62), 40, look=(dx, dy, 0.25), arm="stehen", augen="riesig", braue="schreck", mund="schock")
    g = figur(c, "Gamer", (1.28, 2.42), -42, look=(dx, dy, 0.25), arm=("stehen", "runter_zeigen"), augen="wach", mund="grinsen")
    c.pov.at(c.t0, (dx - 0.02, 0.35, 1.22), (dx - 0.02, dy, 1.05), 0.01, lens=25)
    c.pov.at(c.t0 + 0.12, (dx + 0.02, 1.28, 0.66), (dx, dy, 0.34), 0.60)


@shot("08b_prozent", "flur", lambda T: T.W("p06", 5) - 0.04, fx=["punch"], hq=True)
def s08b(c):
    """Ganz nah: Dackel, grüne Leuchte, achtzig Prozent."""
    dx, dy = S.DOCK
    c.schieb("dackel", [(c.t0, (dx - 0.10, dy - 0.06, 0.03))])
    c.dreh("dackel", 2, [(c.t0, 46)])                        # schräg: man sieht, wie lang er ist
    c.dreh("dackel", 0, [(c.t0, -10)])
    c.dreh("dackel_kopf", 2, [(c.t0, -34)])
    c.wackel("dackel_schwanz", 2, c.t0 - 1, c.t1 + 1, 36, 5)
    c.dreh("dackel_kopf", 1, [(c.t0, 0), (c.t0 + 0.35, 0), (c.t0 + 0.6, 20), (c.t1, 20)])
    c.pov.at(c.t0, (dx + 0.16, dy - 1.35, 0.44), (dx + 0.02, dy, 0.28), 0.01, lens=27)
    c.pov.at(c.t0, (dx + 0.12, dy - 1.10, 0.40), (dx + 0.02, dy, 0.28), c.t1 - c.t0)
