"""Die Familie auf dem Hof: Kind mit roter Mütze, Mama mit Dutt und Schürze, Oma mit Kopftuch, Papa mit Schiebermütze."""
import math

import numpy as np

import bau as B
import kopf as P
import mensch as M
from bau import ell, kap, kas, knete, mat, nur, weg, zus
from mensch import keil, knoepfe, kragen, pantoffel, stoff, streif


def stiefel(farbe="#2a2422", hoch=.20):
    def f(s, x, u): m = mat(farbe, .5, .3, 24, glanz=.25); knete(f"{s.n}_schuh{x}", weg(.004, zus(.02, ell((0, -.060, .042), (.054, .108, .048)), kap((0, .030, .05), (0, .026, hoch), .058, .066)), kas((0, 0, -.06), (.2, .3, .06), .001)), m, .007, u).pass_index = s.nr + 17; B.kasten(f"{s.n}_sohle{x}", (.096, .250, .020), mat("#17120f", .8, .1), (0, -.025, .008), .008, u).pass_index = s.nr + 18
    return f


def schal(s, m, r=.034, zipfel=1, weit=1., hoch=0.):
    g = s.rumpf; w = np.linspace(-.4, 2 * math.pi - .4, 17); R = [(math.cos(a) * .098 * weit, .018 + math.sin(a) * .098 * weit, .478 + hoch + .016 * math.sin(a * 2)) for a in w]; o = knete(s.n + "_schal", zus(.02, *[kap(a, b, r) for a, b in zip(R, R[1:])]), m, .007, g); o.pass_index = s.nr + 21
    if zipfel: o = knete(s.n + "_schalz", zus(.02, kap((.045, -.095, .465), (.060, -.165, .33), .030, .034), kap((.060, -.165, .33), (.058, -.168, .20), .034, .036)), m, .007, g); o.pass_index = s.nr + 22


def rock(s, m, z0=-.02, z1=-.72, weit=.20, nr=15, name="rock", falten=1.):
    """langer Faltenrock als Ring aus Falten; hängt am Rumpf"""
    n = 96; V = []; Z = np.linspace(0, 1, 12)
    for u in Z:
        for i in range(n): a = i * 2 * math.pi / n; r = (.150 if falten == 1 else .186) + (weit - (.150 if falten == 1 else .186)) * u ** .7 + falten * (.004 + .016 * u) * math.sin(a * 13 + .6 * math.sin(a * 3)); V.append((r * math.cos(a), .004 + r * (.82 if falten == 1 else .86) * math.sin(a), z0 + (z1 - z0) * u))
    Q = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(11) for i in range(n)]; o = B.objekt(f"{s.n}_{name}", V, Q, m, s.rumpf); o.pass_index = s.nr + nr; return o


def schuerze(s, m, band, breit=.135, unten=-.52, latz=True):
    g = s.rumpf
    if latz: knete(s.n + "_latz", nur(s.shell(.022), kas((0, -.25, .185), (.092, .25, .185), .01)), m, .006, g).pass_index = s.nr + 18
    X = np.linspace(-breit - .05, breit + .05, 17); Z = np.linspace(unten, .02, 11); y = lambda x, z: -(.150 + .062 * (.02 - z) / .55 + .010 * math.sin(x * 70 + z * 3) * (.3 - z)) * math.sqrt(max(.05, 1 - (x / .27) ** 2)) - .010
    o = B.objekt(s.n + "_schuerze", [(x, y(x, z), z) for z in Z for x in X], [(j * 17 + i, j * 17 + i + 1, (j + 1) * 17 + i + 1, (j + 1) * 17 + i) for j in range(10) for i in range(16)], m, g); o.pass_index = s.nr + 18; d = o.modifiers.new("d", "SOLIDIFY"); d.thickness = .006
    knete(s.n + "_schuerzeg", nur(s.shell(.028), kas((0, 0, -.002), (.5, .5, .016), .005)), band, .005, g).pass_index = s.nr + 14
    if latz: [setattr(B.rohr(f"{s.n}_traeger{x}", B.bogen((x * .080, -.126, .360), (x * .095, -.075, .50), (x * .070, .055, .52), 9), .008, band, g, 8), "pass_index", s.nr + 14) for x in (-1, 1)]


def kind_kleid(s):
    """dicker Wintermantel mit Knebeln, heller Schal, Fäustlinge, Stiefel"""
    g = s.rumpf; m = stoff("#5a6670", .5, 13.); knete(s.n + "_mantel", s.shell(.030), m, .008, g).pass_index = s.nr + 16; rock(s, m, .085, -.235, .222, name="saum", falten=.35); knete(s.n + "_leiste", nur(s.shell(.036), kas((0, -.3, .27), (.018, .3, .21), .004)), stoff("#47525c", .1), .005, g).pass_index = s.nr + 19
    for i, z in enumerate((.33, .20, .07)): B.zyl(f"{s.n}_knebel{i}", .012, .075, mat("#e6dcc4", .4, .1), (-.037, -.166 - .008 * i, z), g, (0, 90, 0), .006, 14).pass_index = s.nr + 23
    schal(s, mat("#d8d4c8", .95, 0, strick=22.), .040, 0, 1.10, .026); s.aermel, s.bund, s.hose, s.schuh, s.armdick = m, stoff("#d8d4c8", .3, 40.), stoff("#3a3632"), stiefel("#2c2624", .17), .058


def mama_kleid(s):
    """langes Kleid, Strickjacke mit hochgeschobenen Ärmeln, helle Schürze"""
    g = s.rumpf; s.rock = 1; k = stoff("#4a4e5a", .4, 13.); knete(s.n + "_kleid", s.shell(.004), k, .008, g).pass_index = s.nr + 16; rock(s, k); J = stoff("#7a7872", .4, 14., 0.); knete(s.n + "_jacke", weg(.004, nur(s.shell(.016), kas((0, 0, .24), (.5, .5, .26), .01)), keil(.045, .095, .04, .47), s.shell(.003)), J, .006, g).pass_index = s.nr + 19; kragen(s, .0205, stoff("#e8e2d4", .1), s.nr + 24, .415)
    schuerze(s, stoff("#ddd6c6", .35, 11.), stoff("#ddd6c6", .1)); s.aermel, s.bund, s.hose, s.schuh, s.armdick = J, stoff("#8e8c86", .2), stoff("#2a2826"), stiefel("#241e1c", .12), .047


def oma_kleid(s):
    """schwarzes Kleid, Schultertuch mit Fransen, dunkle Schürze"""
    g = s.rumpf; s.rock = 1; k = stoff("#2c2a32", .5, 12.); knete(s.n + "_kleid", s.shell(.006), k, .008, g).pass_index = s.nr + 16; rock(s, k); T = streif("#8a8478", "#4a4650", 9, "karo", .5)
    f = nur(zus(.03, s.shell(.026), *[ell((x * .165, .012, .400), (.070, .080, .075)) for x in (-1, 1)]), kas((0, 0, .36), (.5, .5, .20), .01)); f = weg(.01, f, keil(.004, .070, .23, .47), s.shell(.012)); knete(s.n + "_schultertuch", f, T, .007, g).pass_index = s.nr + 19; schuerze(s, stoff("#55525c", .35, 11.), stoff("#55525c", .1), latz=False); s.aermel, s.bund, s.hose, s.schuh, s.armdick = k, stoff("#55525c", .2), stoff("#1c1a20"), pantoffel("#4a4248"), .048


def papa_kleid(s):
    """Hemd ohne Kragen, Weste, Hosenträger, Halstuch"""
    g = s.rumpf; h = streif("#d8d2c4", "#8c8a86", 40, "winkel", .3); knete(s.n + "_hemd", s.shell(.003), h, .007, g).pass_index = s.nr + 16; W = stoff("#3c3a3a", .4, 14.); knete(s.n + "_weste", weg(.004, nur(s.shell(.017), kas((0, 0, .23), (.150, .5, .235), .03)), keil(.012, .100, .17, .47), s.shell(.004)), W, .006, g).pass_index = s.nr + 19; knoepfe(s, (.14, .08, .02), "#a89a7a", 0., .021, .010); knete(s.n + "_bund", nur(s.shell(.008), kas((0, 0, -.070), (.5, .5, .066), .01)), stoff("#46423c"), .007, g).pass_index = s.nr + 15
    schal(s, stoff("#6a6660", .4, 20.), .028, 0); s.aermel, s.bund, s.hose, s.schuh, s.armdick = streif("#d8d2c4", "#8c8a86", 40, "x", .3), stoff("#d8d2c4", .1), stoff("#46423c"), stiefel("#2a211c", .26), .056


def familie(*wer):
    F = {}; p = ("ruhe", "greif", "leg")
    if "kind" in wer: F["kind"] = M.Mensch("kind", P.KIND, kind_kleid, 40, hoch=.66, bauch=.10, breit=.84, posen=("ruhe", "greif", "offen"), haut="#8a8880", kopfgr=1.48, handgr=1.10)
    if "mama" in wer: F["mama"] = M.Mensch("mama", P.MAMA, mama_kleid, 80, hoch=.97, bauch=.0, breit=.86, posen=p + ("zart",))
    if "oma" in wer: F["oma"] = M.Mensch("oma", P.OMA, oma_kleid, 120, hoch=.90, bauch=.25, breit=.95, posen=p + ("offen", "zeig", "kralle"))
    if "papa" in wer: F["papa"] = M.Mensch("papa", P.PAPA, papa_kleid, 160, hoch=1.04, bauch=.18, breit=1.08, posen=p + ("faust",))
    return F
