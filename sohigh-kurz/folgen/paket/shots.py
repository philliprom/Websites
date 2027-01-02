"""Einstellungen für „Selbst verschickt“.

Bildidee: Du steckst bis zu den Schultern im Karton, oben guckt der Kopf raus, vorn klebt „ZERBRECHLICH“. Überall hängen Schilder, die
genau das Gegenteil von dem versprechen, was gerade passiert. Der Nachbar sammelt die Pakete vom ganzen Haus, und du bist eins davon.
"""
from mathutils import Euler

from regie import *
from regie import SHOTS                                     # noqa: F401
import set_paket as S

SPRECHER.update({"oma": ("Oma",), "nachbar": ("Nachbar",)})
SEEDS = {"Oma": 3, "Nachbar": 6, "W1": 4, "W2": 8, "W3": 2, "Bote": 5, "F1": 7, "F2": 9}
SETLOOK = {"laden": dict(bg="#e7d6b0", light=(0.45, -0.5, 0.75), shadow=0.24, licht="kamera"),
           "zentrum": dict(bg="#cfd8e6", light=(0.45, -0.5, 0.75), shadow=0.24, licht="kamera"),
           "haus": dict(bg="#eccb8c", light=(0.45, -0.5, 0.75), shadow=0.26, licht="kamera")}
AN.ARM.update({"aufkleb_vor": (-76, 2, -2, -31), "aufkleb_zu": (-62, 92, -4, -71)})      # rechter Arm aus dem Griffloch: Aufkleber halten, anklatschen
B = S.BAND
TORSO = 0.94                                               # Höhe des Oberkörper-Drehpunkts über den Füßen (Prüfung: ORTE=Gamer_torso)
SITZ = 0.16                                                # Unterkante Karton liegt so weit unter dem Drehpunkt


def karton_an(c, g="Gamer", beine=True):
    """Du trägst den Karton. Ohne Beine: Du sitzt im Paket (Beine eingezogen)."""
    c.halte(g, "torso", "objekt", name="kiste", loc=(0, 0, 0), rot=(0, 0, 0))
    if not beine:
        for s in ("l", "r"):
            c.skal(f"{g}_huefte_{s}", [(c.t0 - 1, 0.001)])


def im_paket(c, pos, rot, z, **kw):
    """Du sitzt im Karton, der mit der Unterkante auf Höhe z steht."""
    g = figur(c, "Gamer", pos, rot, z=z + SITZ - TORSO, **kw)
    karton_an(c, beine=False)
    return g


def schraeg(c, g, kx, ky=0.0, kam=(0, -3, 1.2), t=None, dur=0.01):
    """Ganze Figur kippen und trotzdem in die Kamera schauen (kam = Kamerapunkt zur Ruhelage der Figur)."""
    if t is None:                                            # den Standardblick aus figur() ersetzen, sonst gewinnt er ab Bildbeginn
        t, g.looks = c.t0 - 1, [e for e in g.looks if abs(e[0] - c.t0) > 1e-6]
    g.kipp(t, (kx, ky), dur)
    rz, k = Euler((0, 0, math.radians(g.base_rot))).to_matrix(), Euler((math.radians(kx), math.radians(ky), 0)).to_matrix()
    p = V(g.base_pos)
    g.look(max(t, c.t0 - 1), tuple(p + rz @ k.inverted() @ rz.inverted() @ (V(kam) - p)), dur)


def flug(c, g, v, z0=0.0, hoch=0.0, g_=9.81, zeitlupe=1.0):
    """Wurfbahn in Blickrichtung: v m/s waagerecht, hoch m/s nach oben."""
    r, t0 = vorn(g.base_rot), c.t0
    def f(t):
        u = (t - t0) * zeitlupe
        return r * (v * u) + V((0, 0, z0 + hoch * u - 0.5 * g_ * u * u))
    g.follow = f
    return f


def band(c, v=1.1, x0=-5.0, x1=4.0, plan=(), y=0.0):
    """Das Förderband läuft nach +X: Streifen und Pakete wandern gemeinsam. plan: (Nummer, x, y, rot)"""
    n = S.N_STREIFEN
    for k in range(n):
        x = x0 + (x1 - x0) * k / n
        c.schieb(f"streifen_{k}", [(c.t0 - 0.1, (x - 0.1 * v, y, B + 0.003)), (c.t1 + 0.1, (x + v * (c.t1 + 0.1 - c.t0), y, B + 0.003))], "linear")
    for k, x, yy, r in plan:
        c.schieb(f"pk_{k}", [(c.t0 - 0.1, (x - 0.1 * v, yy, B)), (c.t1 + 0.1, (x + v * (c.t1 + 0.1 - c.t0), yy, B))], "linear")
        c.dreh(f"pk_{k}", 2, [(c.t0, r)])


def pakete_fliegen(c, plan, v, zeitlupe=1.0, seed=3):
    """Pakete fliegen mit: (Nummer, Ort zu Bildbeginn, Geschwindigkeit) und drehen sich."""
    rnd = random.Random(seed)
    for k, p, w in plan:
        keys = []
        for j in range(int((c.t1 - c.t0) / 0.05) + 4):
            t = c.t0 - 0.05 + 0.05 * j
            u = (t - c.t0) * zeitlupe
            q = V(p) + V(w) * u + V((0, 0, -4.9 * u * u))
            keys.append((t, (q.x, q.y, max(0.02, q.z))))
        c.schieb(f"pk_{k}", keys, "linear")
        for ax in (0, 1, 2):
            a = rnd.uniform(0, 360)
            c.dreh(f"pk_{k}", ax, [(c.t0 - 0.1, a), (c.t1 + 0.1, a + rnd.choice((-1, 1)) * rnd.uniform(120, 330) * (c.t1 - c.t0) * zeitlupe)], "linear")


def staub(c, t0, mitte, n=None, v=1.5, seed=2, gross=1.0):
    """Staubwolke: platzt auf und schrumpft weg."""
    rnd = random.Random(seed)
    for k in range(n or S.N_STAUB):
        a = 2 * math.pi * k / (n or S.N_STAUB) + rnd.uniform(-0.3, 0.3)
        w = V((math.cos(a) * rnd.uniform(0.6, 1.2), math.sin(a) * rnd.uniform(0.3, 0.8), rnd.uniform(0.2, 0.9))) * v
        c.schieb(f"staub_{k}", [(t0 + 0.05 * j, tuple(V(mitte) + w * (1 - math.exp(-5 * 0.05 * j)) / 5 * 2.2)) for j in range(16)], "linear")
        c.skal(f"staub_{k}", [(t0 - 0.01, 0.001), (t0 + 0.06, 1.0 * gross), (t0 + 0.28, 1.15 * gross), (t0 + 0.62, 0.001)], "linear")


# ================================================================ Refrain: Du fliegst als Paket durch die Halle
@shot("01a_high", "zentrum", lambda T: 0.0, fx=["refrain"], hq=True)
def s01a(c):
    """Von schräg unten: Aufkleber und Gesicht zugleich, hinten die zwei, die dich geworfen haben."""
    v, y0, z = 2.1, -3.0, 0.62
    g = figur(c, "Gamer", (-0.6, y0), 0, z=z, arm="jubel", mund="schock", augen="riesig", braue="schreck")
    g.blink_off = True
    for s_ in ("l", "r"):                                    # Arme rudern in der Luft, das Gesicht bleibt frei
        c.wackel(f"Gamer_schulter_{s_}", 1, c.t0 - 0.5, c.t1 + 0.1, 13, 2.3)
    karton_an(c)
    kam = V((-0.50, y0 - 2.30, 1.02))
    schraeg(c, g, 24, 0, kam=tuple(kam + V((0, 0.2, 0.15))))
    g.kipp(c.t0 - 0.5, (22, -8), 0.01)
    g.kipp(c.t0, (34, 9), c.t1 - c.t0)
    flug(c, g, v, z0=0.0, hoch=2.45, g_=9.81, zeitlupe=0.27)
    refrain_schlag(c, g, c.W("p01", 4))
    g.mund(c.W("p01", 4), "grinsen", 0.1)
    for nm, x, r in (("W1", -1.42, 12), ("W2", 0.22, -12)):
        f = figur(c, nm, (x, -2.15), r, look=(-0.6, y0 - 1.5, 1.9), arm="zombie", mund="grinsen", augen="wach", bend=(16, 0))
        f.arm(c.t0 + 0.35, "beide", "jubel", 0.35)
        f.bend(c.t0 + 0.35, (0, 0), 0.35)
    pakete_fliegen(c, ((0, (-1.75, -3.4, 1.7), (-0.3, -1.1, 2.2)), (3, (0.72, -3.1, 1.9), (0.35, -1.0, 2.0)), (5, (-1.45, -2.6, 2.4), (-0.1, -0.9, 1.7)), (9, (0.62, -4.0, 0.7), (0.5, -1.0, 2.2))), v, 0.30)
    band(c, plan=((6, -3.2, 0.0, 8), (7, -2.1, 0.1, -12), (10, 1.0, 0.0, 20), (12, 2.1, -0.1, -6), (13, -4.2, 0, 30)))
    fahrt(c, 0, v * 0.27)
    c.pov.at(c.t0, tuple(kam), (-0.60, y0, 1.70), 0.01, lens=22)
    c.pov.at(c.t0, tuple(kam + V((0.04, 0.42, 0.0))), (-0.60, y0, 1.78), c.t1 - c.t0)
    c.pov.shake = 1.0


@shot("01b_scan", "zentrum", lambda T: T.W("p01", 5) - 0.04, fx=["punch"], hq=True)
def s01b(c):
    """Auf dem Band durch den Scanner: PIEP."""
    v = 1.15
    t = c.W("p01", 9)                                        # „selbst“: genau unter dem Bogen
    x0 = -1.0 - v * (t - c.t0)
    g = im_paket(c, (x0, 0.0), 0, B, look="cam", arm=("winken", "stehen"), mund="grinsen", augen="riesig", schwank=1.0)
    g.follow = lambda s: V((v * (s - c.t0), 0, 0))
    c.wackel("Gamer_ellbogen_l", 0, c.t0, c.t1, 16, 2.6)
    g.eyes(t - 0.02, "zu", 0.05)
    g.mund(t - 0.02, "schock", 0.06)
    g.eyes(t + 0.30, "riesig", 0.08)
    c.skal("strahl", [(t - 0.05, 0.001), (t - 0.04, 1.0), (t + 0.10, 1.0), (t + 0.11, 0.001)], "linear")
    c.schieb("strahl", [(c.t0, (-1.0, 0, 0))])
    band(c, v, x0 - 3.2, x0 + 4.2, plan=((1, x0 - 1.05, 0.05, 12), (4, x0 - 1.95, -0.05, -14), (6, x0 + 1.0, 0.0, -8), (8, x0 + 1.85, 0.06, 16), (11, x0 - 2.8, 0, 5), (14, x0 + 2.8, 0, -20)))
    f = figur(c, "W3", (-1.9, 1.35), 20, look=(-1.0, 0, 1.3), arm=("huefte", "tuete"), augen="wach", mund="normal", braue="neutral")
    f.look(t + 0.1, "cam", 0.3)
    f.brow(t + 0.1, "skeptisch", 0.2)
    d = v * (c.t1 - c.t0)                                    # die Kamera fährt mit, etwas langsamer als du
    c.pov.at(c.t0, (x0 + 0.42, -2.75, 1.66), (x0 + 0.34, 0, 1.52), 0.01, lens=23)
    c.pov.at(c.t0, (x0 + d - 0.22, -2.45, 1.62), (x0 + d - 0.20, 0, 1.52), c.t1 - c.t0)


# ================================================================ Tag 36: Automat gegen Paketladen
@shot("02a_tag36", "laden", lambda T: T.S("p02") - 0.05, hq=True)
def s02a(c):
    g = figur(c, "Gamer", (-0.62, 1.55), 20, look="cam", arm="stehen", augen="halb", mund="normal", braue="neutral")
    g.blink_off = True
    t = c.W("p02", 1)
    g.zwinker += [(t + 0.25, t + 0.5, 0), (t + 0.7, t + 0.95, 1)]
    g.eyes(c.W("p02", 3), "riesig", 0.1)
    figur(c, "F1", (-3.05, 1.25), -60, look=(-1.3, 2.5, 1.5), arm=("huefte", "tuete"), augen="wach", mund="normal", braue="boese")
    p = auge(c, "Gamer")
    c.pov.at(c.t0, (p.x + 0.30, p.y - 1.42, p.z + 0.03), (p.x - 0.02, p.y, p.z - 0.10), 0.01, lens=28)
    c.pov.at(c.t0, (p.x + 0.24, p.y - 1.10, p.z + 0.03), (p.x - 0.01, p.y, p.z - 0.095), c.t1 - c.t0)
    c.pov.tilt(c.t0, -4, 0.01)
    c.pov.tilt(c.t0, 3, c.t1 - c.t0)


@shot("02b_zug", "laden", lambda T: T.W("p02", 4) - 0.04, hq=True)
def s02b(c):
    """Der Automat will 140 Euro. Plus Sitzplatz. Plus Ankunft."""
    g = figur(c, "Gamer", (-0.66, 1.72), 190, look=(-1.35, 2.42, 1.45), arm=("greifen", "stehen"), augen="wach", mund="normal", braue="neutral")
    t = c.W("p02", 9)
    g.look(t + 0.10, "cam", 0.18)
    g.mund(t + 0.05, "schock", 0.08)
    g.eyes(t + 0.02, "riesig", 0.08)
    g.brow(t + 0.05, "schreck", 0.1)
    g.arm(t + 0.05, "beide", "kopf_schutz", 0.22)
    c.pov.at(c.t0, (-0.92, -0.05, 1.52), (-1.02, 2.42, 1.48), 0.01, lens=27)
    c.pov.at(c.t0, (-0.84, 0.18, 1.50), (-0.92, 2.42, 1.46), c.t1 - c.t0)


@shot("02c_paket", "laden", lambda T: T.W("p02", 11) - 0.06, fx=["punch"], hq=True)
def s02c(c):
    """Daneben der Paketladen: 6,99 Euro, egal wohin. Langsam kommt dir die Idee."""
    g = figur(c, "Gamer", (1.18, 2.02), -96, look=(0.45, 2.10, 1.36), arm="stehen", augen="wach", mund="normal", braue="neutral")
    t = c.W("p02", 13)
    g.eyes(t, "riesig", 0.1)
    g.look(c.W("p02", 15) - 0.1, "cam", 0.22)
    g.drehen = lambda s: 62 * AN.smooth(c.W("p02", 15) - 0.1, c.W("p02", 15) + 0.2, s)
    g.mund(c.W("p02", 15) + 0.05, "grinsen", 0.14)
    g.arm(c.W("p02", 15), "r", "zeigen_seite", 0.25)
    figur(c, "F2", (2.45, 1.95), 185, look=(2.2, 2.9, 1.2), arm="stehen", mund="normal", augen="wach")
    c.pov.at(c.t0, (0.66, -0.40, 1.46), (0.80, 2.3, 1.36), 0.01, lens=26)
    c.pov.at(c.t0, (0.72, 0.02, 1.44), (0.84, 2.3, 1.36), c.t1 - c.t0)


# ================================================================ Deckel zu, Aufkleber drauf
GX, GY = 1.05, 0.95                                        # dein Karton steht vor dem Laden


def deckel(c, t_zu=None):
    """Klappen des großen Kartons: offen bis t_zu, dann klapp, klapp, klapp, klapp."""
    c.schieb("gross", [(c.t0, (GX, GY, 0))])
    c.dreh("gross", 2, [(c.t0, 0)])
    for k, (ax, s) in enumerate(((1, -1), (1, 1), (0, 1), (0, -1))):
        w = 128 * s
        keys = [(c.t0 - 1, 0.0)] if t_zu is None else [(c.t0 - 1, w), (t_zu + 0.09 * k, w), (t_zu + 0.09 * k + 0.13, 0.0)]
        c.dreh(f"gross_f{k}", ax, keys, "in")


@shot("03a_deckel", "laden", lambda T: T.S("p03") - 0.05, hq=True)
def s03a(c):
    g = figur(c, "Gamer", (GX, GY + 0.02), 0, z=-0.20, look="cam", arm=("winken", "stehen"), mund="grinsen", augen="riesig")
    g.blink_off = True
    c.wackel("Gamer_ellbogen_l", 0, c.t0 - 0.5, c.t1, 18, 3.0)
    t = c.W("p03", 1)
    g.follow = lambda s: V((0, 0, -1.02 * AN.smooth(t + 0.02, t + 0.30, s)))
    g.arm(t - 0.02, "beide", "stehen", 0.16)
    deckel(c, t + 0.26)
    c.wackel("gross", 1, t + 0.45, c.t1 + 0.3, 2.5, 5.0)
    f = figur(c, "F2", (2.35, 1.55), 130, look=(GX, GY, 0.9), arm="stehen", mund="schock", augen="riesig", braue="schreck")
    f.arm(t + 0.35, "beide", "kopf_schutz", 0.25)
    c.pov.at(c.t0, (0.86, -1.75, 1.55), (1.06, 0.95, 0.96), 0.01, lens=25)
    c.pov.at(c.t0, (0.90, -1.35, 1.46), (1.06, 0.95, 0.92), c.t1 - c.t0)


@shot("03b_aufkleber", "laden", lambda T: T.W("p03", 3) - 0.04, fx=["punch"], hq=True)
def s03b(c):
    """Ein Arm kommt aus dem Griffloch und klebt dir den Aufkleber selbst auf die Brust."""
    deckel(c)
    # Du hockst im Karton (Beine unter dem Boden): Nur der rechte Arm kommt vorn durch das Loch heraus
    g = figur(c, "Gamer", (GX - 0.02, GY - 0.08), 0, z=-0.90, look=None, arm=("stehen", "aufkleb_vor"), schwank=0)
    c.skal("Gamer_kopf", [(c.t0 - 1, 0.001)])
    t = c.W("p03", 4)
    g.arm(t - 0.10, "r", "aufkleb_zu", 0.14)
    yv = GY - 0.42 - 0.02                                    # Vorderwand
    c.schieb("aufkl", [(c.t0 - 0.1, (GX + 0.02, yv - 0.20, 0.58)), (t - 0.10, (GX + 0.05, yv - 0.17, 0.52)), (t + 0.04, (GX + 0.10, yv, 0.43))], "inout")
    c.dreh("aufkl", 1, [(c.t0 - 0.1, 16), (t - 0.10, 9), (t + 0.04, -5)])
    c.wackel("aufkl", 1, c.t0 - 0.2, t - 0.12, 5, 2.4)
    c.pov.at(c.t0, (GX - 0.05, GY - 2.45, 0.92), (GX, GY, 0.52), 0.01, lens=27)
    c.pov.at(c.t0, (GX, GY - 2.10, 0.84), (GX + 0.02, GY, 0.50), c.t1 - c.t0)
    c.pov.stoss(t + 0.04, 0.03, 0.25)


# ================================================================ Förderband, Rutsche, Freiflug
@shot("04a_band", "zentrum", lambda T: T.S("p04") - 0.05, hq=True)
def s04a(c):
    """Auf dem Band: Du liegst wie im Liegestuhl."""
    v, x0 = 1.0, -4.6
    g = figur(c, "Gamer", (x0 + 0.85, 0.0), 90, z=B + S.KY / 2 + 0.02, arm="jubel", mund="grinsen", augen="riesig", schwank=0)      # Füße vorn, Kopf hinten
    g.blink_off = True
    karton_an(c)
    schraeg(c, g, -90, 0, kam=(x0 - 0.35, -2.4, 2.1))
    g.follow = lambda t: V((v * (t - c.t0), 0, 0))
    g.arm(c.t0, "beide", "kopf_schutz", 0.01)
    band(c, v, x0 - 4.0, x0 + 4.0, plan=((1, x0 - 2.6, 0.05, 12), (4, x0 + 1.55, -0.05, -14), (6, x0 + 2.45, 0.0, -8), (8, x0 - 3.5, 0.06, 16)))
    for nm, x in (("W1", -5.4), ("W2", -3.6)):
        f = figur(c, nm, (x, 1.35), 0, look=(x0, 0, 1.2), arm="huefte", mund="schock" if nm == "W1" else "normal", augen="wach", braue="skeptisch")
        f.look(c.t0 + 0.1, (x0 + v * (c.t1 - c.t0), 0, 1.2), c.t1 - c.t0)
    c.pov.at(c.t0, (x0 - 0.20, -2.45, 2.05), (x0 - 0.10, 0, 1.25), 0.01, lens=23)
    c.pov.at(c.t0, (x0 + 0.10, -2.30, 2.00), (x0 + 0.18, 0, 1.27), c.t1 - c.t0)


@shot("04b_rutsche", "zentrum", lambda T: T.W("p04", 1) - 0.04, hq=True)
def s04b(c):
    """Die Rutsche runter, Arme hoch, Pakete hinterher."""
    (rx, y0, z0), (_, y1, z1), _e = S.RUTSCHE
    n = V((0, y1 - y0, z1 - z0)).normalized()
    w = math.degrees(math.atan2(z0 - z1, y0 - y1))
    v = 5.0
    p0 = V((rx, y0, z0)) + n * 1.1
    off = V((0, -math.sin(math.radians(w)), math.cos(math.radians(w)))) * (SITZ - TORSO)
    g = figur(c, "Gamer", (rx, p0.y + off.y), 0, z=p0.z + off.z, arm="jubel", mund="schock", augen="riesig", braue="schreck")
    g.blink_off = True
    karton_an(c, beine=False)
    g.follow = lambda t: n * (v * (t - c.t0))
    kam = p0 + n * 2.35 + V((0.12, 0, 1.12))                 # fährt dicht vor dir die Rutsche mit runter
    schraeg(c, g, w, 0, kam=tuple(kam))
    for k, d, dx in ((2, 1.25, 0.18), (5, 2.0, -0.22), (9, 2.8, 0.1)):
        q = V((rx + dx, y0, z0)) + n * (1.1 - d) + V((0, 0, 0.02))
        c.schieb(f"pk_{k}", [(c.t0 - 0.1, tuple(q - n * (0.1 * v))), (c.t1 + 0.1, tuple(q + n * (v * (c.t1 + 0.1 - c.t0))))], "linear")
        c.dreh(f"pk_{k}", 0, [(c.t0, w)])
        c.dreh(f"pk_{k}", 2, [(c.t0, 14 * (-1) ** k)])
    ziel = p0 + V((0, 0, 0.62))
    weg = n * (v * 0.82 * (c.t1 - c.t0))
    c.pov.at(c.t0, tuple(kam), tuple(ziel), 0.01, lens=21)
    c.pov.at(c.t0, tuple(kam + weg), tuple(ziel + weg), c.t1 - c.t0)
    c.pov.shake = 1.6


@shot("04c_freiflug", "zentrum", lambda T: T.W("p04", 2) - 0.04, fx=["punch"], hq=True)
def s04c(c):
    """Unten hört die Rutsche auf. Du nicht."""
    rx, ye, ze = S.RUTSCHE[2]
    v = 3.0
    g = figur(c, "Gamer", (rx, ye - 0.55), 0, z=ze - 0.10, arm="jubel", mund="grinsen", augen="riesig")
    g.blink_off = True
    karton_an(c)
    kam = V((rx - 1.05, ye - 3.05, 1.12))
    schraeg(c, g, 30, 0, kam=tuple(kam + V((0, 0.3, 0.2))))
    g.kipp(c.t0, (52, 12), c.t1 - c.t0)
    flug(c, g, v, hoch=2.6, zeitlupe=0.55)
    pakete_fliegen(c, ((2, (rx + 0.75, ye - 0.3, 1.5), (0.2, -2.5, 3.0)), (5, (rx - 0.95, ye - 0.2, 1.7), (-0.5, -2.2, 2.6)), (9, (rx + 0.95, ye - 1.2, 0.9), (0.5, -2.0, 2.2)), (13, (rx - 0.5, ye + 0.9, 1.9), (0, -2.6, 2.4))), v, 0.55, seed=9)
    f = figur(c, "W3", (rx + 1.55, ye + 0.35), -30, look=(rx, ye - 1.2, 1.9), arm="kopf_schutz", mund="schock", augen="riesig", braue="schreck")
    f.look(c.t0, (rx, ye - 2.0, 1.9), c.t1 - c.t0)
    c.pov.at(c.t0, tuple(kam), (rx - 0.02, ye - 0.9, 1.50), 0.01, lens=21)
    c.pov.at(c.t0, tuple(kam + V((0.0, -0.45, 0.02))), (rx - 0.02, ye - 1.5, 1.58), c.t1 - c.t0)
    c.pov.shake = 1.2


# ================================================================ „Auf dir steht zerbrechlich …“
@shot("04d_steht", "zentrum", lambda T: T.W("p04", 3) - 0.04, hq=True)
def s04d(c):
    g = im_paket(c, (-6.0, -3.1), 0, 0.62, look=(-6.0, -3.6, 0.9), arm="stehen", augen="wach", mund="normal", braue="neutral", schwank=1.0)
    t = c.W("p04", 6)
    g.look(t - 0.12, "cam", 0.16)
    g.mund(t - 0.05, "grinsen", 0.1)
    g.eyes(t - 0.05, "riesig", 0.08)
    c.schieb("pk_0", [(c.t0, (-6.0, -3.1, 0.0))])
    c.skal("pk_0", [(c.t0, (2.2, 2.2, 1.9))])
    for nm, x, r in (("W1", -6.78, 20), ("W2", -5.22, -20)):
        f = figur(c, nm, (x, -2.42), r, look=(-6.0, -3.4, 1.0), arm="stehen", mund="normal", augen="wach", braue="neutral")
        f.look(t + 0.1, (x + (1.8 if x < -6 else -1.8), -2.75, 1.6), 0.2)
        f.mund(t + 0.15, "grinsen", 0.15)
    c.pov.at(c.t0, (-5.94, -5.25, 1.36), (-6.0, -3.1, 1.22), 0.01, lens=27)
    c.pov.at(c.t0, (-5.97, -4.85, 1.30), (-6.0, -3.1, 1.20), c.t1 - c.t0)


@shot("04e_werfen", "zentrum", lambda T: T.W("p04", 7) - 0.04, fx=["punch"], hq=True)
def s04e(c):
    """Blick aus dem Lieferwagen: Hau ruck, hau ruck, und du kommst."""
    wx, wy = S.WAGEN
    t_los = c.W("p04", 10) - 0.02                            # „dich“
    t_an = min(c.t1 - 0.22, t_los + 0.46)
    y0 = wy + 2.15
    g = figur(c, "Gamer", (wx, y0), 0, z=0.10, arm="zombie", mund="grinsen", augen="riesig")
    g.blink_off = True
    karton_an(c)
    kam = V((wx + 0.06, wy - 2.55, 1.62))
    schraeg(c, g, 52, 0, kam=tuple(kam))
    d = t_los - c.t0
    def weg(t):
        u = (t - c.t0) / max(0.2, d)
        if t < t_los:                                        # zweimal Schwung holen
            s = 0.34 * math.sin(2 * math.pi * 1.5 * u + 0.2) * (0.6 + 0.5 * u)
            return V((0, s, 0.10 * abs(s) * 3))
        w = min(1.0, (t - t_los) / (t_an - t_los))
        s0 = 0.34 * math.sin(2 * math.pi * 1.5 + 0.2) * 1.1
        z = 0.70 * w + 0.30 * math.sin(math.pi * w) - 0.30 * max(0.0, t - t_an)      # klatscht vor die Kamera und rutscht ab
        return V((0, s0 + (wy - 0.69 - y0 - s0) * w, z))
    g.follow = weg
    g.mund(t_los, "schock", 0.06)
    g.arm(t_los, "beide", "jubel", 0.15)
    for nm, x, r in (("W1", wx - 0.72, 30), ("W2", wx + 0.72, -30)):
        f = figur(c, nm, (x, y0 + 0.02), r, look=(wx, y0 - 1.5, 1.4), arm="geben", mund="grinsen", augen="wach", bend=(10, 0))
        f.arm(t_los - 0.02, "beide", "zombie", 0.14)
        f.bend(t_los - 0.02, (24, 0), 0.16)
        f.arm(t_an, "beide", "klatsch_zu", 0.2)
        f.bend(t_an, (0, 0), 0.25)
        f.look(t_an, "cam", 0.2)
    c.pov.at(c.t0, tuple(kam), (wx - 0.05, wy + 1.9, 1.38), 0.01, lens=21)
    c.pov.at(c.t0, tuple(kam + V((0, 0.12, 0))), (wx - 0.05, wy + 1.9, 1.40), c.t1 - c.t0)
    c.pov.stoss(t_an, 0.07, 0.4)
    staub(c, t_an, (wx, wy - 1.9, 1.2), v=2.0, gross=0.8)


# ================================================================ Oma ist nicht da
@shot("05a_klingel", "haus", lambda T: T.S("p05") - 0.05, hq=True)
def s05a(c):
    c.gezeigt.update({"tuer_oma", "zettel_oma", "tuer_nachbar"})
    kx, ky, r = -1.10, 1.62, -10
    c.schieb("karre", [(c.t0, (kx, ky, 0))])
    c.dreh("karre", 2, [(c.t0, r)])
    g = im_paket(c, (kx, ky), r, 0.10, look="cam", arm=("jubel", "jubel"), mund="grinsen", augen="riesig", schwank=1.5)
    g.arm(c.W("p05", 1), "r", "stehen", 0.3)
    f = figur(c, "Bote", (-0.24, 2.14), 160, look=(-0.47, 2.95, 1.30), arm=("klingeln", "stehen"), augen="halb", mund="normal", braue="neutral")
    t = c.W("p05", 1)
    f.arm(c.t0, "l", "greifen", 0.01)
    f.arm(t - 0.14, "l", "klingeln", 0.14)
    c.pov.at(c.t0, (-0.58, -0.62, 1.30), (-0.74, 2.4, 1.04), 0.01, lens=23)
    c.pov.at(c.t0, (-0.62, -0.30, 1.28), (-0.76, 2.4, 1.04), c.t1 - c.t0)


@shot("05b_zettel", "haus", lambda T: T.W("p05", 3) - 0.04, fx=["punch"], hq=True)
def s05b(c):
    """BIN KUCHEN KAUFEN! Du guckst ganz traurig aus dem Karton."""
    c.gezeigt.update({"tuer_oma", "zettel_oma", "tuer_nachbar"})
    g = im_paket(c, (-1.44, 1.90), 168, 0.10, look=(-1.23, 2.9, 1.28), arm="stehen", mund="normal", augen="wach", schwank=1)
    t = c.W("p05", 5)
    g.drehen = lambda s: -150 * AN.smooth(t, t + 0.30, s)
    g.look(t, "cam", 0.25)
    g.eyes(t, "hundeblick", 0.15)
    g.brow(t, "schreck", 0.2)
    c.pov.at(c.t0, (-1.20, 0.22, 1.04), (-1.33, 2.9, 0.90), 0.01, lens=26)
    c.pov.at(c.t0, (-1.24, 0.46, 1.02), (-1.36, 2.9, 0.88), c.t1 - c.t0)


@shot("05c_nachbar", "haus", lambda T: T.W("p05", 8) - 0.04, hq=True)
def s05c(c):
    """Nebenan geht die Tür auf, zwei Arme greifen zu, und weg bist du."""
    c.gezeigt.update({"tuer_oma", "zettel_oma"})
    t = c.W("p05", 9)
    zu = c.W("p05", 12)
    c.dreh("tuer_nachbar", 2, [(c.t0 - 1, 0), (c.t0 + 0.02, 4), (t, 82), (zu, 82), (zu + 0.26, 0)], "inout")
    x0, y0 = 0.90, 2.02
    f = figur(c, "Nachbar", (S.NX + 0.02, 3.55), 0, look=(x0, y0, 0.9), arm="umarmen", mund="grinsen", augen="riesig", braue="neutral")
    zieh = lambda s: V((0, 1.35 * AN.smooth(t + 0.24, zu + 0.06, s), 0))
    g = im_paket(c, (x0, y0), 8, 0.02, look="cam", arm="stehen", mund="normal", augen="wach", schwank=1)
    g.follow = zieh
    f.follow = lambda s: V((0, -0.42 * AN.smooth(t - 0.10, t + 0.22, s) + 1.45 * AN.smooth(t + 0.26, zu + 0.08, s), 0))
    f.bend(t, (22, 0), 0.2)
    g.mund(t + 0.2, "schock", 0.1)
    g.eyes(t + 0.2, "riesig", 0.1)
    g.arm(t + 0.22, "beide", "jubel", 0.2)
    h = figur(c, "Bote", (-0.20, 2.05), 40, look=(0.9, 2.6, 1.3), arm=("huefte", "stehen"), augen="wach", mund="normal", braue="skeptisch")
    h.look(zu + 0.2, "cam", 0.2)
    c.pov.at(c.t0, (0.40, -0.42, 1.28), (0.66, 2.6, 1.02), 0.01, lens=23)
    c.pov.at(c.t0, (0.44, -0.12, 1.28), (0.72, 2.6, 1.04), c.t1 - c.t0)
    c.pov.stoss(zu + 0.26, 0.03, 0.25)


# ================================================================ „Haben Sie ein Paket für mich?“
@shot("06_oma", "haus", lambda T: T.S("o01") - 0.07, hq=True)
def s06(c):
    """Über die Schulter des Nachbarn: Oma mit der Kuchentüte."""
    c.gezeigt.update({"tuer_oma", "zettel_oma"})
    c.dreh("tuer_nachbar", 2, [(c.t0, 96)])
    o = figur(c, "Oma", (0.72, 1.72), 172, look=(S.NX + 0.1, 3.2, 1.6), arm=("stehen", "huefte"), augen="wach", mund="normal", braue="neutral")
    c.halte("Oma", "l", "handtasche")
    o.look(c.W("o01", 3), "cam", 0.3)
    f = figur(c, "Nachbar", (S.NX + 0.27, 3.02), 0, look=(0.72, 1.72, 1.45), arm="steif", mund="normal", augen="wach")
    c.pov.at(c.t0, (0.62, 4.35, 1.66), (0.74, 1.7, 1.34), 0.01, lens=27)
    c.pov.at(c.t0, (0.60, 4.15, 1.64), (0.74, 1.7, 1.35), c.t1 - c.t0)


# ================================================================ „Nö.“
@shot("07_noe", "haus", lambda T: T.S("n01") - 0.10, fx=["punch"], hq=True)
def s07(c):
    """Hinter ihm stapeln sich die Pakete vom ganzen Haus. Und dann kommen sie alle raus."""
    c.gezeigt.update({"tuer_oma", "zettel_oma"})
    c.dreh("tuer_nachbar", 2, [(c.t0, 98)])
    t = c.E("n01") + 0.02                                    # hier bricht der Stapel
    f = figur(c, "Nachbar", (S.NX - 0.15, 2.84), 0, look="cam", arm="steif", mund="normal", augen="wach", braue="neutral")
    f.mund(t + 0.02, "schock", 0.08)
    f.eyes(t + 0.02, "riesig", 0.08)
    f.arm(t + 0.05, "beide", "rudern", 0.15)
    f.follow = lambda s: V((-0.55 * AN.smooth(t + 0.10, t + 0.42, s), -0.55 * AN.smooth(t + 0.06, t + 0.45, s), -0.10 * AN.smooth(t + 0.1, t + 0.4, s)))
    f.kipp(c.t0 - 1, (0, 0), 0.01)
    f.kipp(t + 0.10, (38, -34), 0.34)
    g = im_paket(c, (S.NX + 0.27, 4.15), -4, 0.98, look="cam", arm=("winken", "stehen"), mund="grinsen", augen="riesig", schwank=1)
    g.blink_off = True
    c.wackel("Gamer_ellbogen_l", 0, c.t0 - 0.5, t, 18, 2.8)
    g.arm(t, "beide", "jubel", 0.15)
    g.mund(t, "schock", 0.08)
    g.follow = lambda s: V((-0.20 * AN.smooth(t + 0.05, t + 0.6, s), -2.05 * AN.smooth(t + 0.02, t + 0.75, s), 0.26 * math.sin(math.pi * AN.smooth(t, t + 0.75, s)) - 0.25 * AN.smooth(t + 0.2, t + 0.75, s)))
    rnd = random.Random(8)
    plan = [(0, -0.42, 4.25, 0.00), (1, 0.05, 4.20, 0.00), (2, 0.45, 4.25, 0.0), (3, -0.45, 4.28, 0.42), (4, -0.05, 4.25, 0.38), (5, 0.36, 4.3, 0.40), (6, -0.55, 4.5, 0.85), (7, -0.25, 4.6, 0.78), (8, 0.70, 4.9, 0.85),
            (9, -0.62, 4.7, 1.25), (10, -0.25, 4.6, 1.20), (11, 0.66, 4.8, 1.22), (12, -0.55, 4.85, 1.65), (13, -0.15, 4.95, 1.62), (14, 0.25, 5.05, 1.95), (15, 0.66, 4.95, 1.62), (16, -0.5, 5.0, 2.0), (17, 0.1, 5.1, 2.25), (18, 0.6, 5.05, 2.05)]
    for k, dx, y, z in plan:                                 # erst Stapel, dann Lawine
        p = V((S.NX + dx, y, z))
        d = rnd.uniform(0.0, 0.12)
        ziel = V((S.NX + dx * 1.9 + rnd.uniform(-0.3, 0.3), rnd.uniform(0.9, 2.5), max(0.0, rnd.uniform(-0.1, 0.55))))
        dauer = rnd.uniform(0.45, 0.75)
        keys = [(c.t0 - 0.1, tuple(p))]
        xt = max(S.NX - 0.24, min(S.NX + 0.24, p.x))         # durch die Türöffnung, nicht durch die Wand
        for j in range(25):
            u = j / 24
            q = p.lerp(ziel, u) + V((0, 0, 0.35 * math.sin(math.pi * u)))
            if q.y > 3.55:
                q.x = p.x + (xt - p.x) * (p.y - q.y) / max(0.01, p.y - 3.55)
            elif q.y > 2.65:
                q.x = xt
            else:
                q.x = xt + (ziel.x - xt) * (2.65 - q.y) / max(0.01, 2.65 - ziel.y)
            keys.append((t + d + dauer * u, tuple(q)))
        c.schieb(f"pk_{k}", keys, "linear")
        for ax in (0, 2):
            a = rnd.uniform(-10, 10) if ax == 2 else 0
            c.dreh(f"pk_{k}", ax, [(c.t0 - 0.1, a), (t + d, a), (t + d + dauer, a + rnd.choice((-1, 1)) * rnd.uniform(60, 200))], "linear")
    staub(c, t + 0.22, (S.NX, 2.4, 0.25), v=2.4, gross=0.55)
    c.pov.at(c.t0, (0.78, 0.55, 1.58), (0.95, 3.2, 1.36), 0.01, lens=24)
    c.pov.at(c.t0, (0.78, 0.30, 1.56), (0.94, 3.2, 1.34), c.t1 - c.t0)
    c.pov.stoss(t + 0.30, 0.05, 0.5)
