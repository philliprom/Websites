"""Einstellungen für „In die Schule eingebrochen“.

Bildidee: Überall steht groß „FERIEN“ (Tür, Banner, Tafel, hochgestellte Stühle). Jeder sieht es, nur du nicht. Die Alarmanlage hältst du
für die Schulklingel. Am Ende rollt dich der Hausmeister samt Stuhl vom Hof, und du bleibst sitzen.
"""
from regie import *
from regie import SHOTS                                     # noqa: F401
import set_schule as S

SPRECHER.update({"hausmeister": ("Wart",)})
SEEDS = {"Wart": 6}
SETLOOK = {"klasse": dict(bg="#f4ead6", light=(0.45, -0.5, 0.75), shadow=0.28, licht="kamera"), "hof": dict(bg="#a9d2f2", light=(-0.45, -0.6, 0.7), shadow=0.28, licht="kamera")}
WX, WY = -4.0, S.FENSTER_Y
PX, PY = S.PLATZ


def du(c, pos, rot, **kw):
    kw.setdefault("schwank", 2.0)
    return figur(c, "Gamer", pos, rot, **kw)


def glas(c, t0, mitte, richtung, n=S.N_SCHERBEN, v=(1.6, 3.6), seed=4, breit=(0.8, 0.7), fall=2.2, vorlauf=0.0):
    """Scherben fliegen aus der Scheibe in Blickrichtung (Grad), drehen sich und fallen."""
    rnd = random.Random(seed)
    d, q = vorn(richtung), vorn(richtung + 90)
    for k in range(n):
        a, h = rnd.uniform(-breit[0], breit[0]), rnd.uniform(-breit[1], breit[1])
        p0 = V(mitte) + q * a + V((0, 0, h))
        vv = d * rnd.uniform(*v) + q * (a * rnd.uniform(0.6, 1.6)) + V((0, 0, rnd.uniform(0.0, 1.5)))
        keys = []
        for j in range(9):
            u = vorlauf + 0.2 * j
            p = p0 + vv * u + V((0, 0, -0.5 * fall * u * u))
            keys.append((t0 + 0.2 * j, (p.x, p.y, max(0.02, p.z))))
        c.schieb(f"scherbe_{k}", keys, "linear")
        c.skal(f"scherbe_{k}", [(t0 - 0.02, 0.001), (t0, 1.0)], "linear")
        for ax in (0, 1, 2):
            c.dreh(f"scherbe_{k}", ax, [(t0, rnd.uniform(0, 360)), (t0 + 2.0, rnd.uniform(-500, 800))], "linear")


def alarm(c, an=True):
    c.gezeigt.add("alarm")
    if an:
        c.skal("alarm_licht", [(c.t0, (1, 1, 1)), (c.t1, (1, 1, 1))])
        c.wackel("alarm_licht", 2, c.t0 - 1, c.t1 + 1, 40, 2.2)


def zimmer(c, stuhl=True, tuer=0.0):
    """Was im Klassenzimmer immer da ist: dein Stuhl, die Flurtür, die Alarmleuchte."""
    if stuhl:
        c.schieb("jstuhl", [(c.t0, (PX, PY - 0.08, 0))])
    c.dreh("flurtuer", 2, [(c.t0, -90 + tuer)])
    c.gezeigt.add("alarm")
    for k in range(len(S.DEKO)):
        c.wackel(f"deko_{k}", 1, c.t0 - 2, c.t1 + 2, 9 + 2 * (k % 4), 0.55 + 0.09 * (k % 5))


# ================================================================ Refrain: durchs Fenster
@shot("01a_high", "klasse", lambda T: 0.0, fx=["refrain"], hq=True)
def s01a(c):
    g = du(c, (-4.75, WY), 90, z=1.22, look="cam", arm=("hand_hoch", "hand_hoch"), mund="schock", augen="riesig", braue="schreck", bend=(-30, 0))
    g.kipp(c.t0, (70, 0), 0.01)
    t_h = c.W("p01", 4)
    g.follow = lambda t: V((0.62 * (t - c.t0), 0, 0.10 * math.sin(2.0 * (t - c.t0)) - 0.10 * (t - c.t0) ** 2))
    g.mund(t_h - 0.05, "grinsen", 0.1)
    refrain_schlag(c, g, t_h)
    for s_, f in (("l", 3.1), ("r", 3.7)):
        c.wackel(f"Gamer_huefte_{s_}", 0, c.t0 - 1, c.t1 + 1, 16, f)
    glas(c, c.t0 - 0.02, (WX + 0.25, WY, 1.72), 90, v=(0.5, 2.0), fall=0.7, vorlauf=0.25)
    zimmer(c)
    c.pov.at(c.t0, (-1.25, WY - 0.42, 1.06), (-3.6, WY + 0.02, 1.52), 0.01, lens=24)
    c.pov.at(c.t0, (-0.75, WY - 0.34, 1.06), (-3.2, WY + 0.02, 1.52), c.t1 - c.t0)


@shot("01b_schule", "klasse", lambda T: T.W("p01", 5) - 0.04, fx=["punch"], hq=True)
def s01b(c):
    """Auf den Knien über das Linoleum, hinter dir „Schöne Ferien!“."""
    x, y0 = 0.05, 5.1
    g = du(c, (x, y0), 0, arm="jubel", mund="grinsen", augen="riesig", look="cam")
    knien(g)
    d = c.t1 - c.t0
    g.follow = lambda t: V((0, -1.5 * (1 - (1 - min(1.0, max(0.0, (t - c.t0) / 1.3))) ** 2), 0))
    g.mund(c.W("p01", 9), "schock", 0.12)
    zimmer(c)
    glas(c, c.t0 - 0.1, (x, y0 + 0.2, 0.9), 0, n=14, v=(0.8, 2.4), fall=3.0, seed=9, breit=(0.9, 0.4))
    c.pov.at(c.t0, (-0.25, 2.0, 1.95), (-0.22, 5.0, 0.72), 0.01, lens=24)
    c.pov.at(c.t0, (-0.25, 1.75, 1.95), (-0.22, 5.0, 0.72), d)


# ================================================================ Tag 34
@shot("02a_tag34", "hof", lambda T: T.S("p02") - 0.05, hq=True)
def s02a(c):
    x, y = -6.0, -2.9
    g = du(c, (x, y), 90, augen="riesig", arm="rennen", mund="schock")
    g.blink_off = True
    lauf(c, g, 1.7, 1.15)                                    # schneller flimmert die Fensterreihe im Hintergrund
    fahrt(c, 90, 1.7)
    t = c.W("p02", 1)
    g.zwinker += [(t + 0.2, t + 0.42, 0), (t + 0.6, t + 0.8, 1)]
    g.mund(c.W("p02", 3), "grinsen", 0.12)
    p = auge(c, "Gamer")
    c.pov.at(c.t0, (p.x + 1.02, p.y - 0.34, p.z + 0.02), (p.x, p.y, p.z - 0.085), 0.01, lens=31)
    c.pov.at(c.t0, (p.x + 0.86, p.y - 0.30, p.z + 0.03), (p.x, p.y, p.z - 0.085), c.t1 - c.t0)
    c.pov.tilt(c.t0, 5, 0.01)
    c.pov.tilt(c.t0, -4, c.t1 - c.t0)


@shot("02b_sprint", "hof", lambda T: T.W("p02", 4) - 0.04, hq=True)
def s02b(c):
    """Er rennt auf die Kamera zu, sie weicht halb so schnell zurück (seitlich mitfahren ließ die Fensterreihe flackern)."""
    v, x0, y0 = 4.4, -7.6, -3.1
    g = du(c, (x0, y0), 90, augen="wach", arm="rennen", mund="grinsen", look="cam")
    lauf(c, g, v, 1.9)
    d = c.t1 - c.t0
    k0, k1 = x0 + 4.1, x0 + v * d + 1.95
    c.pov.at(c.t0, (k0, y0 - 0.55, 1.02), (x0 + 0.3, y0 + 0.28, 1.12), 0.01, lens=23)
    c.pov.follow = lambda t: V(((k1 - k0) * (t - c.t0) / d, 0, 0))
    c.pov.shake = 1.7


@shot("02c_zu", "hof", lambda T: T.W("p02", 9) - 0.05)
def s02c(c):
    """Rüttelt an der Tür, direkt neben dem riesigen Schild."""
    g = du(c, (0.66, -0.60), -128, arm=("stehen", "greifen"), look=(0.1, 0.0, 1.2), augen="wach", braue="boese", mund="normal")
    t = c.W("p02", 12)
    c.wackel("Gamer_torso", 0, c.t0 - 0.2, t + 0.1, 9, 5.5)
    c.wackel("Gamer_schulter_r", 0, c.t0 - 0.2, t + 0.1, 12, 5.5)
    g.drehen = lambda s: 100 * AN.smooth(t - 0.10, t + 0.14, s)
    g.look(t - 0.06, "cam", 0.14)
    g.arm(t - 0.06, "beide", "posen", 0.2)
    g.mund(t + 0.05, "schock", 0.1)
    g.eyes(t, "riesig", 0.1)
    c.pov.at(c.t0, (0.26, -2.75, 1.62), (0.14, 0.0, 1.48), 0.01, lens=25)
    c.pov.at(c.t0, (0.24, -2.50, 1.62), (0.14, 0.0, 1.50), c.t1 - c.t0)


@shot("02d_fenster", "hof", lambda T: T.W("p02", 13) - 0.04, fx=["punch"])
def s02d(c):
    """Anlauf, Absprung, rein."""
    fx = (S.HOF_FENSTER[0] + S.HOF_FENSTER[1]) / 2
    t_s = c.t1 - 0.46                                    # Absprung
    y0 = -5.0
    g = du(c, (fx, y0), 180, arm="rennen", look=None)
    dur = t_s - c.t0
    g.move(c.t0 - 1.0, c.t1 + 1.0, (fx, y0, 0), walk=True)
    g.gang = 1.9

    def weg(t):
        u = (t - c.t0) / dur
        y = 3.0 * min(1.0, max(0.0, u))
        z = 0.0
        if t > t_s:
            w = (t - t_s) / 0.46
            y += 1.75 * w
            z = 1.02 * math.sin(min(1.0, w) * math.pi / 2)
        return V((0, y, z))
    g.follow = weg
    g.kipp(t_s, (64, 0), 0.30)
    g.arm(t_s - 0.05, "beide", "hand_hoch", 0.14)
    c.pov.at(c.t0, (fx - 0.40, y0 - 1.9, 1.25), (fx, 0.0, 1.60), 0.01, lens=24)
    c.pov.at(c.t0, (fx - 0.35, -3.9, 1.25), (fx, 0.0, 1.62), c.t1 - c.t0)
    t_g = c.t1 - 0.24                                    # die Arme treffen die Scheibe
    c.skal("scheibe", [(t_g - 0.02, 1.0), (t_g, 0.001)], "linear")
    c.pov.stoss(t_g, 0.03, 0.4)
    glas(c, t_g, (fx, -0.05, 1.8), 0, n=12, v=(0.8, 2.6), fall=2.0, seed=3)


# ================================================================ „Es klingelt sogar schon.“
@shot("03_alarm", "klasse", lambda T: T.S("p03") - 0.05)
def s03(c):
    g = du(c, (1.98, 4.60), 14, arm=("jubel", "huefte"), look=(2.9, 5.6, 2.4), augen="wach", mund="grinsen", braue="neutral")
    g.look(c.W("p03", 1), "cam", 0.2)
    zimmer(c)
    alarm(c)
    c.pov.at(c.t0, (2.50, 2.15, 1.55), (2.62, 5.5, 1.70), 0.01, lens=24)
    c.pov.at(c.t0, (2.52, 2.45, 1.55), (2.64, 5.5, 1.72), c.t1 - c.t0)
    c.pov.shake = 1.4


# ================================================================ Keiner da
@shot("04a_keiner", "klasse", lambda T: T.S("p04") - 0.05, hq=True)
def s04a(c):
    """Du sitzt als Einziger, hinter dir lauter hochgestellte Stühle."""
    g = figur(c, "Gamer_s", (PX, PY - 0.08), 180, look=(PX + 1.5, PY + 2, 1.3), arm=("tisch", "tisch"), augen="wach", braue="neutral", mund="normal", schwank=2)
    g.look(c.W("p04", 1), (PX - 2.0, PY + 1.5, 1.2), 0.25)
    g.look(c.W("p04", 2), "cam", 0.25)
    g.brow(c.W("p04", 2), "skeptisch", 0.2)
    zimmer(c)
    c.pov.at(c.t0, (PX + 0.15, PY + 2.45, 1.75), (PX + 0.05, PY - 1.0, 1.02), 0.01, lens=22)
    c.pov.at(c.t0, (PX + 0.15, PY + 2.15, 1.72), (PX + 0.05, PY - 1.0, 1.02), c.t1 - c.t0)


@shot("04b_leer", "klasse", lambda T: T.W("p04", 3) - 0.04)
def s04b(c):
    """Von hinten über deine Schulter: Pult leer, Tafel „Schöne Ferien!“."""
    g = figur(c, "Gamer_s", (PX, PY - 0.08), 180, look=(-1.5, 4.9, 1.2), arm=("tisch", "tisch"), schwank=2)
    g.look(c.W("p04", 5), (2.5, 3.0, 1.2), 0.22)
    zimmer(c)
    c.pov.at(c.t0, (PX + 0.55, PY - 1.35, 1.72), (-0.35, 5.9, 1.22), 0.01, lens=23)
    c.pov.at(c.t0, (PX + 0.45, PY - 1.05, 1.70), (-0.15, 5.9, 1.22), c.t1 - c.t0)


@shot("04c_klassenbuch", "klasse", lambda T: T.W("p04", 7) - 0.04, fx=["punch"])
def s04c(c):
    g = figur(c, "Gamer_s", (PX, PY - 0.08), 180, look="cam", arm="verschraenkt", augen="wach", braue="boese", mund="normal", schwank=1.5)
    c.schieb("klassenbuch", [(c.t0, (PX, PY + 0.44, 0.965))])
    c.dreh("klassenbuch", 2, [(c.t0, 180)])
    c.dreh("klassenbuch", 0, [(c.t0, -14)])
    c.skal("klassenbuch", [(c.t0, 1.16)])
    g.mund(c.W("p04", 9), "grinsen", 0.15)
    g.eyes(c.W("p04", 9), "wach", 0.12)
    g.brow(c.W("p04", 9), "neutral", 0.15)
    zimmer(c)
    c.pov.at(c.t0, (PX + 0.04, PY + 1.70, 1.52), (PX, PY, 1.06), 0.01, lens=27)
    c.pov.at(c.t0, (PX + 0.04, PY + 1.42, 1.50), (PX, PY, 1.07), c.t1 - c.t0)


@shot("04d_puenktlich", "klasse", lambda T: T.W("p04", 12) - 0.04)
def s04d(c):
    g = figur(c, "Gamer_s", (PX, PY - 0.08), 180, look="cam", arm="brust_zeigen", augen="wach", braue="neutral", mund="grinsen", schwank=3)
    g.arm(c.W("p04", 13), "beide", "jubel", 0.22)
    g.eyes(c.W("p04", 13), "riesig", 0.12)
    zimmer(c)
    c.pov.at(c.t0, (PX - 0.55, PY + 1.75, 1.30), (PX, PY - 0.2, 1.18), 0.01, lens=25)
    c.pov.at(c.W("p04", 13) - 0.05, (PX - 0.35, PY + 2.15, 1.30), (PX, PY - 0.2, 1.26), 0.3)


# ================================================================ Die Eins
@shot("05_eins", "klasse", lambda T: T.S("p05") - 0.05, hq=True)
def s05(c):
    g = du(c, (1.02, 5.28), 200, arm=("huefte", "hand_hoch"), look=(1.6, 5.9, 1.9), augen="wach", mund="grinsen")
    c.halte("Gamer", "r", "objekt", name="kreide", loc=(0.0, -0.03, -0.1), rot=(20, 0, 0))
    t = c.W("p05", 6) + 0.06                              # „Mit Sternchen“
    c.gezeigt.add("eins")
    c.skal("eins_stern", [(t - 0.02, 0.001), (t, 1.0)], "linear")
    c.wackel("Gamer_schulter_r", 0, c.t0 - 0.2, t, 14, 3.0)
    g.drehen = lambda s: -172 * AN.smooth(t + 0.06, t + 0.36, s)
    g.look(t + 0.04, "cam", 0.3)
    g.arm(t + 0.1, "r", "huefte", 0.25)
    g.arm(t + 0.1, "l", "zeigen_seite", 0.25)
    zimmer(c)
    c.pov.at(c.t0, (1.15, 2.75, 1.55), (1.25, 5.9, 1.42), 0.01, lens=24)
    c.pov.at(c.t0, (1.20, 3.05, 1.55), (1.30, 5.9, 1.44), c.t1 - c.t0)


# ================================================================ Der Hausmeister
WART = (3.35, 4.52)
DU_T = (1.55, 5.22)


def wart(c, rot=-62, **kw):
    kw.setdefault("arm", ("huefte", "geben"))
    kw.setdefault("augen", "halb")
    kw.setdefault("braue", "boese")
    f = figur(c, "Wart", kw.pop("pos", WART), rot, **kw)
    c.halte("Wart", "r", "objekt", name="lampe", loc=(0.0, -0.03, -0.07), rot=(100, 0, 0))
    return f


@shot("06a_sonntag", "klasse", lambda T: T.S("h01") - 0.07, hq=True)
def s06a(c):
    f = wart(c, rot=-38, look="cam")
    zimmer(c, tuer=100)
    c.pov.at(c.t0, (2.05, 2.25, 1.66), (3.28, 4.5, 1.42), 0.01, lens=27)
    c.pov.at(c.t0, (2.20, 2.55, 1.66), (3.28, 4.5, 1.46), c.t1 - c.t0)


@shot("06b_ferien", "klasse", lambda T: T.S("h02") - 0.05)
def s06b(c):
    """Beide im Bild; er zeigt mit der Lampe auf die Tafel, du drehst dich um und liest."""
    f = wart(c, rot=-60, look=(DU_T[0], DU_T[1], 1.6), arm=("huefte", "zeigen"))
    g = du(c, DU_T, 62, look=(WART[0], WART[1], 1.6), arm=("stehen", "stehen"), mund="normal", augen="riesig", braue="schreck")
    c.gezeigt |= {"eins", "eins_stern"}
    zimmer(c, tuer=100)
    c.pov.at(c.t0, (2.50, 1.75, 1.58), (2.60, 5.0, 1.40), 0.01, lens=24)
    c.pov.at(c.t0, (2.52, 1.95, 1.58), (2.60, 5.0, 1.41), c.t1 - c.t0)


@shot("06c_gesicht", "klasse", lambda T: T.S("h03") - 0.05)
def s06c(c):
    f = wart(c, rot=-38, look="cam", arm=("bauch", "stehen"), braue="skeptisch")
    f.bend(c.W("h03", 2), (7, 0), 0.25)
    zimmer(c, tuer=100)
    p = auge(c, "Wart")
    c.pov.at(c.t0, (p.x - 0.72, p.y - 1.12, p.z + 0.02), (p.x, p.y, p.z - 0.13), 0.01, lens=29)
    c.pov.at(c.t0, (p.x - 0.62, p.y - 0.96, p.z + 0.02), (p.x, p.y, p.z - 0.13), c.t1 - c.t0)


@shot("06d_rechnet", "klasse", lambda T: T.W("h03", 5) - 0.04)
def s06d(c):
    g = du(c, DU_T, 10, look="cam", arm=("stehen", "stehen"), mund="normal", augen="riesig", braue="schreck")
    g.blink_off = True
    t = c.W("h03", 6)
    g.look(t, (0.7, 3.4, 1.95), 0.2)
    g.eyes(t, "wach", 0.2)
    g.brow(t, "skeptisch", 0.2)
    g.zwinker += [(t + 0.2, t + 0.4, 0), (t + 0.2, t + 0.4, 1)]
    c.gezeigt |= {"eins", "eins_stern"}
    zimmer(c)
    p = auge(c, "Gamer")
    c.pov.at(c.t0, (p.x + 0.08, p.y - 1.25, p.z + 0.02), (p.x + 0.02, p.y, p.z - 0.10), 0.01, lens=29)
    c.pov.at(c.t0, (p.x + 0.06, p.y - 1.00, p.z + 0.02), (p.x + 0.02, p.y, p.z - 0.095), c.t1 - c.t0)


# ================================================================ „Egal. Du bleibst sitzen.“
@shot("07a_egal", "klasse", lambda T: T.S("p06") - 0.05)
def s07a(c):
    g = figur(c, "Gamer_s", (PX, PY - 0.08), 180, look="cam", arm="verschraenkt", augen="halb", braue="boese", mund="normal", schwank=0)
    f = figur(c, "Wart", (PX - 0.72, PY - 0.42), 168, look=(PX, PY + 0.2, 1.1), arm="posen", augen="halb", braue="boese")
    f.look(c.t0 + 0.3, "cam", 0.25)
    zimmer(c)
    c.pov.at(c.t0, (PX - 0.30, PY + 2.25, 1.45), (PX - 0.30, PY - 0.2, 1.20), 0.01, lens=24)
    c.pov.at(c.t0, (PX - 0.28, PY + 2.00, 1.45), (PX - 0.28, PY - 0.2, 1.20), c.t1 - c.t0)


@shot("07b_sitzen", "hof", lambda T: T.W("p06", 2) - 0.04, fx=["punch"], hq=True)
def s07b(c):
    """Auf der Sackkarre vom Hof gerollt, Arme verschränkt."""
    v, x0, y0 = 1.25, 2.0, -3.3
    r = -72
    d = vorn(r)
    c.dreh("karre", 2, [(c.t0, r)])
    gleiten(c, "karre", (x0, y0, 0), r, v)
    c.wackel("karre", 0, c.t0 - 1, c.t1 + 1, 1.6, 6.0)
    q = V((x0, y0, 0)) + d * 0.13
    g = figur(c, "Gamer_s", (q.x, q.y), r, z=0.11, look="cam", arm="verschraenkt", augen="halb", braue="boese", mund="normal", schwank=1)
    mit(c, g, r, v)
    w = V((x0, y0, 0)) - d * 0.98
    f = figur(c, "Wart", (w.x, w.y), r, look=(x0 - 3, y0 - 1, 1.4), arm="schieben", augen="halb", braue="boese")
    f.bend(c.t0, (12, 0), 0.01)
    lauf(c, f, v, 1.0)
    arm_ruhig(f, "l")
    arm_ruhig(f, "r")
    fahrt(c, r, v)
    c.pov.at(c.t0, (x0 - 1.75, y0 - 2.35, 1.35), (x0 + 0.28, y0 + 0.25, 1.28), 0.01, lens=23)
    c.pov.at(c.t0, (x0 - 1.45, y0 - 2.0, 1.35), (x0 + 0.25, y0 + 0.25, 1.28), c.t1 - c.t0)
