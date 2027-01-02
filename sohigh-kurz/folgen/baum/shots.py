"""Einstellungen für „Papa aus dem Fenster geworfen“.

Bildidee: Papa hilft die ganze Zeit mit und hält den Baum fest, nur du merkst es nicht. Alles ist Zeichentrick: Er fliegt, landet weich auf
zwanzig Bäumen, bekommt den Stern auf den Kopf und fährt am Ende winkend mit der Müllabfuhr davon (offene Ladefläche, keine Presse).
"""
from mathutils import Euler, Matrix

from regie import *
from regie import SHOTS                                     # noqa: F401
import set_baum as S

SPRECHER.update({"mama": ("Mama",)})
SEEDS = {"Gamer": 1, "Papa": 5, "Papa_s": 5, "Mama": 4, "M1": 3, "M2": 7}
SETLOOK = {"wohnung": dict(bg="#8fc4ee", light=(0.45, -0.5, 0.75), shadow=0.24, licht="kamera"),
           "strasse": dict(bg="#4c8ede", light=(0.45, -0.5, 0.75), shadow=0.26, licht="kamera")}
AN.ARM.update({"nachschieben": (-84, 4, -4, -10), "lenker": (-26, 13, 0, -14), "brett_l": (-62, 26, -4, -62),
                "faellt": (-118, -28, 0, -18)})
FZ, HX, HY = S.FZ, S.HAUFEN[0], S.HAUFEN[1]
STAENDER = (-1.72, 1.15, 0.05)
R = math.radians


# ---------------------------------------------------------------- Helfer
def schraeg(c, g, kx, ky=0.0, kam=(0, -3, 1.2), t=None, dur=0.01):
    """Ganze Figur kippen und trotzdem in die Kamera schauen (kam = Kamerapunkt zur Ruhelage der Figur)."""
    if t is None:
        t, g.looks = c.t0 - 1, [e for e in g.looks if abs(e[0] - c.t0) > 1e-6]
    g.kipp(t, (kx, ky), dur)
    rz, k = Euler((0, 0, R(g.base_rot))).to_matrix(), Euler((R(kx), R(ky), 0)).to_matrix()
    p = V(g.base_pos)
    g.look(max(t, c.t0 - 1), tuple(p + rz @ k.inverted() @ rz.inverted() @ (V(kam) - p)), dur)


def lage(kopf, hin, kam, mass=1.77, um=0.0):
    """Fluglage aus Kopfpunkt und Körperachse (Füße → Kopf); die Brust dreht sich so weit wie möglich zur Kamera, um = Grad daran vorbei.
    Liefert (x, y), z, rot, (kippx, kippy) für figur() und schraeg()."""
    a, zur = V(hin).normalized(), (V(kam) - V(kopf)).normalized()
    n = (zur - a * zur.dot(a)).normalized()
    n = Matrix.Rotation(R(um), 3, a) @ n
    e = Matrix(((-n).cross(a), -n, a)).transposed().to_euler("XYZ")
    f = V(kopf) - a * mass
    return (f.x, f.y), f.z, math.degrees(e.z), (math.degrees(e.x), math.degrees(e.y))


def strampeln(f, hz=3.0, vor=30, hub=24, knie=50, spreiz=9):
    """Beine zappeln in der Luft."""
    def fn(a, t):
        for s, ph in (("l", 0.0), ("r", math.pi)):
            w, sx = math.sin(2 * math.pi * hz * t + ph), 1 if s == "l" else -1
            a.o[f"huefte_{s}"].rotation_euler = (R(-vor - hub * w), R(-sx * spreiz), 0)
            a.o[f"knie_{s}"].rotation_euler = (R(knie + 0.7 * hub * w), 0, 0)
    f.extra.append(fn)


def baum_im_arm(c, nm="Papa", kipp=38, hoch=1.05, vor=0.46, z=0.20, x=0.0):
    """Papa hält den Baum vor der Brust; kipp > 0: Spitze zu seiner linken Schulter, 0 = gleich lang wie er selbst."""
    a = (math.sin(R(kipp)), 0.0, math.cos(R(kipp)))
    c.halte(nm, "torso", "objekt", name="baum", loc=(x - hoch * a[0], -vor, z - hoch * a[2]), rot=(0, kipp, 0))


def staender(c):
    c.schieb("baum", [(c.t0 - 1, STAENDER)])


def haufen(c, keys=None, **kw):
    c.schieb("stapel", [(c.t0 - 1, (HX, HY, 0.0))])
    if keys:
        c.skal("stapel", keys, **kw)


def wagen(c, x, y=-6.9, rot=0.0, last=1.0):
    """Müllwagen hinstellen: x = Zahl oder Schlüssel [(t, x), …]; last: Höhe der Ladung (0 = leer)."""
    keys = x if isinstance(x, list) else [(c.t0 - 1, x)]
    for nm in ("wagen", "ladung"):
        c.schieb(nm, [(t, (xx, y, -0.09)) for t, xx in keys], "out" if len(keys) < 3 else "linear")
        if rot:
            c.dreh(nm, 2, [(c.t0 - 1, rot)])
    c.skal("ladung", last if isinstance(last, list) else [(c.t0 - 1, last)])
    for k in range(2):                                      # gelbe Lampen blinken im Wechsel
        c.skal(f"wagen_l{k}", [(c.t0 - 0.3 + 0.15 * j, 1.16 if (j + k) % 2 else 0.80) for j in range(int((c.t1 - c.t0) / 0.15) + 5)])


def schneefall(c, x=(-2.2, 2.2), y=(-4.2, -1.8), z=(-0.1, 3.4), v=0.75, seed=3):
    """Flocken fallen gleichmäßig und treiben leicht zur Seite."""
    rnd = random.Random(seed)
    hoch = z[1] - z[0]
    for k in range(S.N_SCHNEE):
        x0, y0, ph, vv = rnd.uniform(*x), rnd.uniform(*y), rnd.uniform(0, hoch), v * rnd.uniform(0.75, 1.3)
        keys, t = [], c.t0 - 0.1
        while t < c.t1 + 0.12:
            keys.append((t, (x0 + 0.10 * math.sin(1.7 * t + k), y0, z[1] - ((ph + vv * (t - c.t0 + 5)) % hoch))))
            t += 1 / 30
        c.schieb(f"flocke_{k}", keys, "linear")


def nadeln(c, quelle, v=(0.0, 0.0, 0.0), streu=0.4, hoch=0.7, dauer=0.7, fall=4.0, n=None, seed=3, boden=None, ab=None):
    """Nadeln lösen sich laufend: quelle(t) = Ort am Baum, v = Anfangsgeschwindigkeit. Jede fliegt `dauer` s und beginnt dann von vorn."""
    rnd = random.Random(seed)
    for k in range(n or S.N_NADEL):
        a, r, h = rnd.uniform(0, 6.283), streu * math.sqrt(rnd.random()), rnd.uniform(-hoch, hoch)
        o, w = V((r * math.cos(a), r * math.sin(a), h)), V(v) * rnd.uniform(0.6, 1.3) + V((rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), rnd.uniform(-.1, .5)))
        ph, keys, t = rnd.uniform(0, dauer), [], c.t0 - 1 / 30
        while t <= c.t1 + 2 / 30:
            u = (t - c.t0 + ph) % dauer
            p = V(quelle(max(c.t0 - 0.2, t - u))) + o + w * u - V((0, 0, 0.5 * fall * u * u))
            if ab is not None and t - u < ab:
                p = V((0, 0, -9))
            elif boden is not None:
                p.z = max(boden, p.z)
            keys.append((t, tuple(p)))
            t += 1 / 30
        c.schieb(f"nadel_{k}", keys, "linear")
        b = rnd.uniform(0, 360)
        for ax, d in ((0, 420), (1, 260)):
            c.dreh(f"nadel_{k}", ax, [(c.t0 - 0.1, b), (c.t1 + 0.1, b + rnd.choice((-1, 1)) * d * (c.t1 - c.t0 + 0.2))], "linear")


def schneewolke(c, t, ort, weit=1.5, gross=1.5, dauer=0.55, seed=4):
    """Puff: Schnee stiebt nach allen Seiten."""
    rnd = random.Random(seed)
    for k in range(S.N_STAUB):
        a = 2 * math.pi * k / S.N_STAUB + rnd.uniform(-0.3, 0.3)
        w, h = weit * rnd.uniform(0.7, 1.25), rnd.uniform(0.3, 1.0)
        keys = [(c.t0 - 1, (0, 0, -9)), (t - 0.001, (0, 0, -9)), (t, tuple(V(ort)))]
        for j in range(1, 8):
            u = j / 7
            keys.append((t + dauer * u, (ort[0] + math.cos(a) * w * (1 - (1 - u) ** 2), ort[1] + math.sin(a) * w * (1 - (1 - u) ** 2), ort[2] + h * (1.6 * u - 1.3 * u * u))))
        c.schieb(f"staub_{k}", keys + [(t + dauer + 0.001, (0, 0, -9))], "linear")
        g = gross * rnd.uniform(0.7, 1.2)
        c.skal(f"staub_{k}", [(t, 0.3), (t + 0.10, g), (t + dauer, 0.05)])


def fluegel(c, t=None, w=98, dauer=0.24):
    """Fensterflügel nach innen: t = Zeitpunkt des Öffnens, None = schon offen."""
    for nm, s in (("fluegel_l", 1), ("fluegel_r", -1)):
        c.dreh(nm, 2, [(c.t0 - 1, s * w)] if t is None else [(c.t0 - 1, 0), (t, 0), (t + dauer, s * (w + 8)), (t + dauer + 0.14, s * w)], "out")


def stern_auf(c, nm="Papa", schief=10):
    c.halte(nm, "kopf", "objekt", name="stern", loc=(0, 0.0, 0.315), rot=(0, schief, 0))


# ================================================================ „Du bist so fucking high …“
@shot("01a_high", "strasse", lambda T: 0.0, fx=["refrain"], hq=True)
def s01a(c):
    """Bild 1, steil von unten: Papa stürzt kopfüber auf dich zu, den Baum noch in der Hand. Oben im Fenster: du, die Arme noch ausgestreckt."""
    k0, k1, d = V((0.42, -3.75, 7.35)), V((0.50, -4.35, 6.90)), c.t1 - c.t0
    g = figur(c, "Gamer", (-0.28, 0.02), 4, z=FZ, look=tuple(k0), arm="nachschieben", mund="grinsen", augen="wach", bend=(17, 0), schwank=1.0)
    refrain_schlag(c, g, c.W("p01", 3))
    kopf, hin = V((0.33, -2.15, 8.08)), V((-0.46, -0.44, -0.77))
    pos, z, rot, kip = lage(kopf, hin, k0, um=-8)
    p = figur(c, "Papa", pos, rot, z=z, arm=("jubel", "faellt"), mund="schock", augen="riesig", braue="schreck", schwank=0)
    p.blink_off = True
    schraeg(c, p, *kip, kam=k0)
    p.follow = lambda t: V((0.05, -0.85, -0.67)) * ((t - c.t0) / d)
    strampeln(p, 2.6, vor=18, hub=30, knie=40, spreiz=16)
    baum_im_arm(c, "Papa", 10, hoch=1.10, vor=-0.50)         # auf dem Rücken wie ein Rucksack, Spitze schaut neben dem Kopf heraus
    nadeln(c, lambda t: V((-0.2, -1.9, 7.9)) + V((0.05, -0.85, -0.67)) * ((t - c.t0) / d), v=(0.1, 0.5, 2.2), streu=0.45, hoch=0.6, fall=1.5)
    schneefall(c, x=(-2.4, 2.4), y=(-1.6, -0.5), z=(6.6, 12.4), seed=2)
    c.pov.at(c.t0, tuple(k0), (0.05, 0.0, 8.90), 0.01, lens=24)
    c.pov.at(c.t0, tuple(k1), (0.05, 0.0, 8.60), d)
    c.pov.shake = 0.8


@shot("01b_fenster", "strasse", lambda T: T.W("p01", 5) - 0.04, hq=True)
def s01b(c):
    """Du klopfst dir zufrieden die Hände ab, vorn rauscht Papa durchs Bild."""
    g = figur(c, "Gamer", (0.04, 0.20), 0, z=FZ, look="cam", arm="nachschieben", mund="grinsen", augen="halb", bend=(12, 0), schwank=1.2)
    klatscht(g, c.t0 + 0.30, c.t1 + 0.1, takt=0.25)
    p = figur(c, "Papa", (-0.84, -0.66), 20, z=0.0, arm="jubel", mund="schock", augen="riesig", braue="schreck", schwank=0)
    p.blink_off = True
    p.kipp(c.t0 - 1, (172, 0), 0.01)                        # kopfüber, zuletzt verschwinden die Schuhe
    strampeln(p, 3.4, vor=14, hub=22)
    p.follow = lambda t: V((0, 0, 12.55 - 0.5 * 9.81 * (t - c.t0 + 0.42) ** 2))
    nadeln(c, lambda t: V((-0.3, -0.9, 11.6)), streu=0.9, hoch=0.3, dauer=0.9, fall=3.0, seed=5)
    c.pov.at(c.t0, (-0.55, -2.35, FZ + 1.74), (0.05, 0.1, FZ + 1.44), 0.01, lens=25)
    c.pov.at(c.t0, (-0.45, -2.10, FZ + 1.72), (0.05, 0.1, FZ + 1.48), c.t1 - c.t0)


@shot("01c_tief", "strasse", lambda T: T.W("p01", 9) - 0.04, fx=["punch"], hq=True)
def s01c(c):
    """Senkrecht nach unten: Papa wird immer kleiner und winkt noch, unten wartet der Haufen. Du winkst zurück."""
    haufen(c)
    k0, d = V((0.20, -0.95, FZ + 3.0)), c.t1 - c.t0
    g = figur(c, "Gamer", (0.02, 0.10), 0, z=FZ, look=(0.1, -2.6, 2.0), arm=("stehen", "winken"), augen="halb", mund="grinsen", bend=(38, 0), schwank=0.6)
    p = figur(c, "Papa", (HX + 0.10, HY + 0.95), 176, z=0.0, arm="umarmen", mund="schock", augen="riesig", braue="schreck", schwank=0)
    p.blink_off = True
    schraeg(c, p, -76, 0, kam=tuple(k0 - V((0, 0, 7.2))))
    p.follow = lambda t: V((0, 0, 7.9 - 6.2 * max(0.0, (t - c.t0) / d) ** 1.5))
    p.drehen = lambda t: -12 * (t - c.t0)
    strampeln(p, 3.0)
    baum_im_arm(c, "Papa", 34)
    schneefall(c, x=(-1.6, 1.8), y=(-4.6, -1.4), z=(1.0, 10.6), v=1.4, seed=8)
    c.pov.at(c.t0, tuple(k0), (0.12, -2.70, 0.0), 0.01, lens=24)
    c.pov.at(c.t0, tuple(k0 + V((0, 0.02, -0.25))), (0.12, -2.72, 0.0), d)


# ================================================================ „Tag 37 ohne Schlaf …“
@shot("02a_tag37", "wohnung", lambda T: T.S("p02") - 0.05, fx=["refrain"], hq=True)
def s02a(c):
    """Du, der halb kahle Baum, und hinter euch Papa, der hilfsbereit die letzten Kugeln abnimmt."""
    staender(c)
    fluegel(c, w=0)
    figur(c, "Gamer", (-0.42, 1.45), 180, look="cam", arm="stehen", mund="normal", augen="halb", schwank=2.8)
    p = figur(c, "Papa", (-1.14, 0.60), 222, look=(-1.60, 1.1, 1.45), arm=("stehen", "greifen"), mund="grinsen", augen="auf")
    c.halte("Papa", "r", "objekt", name="kugel_0", loc=(0, -0.03, -0.11))
    p.look(c.W("p02", 2), "cam", 0.25)
    nadeln(c, lambda t: V((STAENDER[0], STAENDER[1], 1.05)), streu=0.42, hoch=0.7, dauer=0.8, fall=3.2, boden=0.02, seed=7, n=26)
    c.pov.at(c.t0, (-0.82, 4.25, 1.54), (-1.00, 1.2, 1.32), 0.01, lens=27)
    c.pov.at(c.t0, (-0.80, 3.98, 1.53), (-0.98, 1.2, 1.34), c.t1 - c.t0)


@shot("02b_raus", "wohnung", lambda T: T.W("p02", 4) - 0.04, hq=True)
def s02b(c):
    """Du packst den Baum von hinten, Papa vorn. Ihr tragt ihn zum Fenster; er freut sich, dass du mal hilfst."""
    fluegel(c, w=0)
    v, x, d = 0.26, -0.92, c.t1 - c.t0
    g = figur(c, "Gamer", (x, 1.86), 0, look="cam", arm="nachschieben", mund="normal", augen="halb", schwank=1.6, bend=(8, 0))
    lauf(c, g, v, 0.7)
    p = figur(c, "Papa", (x, 0.46), 180, look="cam", arm="nachschieben", mund="grinsen", augen="auf", schwank=0.6)
    lauf(c, p, -v, 0.7)
    p.look(c.W("p02", 7) - 0.05, (x, 1.8, 1.7), 0.2)
    p.brow(c.W("p02", 7) - 0.05, "schreck", 0.1)
    c.schieb("baum", [(c.t0 - 0.1, (x, 1.17, 0.10)), (c.t1 + 0.1, (x, 1.17 - v * (d + 0.2), 0.10))], "linear")
    c.wackel("baum", 0, c.t0 - 1, c.t1 + 1, 2.6, 2.1)
    nadeln(c, lambda t: V((x, 1.17 - v * (t - c.t0), 1.0)), streu=0.44, hoch=0.7, dauer=0.7, fall=4.0, boden=0.02, seed=9)
    c.pov.at(c.t0, (2.05, 1.28, 1.52), (-0.9, 1.20, 1.20), 0.01, lens=24)
    c.pov.at(c.t0, (1.82, 1.08, 1.50), (-0.9, 1.00, 1.22), d)


@shot("02c_dritter", "strasse", lambda T: T.W("p02", 8) - 0.04, fx=["punch"], hq=True)
def s02c(c):
    """Die ganze Höhe auf einmal: unten der Haufen mit dem Schild, oben winzig du im Fenster."""
    haufen(c)
    figur(c, "Gamer", (0.0, 0.05), 0, z=FZ, look=(0, -4, 2.0), arm="stehen", augen="halb", mund="normal", bend=(20, 0))
    schneefall(c, x=(-3.0, 3.4), y=(-7.5, -3.4), z=(-0.1, 11.0), v=1.1, seed=4)
    c.pov.at(c.t0, (0.90, -11.8, 1.30), (-0.20, -1.0, 5.45), 0.01, lens=29)
    c.pov.at(c.t0, (0.80, -11.2, 1.36), (-0.18, -1.0, 5.60), c.t1 - c.t0)


@shot("02d_fenster", "wohnung", lambda T: T.W("p02", 10) - 0.04, hq=True)
def s02d(c):
    """Von draußen: Du reißt das Fenster auf, hinter dir steht Papa mit dem Baum im Arm bereit."""
    t = c.W("p02", 11) - 0.10
    fluegel(c, t)
    g = figur(c, "Gamer", (0.10, 0.66), 0, look="cam", arm="nachschieben", mund="normal", augen="halb", schwank=0.8)
    g.arm(t, "beide", "jubel", 0.20)
    g.mund(t, "grinsen", 0.1)
    figur(c, "Papa", (-0.50, 1.62), 4, look="cam", arm="umarmen", mund="grinsen", augen="auf")
    baum_im_arm(c, "Papa", -14, vor=0.50)
    schneefall(c, x=(-1.3, 1.3), y=(-1.3, -0.5), z=(-0.2, 3.2), seed=6)
    c.pov.at(c.t0, (0.25, -2.70, 1.64), (0.0, 0.3, 1.44), 0.01, lens=26)
    c.pov.at(c.t0, (0.20, -2.45, 1.64), (0.0, 0.3, 1.46), c.t1 - c.t0)


@shot("02e_zack", "wohnung", lambda T: T.W("p02", 12) - 0.04, hq=True)
def s02e(c):
    """Von der Seite: Der Baum steckt im Fenster, hinten gucken zwei Schuhe raus. Du schiebst an den Schuhen. Zack."""
    fluegel(c)
    t = c.W("p02", 13)
    g = figur(c, "Gamer", (0.02, 1.62), 0, look=(0, 0.6, 1.0), arm="nachschieben", mund="normal", augen="halb", bend=(24, 0))
    p = figur(c, "Papa", (0.0, 0.98), 0, z=1.06, look=None, arm="umarmen", augen="riesig", mund="schock", schwank=0)
    p.kipp(c.t0 - 1, (88, 0), 0.01)
    strampeln(p, 3.2, vor=-4, hub=16, knie=24, spreiz=5)
    baum_im_arm(c, "Papa", 0, hoch=1.25)
    def weg(s):
        u = max(0.0, s - t)
        return V((0, 0.05 * math.sin(20 * (s - c.t0)) * (1 if s < t else 0) - 26.0 * u * u, 0.0))
    p.follow = weg
    g.move(t - 0.02, t + 0.16, (0.02, 1.16, 0.0), walk=True)
    g.bend(t - 0.02, (34, 0), 0.12)
    g.bend(t + 0.26, (4, 0), 0.20)
    g.look(t + 0.24, "cam", 0.18)
    g.mund(t + 0.24, "grinsen", 0.1)
    nadeln(c, lambda s: V((0, 0.1, 1.15)), v=(0, 0.7, 0.9), streu=0.5, hoch=0.4, dauer=0.9, fall=5.0, boden=0.02, seed=11, ab=t - 0.02)
    c.pov.at(c.t0, (2.45, 1.80, 1.55), (-0.1, 0.76, 1.16), 0.01, lens=23)
    c.pov.at(c.t0, (2.30, 1.72, 1.53), (-0.1, 0.74, 1.18), c.t1 - c.t0)
    c.pov.stoss(t + 0.02, 0.014, 0.4)


# ================================================================ „Der Baum fliegt super. Nur hat Papa ihn noch festgehalten.“
@shot("03a_fliegt", "wohnung", lambda T: T.S("p03") - 0.05, hq=True)
def s03a(c):
    """Stolz wie ein Raketeningenieur: Der Baum zieht eine lange Bahn über die Dächer. Hinten dran: zwei Beine."""
    fluegel(c)
    g = figur(c, "Gamer", (0.36, 0.66), -62, look=(-1.0, -9.0, 3.0), arm=("zeigen_seite", "stehen"), mund="grinsen", augen="wach", schwank=0.8)
    g.look(c.W("p03", 3) + 0.02, "cam", 0.24)
    d = c.t1 - c.t0
    def weg(t):
        u = (t - c.t0) / d
        return V((-0.15 - 1.5 * u, -2.2 - 12.5 * u, 1.35 + 5.2 * u - 2.6 * u * u))
    p = figur(c, "Papa", (0, 0), 6, z=0.0, look=None, arm="umarmen", mund="schock", augen="riesig", schwank=0)
    p.kipp(c.t0 - 1, (74, 0), 0.01)
    p.follow = weg
    strampeln(p, 3.6, vor=6, hub=30, knie=34)
    baum_im_arm(c, "Papa", 0, hoch=1.15)
    nadeln(c, lambda t: weg(t) + V((0, 0.1, 0.1)), v=(0.0, 1.6, -0.2), streu=0.24, hoch=0.2, dauer=0.5, fall=2.0, seed=13)
    c.pov.at(c.t0, (-0.35, 2.95, 1.58), (-0.16, -2.5, 1.92), 0.01, lens=26)
    c.pov.at(c.t0, (-0.33, 2.72, 1.58), (-0.16, -2.5, 1.94), d)


@shot("03b_papa", "strasse", lambda T: T.W("p03", 4) - 0.05, fx=["punch"], hq=True)
def s03b(c):
    """Papa reitet auf dem Baum wie auf einem Besen, guckt in die Kamera, blinzelt zweimal. Dann fällt ihm die Schwerkraft ein."""
    v, t0, fall = 1.5, c.t0, c.t1 - 0.34
    def ab(t):
        u = max(0.0, t - fall)
        return V((0.03 * math.sin(3 * t), -v * (t - t0), 0.05 * math.sin(4.2 * t) - 16.0 * u * u))
    figur(c, "Gamer", (0.0, 0.10), 0, z=FZ, look="cam", arm=("stehen", "winken"), mund="grinsen", augen="halb", bend=(14, 0))
    p = figur(c, "Papa_s", (0.03, -5.0), 0, z=9.24, look="cam", arm="lenker", mund="normal", augen="wach", braue="neutral", schwank=0.6)
    p.blink_off = True
    p.follow = ab
    for t in (c.W("p03", 5) + 0.05, c.W("p03", 7)):
        p.eyes(t, "zu", 0.04)
        p.eyes(t + 0.10, "wach", 0.05)
    p.look(fall - 0.34, (0.3, -5.9, 6.0), 0.14)
    p.look(fall - 0.10, "cam", 0.10)
    p.eyes(fall - 0.10, "riesig", 0.06)
    p.brow(fall - 0.10, "schreck", 0.06)
    p.mund(fall - 0.06, "schock", 0.06)
    keys, t = [], c.t0 - 1 / 30
    while t <= c.t1 + 2 / 30:
        keys.append((t, tuple(V((0.05, -4.45, 9.45)) + ab(t))))
        t += 1 / 30
    c.schieb("baum", keys, "linear")
    c.dreh("baum", 0, [(c.t0 - 1, 90), (fall, 90), (c.t1, 112)])
    nadeln(c, lambda t: V((0.05, -5.0, 9.45)) + V((0, -v * (t - t0), 0)), v=(0, 1.3, 0.3), streu=0.45, hoch=0.3, dauer=0.5, fall=2.0, seed=15)
    c.pov.at(c.t0, (1.15, -7.9, 9.98), (0.05, -5.20, 9.92), 0.01, lens=25)
    fahrt(c, 0, v)


# ================================================================ „Ihm geht es gut …“
@shot("04a_gut", "strasse", lambda T: T.S("p04") - 0.05, fx=["punch"], hq=True)
def s04a(c):
    """Puff! Der Haufen federt, dann ploppt Papas Kopf heraus, mit dem Stern obendrauf. Er winkt."""
    t = c.t0 + 0.30
    haufen(c, [(c.t0 - 1, (1.10, 1.10, 0.66)), (c.t0 + 0.06, (1.10, 1.10, 0.66)), (t, (0.97, 0.97, 1.08)), (t + 0.18, (1.02, 1.02, 0.96)), (t + 0.34, 1.0)])
    schneewolke(c, c.t0 - 0.06, (HX, HY, 1.0), 1.9, 1.7, 0.62)
    p = figur(c, "Papa", (HX, HY + 0.03), 0, look="cam", arm="stehen", mund="normal", augen="riesig", braue="schreck", schwank=1.0)
    p.blink_off = True
    def hoch(s):
        u = AN.smooth(t - 0.05, t + 0.12, s)
        return V((0, 0, -1.45 + 1.58 * u - 0.13 * AN.smooth(t + 0.12, t + 0.28, s)))
    p.follow = hoch
    stern_auf(c)
    b = c.W("p04", 3)
    p.arm(b - 0.16, "r", "winken", 0.16)
    p.eyes(b - 0.10, "wach", 0.08)
    p.mund(b - 0.08, "grinsen", 0.1)
    p.brow(b - 0.08, "neutral", 0.1)
    nadeln(c, lambda s: V((HX, HY, 1.5)), v=(0, 0, 2.2), streu=0.5, hoch=0.1, dauer=0.8, fall=6.0, seed=17)
    c.pov.at(c.t0, (HX + 0.32, HY - 2.60, 1.84), (HX, HY, 1.52), 0.01, lens=27)
    c.pov.at(c.t0, (HX + 0.26, HY - 2.30, 1.84), (HX, HY, 1.56), c.t1 - c.t0)


@shot("04b_weich", "strasse", lambda T: T.W("p04", 4) - 0.04, hq=True)
def s04b(c):
    """Zeitlupe von vorhin: Er federt auf den Bäumen wie auf einem Trampolin und findet es langsam richtig gut."""
    per, h0 = 0.62, 1.42
    def phase(t):
        return ((t - c.t0) / per + 0.42) % 1.0
    def z(t):
        k = phase(t)
        return h0 + 4 * 1.25 * k * (1 - k) - (0.16 if k < 0.08 or k > 0.92 else 0.0)
    kam = V((-2.55, -6.1, 1.35))
    p = figur(c, "Papa", (HX - 0.95, HY), 90, z=0.0, look=None, arm="jubel", mund="schock", augen="riesig", braue="schreck", schwank=0)
    p.blink_off = True
    schraeg(c, p, -82, 0, kam=tuple(kam - V((0, 0, 1.9))))
    p.follow = lambda t: V((0, 0, z(t)))
    strampeln(p, 1.6, vor=16, hub=18, knie=26, spreiz=12)
    stern_auf(c)
    p.mund(c.t0 + 0.52, "grinsen", 0.12)
    p.brow(c.t0 + 0.52, "neutral", 0.12)
    keys, t = [], c.t0 - 1 / 30
    while t <= c.t1 + 2 / 30:
        k = phase(t)
        q = max(0.0, 1 - min(k, 1 - k) / 0.14)
        keys.append((t, (1 + 0.07 * q, 1 + 0.07 * q, 1 - 0.20 * q)))
        t += 1 / 30
    haufen(c, keys, ease="linear")
    nadeln(c, lambda s: V((HX, HY, 1.45)), v=(0, 0, 1.9), streu=0.9, hoch=0.1, dauer=0.62, fall=7.0, seed=19)
    schneefall(c, x=(-2.4, 2.2), y=(-5.0, -3.6), z=(-0.1, 4.2), seed=10)
    c.pov.at(c.t0, tuple(kam), (HX, HY, 1.95), 0.01, lens=25)
    c.pov.at(c.t0, tuple(kam + V((0.25, 0.3, 0.05))), (HX, HY, 1.98), c.t1 - c.t0)


@shot("04c_zwanzig", "strasse", lambda T: T.W("p04", 8) - 0.04, fx=["punch"], hq=True)
def s04c(c):
    """Von oben: Papa liegt mitten in zwanzig Bäumen wie im Liegestuhl, Arme hinterm Kopf."""
    haufen(c, [(c.t0 - 1, 1.0), (c.t0 + 0.3, 1.015), (c.t0 + 0.6, 1.0), (c.t0 + 0.9, 1.015), (c.t1 + 0.1, 1.0)])
    d = c.t1 - c.t0
    kam = V((HX + 0.15, HY - 2.1, 4.9))
    p = figur(c, "Papa", (HX, HY - 0.98), 0, z=1.58, look=None, arm="kopf_schutz", mund="grinsen", augen="wach", schwank=0)
    schraeg(c, p, -84, 0, kam=tuple(kam + V((0, 0, 1.0))))
    def beine(a, t):                                        # ein Bein übers andere geschlagen, Fuß wippt
        a.o["huefte_l"].rotation_euler, a.o["knie_l"].rotation_euler = (R(-30), 0, 0), (R(58), 0, 0)
        a.o["huefte_r"].rotation_euler, a.o["knie_r"].rotation_euler = (R(-58), R(-20), 0), (R(70 + 9 * math.sin(7 * t)), 0, 0)
    p.extra.append(beine)
    stern_auf(c)
    schneefall(c, x=(-1.8, 2.0), y=(-4.6, -1.2), z=(1.4, 5.0), v=0.9, seed=12)
    c.pov.at(c.t0, tuple(kam), (HX, HY + 0.05, 1.1), 0.01, lens=25)
    c.pov.at(c.t0, tuple(kam + V((0.0, -0.45, 1.5))), (HX, HY + 0.05, 1.0), d)


# ================================================================ „Dann kommt die Müllabfuhr …“
@shot("05a_kommt", "strasse", lambda T: T.S("p05") - 0.05, hq=True)
def s05a(c):
    """Der orange Wagen biegt an, gelbe Lampen blinken. Im Haufen dreht sich Papas Kopf."""
    haufen(c)
    b = c.W("p05", 3) + 0.30
    wagen(c, [(c.t0 - 0.05, 11.5), (b, 2.25)], last=0.55)
    c.dreh("wagen", 1, [(c.t0 - 1, 0), (b - 0.16, 0), (b, -2.4), (b + 0.16, 0.8), (b + 0.30, 0)])
    p = figur(c, "Papa", (HX, HY + 0.03), -42, z=-0.02, look="cam", arm="stehen", mund="grinsen", augen="wach", schwank=0.8)
    p.look(c.W("p05", 1), (6.0, -6.9, 1.9), 0.22)
    p.eyes(c.W("p05", 3), "riesig", 0.08)
    p.mund(c.W("p05", 3), "normal", 0.1)
    stern_auf(c)
    schneefall(c, x=(-3.6, 2.4), y=(-7.4, -4.2), z=(-0.1, 4.2), seed=14)
    c.pov.at(c.t0, (-4.9, -8.1, 1.32), (0.9, -4.75, 1.50), 0.01, lens=23)
    c.pov.at(c.t0, (-4.7, -7.9, 1.34), (0.9, -4.75, 1.52), c.t1 - c.t0)


def wurf(c, nm, t, von, nach, hoch=1.5, dauer=0.42, dreh=300):
    """Ein Baum fliegt im Bogen auf die Ladefläche; vorher und nachher unsichtbar."""
    keys = [(c.t0 - 1, (0, 0, -9)), (t - 0.001, (0, 0, -9))]
    for j in range(13):
        u = j / 12
        p = V(von).lerp(V(nach), u) + V((0, 0, 4 * hoch * u * (1 - u)))
        keys.append((t + dauer * u, tuple(p)))
    return keys + [(t + dauer + 0.001, (0, 0, -9))]


@shot("05b_alles", "strasse", lambda T: T.W("p05", 4) - 0.04, hq=True)
def s05b(c):
    """Zwei Männer, zwanzig Bäume: Im Takt fliegen sie auf die Ladefläche. Der Haufen schrumpft, Papa sinkt mit."""
    d = c.t1 - c.t0
    haufen(c, [(c.t0 - 1, (1, 1, 1)), (c.t0, (1, 1, 1)), (c.t0 + 0.35 * d, (0.98, 0.98, 0.80)), (c.t0 + 0.70 * d, (0.95, 0.95, 0.60)), (c.t1, (0.92, 0.92, 0.46))])
    wagen(c, 2.25, last=[(c.t0 - 1, 0.55), (c.t0 + 0.3, 0.60), (c.t1, 1.0)])
    p = figur(c, "Papa", (HX - 0.10, HY + 0.10), -50, look=(1.0, -5.5, 1.6), arm="stehen", mund="normal", augen="riesig", braue="schreck", schwank=0.6)
    p.follow = lambda t: V((0, 0, -0.02 - 0.55 * AN.smooth(c.t0, c.t1, t)))
    stern_auf(c)
    m1 = figur(c, "M1", (0.55, -4.72), 20, look=(1.6, -6.9, 2.0), arm="nachschieben", mund="normal", augen="auf")
    m2 = figur(c, "M2", (2.55, -4.70), -20, look=(2.0, -6.9, 2.0), arm="nachschieben", mund="grinsen", augen="auf")
    plan = {"wurf_0": [], "wurf_1": [], "wurf_2": []}
    takt = 0.27
    for j in range(int(d / takt) + 2):
        t = c.t0 - 0.12 + takt * j
        m, x = (m1, 0.55) if j % 2 == 0 else (m2, 2.55)
        m.arm(t - 0.14, "beide", "sack", 0.10)
        m.arm(t - 0.02, "beide", "hauen", 0.10)
        plan[f"wurf_{j % 3}"] += wurf(c, f"wurf_{j % 3}", t, (x, -4.95, 1.35), (1.6 + 0.9 * (j % 3), -6.9, 1.9), 1.0, 0.44)[1:]
        c.dreh(f"wurf_{j % 3}", 0, [(t - 0.01, 0), (t, 70), (t + 0.46, 120)], "linear")
    for nm, keys in plan.items():
        c.schieb(nm, [(c.t0 - 1, (0, 0, -9))] + sorted(keys), "linear")
    schneewolke(c, c.t0 + 0.1, (1.9, -6.6, 1.8), 1.6, 1.1, 0.7, seed=6)
    c.pov.at(c.t0, (-3.55, -1.55, 2.35), (1.35, -5.25, 1.35), 0.01, lens=24)
    c.pov.at(c.t0, (-3.30, -1.75, 2.30), (1.40, -5.30, 1.38), d)


def auf_ladung(c, x=1.55, rot=180, **kw):
    """Papa sitzt oben auf den Bäumen; x = Mitte des Wagens (Papa sitzt 0,35 m dahinter)."""
    p = figur(c, "Papa_s", (x + 0.35, -6.85), rot, z=1.72, **kw)
    stern_auf(c, "Papa_s")
    return p


@shot("05c_auch", "strasse", lambda T: T.W("p05", 8) - 0.05, fx=["punch"], hq=True)
def s05c(c):
    """Oben auf der Ladung sitzt Papa, mit Stern und Aufkleber BIOMÜLL. Der Müllmann schaut auf seine Liste."""
    wagen(c, 1.55, last=1.0)
    p = auf_ladung(c, look="cam", arm="sitzen", mund="normal", augen="wach", braue="neutral", schwank=0.6)
    p.blink_off = True
    for t in (c.t0 + 0.28, c.t0 + 0.74):
        p.eyes(t, "zu", 0.04)
        p.eyes(t + 0.10, "wach", 0.05)
    c.halte("Papa_s", "torso", "objekt", name="aufkleber", loc=(0.0, -0.285, 0.19), rot=(-8, -7, 0))
    m = figur(c, "M1", (0.42, -5.00), 200, look=(0.5, -4.5, 1.25), arm=("brett_l", "stehen"), mund="normal", augen="auf")
    c.halte("M1", "l", "objekt", name="klemmbrett", welt=dict(vorn=(-0.15, 1.0, 0.35), griff=(0.0, 0.02, -0.18)))
    m.look(c.W("p05", 9), (1.8, -6.6, 2.9), 0.2)
    schneefall(c, x=(-0.6, 3.2), y=(-5.0, -4.3), z=(0.4, 4.6), seed=16)
    c.pov.at(c.t0, (1.95, -2.65, 1.62), (1.25, -6.6, 2.12), 0.01, lens=25)
    c.pov.at(c.t0, (1.90, -2.90, 1.62), (1.28, -6.6, 2.16), c.t1 - c.t0)


@shot("05d_bart", "strasse", lambda T: T.W("p05", 12) - 0.06, fx=["punch"], hq=True)
def s05d(c):
    """Ganz nah: die Liste. Tanne, Tanne, Tanne, Tanne mit Schnurrbart. Dahinter Papa, der dazu nichts sagt."""
    wagen(c, 1.55, last=1.0)
    p = auf_ladung(c, x=0.80, look="cam", arm="sitzen", mund="normal", augen="schmal", braue="neutral", schwank=0.4)
    c.halte("Papa_s", "torso", "objekt", name="aufkleber", loc=(0.0, -0.285, 0.19), rot=(-8, -7, 0))
    p.brow(c.t0 + 0.30, "skeptisch", 0.12)
    c.schieb("klemmbrett", [(c.t0 - 1, (1.47, -5.22, 2.53)), (c.t1, (1.47, -5.20, 2.53))], "linear")
    c.dreh("klemmbrett", 2, [(c.t0 - 1, 176)])
    c.dreh("klemmbrett", 1, [(c.t0 - 1, 4)])
    schneefall(c, x=(0.0, 2.6), y=(-6.1, -5.5), z=(1.4, 4.6), seed=18)
    c.pov.at(c.t0, (1.20, -4.20, 2.60), (1.38, -6.6, 2.62), 0.01, lens=26)
    c.pov.at(c.t0, (1.21, -4.28, 2.60), (1.38, -6.6, 2.62), c.t1 - c.t0)


# ================================================================ „Wo ist denn Papa?“
@shot("06_wo", "wohnung", lambda T: T.S("m01") - 0.05, fx=["punch"], hq=True)
def s06(c):
    """Mama steht mit großen Augen im leeren Wohnzimmer: kein Baum, kein Papa, Fenster offen, es schneit herein."""
    fluegel(c)
    m = figur(c, "Mama", (0.32, 1.72), 172, look=(-1.7, 1.2, 0.6), arm="stehen", augen="wach", braue="skeptisch", schwank=0.8)
    m.look(c.W("m01", 2) - 0.05, (-0.78, 1.6, 1.66), 0.2)
    g = figur(c, "Gamer", (-0.78, 1.45), 186, look="cam", arm="posen", mund="grinsen", augen="halb", schwank=1.8)
    c.schieb("kugel_1", [(c.t0 - 1, (-0.25, 2.25, 0.055)), (c.t1, (-0.05, 2.30, 0.055))], "linear")
    schneefall(c, x=(-0.85, 0.85), y=(-0.6, 0.5), z=(0.5, 2.4), v=0.5, seed=20)
    c.pov.at(c.t0, (-0.06, 4.30, 1.56), (-0.30, 1.2, 1.40), 0.01, lens=24)
    c.pov.at(c.t0, (-0.08, 4.08, 1.55), (-0.30, 1.2, 1.42), c.t1 - c.t0)


@shot("07a_der", "wohnung", lambda T: T.S("p06") - 0.05, hq=True)
def s07a(c):
    """Ganz trocken, Daumen Richtung Fenster."""
    fluegel(c)
    g = figur(c, "Gamer", (-0.46, 1.45), 180, look="cam", arm=("stehen", "zeigen_hinten"), mund="normal", augen="halb", schwank=1.6)
    m = figur(c, "Mama", (0.36, 1.05), 205, look=(-0.46, 1.5, 1.66), arm="stehen", mund="normal", augen="riesig", braue="schreck")
    schneefall(c, x=(-0.85, 0.85), y=(-0.6, 0.4), z=(0.5, 2.4), v=0.5, seed=22)
    c.pov.at(c.t0, (-0.34, 3.10, 1.62), (-0.26, 1.3, 1.50), 0.01, lens=27)
    c.pov.at(c.t0, (-0.36, 2.92, 1.62), (-0.27, 1.3, 1.52), c.t1 - c.t0)


@shot("07b_muell", "strasse", lambda T: T.W("p06", 3) - 0.05, fx=["punch"], hq=True)
def s07b(c):
    """Der Wagen fährt davon. Oben auf den Bäumen sitzt Papa mit dem Stern auf dem Kopf und winkt wie ein Faschingsprinz."""
    d, t0 = c.t1 - c.t0, c.t0
    weg = lambda t: -2.9 * max(0.0, t - t0) - 0.5 * 0.9 * max(0.0, t - t0) ** 2
    keys = [(t0 - 0.1, 0.9)] + [(t0 + j / 30, 0.9 + weg(t0 + j / 30)) for j in range(int(d * 30) + 4)]
    wagen(c, keys, last=1.0)
    p = figur(c, "Papa_s", (0.9 + 1.15, -6.9), 78, z=1.62, look="cam", arm=("stehen", "winken"), mund="grinsen", augen="wach", schwank=1.2)
    p.follow = lambda t: V((weg(t), 0, 0.02 * math.sin(16 * t)))
    c.wackel("Papa_s_schulter_r", 1, t0 - 1, c.t1 + 1, 11, 2.3)
    stern_auf(c, "Papa_s")
    c.halte("Papa_s", "torso", "objekt", name="aufkleber", loc=(0.0, -0.285, 0.19), rot=(-8, -7, 0))
    nadeln(c, lambda t: V((2.6 + weg(t), -6.9, 1.7)), v=(1.2, 0, 0.8), streu=0.7, hoch=0.2, dauer=0.9, fall=3.0, seed=23)
    schneefall(c, x=(-6.0, 2.6), y=(-8.6, -5.0), z=(-0.1, 4.6), seed=24)
    c.pov.at(c.t0, (5.1, -7.7, 1.72), (-2.5, -6.7, 2.05), 0.01, lens=27)
    c.pov.at(c.t0, (4.7, -7.7, 1.80), (-2.5, -6.7, 2.05), d)
