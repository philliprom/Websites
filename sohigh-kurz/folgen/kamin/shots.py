"""Einstellungen für „Familie aus den Flammen gerettet“.

Bildidee: Das Feuer ist von der ersten Sekunde an als Kaminvideo zu erkennen (Titelleiste „KAMINFEUER · 10 STUNDEN · 4K“). Alle retten, löschen,
fluten, nur der Fernseher brennt weiter. Papa schläft durch, bis jemand ausschaltet.
"""
from regie import *
from regie import SHOTS                                     # noqa: F401
import set_kamin as S

SPRECHER.update({"papa": ("Papa_s",)})
SEEDS = {"Papa_s": 3, "Oma_s": 5, "Chef": 8, **{f"FW{k}": 11 + k for k in range(11)}}
SETLOOK = {"haus": dict(bg="#3a3468", light=(0.45, -0.5, 0.75), shadow=0.30, licht="kamera")}
TX, TY, TZ = S.TV
SX, SY = S.SESSEL
GZ = S.GZ
HEIM = (-1.15, -4.3)                   # Papas Platz im Schnee, Blick zum Haus
WASSER_Z = 0.62


# ---------------------------------------------------------------- Dinge, die sich immer bewegen
def feuer(c, staerke=1.0):
    """Die Flammen im Fernseher lodern, jede in ihrem eigenen Takt."""
    for k in range(S.N_FLAMMEN):
        f1, f2, p = 1.7 + 0.23 * (k % 5), 3.1 + 0.31 * (k % 4), k * 1.9
        keys, t = [], c.t0 - 0.2
        while t < c.t1 + 0.3:
            s = 0.88 + 0.20 * math.sin(2 * math.pi * f1 * t + p) + 0.10 * math.sin(2 * math.pi * f2 * t + 2 * p)
            keys.append((t, (1.06 - 0.14 * (s - 0.88), 1.0, max(0.3, s * staerke))))
            t += 0.08
        c.skal(f"fl_{k}", keys, "linear")
        c.wackel(f"fl_{k}", 1, c.t0 - 1, c.t1 + 1, 6, 1.1 + 0.27 * (k % 4))


def tv_aus(c, t):
    """Bild fällt zu einer hellen Linie zusammen, dann schwarz."""
    c.skal("tv_aus", [(t - 0.02, 0.001), (t, 1.0)], "linear")
    c.skal("tv_linie", [(t - 0.02, 0.001), (t, (1, 1, 1.4)), (t + 0.10, (0.6, 1, 0.5)), (t + 0.20, (0.03, 1, 0.5)), (t + 0.22, 0.001)], "linear")


def tueren(c, auf=100):
    c.dreh("tuer_l", 2, [(c.t0, auf)])
    c.dreh("tuer_r", 2, [(c.t0, -auf)])


def heil(c):
    c.gezeigt.add("scheibe")


def flocken(c):
    for g, v in ((0, 0.9), (1, 1.25)):
        a = -((c.t0 * v) % 2.5)
        c.schieb(f"flocken_{g}", [(c.t0, (0, 0, a)), (c.t1 + 0.2, (0, 0, a - v * (c.t1 + 0.2 - c.t0)))], "linear")


def sessel(c, pos, rot, v=0.0, z=0.0, kipp=0.0, schlaf=True, dackel=False):
    """Sessel mit schlafendem Papa; gleitet mit v m/s in Blickrichtung."""
    d = vorn(rot)
    c.dreh("sessel", 2, [(c.t0, rot)])
    if kipp:
        c.dreh("sessel", 0, [(c.t0, kipp)])
    if v:
        gleiten(c, "sessel", (pos[0], pos[1], z), rot, v)
    else:
        c.schieb("sessel", [(c.t0, (pos[0], pos[1], z))])
    q = V((pos[0], pos[1], 0)) - d * 0.05
    p = figur(c, "Papa_s", (q.x, q.y), rot, z=z, look=tuple(q + d * 2.0 + V((0, 0, z + 2.05))), arm="bauch", augen="zu" if schlaf else "riesig", braue="neutral",
              mund="schock", schwank=1.2)
    p.blink_off = True
    if v:
        mit(c, p, rot, v)
    if schlaf:                                            # schnarcht: Mund auf, Mund zu
        t, auf = c.t0 + 0.45, False
        while t < c.t1:
            p.mund(t, "schock" if auf else "normal", 0.25)
            t, auf = t + 0.55, not auf
    if dackel:
        b = V((pos[0], pos[1], z)) + d * 0.20
        c.dreh("dackel", 2, [(c.t0, rot)])
        c.schieb("dackel", [(c.t0, (b.x, b.y, z + 0.60)), (c.t1 + 0.2, tuple(V((b.x, b.y, z + 0.60)) + d * (v * (c.t1 + 0.2 - c.t0))))], "linear")
    return p


def oma(c, pos, rot, z=0.0, look="cam", **kw):
    o = figur(c, "Oma_s", pos, rot, z=z, look=look, arm="kalender", augen=kw.pop("augen", "halb"), mund="normal", schwank=1.0, **kw)
    c.halte("Oma_s", "r", "strickzeug", loc=(0.037, -0.035, -0.093), rot=(110.0, 41.1, -10.7), streifen=5, breite=0.11, hoehe=0.045)
    c.wackel("Oma_s_ellbogen_r", 0, c.t0 - 1, c.t1 + 1, 5, 3.2)
    return o


def im_schnee(c, rot=180, schlaf=True, hund=(0.74, 1.05)):
    """Die gerettete Familie im Garten: Papa im Sessel, Oma auf dem Schneehaufen, der Dackel davor."""
    x, y = HEIM
    p = sessel(c, (x, y), rot, z=GZ, schlaf=schlaf)
    c.schieb("haufen_0", [(c.t0, (x + 1.55, y + 0.15, GZ))])
    o = oma(c, (x + 1.50, y + 0.20), rot, z=GZ + 0.02)
    c.schieb("dackel", [(c.t0, (x + hund[0], y + hund[1], GZ + 0.02))])
    c.dreh("dackel", 2, [(c.t0, rot + 25)])
    c.wackel("dackel_schwanz", 2, c.t0 - 1, c.t1 + 1, 30, 4.5)
    return p, o


def spritzen(c, k, von, nach, t0=None, seed=2):
    """Strahl k vom Rohr zum Ziel, mit Gischt und Tropfen."""
    a, b = V(von), V(nach)
    d = b - a
    t0 = c.t0 - 0.2 if t0 is None else t0
    yaw = math.degrees(math.atan2(d.x, -d.y))
    hoehe = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    n = f"strahl_{k}"
    c.schieb(n, [(c.t0, tuple(a))])
    c.dreh(n, 2, [(c.t0, yaw)])
    c.dreh(n, 0, [(c.t0, -hoehe)])
    keys, t = [(t0, (1, 0.02, 1)), (t0 + 0.14, (1, d.length, 1))], t0 + 0.2
    rnd = random.Random(seed + k)
    while t < c.t1 + 0.2:
        q = rnd.uniform(0.84, 1.18)
        keys.append((t, (q, d.length, q)))
        t += 0.07
    c.skal(n, [(t0 - 0.02, 0.001)] + keys, "linear")
    c.schieb(f"platsch_{k}", [(c.t0, tuple(b - d.normalized() * 0.06))])
    c.skal(f"platsch_{k}", [(t0 + 0.10, 0.001)] + [(t0 + 0.14 + 0.06 * j, rnd.uniform(0.75, 1.35)) for j in range(int((c.t1 - t0) / 0.06) + 3)], "linear")
    c.dreh(f"platsch_{k}", 1, [(t0, 0), (c.t1 + 0.2, 900)], "linear")
    for j in range(7):                                    # Tropfen spritzen vom Ziel weg
        m = k * 7 + j
        if m >= S.N_TROPFEN:
            break
        keys, t = [], t0 + 0.14 + 0.05 * j
        while t < c.t1 + 0.2:
            w = V((rnd.uniform(-0.8, 0.8), rnd.uniform(-1.3, -0.2), rnd.uniform(0.3, 1.5)))
            for u in (0.0, 0.1, 0.2, 0.3, 0.38):
                p = b + w * u + V((0, 0, -3.2 * u * u))
                keys.append((t + u, (p.x, p.y, p.z)))
            t += 0.42
        c.schieb(f"tropfen_{m}", keys, "linear")


def flut(c, z=WASSER_Z):
    """Das Zimmer steht unter Wasser; die Oberfläche schaukelt."""
    c.schieb("wasser", [(c.t0 - 1 + 0.4 * j, (0.05 * math.sin(j), 0, z + 0.012 * math.sin(1.7 * j))) for j in range(int((c.t1 - c.t0 + 2.4) / 0.4) + 1)])


def treibt(c, name, pos, rot=0.0, amp=0.03, f=0.8, drift=(0, 0)):
    n = int((c.t1 - c.t0 + 2.2) / 0.15) + 1
    c.schieb(name, [(c.t0 - 1 + 0.15 * j, (pos[0] + drift[0] * (0.15 * j - 1), pos[1] + drift[1] * (0.15 * j - 1), pos[2] + amp * math.sin(2 * math.pi * f * 0.15 * j))) for j in range(n)], "linear")
    c.dreh(name, 2, [(c.t0, rot)])
    c.wackel(name, 1, c.t0 - 1, c.t1 + 1, 6, f * 1.1)


def brocken(c, t0, mitte, n=16, v=1.6, seed=3, hoch=1.6):
    """Schneebrocken spritzen hoch."""
    rnd = random.Random(seed)
    for k in range(n):
        a = rnd.uniform(0, 6.28)
        w = V((math.cos(a) * rnd.uniform(0.3, 1.0) * v, math.sin(a) * rnd.uniform(0.3, 1.0) * v, rnd.uniform(0.5, 1.0) * hoch * 1.5))
        keys = [(t0 + 0.09 * j, tuple(V(mitte) + w * (0.09 * j) + V((0, 0, -4.2 * (0.09 * j) ** 2)))) for j in range(9)]
        c.schieb(f"brocken_{k}", [(t, (p[0], p[1], max(GZ - 0.1, p[2]))) for t, p in keys], "linear")
        c.skal(f"brocken_{k}", [(t0 - 0.02, 0.001), (t0, 1.0)], "linear")
        for ax in (0, 1, 2):
            c.dreh(f"brocken_{k}", ax, [(t0, rnd.uniform(0, 360)), (t0 + 1.2, rnd.uniform(-500, 800))], "linear")


def fw(c, k, pos, rot, **kw):
    return figur(c, "Chef" if k < 0 else f"FW{k}", pos, rot, **kw)


# ================================================================ Refrain: aus der Tür in den Schnee
@shot("01a_high", "haus", lambda T: 0.0, fx=["refrain"], hq=True)
def s01a(c):
    v, x, y0 = 1.0, -1.42, -0.95
    sessel(c, (x, y0), -6, v=v, z=0.0, kipp=7, dackel=True)
    g = figur(c, "Gamer", (x + 0.26, y0 + 0.98), -6, look="cam", arm="schieben", mund="schock", augen="riesig", braue="schreck")
    g.blink_off = True
    lauf(c, g, v, 1.9)
    arm_ruhig(g, "l")
    arm_ruhig(g, "r")
    refrain_schlag(c, g, c.W("p01", 4))
    c.wackel("dackel_kopf", 1, c.t0 - 1, c.t1 + 1, 16, 3.2)
    tueren(c)
    heil(c)
    feuer(c, 1.15)
    flocken(c)
    brocken(c, c.t0 + 0.12, (x, y0 - 1.0, GZ), v=1.5)
    c.pov.at(c.t0, (-0.58, -4.05, 1.78), (-1.02, -0.2, 1.10), 0.01, lens=24)
    c.pov.at(c.t0, (-0.80, -5.55, 1.66), (-1.16, -1.4, 1.00), c.t1 - c.t0)


@shot("01b_oma", "haus", lambda T: T.W("p01", 5) - 0.04)
def s01b(c):
    """Oma fliegt strickend durchs Bild und landet im Schneehaufen neben Papa."""
    x, y = HEIM
    sessel(c, (x - 0.15, y + 1.3), 0, z=GZ, kipp=0, dackel=False)
    c.schieb("haube_kopf", [(c.t0, (x - 0.15, y + 1.36, 1.55 + GZ))])
    c.schieb("haufen_0", [(c.t0, (x + 1.25, y + 1.0, GZ))])
    o = oma(c, (x + 1.25, y + 1.05), 0, z=GZ + 0.02)
    t_l = c.t0 + 0.42

    def flug(t):
        u = min(1.0, max(0.0, (t - c.t0 + 0.10) / (t_l - c.t0 + 0.10)))
        return V(((1 - u) * -0.6, (1 - u) * 1.7, 0.95 * math.sin(math.pi * min(1.0, 0.25 + 0.75 * u)) * (1 if u < 1 else 0)))
    o.follow = flug
    o.kipp(c.t0 - 0.05, (-26, 14), 0.01)
    o.kipp(t_l - 0.16, (0, 0), 0.16)
    brocken(c, t_l, (x + 1.25, y + 0.7, GZ + 0.15), v=1.3)
    tueren(c)
    heil(c)
    feuer(c)
    flocken(c)
    c.pov.at(c.t0, (x + 0.85, y - 1.75, 1.12), (x + 0.50, y + 1.6, 0.92), 0.01, lens=23)
    c.pov.at(c.t0, (x + 0.80, y - 1.35, 1.10), (x + 0.52, y + 1.6, 0.82), c.t1 - c.t0)


@shot("01c_gerettet", "haus", lambda T: T.W("p01", 9) - 0.05, fx=["punch"], hq=True)
def s01c(c):
    """Heldenbild: Du vor dem „brennenden“ Haus, die Familie um dich herum."""
    x, y = -1.05, -3.5
    sessel(c, (x - 1.02, y + 0.55), 12, z=GZ)
    c.schieb("haube_kopf", [(c.t0, (x - 1.0, y + 0.64, 1.55 + GZ))])
    c.schieb("haufen_0", [(c.t0, (x + 1.15, y + 0.35, GZ))])
    oma(c, (x + 1.15, y + 0.40), -10, z=GZ + 0.02)
    g = figur(c, "Gamer", (x, y), 0, z=GZ, look="cam", arm="simba", mund="grinsen", augen="riesig")
    c.schieb("dackel", [(c.t0, (x, y - 0.30, 1.66 + GZ))])
    c.dreh("dackel", 2, [(c.t0, 0)])
    c.dreh("dackel", 0, [(c.t0, -8)])
    c.wackel("dackel_schwanz", 2, c.t0 - 1, c.t1 + 1, 34, 5)
    c.wackel("dackel_kopf", 2, c.t0 - 1, c.t1 + 1, 12, 1.4)
    tueren(c)
    heil(c)
    feuer(c, 1.1)
    flocken(c)
    c.pov.at(c.t0, (x + 0.52, y - 3.15, 0.86), (x + 0.12, y + 1.0, 1.18), 0.01, lens=24)
    c.pov.at(c.t0, (x + 0.50, y - 2.55, 0.82), (x + 0.12, y + 1.0, 1.24), c.t1 - c.t0)


# ================================================================ Tag 34
@shot("02a_tag34", "haus", lambda T: T.S("p02") - 0.05, hq=True)
def s02a(c):
    g = figur(c, "Gamer", (0.10, 2.35), 186, look="cam", augen="halb", mund="normal", arm=("stehen", "stehen"))
    t = c.W("p02", 1)
    g.zwinker += [(t + 0.25, t + 0.47, 0), (t + 0.65, t + 0.85, 1)]
    g.eyes(c.W("p02", 3), "riesig", 0.10)
    g.mund(c.W("p02", 3) + 0.05, "schock", 0.12)
    g.arm(c.W("p02", 3), "beide", "kopf_schutz", 0.2)
    heil(c)
    tueren(c, 0)
    p = auge(c, "Gamer")
    c.pov.at(c.t0, (p.x - 0.24, p.y + 0.98, p.z + 0.02), (p.x, p.y, p.z - 0.085), 0.01, lens=31)
    c.pov.at(c.t0, (p.x - 0.20, p.y + 0.84, p.z + 0.03), (p.x, p.y, p.z - 0.085), c.t1 - c.t0)
    c.pov.tilt(c.t0, 4, 0.01)
    c.pov.tilt(c.t0, -4, c.t1 - c.t0)


@shot("02b_brennt", "haus", lambda T: T.W("p02", 4) - 0.04, hq=True)
def s02b(c):
    """Über Papas Sessel hinweg auf das Feuer: ein Kaminvideo."""
    sessel(c, (SX, SY), 180)
    feuer(c, 1.1)
    c.pov.at(c.t0, (-0.10, 0.55, 1.95), (TX + 0.10, TY, 1.02), 0.01, lens=26)
    c.pov.at(c.t0, (-0.45, 1.25, 1.75), (TX + 0.02, TY, 1.14), c.t1 - c.t0)
    c.licht_seite = -38


@shot("02c_papa", "haus", lambda T: T.W("p02", 8) - 0.04)
def s02c(c):
    """Vom Fernseher aus: Papa schnarcht, dahinter stehst du und begreifst."""
    sessel(c, (SX, SY), 180)
    g = figur(c, "Gamer", (-0.28, 1.28), 180, look=(TX + 0.2, TY, 1.3), augen="riesig", braue="schreck", mund="schock", arm="kopf_schutz")
    c.schieb("fernbedienung", [(c.t0, (SX - 0.415, SY + 0.15, 0.665))])
    c.dreh("fernbedienung", 2, [(c.t0, 190)])
    heil(c)
    tueren(c, 0)
    c.pov.at(c.t0, (SX + 0.95, SY + 2.0, 1.45), (SX + 0.26, SY - 0.2, 0.96), 0.01, lens=24)
    c.pov.at(c.t0, (SX + 0.75, SY + 1.7, 1.42), (SX + 0.24, SY - 0.2, 0.98), c.t1 - c.t0)


# ================================================================ Alle raus
@shot("03a_sessel", "haus", lambda T: T.S("p03") - 0.05, fx=["punch"])
def s03a(c):
    v, y0, x = 1.55, 3.10, -1.10
    sessel(c, (x, y0), 0, v=v)
    g = figur(c, "Gamer", (x + 0.14, y0 + 0.98), 0, look=(x + 0.4, -4, 1.3), arm="schieben", mund="schock", augen="wach", braue="boese")
    lauf(c, g, v, 2.2)
    arm_ruhig(g, "l")
    arm_ruhig(g, "r")
    c.wackel("sessel", 1, c.t0 - 1, c.t1 + 1, 1.8, 5)
    feuer(c)
    tueren(c)
    heil(c)
    fahrt(c, 0, v)
    c.pov.at(c.t0, (x + 0.42, y0 - 2.55, 1.66), (x + 0.10, y0 + 0.4, 1.06), 0.01, lens=23)
    c.pov.at(c.t0, (x + 0.38, y0 - 2.25, 1.60), (x + 0.10, y0 + 0.4, 1.04), c.t1 - c.t0)
    c.pov.shake = 1.6


@shot("03b_oma", "haus", lambda T: T.W("p03", 5) - 0.04, fx=["punch"])
def s03b(c):
    """Oma fliegt samt Strickzeug durch die Tür."""
    o = oma(c, (-1.05, -0.5), 0, z=0.15, look="cam", augen="wach")
    d = c.t1 - c.t0
    o.follow = lambda t: V((0.35 * (t - c.t0) / d, -2.2 * (t - c.t0) / d, 1.05 * math.sin(math.pi * (0.18 + 0.72 * (t - c.t0) / d)) - 0.55))
    o.kipp(c.t0, (-18, 10), 0.01)
    o.kipp(c.t0, (24, -12), d)
    g = figur(c, "Gamer", (-1.05, 0.35), 0, look=(-0.8, -3, 1.2), arm="geben", mund="schock", augen="riesig")
    tueren(c)
    heil(c)
    feuer(c)
    flocken(c)
    c.pov.at(c.t0, (0.75, -4.9, 1.25), (-0.75, -0.8, 1.22), 0.01, lens=24)
    c.pov.at(c.t0, (0.70, -5.1, 1.20), (-0.60, -1.4, 1.10), d)


@shot("03c_dackel", "haus", lambda T: T.W("p03", 7) - 0.04, fx=["punch"])
def s03c(c):
    """Der Dackel rodelt auf dem Sofakissen hinterher."""
    d = c.t1 - c.t0
    weg = [(c.t0 + d * u, (-1.15 + 0.5 * u, -1.5 - 2.3 * u, GZ + 0.12 + 0.10 * abs(math.sin(7 * u)))) for u in (0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2)]
    c.schieb("schwimmkissen", weg, "linear")
    c.dreh("schwimmkissen", 2, [(c.t0, 78)])
    c.schieb("dackel", [(t, (p[0], p[1] - 0.05, p[2] + 0.13)) for t, p in weg], "linear")
    c.dreh("dackel", 2, [(c.t0, 12)])
    c.wackel("dackel_kopf", 1, c.t0 - 1, c.t1 + 1, 18, 4.5)
    c.wackel("dackel_schwanz", 2, c.t0 - 1, c.t1 + 1, 40, 6)
    brocken(c, c.t0 + 0.05, (-1.0, -2.4, GZ), v=1.5, hoch=0.9)
    tueren(c)
    heil(c)
    feuer(c)
    flocken(c)
    c.pov.at(c.t0, (-0.35, -5.35, 0.42), (-0.95, -2.0, 0.42), 0.01, lens=25)
    c.pov.at(c.t0, (-0.35, -5.55, 0.40), (-0.70, -3.0, 0.32), d)


@shot("03d_schnee", "haus", lambda T: T.W("p03", 9) - 0.04, hq=True)
def s03d(c):
    """Von der Terrasse in den Garten: alle im Schnee, Papa schläft weiter. Du klopfst dir die Hände ab."""
    im_schnee(c)
    x, y = HEIM
    g = figur(c, "Gamer", (x + 0.52, y - 1.0), 180, z=GZ, look="cam", arm="posen", mund="grinsen", augen="wach")
    flocken(c)
    c.pov.at(c.t0, (x + 0.55, y + 3.75, 1.45), (x + 0.38, y - 0.8, 0.72), 0.01, lens=24)
    c.pov.at(c.t0, (x + 0.50, y + 3.45, 1.40), (x + 0.38, y - 0.8, 0.74), c.t1 - c.t0)


# ================================================================ Die Feuerwehr
@shot("04a_feuerwehr", "haus", lambda T: T.S("p04") - 0.05, hq=True)
def s04a(c):
    """Blaulicht hinterm Zaun, Männer rennen auf uns zu, Papa schläft."""
    x, y = HEIM
    sessel(c, (x - 0.02, y + 0.9), 172, z=GZ)
    c.schieb("haube_kopf", [(c.t0, (x - 0.02, y + 0.84, 1.55 + GZ))])
    ax, ay = S.AUTO
    c.schieb("auto", [(c.t0 - 0.1, (ax + 3.4, ay, GZ)), (c.t0 + 0.75, (ax, ay, GZ))], "out")
    for k in (0, 1):
        c.skal(f"auto_blau_{k}", [(c.t0 + 0.18 * j, 1.35 if (j + k) % 2 else 0.8) for j in range(int((c.t1 - c.t0) / 0.18) + 2)], "linear")
    for k, (px, py, v) in enumerate(((0.72, -6.0, 2.6), (0.05, -7.0, 2.8), (1.35, -7.2, 2.7), (0.55, -8.0, 2.9), (-0.75, -7.8, 2.8))):
        f = fw(c, k, (px, py), 180, z=GZ, look=(px * 0.5, 0, 1.3), arm="rennen", mund="schock", augen="wach", braue="boese")
        lauf(c, f, v, 2.0)
    flocken(c)
    c.pov.at(c.t0, (-0.10, -0.75, 1.50), (-0.35, -6.0, 1.02), 0.01, lens=23)
    c.pov.at(c.t0, (-0.15, -0.55, 1.50), (-0.35, -6.0, 1.04), c.t1 - c.t0)
    c.pov.shake = 1.2


@shot("04b_fenster", "haus", lambda T: T.W("p04", 4) - 0.04, fx=["punch"])
def s04b(c):
    """Kopfüber durchs Wohnzimmerfenster, einer nach dem anderen."""
    d = c.t1 - c.t0
    fx = (S.FENSTER[0] + S.FENSTER[1]) / 2
    for k, (dt, x0, x1) in enumerate(((-0.16, fx - 0.25, 0.55), (0.12, fx + 0.30, 1.75), (0.42, fx - 0.10, 0.95), (0.70, fx + 0.15, 1.45))):
        f = fw(c, k, (x0, -1.0), 180, z=0.0, look="cam", arm="hand_hoch", mund="schock", augen="riesig")
        t_s = c.t0 + dt

        def flug(t, t_s=t_s, x0=x0, x1=x1):
            u = max(-0.4, (t - t_s) / 0.62)
            return V(((x1 - x0) * u, 2.9 * u, 0.62 + 0.72 * u - 1.25 * u * u))
        f.follow = flug
        f.kipp(c.t0, (72, 0), 0.01)
        f.kipp(t_s + 0.3, (100, 0), 0.4)
    rnd = random.Random(4)
    for k in range(S.N_SCHERBEN):
        p0 = V((rnd.uniform(0.45, 2.05), 0.0, rnd.uniform(1.05, 2.1)))
        w = V((rnd.uniform(-0.8, 0.8), rnd.uniform(1.0, 3.2), rnd.uniform(0.0, 1.6)))
        t0 = c.t0 + 0.02
        c.schieb(f"scherbe_{k}", [(t0 + 0.12 * j, tuple(p0 + w * (0.12 * j) + V((0, 0, -3.5 * (0.12 * j) ** 2)))) for j in range(9)], "linear")
        for ax in (0, 1, 2):
            c.dreh(f"scherbe_{k}", ax, [(t0, rnd.uniform(0, 360)), (t0 + 1.2, rnd.uniform(-600, 800))], "linear")
    flocken(c)
    c.pov.at(c.t0, (fx - 0.35, 3.55, 1.42), (fx, 0.0, 1.42), 0.01, lens=24)
    c.pov.at(c.t0, (fx - 0.30, 3.75, 1.40), (fx, 0.0, 1.36), d)
    c.pov.shake = 1.8


REIHEN = [(-1.72, 2.62, 0.0), (-0.62, 2.72, 0.0), (0.42, 2.58, 0.0), (-1.18, 2.02, 0.16), (-0.12, 2.06, 0.18), (0.92, 1.98, 0.16),
          (-1.78, 1.42, 0.32), (-0.66, 1.44, 0.34), (0.44, 1.40, 0.32), (-1.24, 0.80, 0.50), (-0.14, 0.82, 0.52), (0.98, 0.80, 0.50)]


@shot("04c_zwoelf", "haus", lambda T: T.W("p04", 6) - 0.04, hq=True)
def s04c(c):
    """Zwölf Mann im Wohnzimmer, vom Fernseher aus gesehen."""
    for k, (x, y, z) in enumerate(REIHEN):
        f = fw(c, k - 1, (x, y), 180 + 6 * ((k * 7) % 5 - 2), z=z, look="cam", arm=("stehen", "posen", "verschraenkt", "stehen")[k % 4], mund="normal", augen="wach" if k % 3 else "riesig",
                 braue="boese" if k % 2 else "skeptisch", schwank=2.5)
        t = c.t0 + 0.05 * ((k * 5) % 12)
        c.huepf(f"{'Chef' if k == 0 else f'FW{k - 1}'}_torso", t, t + 0.30, 0.05, 3.3)
    c.pov.at(c.t0, (-0.45, 4.42, 2.12), (-0.40, 1.9, 1.14), 0.01, lens=17)
    c.pov.at(c.t0, (-0.45, 4.50, 2.16), (-0.40, 1.9, 1.14), c.t1 - c.t0)


@shot("04d_schlaeuche", "haus", lambda T: T.W("p04", 9) - 0.04, fx=["punch"])
def s04d(c):
    """Drei Rohre auf den Fernseher, volles Programm."""
    t0 = c.W("p04", 10)
    plan = ((0, (-2.15, 2.95), (-1.50, TY - 0.1, 1.02)), (1, (-1.72, 1.95), (-1.05, TY - 0.1, 1.42)), (2, (0.12, 2.80), (-0.50, TY - 0.1, 1.02)))
    for k, (x, y), ziel in plan:
        r = heading((x, y), ziel)
        f = fw(c, k, (x, y), r, look=ziel, arm=("geben", "geben"), mund="schock", augen="wach", braue="boese", bend=(8, 0))
        c.wackel(f"FW{k}_torso", 0, t0, c.t1 + 1, 2.5, 9)
        d = vorn(r)
        rohr = V((x, y, 1.10)) + d * 0.50
        c.schieb(f"schlauch_{k}", [(c.t0, tuple(rohr))])
        c.dreh(f"schlauch_{k}", 2, [(c.t0, r)])
        spritzen(c, k, tuple(rohr + d * 0.30), ziel, t0=t0)
    feuer(c)
    c.pov.at(c.t0, (-0.55, 0.35, 2.02), (TX, TY - 0.6, 1.00), 0.01, lens=22)
    c.pov.at(c.t0, (-0.62, 0.70, 1.96), (TX, TY - 0.6, 1.02), c.t1 - c.t0)
    c.pov.shake = 1.4


# ================================================================ Unter Wasser
@shot("05a_wasser", "haus", lambda T: T.S("p05") - 0.05, hq=True)
def s05a(c):
    """Du treibst auf dem Sofapolster durchs Wohnzimmer, neben dir die Ente."""
    flut(c)
    x, y = -0.35, 2.55
    treibt(c, "schwimmkissen", (x, y, WASSER_Z + 0.06), rot=8, amp=0.03, f=0.7, drift=(0.16, 0.10))
    g = figur(c, "Gamer_s", (x, y + 0.02), 176, z=WASSER_Z - 0.28, look="cam", arm="posen", augen="riesig", mund="normal", braue="skeptisch", schwank=3)
    g.follow = lambda t: V((0.16 * (t - c.t0), 0.10 * (t - c.t0), 0.03 * math.sin(2 * math.pi * 0.7 * (t - c.t0 + 1))))
    treibt(c, "ente", (x - 0.95, y + 0.75, WASSER_Z + 0.02), rot=150, f=1.0, drift=(0.25, 0.05))
    for k, (px, py, r) in enumerate(((-1.75, 1.15, 168), (0.85, 1.35, 190), (1.85, 2.3, 215), (0.1, 0.62, 180))):
        f = fw(c, k - 1, (px, py), r, look="cam" if k != 2 else (x, y, 1.0), arm=("stehen", "posen", "verschraenkt", "stehen")[k], augen="wach", braue="skeptisch", mund="normal", schwank=2)
    c.pov.at(c.t0, (-0.85, 4.45, 1.62), (-0.10, 1.9, 0.88), 0.01, lens=21)
    c.pov.at(c.t0, (-0.75, 4.30, 1.58), (-0.05, 1.9, 0.90), c.t1 - c.t0)


@shot("05b_feuer", "haus", lambda T: T.W("p05", 4) - 0.04, hq=True)
def s05b(c):
    """Alle Strahlen drauf, das Feuer lodert ungerührt."""
    flut(c)
    plan = ((0, (-2.0, 2.45), (-1.60, TY - 0.1, 1.00)), (1, (0.05, 2.45), (-0.45, TY - 0.1, 1.02)))
    for k, (x, y), ziel in plan:
        r = heading((x, y), ziel)
        fw(c, k, (x, y), r, look=ziel, arm=("geben", "geben"), augen="wach", braue="boese", bend=(6, 0))
        d = vorn(r)
        rohr = V((x, y, 1.12)) + d * 0.50
        c.schieb(f"schlauch_{k}", [(c.t0, tuple(rohr))])
        c.dreh(f"schlauch_{k}", 2, [(c.t0, r)])
        spritzen(c, k, tuple(rohr + d * 0.30), ziel)
    treibt(c, "ente", (-1.55, 3.55, WASSER_Z + 0.02), rot=60, f=1.0, drift=(0.35, 0.0))
    feuer(c, 1.2)
    c.pov.at(c.t0, (-0.55, 1.35, 1.72), (TX, TY, 1.14), 0.01, lens=25)
    c.pov.at(c.t0, (-0.80, 2.15, 1.55), (TX, TY, 1.20), c.t1 - c.t0)


@shot("05c_gucken", "haus", lambda T: T.W("p05", 7) - 0.04)
def s05c(c):
    """Gegenschuss: tropfnasse Gesichter schauen ins Feuer."""
    flut(c)
    for k, (x, y, z, r) in enumerate(((-1.72, 2.75, 0, 172), (-1.05, 2.15, 0.10, 180), (0.30, 2.25, 0.06, 190), (-0.35, 1.55, 0.16, 180))):
        f = fw(c, (1, -1, 4, 3)[k], (x, y), r, z=z, look=(TX, TY, 1.05), arm="stehen", augen=("halb", "wach", "halb", "wach")[k], braue="skeptisch", mund="normal", schwank=1.5)
    g = figur(c, "Gamer", (-0.40, 2.85), 184, look=(TX, TY, 1.05), arm="stehen", augen="riesig", braue="skeptisch", mund="normal", schwank=1.5)
    for j in range(12):                                   # es tropft von den Helmen
        px, py, pz = ((-1.72, 2.60, 1.78), (-1.05, 2.0, 1.95), (0.30, 2.1, 1.85), (-0.40, 2.70, 1.72))[j % 4]
        dx = 0.13 * math.cos(j * 2.1)
        t = c.t0 - 0.35 + 0.13 * j
        c.schieb(f"tropfen_{j}", [(t + 0.06 * i, (px + dx, py + 0.10, max(WASSER_Z - 0.1, pz - 4.9 * (0.06 * i) ** 2))) for i in range(10)], "linear")
        c.skal(f"tropfen_{j}", [(t, 0.6)])
    treibt(c, "ente", (-1.6, 3.55, WASSER_Z + 0.02), rot=90, f=1.0, drift=(0.75, 0.0))
    c.pov.at(c.t0, (TX + 0.18, TY - 0.12, 1.50), (-0.62, 2.2, 1.26), 0.01, lens=23)
    c.pov.at(c.t0, (TX + 0.18, TY - 0.30, 1.50), (-0.62, 2.2, 1.28), c.t1 - c.t0)


# ================================================================ Die Fernbedienung
@shot("06a_chef", "haus", lambda T: T.S("p06") - 0.05, hq=True)
def s06a(c):
    """Der Chef fischt die Fernbedienung aus dem Wasser und schaut dich an."""
    flut(c)
    f = fw(c, -1, (-0.62, 2.35), 176, look=(-0.9, 3.2, 0.7), arm=("stehen", "greifen"), augen="halb", braue="boese", mund="normal", bend=(20, 0), schwank=1.5)
    c.halte("Chef", "r", "objekt", name="fernbedienung", loc=(0.0, -0.05, -0.09), rot=(70, 0, 0))
    t = c.W("p06", 4)
    f.bend(t - 0.25, (0, 0), 0.3)
    f.arm(t - 0.25, "r", "pokal", 0.3)
    f.look(t, (-1.0, 3.2, 1.55), 0.2)
    f.look(c.W("p06", 5) + 0.1, "cam", 0.2)
    f.eyes(c.W("p06", 5) + 0.1, "schmal", 0.15)
    g = figur(c, "Gamer", (0.28, 1.75), 186, look=(-0.7, 3.0, 1.4), arm="stehen", augen="riesig", mund="normal", braue="skeptisch", schwank=1.5)
    for k, (x, y, r) in enumerate(((-1.75, 1.55, 172), (-0.75, 1.0, 180), (1.25, 1.1, 196))):
        fw(c, k, (x, y), r, look=(-0.7, 3.0, 1.4), arm="stehen", augen="wach", mund="normal", schwank=1.5)
    c.pov.at(c.t0, (-0.95, 4.25, 1.52), (-0.52, 2.3, 1.24), 0.01, lens=25)
    c.pov.at(c.t0, (-0.92, 4.05, 1.52), (-0.52, 2.3, 1.30), c.t1 - c.t0)


@shot("06b_aus", "haus", lambda T: T.W("p06", 6) - 0.04, fx=["punch"], hq=True)
def s06b(c):
    """Klick."""
    flut(c)
    t = c.W("p06", 10)
    f = fw(c, -1, (-0.30, 2.15), 168, look=(TX, TY, 1.25), arm=("stehen", "zeigen"), augen="halb", schwank=1.0)
    c.halte("Chef", "r", "objekt", name="fernbedienung", loc=(0.0, -0.05, -0.09), rot=(90, 0, 0))
    c.wackel("Chef_ellbogen_r", 0, t - 0.08, t + 0.08, 7, 6)
    fw(c, 2, (-2.05, 2.35), 168, look=(TX, TY, 1.25), arm="stehen", schwank=1)
    fw(c, 4, (0.72, 2.75), 200, look=(TX, TY, 1.25), arm="stehen", schwank=1)
    treibt(c, "ente", (-1.35, 3.6, WASSER_Z + 0.02), rot=40, f=1.0)
    feuer(c, 1.1)
    tv_aus(c, t + 0.02)
    c.pov.at(c.t0, (-0.72, 0.95, 1.72), (TX + 0.04, TY, 1.16), 0.01, lens=25)
    c.pov.at(c.t0, (-0.75, 1.25, 1.68), (TX + 0.04, TY, 1.18), c.t1 - c.t0)


# ================================================================ „Hey! Ich guck das noch!“
@shot("07a_hey", "haus", lambda T: T.S("v01") - 0.07, fx=["punch"], hq=True)
def s07a(c):
    x, y = HEIM
    p, o = im_schnee(c, schlaf=True, hund=(-1.10, 0.95))    # sonst ragt er unten links halb ins Bild
    t = c.S("v01")
    p.eyes(t - 0.02, "riesig", 0.06)
    p.brow(t, "boese", 0.1)
    p.look(t - 0.02, "cam", 0.14)
    c.schieb("haube_kopf", [(c.t0, (x, y + 0.01, 1.55 + GZ)), (t, (x, y + 0.01, 1.55 + GZ)), (t + 0.12, (x + 0.16, y + 0.25, 1.66 + GZ)), (t + 0.42, (x + 0.55, y + 0.55, GZ + 0.2))], "linear")
    c.dreh("haube_kopf", 1, [(t, 0), (t + 0.42, 130)])
    w = c.W("v01", 2)
    p.arm(t, "beide", "abwehr", 0.12)
    p.arm(w - 0.05, "l", "zeigen", 0.15)
    p.arm(w - 0.05, "r", "stehen", 0.15)
    p.bend(t, (14, 0), 0.15)
    o.look(t + 0.1, (x, y + 0.2, 1.2), 0.2)
    c.schieb("auto", [(c.t0, (S.AUTO[0], S.AUTO[1], GZ))])
    for k in (0, 1):
        c.skal(f"auto_blau_{k}", [(c.t0 + 0.18 * j, 1.35 if (j + k) % 2 else 0.8) for j in range(int((c.t1 - c.t0) / 0.18) + 2)], "linear")
    flocken(c)
    c.pov.at(c.t0, (x + 0.16, y + 1.95, 1.05), (x + 0.04, y - 0.2, 0.96), 0.01, lens=26)
    c.pov.at(w - 0.08, (x + 0.36, y + 2.30, 1.16), (x + 0.16, y - 0.3, 0.90), 0.22)
