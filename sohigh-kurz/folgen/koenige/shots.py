"""Einstellungen für „Drei Könige ausgeraubt“.

Bildidee: Auf der Kasse steht die ganze Zeit groß „FÜR ARME KINDER“. Alle lesen es, nur du nicht. Am Ende sitzen drei Kronen auf deinem Kopf,
und der Haussegen ist das beste WLAN-Passwort, das du je hattest.
"""
from regie import *
from regie import SHOTS                                     # noqa: F401
import set_koenige as S

SPRECHER.update({"kind": ("K1",)})
SEEDS = {"K1": 3, "K2": 7, "K3": 5}
SETLOOK = {"tuer": dict(bg="#c98aa8", light=(0.45, -0.5, 0.75), shadow=0.26, licht="kamera")}
AN.ARM.update({"haende_hoch": (-166, -14, 0, -34), "kasse_r": (-44, -2, -28, -62), "kasse_l": (-44, -2, -28, -62), "faecher": (-24, 52, 24, -116),
               "stern_r": (-38, 14, 0, -84), "kreide_h": (-152, 4, -8, -22), "kreide_l": (-135, -15, 33, -8), "stuetzt": (-55, -9, -24, -59)})
KINDER = ("K1", "K2", "K3")
TUER_AUF = 104


# ---------------------------------------------------------------- Helfer
def tuer(c, w=TUER_AUF, keys=None):
    c.dreh("haustuer", 2, keys or [(c.t0 - 1, w)], "inout")


def schneefall(c, x=(-2.2, 2.2), y=(-4.2, -1.8), z=(-0.1, 3.4), v=0.75, seed=3):
    """Flocken fallen gleichmäßig und treiben leicht zur Seite."""
    rnd = random.Random(seed)
    hoch = z[1] - z[0]
    for k in range(S.N_FLOCKE):
        x0, y0, ph, vv = rnd.uniform(*x), rnd.uniform(*y), rnd.uniform(0, hoch), v * rnd.uniform(0.75, 1.3)
        keys, t = [], c.t0 - 0.1
        while t < c.t1 + 0.12:
            h = z[1] - ((ph + vv * (t - c.t0 + 5)) % hoch)
            keys.append((t, (x0 + 0.10 * math.sin(1.7 * t + k), y0, h)))
            t += 1 / 30
        c.schieb(f"flocke_{k}", keys, "linear")


def kinder(c, orte, rot=180, look=(0.0, 0.4, 1.6), **kw):
    """Die drei Könige; orte = ((x, y), …) für K1, K2, K3."""
    out = []
    for nm, (x, y) in zip(KINDER, orte):
        out.append(figur(c, nm, (x, y), rot, look=look, **kw))
    return out


def kasse_halten(c, nm, ort, rot=0.0, auf=0.0):
    """Die Kasse steht vor dem Bauch (ort = Mitte des Bodens, Weltkoordinaten); die Hände fassen von beiden Seiten an."""
    c.schieb("kasse", [(c.t0 - 1, tuple(ort))])
    c.dreh("kasse", 2, [(c.t0 - 1, rot)])
    if auf:
        c.dreh("kasse_deckel", 0, [(c.t0 - 1, auf)])


def stern_halten(c, nm="K2", tempo=70.0):
    c.halte(nm, "r", "objekt", name="stern", loc=(0, -0.02, -0.05), welt=dict(vorn="kamera", griff=(0, 0, -0.10)))
    c.dreh("stern_rad", 1, [(c.t0 - 1, 0), (c.t1 + 1, tempo * (c.t1 - c.t0 + 2))], "linear")


def faecher(c, g, seite="r", n=4, oeffnung=26):
    """Scheine als Fächer in der Hand, Vorderseite zur Kamera."""
    for k in range(n):
        a = math.radians((k - (n - 1) / 2) * oeffnung + (10 if seite == "r" else -10))
        c.halte(g, seite, "objekt", name=f"schein_{k}", welt=dict(vorn="kamera", oben=(-math.cos(a), 0.0, math.sin(a)) if False else (math.sin(a), 0.0, math.cos(a)), griff=(0, 0.004 * k, -0.055)))


def hochkant(c, k):
    """Schein hochkant (für den Fächer): um die Blickachse gedreht."""
    c.dreh(f"schein_{k}", 1, [(c.t0 - 1, 90)])


def kronen_stapel(c, n=3, g="Gamer"):
    for k in range(n):
        c.halte(g, "kopf", "objekt", name=f"krone_{k}", loc=(0.006 * (-1) ** k, 0.008, 0.292 + 0.088 * k), rot=(-5 + 3 * k, 6 * (-1) ** k, 15 * k))


def traenenstrom(c, nm, t0, seite_n=4, k0=0, seed=1):
    """Comic-Tränen: Tropfen fliegen im Bogen aus beiden Augen."""
    p = auge(c, nm)
    r = vorn(c.a[nm].base_rot)
    q = V((-r.y, r.x, 0))
    n = 2 * seite_n
    for j in range(n):
        s = 1 if j % 2 else -1
        ph = (j // 2) / seite_n * 0.42
        keys, t = [], t0
        while t < c.t1 + 0.1:
            u = ((t - t0 + ph) % 0.42)
            o = p + q * (s * (0.07 + 0.95 * u)) + r * (0.16 + 0.35 * u) + V((0, 0, 0.02 + 1.5 * u - 4.9 * u * u))
            keys.append((t, tuple(o)))
            t += 1 / 30
        c.schieb(f"traene_{k0 + j}", keys, "linear")
        c.skal(f"traene_{k0 + j}", [(t0 - 0.02, 0.001), (t0 + 0.02, 1.0)], "linear")


# ================================================================ Refrain: Überfall vor der Haustür
@shot("01a_high", "tuer", lambda T: 0.0, fx=["refrain"], hq=True)
def s01a(c):
    """Vorn du mit der Kasse und einem Fächer aus Zwanzigern, hinter dir drei Könige mit erhobenen Händen."""
    c.licht_seite = -34
    tuer(c, 0)
    schneefall(c, y=(-1.8, -1.0), seed=4)
    g = figur(c, "Gamer", (0.24, -2.02), -6, z=S.GZ, look="cam", arm=("kasse_l", "faecher"), mund="grinsen", augen="riesig")
    g.blink_off = True
    kasse_halten(c, "Gamer", (0.17, -2.36, 0.80), rot=-4)
    c.halte("Gamer", "r", "objekt", name="schein_0", welt=dict(vorn="kamera", oben=(-0.42, 0, 0.91), griff=(0.0, 0.0, -0.06)))
    c.halte("Gamer", "r", "objekt", name="schein_1", welt=dict(vorn="kamera", oben=(0.0, 0, 1.0), griff=(0.0, 0.004, -0.06)))
    c.halte("Gamer", "r", "objekt", name="schein_2", welt=dict(vorn="kamera", oben=(0.42, 0, 0.91), griff=(0.0, 0.008, -0.06)))
    refrain_schlag(c, g, c.W("p01", 4))
    fs = kinder(c, ((-1.04, -0.66), (-0.54, -0.58), (-0.04, -0.66)), rot=0, look="cam", arm="haende_hoch", mund="schock", augen="riesig", braue="schreck")
    for f in fs:
        f.schwank = 1.6
        f.blink_off = True
    c.schieb("stern", [(c.t0, (-1.22, -0.14, 0.60))])        # der Stern lehnt an der Wand
    c.dreh("stern", 1, [(c.t0, -7)])
    c.dreh("stern_rad", 1, [(c.t0 - 1, 0), (c.t1 + 1, 160)], "linear")
    c.pov.at(c.t0, (0.02, -3.60, 1.38), (-0.06, -1.2, 1.26), 0.01, lens=24)
    c.pov.at(c.t0, (-0.02, -3.44, 1.36), (-0.06, -1.2, 1.27), c.t1 - c.t0)


@shot("01b_koenige", "tuer", lambda T: T.W("p01", 8) - 0.05, fx=["punch"], hq=True)
def s01b(c):
    """Nah: drei Kronen, sechs Hände, null Ahnung."""
    c.licht_seite = -34
    tuer(c, 0)
    schneefall(c, x=(-1.3, 1.3), y=(-1.10, -0.95), seed=6)
    fs = kinder(c, ((-0.52, -0.64), (0.0, -0.50), (0.52, -0.64)), rot=0, look="cam", arm="haende_hoch", mund="schock", augen="riesig", braue="schreck")
    for f in fs:
        f.blink_off = True
    c.wackel("K2_krone", 0, c.t0, c.t1, 5, 3.0)
    t = c.W("p01", 10)
    c.dreh("K1_krone", 0, [(c.t0 - 1, -4), (t, -4), (t + 0.18, 24)], "in")      # die Krone rutscht über die Augen
    c.pov.at(c.t0, (0.0, -2.62, 1.40), (0.0, -0.6, 1.34), 0.01, lens=27)
    c.pov.at(c.t0, (0.0, -2.34, 1.38), (0.0, -0.6, 1.35), c.t1 - c.t0)


# ================================================================ „Tag siebenunddreißig … Es klingelt …“
@shot("02a_tag37", "tuer", lambda T: T.S("p02") - 0.06, hq=True)
def s02a(c):
    """Du stehst im Flur, kippst fast um und schläfst trotzdem nicht."""
    tuer(c, 0)
    g = figur(c, "Gamer", (0.02, 0.92), 180, look="cam", arm="stehen", mund="normal", augen="halb", braue="neutral", schwank=1.2)
    t = c.W("p02", 1)
    g.kipp(c.t0 - 1, (-2, 0), 0.01)
    g.kipp(c.t0 + 0.05, (11, 4), t + 0.25 - c.t0)
    g.kipp(c.W("p02", 3) - 0.05, (-3, 0), 0.16)              # kurz vorm Umkippen: wach
    g.eyes(t + 0.05, "zu", 0.25)
    g.eyes(c.W("p02", 3) - 0.05, "riesig", 0.08)
    c.pov.at(c.t0, (-0.10, 2.52, 1.60), (0.02, 0.9, 1.50), 0.01, lens=26)
    c.pov.at(c.t0, (-0.06, 2.34, 1.60), (0.02, 0.9, 1.51), c.t1 - c.t0)


@shot("02b_klingelt", "tuer", lambda T: T.W("p02", 4) - 0.05, fx=["punch"], hq=True)
def s02b(c):
    """Ding dong: Du springst an die Decke."""
    t = c.W("p02", 5)
    tuer(c, 0)
    g = figur(c, "Gamer", (0.05, 0.95), 176, look="cam", arm="stehen", mund="normal", augen="wach", schwank=0)
    g.mund(t, "schock", 0.05)
    g.eyes(t, "riesig", 0.05)
    g.arm(t, "beide", "jubel", 0.12)
    g.follow = lambda s: V((0, 0, 0.42 * math.sin(math.pi * min(1.0, max(0.0, (s - t) / 0.42)))))
    c.pov.at(c.t0, (-0.20, 3.55, 1.42), (0.05, 0.9, 1.36), 0.01, lens=24)
    c.pov.at(c.t0, (-0.16, 3.35, 1.42), (0.05, 0.9, 1.42), c.t1 - c.t0)
    c.pov.stoss(t, 0.02, 0.4)


@shot("02c_drei", "tuer", lambda T: T.W("p02", 6) - 0.04, hq=True)
def s02c(c):
    """Die Tür geht auf: drei Könige im Schnee, hinten die Straße im Abendrot."""
    t = c.t0 + 0.04
    tuer(c, keys=[(c.t0 - 1, 12), (t, 12), (t + 0.34, TUER_AUF)])
    schneefall(c, y=(-3.4, -1.9), seed=9)
    fs = kinder(c, ((-0.50, -1.02), (0.0, -0.86), (0.50, -1.02)), look="cam", mund="grinsen", augen="auf", braue="neutral", arm="stehen")
    fs[0].arm(c.t0, "beide", "kasse_r", 0.01)
    fs[1].arm(c.t0, "r", "stern_r", 0.01)
    stern_halten(c)
    kasse_halten(c, "K1", (-0.50, -0.72, 0.62), rot=180)
    fs[2].arm(c.t0 + 0.4, "r", "winken", 0.25)
    c.wackel("K3_ellbogen_r", 0, c.t0 + 0.5, c.t1, 18, 2.6)
    c.pov.at(c.t0, (0.02, 1.98, 1.34), (0.0, -1.0, 1.22), 0.01, lens=25)
    c.pov.at(c.t0, (0.02, 1.42, 1.34), (0.0, -1.0, 1.24), c.t1 - c.t0)


@shot("02d_krone", "tuer", lambda T: T.W("p02", 11) - 0.05, fx=["punch"], hq=True)
def s02d(c):
    """Krone."""
    tuer(c)
    schneefall(c, x=(-0.5, 1.5), y=(-2.6, -1.9), seed=2)
    f = figur(c, "K3", (0.50, -1.02), 180, look="cam", mund="grinsen", augen="auf", arm=("stehen", "haende_hoch"))
    c.dreh("K3_krone", 2, [(c.t0 - 1, 0), (c.t1 + 1, 120)], "linear")
    c.pov.at(c.t0, (0.44, -0.10, 1.50), (0.50, -1.02, 1.40), 0.01, lens=30)
    c.pov.at(c.t0, (0.45, -0.18, 1.49), (0.50, -1.02, 1.41), c.t1 - c.t0)


@shot("02e_stern", "tuer", lambda T: T.W("p02", 13) - 0.04, hq=True)
def s02e(c):
    """Stern."""
    tuer(c)
    schneefall(c, x=(-1.0, 1.0), y=(-2.6, -1.9), seed=3)
    f = figur(c, "K2", (0.10, -0.90), 180, look="cam", mund="grinsen", augen="riesig", arm=("stehen", "stern_r"))
    stern_halten(c, tempo=170)
    c.pov.at(c.t0, (0.20, 0.60, 1.66), (0.23, -0.9, 1.74), 0.01, lens=28)
    c.pov.at(c.t0, (0.20, 0.46, 1.66), (0.23, -0.9, 1.78), c.t1 - c.t0)


@shot("02f_kasse", "tuer", lambda T: T.W("p02", 15) - 0.05, fx=["punch"], hq=True)
def s02f(c):
    """Und einer Kasse, auf der groß steht, für wen das Geld ist."""
    tuer(c)
    schneefall(c, x=(-1.0, 1.0), y=(-2.6, -1.9), seed=5)
    f = figur(c, "K1", (0.0, -0.95), 180, look="cam", mund="grinsen", augen="auf", arm="kasse_r")
    c.schieb("kasse", [(c.t0 - 1, (0.0, -0.64, 0.72))])
    c.dreh("kasse", 2, [(c.t0 - 1, 180)])
    c.wackel("kasse", 1, c.t0, c.t1, 5, 5.0)
    c.pov.at(c.t0, (0.0, 0.42, 1.16), (0.0, -0.8, 1.02), 0.01, lens=27)
    c.pov.at(c.t0, (0.0, 0.30, 1.14), (0.0, -0.8, 1.01), c.t1 - c.t0)


# ================================================================ „Erst singen sie …“
@shot("03a_singen", "tuer", lambda T: T.S("p03") - 0.05, hq=True)
def s03a(c):
    """Augen zu, Mund auf, Noten raus."""
    tuer(c)
    schneefall(c, y=(-3.4, -2.0), seed=8)
    fs = kinder(c, ((-0.48, -1.00), (0.0, -0.84), (0.48, -1.00)), look="cam", mund="schock", augen="zu", braue="schreck", arm="singen")
    arme(c, fs[0], ("singen", "stehen"))                     # innere Arme unten, sonst greifen sie durch den mittleren König
    arme(c, fs[1], ("brust_zeigen", "stern_r"))
    arme(c, fs[2], ("stehen", "singen"))
    stern_halten(c, tempo=120)
    for j, f in enumerate(fs):
        plappern(f, c.t0 - 0.1, c.t1 + 0.1, seed=3 + j, staerke=1.0)
        c.wackel(f"{KINDER[j]}_root", 1, c.t0 - 1, c.t1 + 1, 4.0, 1.3)
    rnd = random.Random(4)
    for k in range(S.N_NOTE):
        x0, t = (-0.9, 0.85, -0.55, 0.62, -0.15, 0.3)[k], c.t0 - 0.35 + 0.14 * k
        keys = [(t + 0.06 * j, (x0 + 0.10 * math.sin(4 * 0.06 * j + k), -0.55, 1.25 + 0.75 * 0.06 * j)) for j in range(int((c.t1 - t) / 0.06) + 3)]
        c.schieb(f"note_{k}", keys, "linear")
        c.dreh(f"note_{k}", 2, [(c.t0 - 1, 180)])
        c.wackel(f"note_{k}", 1, c.t0 - 0.5, c.t1 + 0.1, 14, 1.8)
        c.skal(f"note_{k}", [(t, 0.001), (t + 0.12, 1.25)], "out")
    c.pov.at(c.t0, (0.0, 1.05, 1.36), (0.0, -1.0, 1.36), 0.01, lens=24)
    c.pov.at(c.t0, (0.0, 0.92, 1.36), (0.0, -1.0, 1.37), c.t1 - c.t0)


@shot("03b_hinhalten", "tuer", lambda T: T.W("p03", 3) - 0.04, fx=["punch"], hq=True)
def s03b(c):
    """Die Kasse kommt dir direkt vors Gesicht."""
    tuer(c)
    schneefall(c, y=(-3.4, -2.0), seed=8)
    fs = kinder(c, ((0.0, -0.98), (0.55, -1.25), (-0.55, -1.25)), look="cam", mund="grinsen", augen="hundeblick", braue="schreck", arm="stehen")
    fs[1].arm(c.t0, "r", "stern_r", 0.01)
    stern_halten(c, tempo=60)
    t = c.W("p03", 4)
    fs[0].arm(c.t0, "beide", "kasse_r", 0.01)
    fs[0].arm(t, "beide", "zombie_eng", 0.3)
    c.schieb("kasse", [(c.t0 - 1, (0.0, -0.66, 0.70)), (t, (0.0, -0.66, 0.70)), (t + 0.32, (0.0, -0.26, 1.02))], "out")
    c.dreh("kasse", 2, [(c.t0 - 1, 180)])
    c.wackel("kasse", 1, t + 0.35, c.t1, 4, 4.5)
    c.pov.at(c.t0, (0.02, 0.86, 1.56), (0.0, -0.9, 1.26), 0.01, lens=24)
    c.pov.at(c.t0, (0.02, 0.72, 1.52), (0.0, -0.9, 1.24), c.t1 - c.t0)


@shot("03c_nett", "tuer", lambda T: T.W("p03", 10) - 0.05, fx=["punch"], hq=True)
def s03c(c):
    """Voll nett. Du bist gerührt."""
    c.licht_seite = -34
    tuer(c)
    g = figur(c, "Gamer", (0.0, 0.10), 0, look="cam", arm=("stehen", "brust_zeigen"), mund="grinsen", augen="hundeblick", braue="schreck", schwank=1.2)
    c.pov.at(c.t0, (-0.10, -1.42, 1.58), (0.02, 0.1, 1.58), 0.01, lens=29)
    c.pov.at(c.t0, (-0.08, -1.28, 1.58), (0.02, 0.1, 1.59), c.t1 - c.t0)


@shot("03d_nimmt", "tuer", lambda T: T.W("p03", 12) - 0.05, hq=True)
def s03d(c):
    """Griff in die Kasse: zwanzig Euro. Sechs Augen wandern mit."""
    c.licht_seite = -34
    tuer(c)
    t = c.W("p03", 15) - 0.05                                # „zwanzig“
    g = figur(c, "Gamer", (0.06, -0.06), 0, look=(0.0, -0.6, 0.95), arm=("stehen", "greifen"), mund="grinsen", augen="wach")
    g.look(t, "cam", 0.2)
    g.arm(t - 0.06, "r", "faecher", 0.2)
    kasse_halten(c, "K1", (-0.10, -0.52, 0.80), auf=-112)
    c.halte("Gamer", "r", "objekt", name="schein_0", welt=dict(vorn="kamera", oben=(0.1, 0, 1.0), griff=(0.0, 0.0, -0.05), t=t + 0.3))
    fs = kinder(c, ((-0.10, -1.02), (0.52, -1.12), (-0.66, -1.10)), rot=180, look=(0.0, -0.3, 0.9), mund="normal", augen="wach", arm="stehen")
    fs[0].arm(c.t0, "beide", "kasse_r", 0.01)
    for j, f in enumerate(fs):
        f.look(t, (-0.35, -0.2, 1.75), 0.2)
    c.pov.at(c.t0, (0.86, -2.20, 1.94), (-0.06, -0.3, 1.22), 0.01, lens=25)
    c.pov.at(c.t0, (0.80, -2.06, 1.92), (-0.06, -0.3, 1.26), c.t1 - c.t0)


# ================================================================ „Das ist für arme Kinder!“
@shot("03e_arme", "tuer", lambda T: T.S("k01") - 0.07, hq=True)
def s03e(c):
    tuer(c)
    schneefall(c, x=(-1.0, 1.0), y=(-2.8, -1.9), seed=5)
    f = figur(c, "K1", (0.0, -1.00), 180, look="cam", augen="riesig", braue="boese", arm=("kasse_l", "runter_zeigen"), mund="normal")
    f.arm(c.W("k01", 3), "r", "greifen", 0.12)
    c.schieb("kasse", [(c.t0 - 1, (0.0, -0.66, 0.66))])
    c.dreh("kasse", 2, [(c.t0 - 1, 180)])
    c.huepf("kasse", c.W("k01", 3), c.W("k01", 3) + 0.4, 0.05, 2.5)
    for nm, x in (("K2", 0.56), ("K3", -0.56)):
        h = figur(c, nm, (x, -1.28), 180, look="cam", augen="wach", braue="boese", mund="normal", arm="verschraenkt")
    c.pov.at(c.t0, (0.02, 0.66, 1.40), (0.0, -1.0, 1.20), 0.01, lens=26)
    c.pov.at(c.t0, (0.02, 0.48, 1.38), (0.0, -1.0, 1.20), c.t1 - c.t0)


# ================================================================ „Also zeigst du ihnen deinen Kontostand.“
@shot("04a_handy", "tuer", lambda T: T.S("p04") - 0.05, hq=True)
def s04a(c):
    """Über die Kronen: Du ziehst das Handy und hältst es ihnen hin."""
    c.licht_seite = -34
    tuer(c)
    t = c.W("p04", 1)
    g = figur(c, "Gamer", (0.04, -0.02), 0, look=(0.0, -1.2, 1.2), arm=("stehen", "handy_schauen"), mund="normal", augen="hundeblick", braue="schreck", schwank=0.8)
    c.halte("Gamer", "r", "handy", bild="kontostand.png", welt=dict(vorn=(0.0, -1.0, 0.0), griff=(0, 0.004, -0.04), t=t + 0.35))
    g.arm(t, "r", "hinhalten", 0.28)
    fs = kinder(c, ((0.02, -1.32), (0.58, -1.24), (-0.54, -1.24)), rot=180, look=(0.0, -0.4, 1.35), arm="stehen")
    c.pov.at(c.t0, (0.30, -2.66, 2.06), (0.0, 0.0, 1.30), 0.01, lens=27)
    c.pov.at(c.t0, (0.22, -2.50, 2.04), (0.0, 0.0, 1.32), c.t1 - c.t0)


@shot("04b_konto", "tuer", lambda T: T.W("p04", 4) - 0.05, fx=["punch"], hq=True)
def s04b(c):
    """Minus 843 Euro. Dahinter drei Gesichter, die langsam verstehen."""
    tuer(c)
    schneefall(c, x=(-1.0, 1.0), y=(-2.8, -1.9), seed=5)
    fs = kinder(c, ((-0.11, -1.06), (0.42, -1.16), (-0.60, -1.14)), look=(0.12, 0.2, 1.42), mund="normal", augen="wach", braue="neutral", arm="stehen")
    t = c.W("p04", 5)
    for j, f in enumerate(fs):
        f.eyes(t + 0.08 * j, "riesig", 0.08)
        f.mund(t + 0.08 * j, "schock", 0.1)
        f.brow(t + 0.08 * j, "schreck", 0.1)
    c.gezeigt.add("handy_gross")
    c.schieb("handy_gross", [(c.t0 - 1, (0.140, 0.01, 1.39)), (c.t1, (0.136, -0.04, 1.39))], "linear")
    c.dreh("handy_gross", 1, [(c.t0 - 1, 5)])
    c.pov.at(c.t0, (0.0, 0.62, 1.46), (0.0, -1.0, 1.32), 0.01, lens=23)
    c.pov.at(c.t0, (0.0, 0.56, 1.45), (0.0, -1.0, 1.32), c.t1 - c.t0)


# ================================================================ „Jetzt weinen alle drei und legen noch was drauf.“
@shot("05a_weinen", "tuer", lambda T: T.S("p05") - 0.05, fx=["punch"], hq=True)
def s05a(c):
    tuer(c)
    schneefall(c, y=(-3.4, -2.0), seed=8)
    fs = kinder(c, ((0.0, -0.84), (0.48, -0.98), (-0.48, -0.98)), look="cam", mund="schock", augen="hundeblick", braue="schreck", arm="stehen")
    for j, (nm, f) in enumerate(zip(KINDER, fs)):
        plappern(f, c.t0 - 0.1, c.t1 + 0.1, seed=6 + j, staerke=1.0)
        c.halte(nm, "kopf", "traenen")
        traenenstrom(c, nm, c.t0 - 0.5, k0=8 * j, seed=j)
        c.wackel(f"{nm}_hals", 1, c.t0 - 1, c.t1 + 1, 7, 2.2 + 0.2 * j)
    c.pov.at(c.t0, (0.0, 0.94, 1.38), (0.0, -1.0, 1.34), 0.01, lens=25)
    c.pov.at(c.t0, (0.0, 0.80, 1.38), (0.0, -1.0, 1.34), c.t1 - c.t0)


@shot("05b_drauf", "tuer", lambda T: T.W("p05", 4) - 0.05, hq=True)
def s05b(c):
    """Teddy, Mandarine, Lolli, Zwanziger, und eine Krone nach der anderen auf deinen Kopf."""
    c.licht_seite = -34
    tuer(c)
    g = figur(c, "Gamer", (0.0, 0.00), 0, look="cam", arm="kasse_r", mund="grinsen", augen="hundeblick", braue="schreck", schwank=0.6)
    bx, by, bz = 0.0, -0.36, 0.98
    c.schieb("kasse", [(c.t0 - 1, (bx, by, bz))])
    oben = bz + 0.275
    a, n = c.W("p05", 5) - 0.12, 9
    takt = max(0.10, (c.t1 - 0.28 - a) / n)
    plan = (("gabe_0", (-0.075, by + 0.03, oben), None), ("krone_0", None, 0), ("gabe_1", (0.085, by - 0.03, oben), None), ("gabe_2", (0.120, by + 0.05, oben + 0.02), None), ("krone_1", None, 1),
            ("gabe_3", (0.030, by - 0.08, oben), None), ("gabe_4", (0.055, by + 0.06, oben), None), ("krone_2", None, 2), ("gabe_5", (0.100, by - 0.075, oben + 0.06), None))
    kopf = auge(c, "Gamer")
    for j, (nm, p, st) in enumerate(plan):
        t = a + takt * j
        if st is not None:
            p = (kopf.x + 0.004 * (-1) ** st, kopf.y + 0.13, kopf.z + 0.118 + 0.088 * st)
            c.dreh(nm, 1, [(c.t0 - 1, 7 * (-1) ** st)])
            c.dreh(nm, 2, [(c.t0 - 1, 20 * st)])
        c.schieb(nm, [(c.t0 - 1, (p[0], p[1], p[2] + 1.3)), (t, (p[0], p[1], p[2] + 1.3)), (t + 0.16, tuple(p))], "in")
        if st is not None:
            g.bend(t + 0.16, (5, 0), 0.05)
            g.bend(t + 0.24, (0, 0), 0.10)
    fs = kinder(c, ((-0.02, -1.20), (0.60, -1.00), (-0.62, -1.00)), rot=180, look=(0.0, 0.0, 1.6), arm="stehen")
    for j, f in enumerate(fs):
        f.arm(a + 0.18 * j, "beide", "hochhalten", 0.14)
        f.arm(a + 0.18 * j + 0.34, "beide", "jubel", 0.2)
    c.pov.at(c.t0, (0.10, -2.25, 2.10), (0.0, 0.0, 1.42), 0.01, lens=26)
    c.pov.at(c.t0, (0.06, -2.12, 2.12), (0.0, 0.0, 1.46), c.t1 - c.t0)


# ================================================================ „… das WLAN-Passwort geschrieben“
@shot("06a_kreide", "tuer", lambda T: T.S("p06") - 0.05, hq=True)
def s06a(c):
    """Der Kleinste steht auf der Spendenkasse und schreibt mit Kreide an die Tür, einer hält ihn fest."""
    c.licht_seite = -34
    tuer(c, 0)
    schneefall(c, y=(-1.9, -1.4), seed=7)
    a, b = c.W("p06", 1), c.W("p06", 6)
    c.schieb("kasse", [(c.t0 - 1, (0.34, -0.36, 0.0))])
    g = figur(c, "K1", (0.34, -0.36), 180, z=0.265, look=(-0.05, 0.1, 1.70), arm=("kreide_l", "stehen"), mund="grinsen", augen="auf")
    c.wackel("K1_schulter_l", 2, c.t0, c.t1, 5, 4.2)
    f = figur(c, "K3", (0.66, -0.80), 158, look=(0.30, -0.2, 1.45), arm="stuetzt", mund="normal", augen="wach", braue="schreck", schwank=0.8)
    c.halte("K1", "l", "objekt", name="kreide", loc=(0, -0.03, -0.09))
    for k in range(3):
        c.skal(f"segen_{k}", [(c.t0 - 1, 0.001), (a + (b - a) * k / 3.0, 0.001), (a + (b - a) * k / 3.0 + 0.10, 1.0)], "out")
    h = figur(c, "K2", (-0.60, -0.86), 196, look=(0.0, 0.1, 1.66), arm=("stehen", "stern_r"), mund="grinsen", augen="auf")
    stern_halten(c, tempo=40)
    c.pov.at(c.t0, (-0.12, -2.85, 1.40), (0.03, 0.0, 1.30), 0.01, lens=25)
    c.pov.at(c.t0, (-0.12, -2.68, 1.42), (0.03, 0.0, 1.36), c.t1 - c.t0)


@shot("06b_wlan", "tuer", lambda T: T.W("p06", 7) - 0.05, fx=["punch"], hq=True)
def s06b(c):
    """Du tippst es ab. Drei Kronen auf dem Kopf, Zunge fast raus."""
    c.licht_seite = -34
    tuer(c, 0)
    for k in range(3):
        c.skal(f"segen_{k}", [(c.t0 - 1, 1.0)])
        c.gezeigt.add(f"segen_{k}")
    t = c.W("p06", 9) + 0.38                                # mitten in „WLAN-Passwort“: verbunden!
    c.gezeigt.add("handy_sucht")
    c.schieb("handy_sucht", [(c.t0 - 1, (0.135, -0.60, 1.285)), (t, (0.135, -0.60, 1.285)), (t + 0.001, (0.135, -0.60, -6.0))], "linear")
    c.schieb("handy_da", [(c.t0 - 1, (0.135, -0.60, -6.0)), (t, (0.135, -0.60, -6.0)), (t + 0.001, (0.135, -0.60, 1.285))], "linear")
    c.skal("handy_da", [(t, 1.0), (t + 0.07, 1.10), (t + 0.18, 1.0)])
    for nm in ("handy_sucht", "handy_da"):
        c.dreh(nm, 1, [(c.t0 - 1, 4)])
    c.pov.at(c.t0, (0.02, -1.46, 1.54), (0.02, 0.0, 1.50), 0.01, lens=26)
    c.pov.at(c.t0, (0.02, -1.38, 1.54), (0.02, 0.0, 1.50), c.t1 - c.t0)


@shot("06c_verbunden", "tuer", lambda T: T.W("p06", 10) - 0.04, fx=["punch"], hq=True)
def s06c(c):
    """Verbunden! Du jubelst mit drei Kronen auf dem Kopf, die Kinder gucken sich an."""
    c.licht_seite = -34
    tuer(c, 0)
    schneefall(c, y=(-1.9, -1.4), seed=7)
    for k in range(3):
        c.skal(f"segen_{k}", [(c.t0 - 1, 1.0)])
        c.gezeigt.add(f"segen_{k}")
    g = figur(c, "Gamer", (0.30, -0.62), 0, look="cam", arm=("jubel", "jubel"), mund="grinsen", augen="riesig")
    c.huepf("Gamer_root", c.t0, c.t1, 0.06, 2.4)
    kronen_stapel(c)
    c.halte("Gamer", "r", "handy", bild="wlan_da.png", welt=dict(vorn="kamera", griff=(0, 0.004, -0.04)))
    f = figur(c, "K1", (-0.52, -1.00), 60, look=(0.3, -0.6, 1.5), arm="stehen", mund="normal", augen="wach", braue="skeptisch")
    f.look(c.t0 + 0.22, "cam", 0.2)
    h = figur(c, "K3", (-0.98, -1.12), 70, look=(0.3, -0.6, 1.5), arm="stehen", mund="normal", augen="wach", braue="skeptisch")
    h.look(c.t0 + 0.30, "cam", 0.2)
    c.pov.at(c.t0, (-0.20, -3.05, 1.42), (-0.14, -0.6, 1.36), 0.01, lens=26)
    c.pov.at(c.t0, (-0.20, -2.92, 1.42), (-0.14, -0.6, 1.38), c.t1 - c.t0)
