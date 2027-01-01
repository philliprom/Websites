"""Einstellungen für „Einem Fremden das Leben gerettet“ (knapp 30 Sekunden).

Bildidee: Du meinst es todernst, es ist aber ein Schneemann. Der Zuschauer sieht ihn schmelzen, du hältst die Tropfen für Tränen. Die
entscheidende Sekunde (05a): Vorn nimmst du selig einen Keks, hinten sackt dein Patient in sich zusammen.
"""
from mathutils import Matrix

from regie import *
from regie import SHOTS                                     # noqa: F401  (render_shot.py liest shots.SHOTS)
import set_schneemann as K

SPRECHER.update({"kind": ("Kind",)})
SEEDS = {"Kind": 4}
SETLOOK = {"haus": dict(bg="#5a4a86", light=(0.3, -0.35, 0.85), shadow=0.27)}
SET = "haus"
PX, PY = K.PLATZ
LX, LY = K.LIEGT
GX, GY = K.GARTEN
TX, TY = K.TEPPICH


def sm01(a, b, x):
    return AN.smooth(a, b, x)


# ---------------------------------------------------------------- der Schneemann
def schmelze(m):
    """Lage und Größe der Teile beim Schmelzgrad m (0 = frisch, 1 = nur noch Matsch)."""
    u = (1 + 0.34 * m) * (1 - 0.75 * sm01(0.78, 1.0, m))
    uz = max(0.05, 1 - 0.95 * m ** 1.15)
    s2, s3 = 1 - 0.62 * m, 1 - 0.42 * m
    zu = 0.35 * uz
    zm = 0.70 * uz + 0.18 * s2
    zk = zm + 0.19 * s2 + 0.21 * s3
    zk = max(zk, 0.10)
    return dict(u=(u, u, uz), zu=zu, m=s2, zm=zm, k=s3, zk=zk)


def schneemann(c, pos, rot=0.0, m=0.0, z=0.0, neigung=(0.0, 0.0), arme=(0.0, 0.0), nase=True, hut=None):
    """Aufrecht stehend; m = Zahl oder Funktion der Zeit. arme = zusätzliche Hebung links/rechts in Grad (Zahl oder Funktion)."""
    f = m if callable(m) else (lambda t: m)
    al, ar = (a if callable(a) else (lambda t, a=a: a) for a in arme)
    c.schieb("sm", [(c.t0, (pos[0], pos[1], z))])
    c.dreh("sm", 2, [(c.t0, rot)])
    c.dreh("sm", 0, [(c.t0, neigung[0])])
    c.dreh("sm", 1, [(c.t0, neigung[1])])
    n = max(2, int((c.t1 - c.t0 + 0.1) * 15)) if callable(m) or callable(arme[0]) or callable(arme[1]) else 1
    ts = [c.t0 + (c.t1 - c.t0 + 0.1) * i / max(1, n - 1) for i in range(n)]
    w = [(t, schmelze(f(t)), f(t)) for t in ts]
    c.schieb("sm_unten", [(t, (0, 0, q["zu"])) for t, q, _ in w], "linear")
    c.skal("sm_unten", [(t, q["u"]) for t, q, _ in w], "linear")
    c.schieb("sm_mitte", [(t, (0, 0, q["zm"])) for t, q, _ in w], "linear")
    c.skal("sm_mitte", [(t, (q["m"] * (1 + 0.15 * x), q["m"] * (1 + 0.15 * x), q["m"])) for t, q, x in w], "linear")
    c.schieb("sm_kopf", [(t, (0, -0.05 * x, q["zk"])) for t, q, x in w], "linear")
    c.skal("sm_kopf", [(t, q["k"]) for t, q, _ in w], "linear")
    c.dreh("sm_kopf", 0, [(t, 10 * x) for t, _, x in w], "linear")
    c.dreh("sm_nase", 0, [(t, 62 * sm01(0.06, 0.5, x)) for t, _, x in w], "linear")
    for s, g in (("l", 1), ("r", -1)):
        c.schieb(f"sm_auge_{s}", [(t, (g * 0.082, -0.186 - 0.01 * x, 0.05 - 0.075 * x)) for t, _, x in w], "linear")
    c.schieb("sm_hut", [(t, (0.02 * x, -0.03 * x, 0.165 - 0.10 * x)) for t, _, x in w], "linear")
    c.dreh("sm_hut", 1, [(t, 20 * sm01(0.05, 0.6, x) if hut is None else hut) for t, _, x in w], "linear")
    c.schieb("sm_schal", [(t, (0, 0, q["zm"] + 0.215 * q["m"])) for t, q, _ in w], "linear")
    c.skal("sm_schal", [(t, 1 - 0.30 * x) for t, _, x in w], "linear")
    for s, g, h in (("l", 1, al), ("r", -1, ar)):
        c.schieb(f"sm_arm_{s}", [(t, (g * 0.25 * (1 - 0.3 * x), 0, q["zm"] + 0.08 * q["m"])) for t, q, x in w], "linear")
        c.dreh(f"sm_arm_{s}", 1, [(t, g * (70 * x - h(t))) for t, _, x in w], "linear")
    if not nase:
        c.skal("sm_nase", [(c.t0, 0.001)])


def lage(hoch, front):
    """Euler-Winkel, damit die Körperachse nach „hoch“ und das Gesicht nach „front“ zeigt (beide Richtungen senkrecht zueinander)."""
    zv, yv = V(hoch).normalized(), -V(front).normalized()
    yv = (yv - zv * yv.dot(zv)).normalized()
    xv = yv.cross(zv)
    e = Matrix((xv, yv, zv)).transposed().to_euler("XYZ")
    return tuple(math.degrees(a) for a in e), Matrix((xv, yv, zv)).transposed()


def liegend(c, mitte, hoch, front, weg=None):
    """Schneemann quer: mitte = Weltort der mittleren Kugel. weg = (Richtung in Grad, m/s), wenn er getragen wird."""
    e, R = lage(hoch, front)
    p = V(mitte) - R @ V((0, 0, 0.87))
    for ax in range(3):
        c.dreh("sm", ax, [(c.t0, e[ax])])
    if weg:
        gleiten(c, "sm", tuple(p), weg[0], weg[1])
    else:
        c.schieb("sm", [(c.t0, tuple(p))])
    return R, p


def tuer(c, auf=86):
    c.dreh("tuer_l", 2, [(c.t0, auf)])
    c.dreh("tuer_r", 2, [(c.t0, -auf)])


def schnee(c, v=0.9):
    for g, k in ((0, 1.0), (1, 1.5)):
        c.schieb(f"flocken_{g}", [(c.t0, (0, 0, -((c.t0 * v * k) % 2.5))), (c.t1 + 0.2, (0, 0, -((c.t0 * v * k) % 2.5) - v * k * (c.t1 + 0.2 - c.t0)))], "linear")


def wolke(c, k, t, p0, p1, dauer=0.5, s=(0.3, 1.1)):
    """Ein Wölkchen (Dampf, Atem, Schneestaub) steigt von p0 nach p1 und verschwindet."""
    nm = f"dampf_{k}"
    c.schieb(nm, [(t, p0), (t + dauer, p1)], "out")
    c.skal(nm, [(t - 0.02, 0.001), (t, s[0]), (t + 0.45 * dauer, s[1]), (t + dauer, 0.001)], "linear")


def dampfen(c, x, y, z, breite=0.5, hoehe=0.5, takt=0.16, erste=0, n=6, s=(0.25, 0.85)):
    """Fortlaufend aufsteigende Wölkchen über einer Stelle (jedes Wölkchen taucht immer wieder auf)."""
    rnd = random.Random(3 + erste)
    for k in range(n):
        ks_l, ks_s = [], []
        t = c.t0 - 0.5 + takt * k
        while t < c.t1 + 0.1:
            px = x + rnd.uniform(-breite / 2, breite / 2)
            d = takt * n * 0.96
            ks_l += [(t, (px, y, z)), (t + d, (px + rnd.uniform(-0.08, 0.08), y, z + hoehe))]
            ks_s += [(t, 0.001), (t + 0.02, s[0]), (t + 0.5 * d, s[1]), (t + d, 0.001)]
            t += takt * n
        c.schieb(f"dampf_{erste + k}", ks_l, "linear")
        c.skal(f"dampf_{erste + k}", ks_s, "linear")


def traenen(c, R, p, kopf_z, skala=1.0, takt=0.17, ab=None, laenge=0.34):
    """Wasser läuft aus den Kohleaugen über das Gesicht und tropft ab. R, p = Lage des Schneemanns (Drehmatrix, Fußpunkt)."""
    ab = c.t0 - 0.6 if ab is None else ab
    n = K.N_TRAENEN
    for k in range(n):
        seite = 1 if k % 2 else -1
        ks_l, ks_s = [], []
        t = ab + takt * k
        while t < c.t1 + 0.1:
            x = seite * (0.082 + 0.012 * math.sin(k * 2.1)) * skala
            bahn = ((0.0, (x, -0.212 * skala, 0.035 * skala)), (0.10, (x * 1.06, -0.214 * skala, -0.02 * skala)),
                    (0.30, (x * 1.1, -0.188 * skala, -0.115 * skala)), (0.42, (x * 1.05, -0.165 * skala, -0.19 * skala)),
                    (0.66, (x * 1.05, -0.235 * skala, -0.19 * skala - laenge)))
            for dt, q in bahn:
                ks_l.append((t + dt, tuple(p + R @ V((q[0], q[1], q[2] + kopf_z)))))
            ks_s += [(t, 0.001), (t + 0.06, 1.0), (t + 0.42, 1.0), (t + 0.64, 0.9), (t + 0.66, 0.001)]
            t += takt * n
        c.schieb(f"traene_{k}", ks_l, "linear")
        c.skal(f"traene_{k}", ks_s, "linear")


def rotz(rot):
    return Matrix.Rotation(math.radians(rot), 3, "Z")


def du(c, pos, rot=0, **kw):
    kw.setdefault("schwank", 2.0)
    return figur(c, "Gamer", pos, rot, **kw)


def herzmassage(c, g, t0, t1, freq=2.7, tief=9.0, basis=22.0):
    """Drückt im Takt: Oberkörper federt, die mittlere Kugel wird platt, Schneestaub fliegt auf."""
    def druck(t):
        return 0.5 - 0.5 * math.cos(2 * math.pi * freq * (t - t0)) if t0 <= t <= t1 else 0.0

    def fn(a, t):
        u = druck(t)
        w = basis if t <= t1 else basis * (1 - AN.smooth(t1, t1 + 0.18, t))
        a.o["torso"].rotation_euler.x = math.radians(w + tief * u)
    g.extra.append(fn)
    n = int((c.t1 - c.t0 + 0.1) * 30) + 1
    ts = [c.t0 + i / 30 for i in range(n)]
    c.skal("sm_mitte", [(t, (1 + 0.08 * druck(t), 1 - 0.24 * druck(t), 1 + 0.08 * druck(t))) for t in ts], "linear")
    return druck


# ================================================================ Refrain: Herzmassage
@shot("01a_high", SET, lambda T: 0.0, fx=["refrain"], hq=True)
def s01a(c):
    tuer(c)
    schnee(c)
    R, p = liegend(c, (LX + 0.10, LY + 0.02, 0.40), (1, 0, 0.06), (0, 0.66, 0.75))
    c.schieb("liegekissen", [(c.t0, (LX + 0.52, LY - 0.02, 0.0))])
    g = du(c, (LX + 0.12, LY - 0.50), rot=180, arm="druecken", mund="schock", augen="riesig", braue="schreck", look="cam")
    g.look(c.t0, (LX + 0.10, LY + 1.9, 1.95), 0.01)            # Kopf hoch: Das Gesicht ist vom ersten Bild an zu sehen
    knien(g, 0.40)
    refrain_schlag(c, g, c.W("p01", 4))
    g.look(c.W("p01", 3), (LX + 0.10, LY + 1.7, 2.12), 0.2)     # über die Kamera: Der Oberkörper beugt sich schon nach vorn
    g.mund(c.W("p01", 4) - 0.05, "grinsen", 0.12)
    dr = herzmassage(c, g, c.t0 - 0.2, c.t1 + 1)
    for s, h in (("l", 1), ("r", -1)):
        c.wackel(f"sm_arm_{s}", 1, c.t0 - 1, c.t1 + 1, 9 * h, 2.7)
    rnd = random.Random(2)
    for k in range(9):                                       # Schneestaub bei jedem Druck
        t = c.t0 - 0.05 + 0.37 * (k // 3) + 0.02 * (k % 3)
        x = LX + 0.12 + rnd.uniform(-0.18, 0.18)
        wolke(c, k, t, (x, LY + 0.25, 0.55), (x + rnd.uniform(-0.5, 0.5), LY + 0.35 + rnd.uniform(0, 0.3), 0.95 + rnd.uniform(0, 0.4)), 0.42, (0.25, 0.62))
    c.pov.at(c.t0, (LX + 0.05, LY + 2.05, 1.62), (LX + 0.10, LY - 0.25, 0.86), 0.01, lens=25)
    c.pov.at(c.W("p01", 3) - 0.05, (LX + 0.10, LY + 1.62, 1.52), (LX + 0.12, LY - 0.25, 0.90), 0.4)


@shot("01b_gerettet", SET, lambda T: T.W("p01", 5) - 0.04, hq=True)
def s01b(c):
    """Sein Gesicht ganz vorn, völlig unbeeindruckt. Hinten feierst du deine Heldentat."""
    tuer(c)
    schnee(c)
    t = c.W("p01", 11)
    R, p = liegend(c, (LX + 0.10, LY + 0.02, 0.40), (1, 0, 0.06), (0.25, 0.72, 0.65))
    c.schieb("liegekissen", [(c.t0, (LX + 0.52, LY - 0.02, 0.0))])
    g = du(c, (LX + 0.06, LY - 0.52), rot=150, arm="druecken", mund="grinsen", augen="riesig", look=(LX + 0.5, LY + 0.1, 0.5))
    knien(g, 0.40)
    herzmassage(c, g, c.t0 - 0.4, t - 0.1)
    g.arm(t - 0.1, "beide", "jubel", 0.22)
    g.look(t - 0.1, "cam", 0.2)
    c.dreh("sm_arm_l", 1, [(c.t0, 0), (c.W("p01", 12), 0), (c.W("p01", 12) + 0.1, -34)], "out")      # ein Stock springt hoch
    c.pov.at(c.t0, (LX + 1.62, LY + 1.12, 0.86), (LX + 0.42, LY - 0.15, 0.80), 0.01, lens=25)
    c.pov.at(c.t0, (LX + 1.45, LY + 0.98, 0.78), (LX + 0.42, LY - 0.15, 0.82), c.t1 - c.t0)


# ================================================================ Der Mann im Garten
@shot("02a_tag33", SET, lambda T: T.S("p02") - 0.05, hq=True)
def s02a(c):
    """Du starrst durch die Terrassentür in den Schnee."""
    tuer(c)
    schnee(c)
    g = du(c, (-1.05, 0.40), rot=0, augen="riesig")
    g.blink_off = True
    t = c.W("p02", 1)
    g.zwinker += [(t + 0.15, t + 0.37, 0), (t + 0.5, t + 0.7, 0), (c.W("p02", 3), c.W("p02", 3) + 0.3, 1)]
    g.eyes(c.W("p02", 3), "leer", 0.3)
    p = auge(c, "Gamer")
    c.pov.at(c.t0, (p.x + 0.22, p.y - 1.75, p.z - 0.06), (p.x, p.y, p.z - 0.10), 0.01, lens=52)       # Mund über dem Untertitel
    c.pov.at(c.t0, (p.x + 0.10, p.y - 1.35, p.z - 0.03), (p.x, p.y, p.z - 0.10), c.t1 - c.t0)
    c.pov.tilt(c.t0, 4, 0.01)
    c.pov.tilt(c.t0, -4, c.t1 - c.t0)


@shot("02b_garten", SET, lambda T: T.W("p02", 4) - 0.04, hq=True)
def s02b(c):
    """Blick über deine Schulter: Da steht einer."""
    tuer(c)
    schnee(c)
    schneemann(c, (GX, GY), 180, z=K.GZ)
    g = du(c, (-1.42, 0.30), rot=0, look=(GX, GY, 1.2), arm=("stehen", "augen_schutz"))
    t = c.W("p02", 6) - 0.05
    c.pov.at(c.t0, (-0.92, 1.55, 1.68), (GX - 0.12, GY, 1.10), 0.01, lens=27)
    c.pov.at(t, (-0.80, -0.55, 1.50), (GX, GY, 0.98), 0.5)


@shot("02c_minus8", SET, lambda T: T.W("p02", 9) - 0.04)
def s02c(c):
    """Auge in Auge vor dem Abendhimmel; du fühlst ihm die Stirn."""
    schnee(c)
    schneemann(c, (GX + 0.36, GY), -90, z=K.GZ)
    g = du(c, (GX - 0.38, GY), rot=90, z=K.GZ, look=(GX + 0.3, GY, 1.2), braue="sorge", augen="wach", arm=("hinhalten", "verschraenkt"))
    g.look(c.W("p02", 10), "cam", 0.2)
    for s, f in (("l", 9.0), ("r", 10.0)):
        c.wackel(f"Gamer_schulter_{s}", 1, c.t0 - 1, c.t1 + 1, 2.2, f)        # zittert vor Kälte
    for k in range(4):                                       # Atemwolken
        t = c.t0 - 0.2 + 0.42 * k
        wolke(c, k, t, (GX - 0.30, GY + 0.08, 1.42), (GX + 0.02, GY + 0.34, 1.66), 0.6, (0.15, 0.62))
    c.pov.at(c.t0, (GX + 0.10, GY + 2.55, 1.34), (GX - 0.05, GY, 1.10), 0.01, lens=26)
    c.pov.at(c.t0, (GX + 0.02, GY + 2.15, 1.36), (GX - 0.05, GY, 1.14), c.t1 - c.t0)


@shot("02d_blass", SET, lambda T: T.W("p02", 12) - 0.04)
def s02d(c):
    """Nahaufnahme: Kohleaugen, kein Wort. Du hältst ihm dein Ohr hin."""
    schnee(c)
    schneemann(c, (GX, GY), 180, z=K.GZ)
    t = c.W("p02", 14) - 0.05
    g = du(c, (GX - 0.52, GY + 0.05), rot=120, z=K.GZ, look=(GX, GY + 0.15, 1.2), braue="sorge", augen="wach", bend=(4, 0))
    g.bend(t, (20, 0, -8), 0.25)
    g.look(t, (GX + 0.9, GY + 2.0, 1.3), 0.25)
    g.look(c.W("p02", 16), "cam", 0.2)
    g.brow(c.W("p02", 16), "skeptisch", 0.15)
    c.pov.at(c.t0, (GX - 0.05, GY + 1.75, 1.20), (GX - 0.10, GY, 1.13), 0.01, lens=30)
    c.pov.at(t, (GX - 0.12, GY + 1.45, 1.22), (GX - 0.20, GY, 1.16), 0.35)


# ================================================================ Rettung: rein, Heizung, Decke, Tee
@shot("03a_rein", SET, lambda T: T.S("p03") - 0.05)
def s03a(c):
    """Auf den Armen wie ein Brautpaar durch die Terrassentür."""
    tuer(c)
    schnee(c)
    v, x0, y0 = 1.55, -1.02, 0.35
    g = du(c, (x0, y0), rot=180, arm="braut", mund="schock", augen="riesig", braue="schreck", schwank=4)
    lauf(c, g, v, 1.5)
    liegend(c, (x0 + 0.02, y0 + 0.40, 1.08), (1, 0, 0.05), (0, 0.86, 0.5), weg=(180, v))
    c.wackel("sm_arm_l", 1, c.t0 - 1, c.t1 + 1, 8, 2.6)
    c.wackel("sm_arm_r", 1, c.t0 - 1, c.t1 + 1, 8, 3.1)
    fahrt(c, 180, v * 0.86)
    c.pov.at(c.t0, (x0 + 0.20, y0 + 2.75, 1.46), (x0 + 0.02, y0, 1.16), 0.01, lens=22)
    c.pov.at(c.t0, (x0 + 0.08, y0 + 2.62, 1.46), (x0 + 0.02, y0, 1.18), c.t1 - c.t0)
    c.pov.shake = 1.1


def an_der_heizung(c, m, **kw):
    schneemann(c, (PX, PY), 180, m=m, **kw)


def pfuetze(c, g0, g1=None, t0=None, t1=None):
    c.schieb("pfuetze", [(c.t0, (PX, PY + 0.15, 0.012))])
    if g1 is None:
        c.skal("pfuetze", [(c.t0, (g0, g0, 1))])
    else:
        c.skal("pfuetze", [(t0, (g0, g0, 1)), (t1, (g1, g1, 1))], "linear")


@shot("03b_heizung", SET, lambda T: T.W("p03", 4) - 0.04)
def s03b(c):
    """Schön dicht ran, Thermostat auf fünf. Es zischt."""
    schnee(c)
    an_der_heizung(c, 0.02)
    g = du(c, (PX - 0.74, PY + 0.02), rot=78, arm=("schranke", "posen"), mund="grinsen", augen="riesig", look=(PX, PY, 1.3))
    g.look(c.W("p03", 7), "cam", 0.2)
    dampfen(c, PX, PY - 0.25, 0.75, breite=0.9, hoehe=0.75, n=7)
    c.pov.at(c.t0, (PX - 0.42, PY + 2.35, 1.42), (PX - 0.22, PY, 1.04), 0.01, lens=25)
    c.pov.at(c.t0, (PX - 0.34, PY + 1.95, 1.40), (PX - 0.22, PY, 1.08), c.t1 - c.t0)


@shot("03c_decke", SET, lambda T: T.W("p03", 8) - 0.04)
def s03c(c):
    an_der_heizung(c, 0.06)
    pfuetze(c, 0.35)
    t = c.t0 + 0.04
    c.schieb("decke", [(t, (PX, PY, 1.35)), (t + 0.26, (PX, PY, 0.0))], "in")
    c.skal("decke", [(t, (1.25, 1.25, 0.8)), (t + 0.26, (1.05, 1.05, 0.9)), (t + 0.36, (1, 1, 1.03)), (t + 0.45, 1.0)])
    c.dreh("decke", 2, [(c.t0, 180)])
    g = du(c, (PX - 0.80, PY + 0.10), rot=80, arm="hochhalten", mund="grinsen", augen="riesig", look=(PX, PY, 1.2))
    g.arm(t + 0.05, "beide", "geben", 0.25)
    dampfen(c, PX, PY - 0.25, 0.75, breite=0.9, hoehe=0.75, n=7)
    c.pov.at(c.t0, (PX - 0.25, PY + 2.0, 1.40), (PX - 0.24, PY, 1.06), 0.01, lens=26)
    c.pov.at(c.t0, (PX - 0.22, PY + 1.85, 1.38), (PX - 0.24, PY, 1.06), c.t1 - c.t0)


def decke_um(c, kx=1.0, kz=1.0):
    c.schieb("decke", [(c.t0, (PX, PY, 0.0))])
    c.dreh("decke", 2, [(c.t0, 180)])
    c.skal("decke", [(c.t0, (kx, kx, kz))])


@shot("03d_tee", SET, lambda T: T.W("p03", 10) - 0.04)
def s03d(c):
    """Dampfender Tee direkt unter die Nase. Die Möhre senkt sich."""
    a, b = c.t0, c.t1
    schnee(c)
    an_der_heizung(c, lambda t: 0.10 + 0.07 * sm01(a, b, t))
    pfuetze(c, 0.5)
    decke_um(c)
    g = du(c, (PX - 0.66, PY + 0.20), rot=84, arm=("becher", "stehen"), mund="grinsen", augen="wach", look=(PX, PY + 0.1, 1.15))
    c.halte("Gamer", "l", "objekt", name="tee", loc=(0.0, -0.045, -0.06), rot=(90, 0, 0))
    g.look(c.W("p03", 11), "cam", 0.2)
    g.eyes(c.W("p03", 11), "hundeblick", 0.15)
    dampfen(c, PX - 0.34, PY + 0.44, 1.30, breite=0.08, hoehe=0.42, n=6, s=(0.10, 0.42))
    c.pov.at(c.t0, (PX - 0.20, PY + 2.02, 1.38), (PX - 0.34, PY, 1.16), 0.01, lens=28)
    c.pov.at(c.t0, (PX - 0.18, PY + 1.86, 1.36), (PX - 0.36, PY, 1.17), c.t1 - c.t0)


# ================================================================ „Und dann weint er. Vor Glück.“
@shot("04a_weint", SET, lambda T: T.S("p04") - 0.05, hq=True)
def s04a(c):
    a, b = c.t0, c.t1
    m = lambda t: 0.20 + 0.10 * sm01(a, b, t)
    an_der_heizung(c, m)
    decke_um(c, 1.0, 0.92)
    pfuetze(c, 0.6)
    q = schmelze(m((a + b) / 2))
    traenen(c, rotz(180), V((PX, PY, 0.0)), q["zk"], q["k"])
    zk = q["zk"]
    c.pov.at(c.t0, (PX + 0.16, PY + 1.25, zk + 0.10), (PX, PY, zk - 0.03), 0.01, lens=31)
    c.pov.at(c.t0, (PX + 0.06, PY + 1.02, zk + 0.08), (PX, PY, zk - 0.04), c.t1 - c.t0)


@shot("04b_glueck", SET, lambda T: T.W("p04", 4) - 0.04)
def s04b(c):
    """Du bist gerührt und drückst ihn. Er tropft."""
    a, b = c.t0, c.t1
    m = lambda t: 0.30 + 0.06 * sm01(a, b, t)
    an_der_heizung(c, m)
    decke_um(c, 1.0, 0.86)
    pfuetze(c, 0.75)
    q = schmelze(0.33)
    traenen(c, rotz(180), V((PX, PY, 0.0)), q["zk"], q["k"])
    g = du(c, (PX - 0.54, PY + 0.10), rot=128, arm=("umarmen", "bauch"), mund="grinsen", augen="zu", braue="sorge", look=None)
    g.bend(c.t0, (10, 0, -10), 0.01)
    g.eyes(c.W("p04", 5) + 0.05, "hundeblick", 0.15)
    g.look(c.W("p04", 5) + 0.05, "cam", 0.2)
    c.pov.at(c.t0, (PX - 0.16, PY + 1.95, 1.34), (PX - 0.26, PY, 1.16), 0.01, lens=28)
    c.pov.at(c.t0, (PX - 0.18, PY + 1.70, 1.34), (PX - 0.26, PY, 1.18), c.t1 - c.t0)


# ================================================================ Keks holen
@shot("05a_keks", SET, lambda T: T.S("p05") - 0.05, hq=True)
def s05a(c):
    """Vorn suchst du selig einen Keks aus. Hinten sackt er zusammen."""
    t0, t1 = c.W("p05", 2), c.W("p05", 5) + 0.05
    schnee(c)
    m = lambda t: 0.40 + 0.60 * sm01(t0, t1, t)
    an_der_heizung(c, m)
    c.schieb("decke", [(c.t0, (PX, PY, 0.0))])
    c.dreh("decke", 2, [(c.t0, 180)])
    c.skal("decke", [(t, (1 + 0.28 * sm01(t0, t1, t), 1 + 0.28 * sm01(t0, t1, t), 0.80 - 0.68 * sm01(t0, t1, t))) for t in [t0 + (t1 - t0) * i / 20 for i in range(21)]], "linear")
    pfuetze(c, 0.8, 1.0, t0, t1)
    g = du(c, (K.TISCH[0] - 0.42, K.TISCH[1] - 0.66), rot=172, arm=("stehen", "runter_zeigen"), mund="grinsen", augen="wach", look=(K.TISCH[0] - 0.1, K.TISCH[1], 0.5))
    c.halte("Gamer", "r", "keks", s=2.5)
    g.arm(c.W("p05", 2), "r", "handy_schauen", 0.35)
    g.look(c.W("p05", 3), (K.TISCH[0] - 0.30, K.TISCH[1] + 0.2, 1.22), 0.25)
    g.eyes(c.W("p05", 4), "hundeblick", 0.2)
    c.pov.at(c.t0, (K.TISCH[0] + 0.05, K.TISCH[1] + 1.38, 1.68), (K.TISCH[0] + 0.08, K.TISCH[1] - 1.0, 0.66), 0.01, lens=24)
    c.pov.at(c.t0, (K.TISCH[0] + 0.02, K.TISCH[1] + 1.22, 1.66), (K.TISCH[0] + 0.10, K.TISCH[1] - 1.0, 0.66), c.t1 - c.t0)


def nur_reste(c, moehre=True):
    c.schieb("reste", [(c.t0, (PX, PY + 0.20, 0.0))])
    c.dreh("reste", 2, [(c.t0, 180)])
    c.schieb("pfuetze", [(c.t0, (PX, PY + 0.20, 0.012))])
    c.skal("pfuetze", [(c.t0, (1.15, 1.15, 1))])
    c.schieb("tee", [(c.t0, (PX - 0.62, PY + 0.55, 0.0))])
    if moehre:
        c.schieb("moehre", [(c.t0, (PX + 0.04, PY + 0.20, 0.05))])        # gut sichtbar mitten in der Pfütze
        c.dreh("moehre", 2, [(c.t0, 118)])


@shot("05b_zurueck", SET, lambda T: T.W("p05", 6) - 0.04)
def s05b(c):
    """Strahlend kommst du mit dem Riesenkeks zurück."""
    v = 1.1
    p0 = (PX - 0.55, PY + 2.05)
    g = du(c, p0, rot=heading(p0, (PX - 0.35, PY)), arm=("stehen", "zeigzettel"), mund="grinsen", augen="wach", look="cam")
    lauf(c, g, v, 0.7)
    arm_ruhig(g, "r")
    c.halte("Gamer", "r", "keks", s=2.5)
    c.pov.at(c.t0, (PX - 0.36, PY - 0.34, 1.50), (PX - 0.50, PY + 2.0, 1.34), 0.01, lens=27)
    c.pov.at(c.t0, (PX - 0.36, PY - 0.40, 1.50), (PX - 0.50, PY + 2.0, 1.36), c.t1 - c.t0)


@shot("05c_weg", SET, lambda T: T.W("p05", 8) - 0.04, hq=True)
def s05c(c):
    """Gleicher Bildausschnitt wie an der Heizung: nur noch Hut, Decke, Stöcke und viel Wasser. Du suchst auf Augenhöhe."""
    schnee(c)
    nur_reste(c)
    g = du(c, (PX - 0.74, PY + 0.12), rot=78, arm=("geben", "stehen"), mund="normal", augen="wach", look=(PX, PY, 1.35))
    c.halte("Gamer", "l", "keks", s=2.5, rot=(0, 0, 58))
    t = c.W("p05", 10)
    g.look(c.W("p05", 9), (PX + 1.5, PY - 0.2, 1.9), 0.18)
    g.look(t, (PX - 1.6, PY + 1.6, 1.6), 0.2)
    g.look(c.W("p05", 11) + 0.05, "cam", 0.2)
    g.eyes(c.W("p05", 11) + 0.05, "riesig", 0.1)
    c.pov.at(c.t0, (PX - 0.50, PY + 2.25, 1.55), (PX - 0.38, PY, 0.84), 0.01, lens=25)      # dein Gesicht bleibt ganz im Bild
    c.pov.at(c.t0, (PX - 0.46, PY + 2.02, 1.55), (PX - 0.41, PY, 0.84), c.t1 - c.t0)


# ================================================================ Kein Danke
@shot("06a_danke", SET, lambda T: T.S("p06") - 0.05)
def s06a(c):
    nur_reste(c)
    g = du(c, (PX - 0.62, PY + 0.45), rot=172, arm="posen", mund="normal", augen="schmal", braue="boese")
    p = auge(c, "Gamer")
    for k, x in enumerate((0.45, -0.45, 0.0)):                 # „nix“: Kopfschütteln
        g.look(c.W("p06", 2) - 0.06 + 0.15 * k, (p.x + x, p.y + 1.2, p.z), 0.13)
    c.pov.at(c.t0, (p.x + 0.16, p.y + 1.30, p.z + 0.04), (p.x + 0.03, p.y, p.z - 0.16), 0.01, lens=30)
    c.pov.at(c.t0, (p.x + 0.12, p.y + 1.08, p.z + 0.05), (p.x + 0.03, p.y, p.z - 0.14), c.t1 - c.t0)


@shot("06b_teppich", SET, lambda T: T.W("p06", 3) - 0.04, hq=True)
def s06b(c):
    """Blick wandert runter auf den nassen Teppich. Hände bleiben in den Hüften (mit dem Arm nach unten sah es bei „gepinkelt“ nach
    dir selbst aus)."""
    nur_reste(c)
    g = du(c, (PX - 0.66, PY + 0.30), rot=150, arm="posen", mund="normal", augen="wach", braue="boese", look="cam")
    t = c.W("p06", 6) - 0.1
    g.look(t, (PX + 0.1, PY + 0.3, 0.1), 0.25)
    g.look(c.W("p06", 9), "cam", 0.25)
    g.eyes(c.W("p06", 9) + 0.1, "schmal", 0.15)
    c.pov.at(c.t0, (PX - 0.10, PY + 2.10, 1.72), (PX - 0.42, PY + 0.1, 1.20), 0.01, lens=25)
    c.pov.at(t, (PX - 0.18, PY + 2.15, 1.86), (PX - 0.36, PY + 0.2, 0.70), 0.45)


# ================================================================ Die Nase
@shot("07a_nase", SET, lambda T: T.S("p07") - 0.05, hq=True)
def s07a(c):
    """Erst anschauen, dann an die eigene Nase halten. Passt."""
    schnee(c)
    g = du(c, (PX - 0.55, PY + 0.60), rot=136, arm=("stehen", "moehre_vor"), mund="normal", augen="wach", braue="skeptisch", look=None)
    c.halte("Gamer", "kopf", "objekt", name="moehre", loc=(0.0, -0.165, 0.135), rot=(0, 0, 0))
    t = c.W("p07", 1)                                          # „seine Nase“: ansetzen
    c.schieb("moehre", [(t - 0.02, (0.0, -0.40, 0.095)), (t + 0.20, (0.0, -0.165, 0.135))], "inout")
    g.arm(t - 0.02, "r", "moehre_nase", 0.22)
    g.arm(t + 0.36, "r", "stehen", 0.3)
    g.brow(t + 0.20, "schreck", 0.1)
    g.eyes(t + 0.20, "riesig", 0.1)
    p = auge(c, "Gamer")
    c.pov.at(c.t0, (p.x + 0.02, p.y + 1.26, p.z + 0.02), (p.x + 0.04, p.y, p.z - 0.09), 0.01, lens=30)
    c.pov.at(c.t0, (p.x + 0.00, p.y + 1.08, p.z + 0.02), (p.x + 0.02, p.y, p.z - 0.08), c.t1 - c.t0)


def kauen(f, c, schlaege, staerke=0.75):
    """Kaubewegung: ein Mundöffnen je Zeitpunkt in schlaege."""
    n = int((c.t1 - c.t0 + 0.4) * AN.FPS) + 2
    u = c.t0 - 0.1 + np.arange(n) / AN.FPS
    w = sum(np.exp(-((u - s) / 0.075) ** 2) for s in schlaege)
    f.say(c.t0 - 0.1, staerke * np.clip(w, 0, 1))


@shot("07b_moehre", SET, lambda T: T.W("p07", 6) - 0.06, hq=True)
def s07b(c):
    """Knack. Abgebissen: erst steckt die Spitze im Mund, dann fehlt sie."""
    g = du(c, (PX - 0.55, PY + 0.60), rot=180, arm=("stehen", "abbeissen"), mund="normal", augen="wach", braue="neutral", look="cam")
    schnee(c)
    t = c.t0 + 0.22
    # ganze Möhre: Spitze im Mund, das dicke Ende in der Hand (Richtung vom Mund zur Hand: seitlich, etwas nach vorn und unten)
    c.halte("Gamer", "kopf", "objekt", name="moehre", loc=(-0.163, -0.229, 0.011), rot=(-20.9, 0, 119.3))
    c.skal("moehre", [(t, 1.0), (t + 0.034, 0.001)], "linear")
    c.halte("Gamer", "r", "objekt", name="moehre_halb", loc=(0.0, -0.05, -0.05), rot=(70, 0, 0))
    c.skal("moehre_halb", [(t, 0.001), (t + 0.034, 1.0)], "linear")
    g.arm(t, "r", "zeigzettel", 0.28)
    g.mouth_closed = 0.12
    kauen(g, c, [c.t0 + 0.05] + [c.t0 + 0.42 + 0.27 * k for k in range(12)])
    g.look(c.W("p07", 7), (PX - 1.4, PY + 2.2, 2.1), 0.25)
    g.brow(c.W("p07", 7), "skeptisch", 0.2)
    g.look(c.W("p07", 8) + 0.1, "cam", 0.2)
    p = auge(c, "Gamer")
    c.pov.at(c.t0, (p.x + 0.07, p.y + 1.08, p.z + 0.02), (p.x + 0.045, p.y, p.z - 0.10), 0.01, lens=29)
    c.pov.at(c.t0, (p.x + 0.06, p.y + 0.98, p.z + 0.02), (p.x + 0.055, p.y, p.z - 0.10), c.t1 - c.t0)


# ================================================================ Das Nachbarskind
@shot("08_kind", SET, lambda T: T.S("k01") - 0.08, hq=True)
def s08(c):
    tuer(c)
    schnee(c)
    k = figur(c, "Kind", (-0.98, -0.02), 176, look="cam", augen="hundeblick", braue="sorge", arm="gutschein")
    c.halte("Kind", "r", "zettel", tex="vermisst.png", groesse=(0.34, 0.425), welt=dict(vorn="kamera", griff=(-0.11, 0.0, -0.13)))
    p = auge(c, "Kind")
    c.pov.at(c.t0, (p.x + 0.34, p.y + 2.45, p.z + 0.42), (p.x + 0.02, p.y, p.z - 0.10), 0.01, lens=27)
    c.pov.at(c.t0, (p.x + 0.20, p.y + 1.55, p.z + 0.22), (p.x + 0.02, p.y, p.z - 0.12), c.t1 - c.t0)


@shot("09_langsamer", SET, lambda T: T.S("p08") - 0.12, hq=True)
def s09(c):
    """Du kaust. Hinter dir in der Tür: das Kind mit dem Suchzettel. Du kaust langsamer. Dann gar nicht mehr."""
    tuer(c)
    schnee(c)
    g = du(c, (0.34, 1.72), rot=172, arm=("zeigzettel", "stehen"), mund="normal", augen="wach", braue="neutral", look="cam")
    c.halte("Gamer", "l", "objekt", name="moehre_halb", loc=(0.0, -0.05, -0.05), rot=(70, 0, 0))
    g.mouth_closed = 0.12
    t, ks, d = c.t0 + 0.05, [], 0.24
    while t < c.t1 + 0.1:
        ks.append(t)
        d *= 1.28
        t += d
    kauen(g, c, ks)
    g.eyes(c.W("p08", 1), "riesig", 0.3)
    g.brow(c.W("p08", 2), "schreck", 0.3)
    g.arm(c.W("p08", 2) + 0.15, "l", "stehen", 0.6)                   # Beweisstück verschwindet langsam nach unten
    figur(c, "Kind", (-0.98, -0.02), 160, look="cam", augen="hundeblick", braue="sorge", arm="gutschein")
    c.halte("Kind", "r", "zettel", tex="vermisst.png", groesse=(0.34, 0.425), welt=dict(vorn="kamera", griff=(-0.11, 0.0, -0.13)))
    p = auge(c, "Gamer")
    c.pov.at(c.t0, (p.x + 0.06, p.y + 1.26, p.z + 0.04), (p.x - 0.24, p.y, p.z - 0.16), 0.01, lens=26)
    c.pov.at(c.t0, (p.x + 0.04, p.y + 1.06, p.z + 0.04), (p.x - 0.22, p.y, p.z - 0.14), c.t1 - c.t0)
