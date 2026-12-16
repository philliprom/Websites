"""Einstellungen für SO HIGH · Staffel 2, Folge 3 „Das Casting“ (schnelle Schnitte, etwa ein Bild je Satz).

Rezept („Die Hose“, „Der Tierarzt“, „Der Follower“): Der Witz geht auf dich, alle anderen haben es längst verstanden.
- Erstes Bild = stärkstes Bild: du ganz nah zwischen zwei Zombies im Warteraum, genauso grau und rotäugig wie sie.
- Faire Hinweise: Plakat „DIE UNTOTEN“ im Warteraum, Kleingedrucktes auf dem Zettel „Rolle: Zombie Nr. 1“, die
  Maskenbildnerin braucht bei dir nichts, dein ganz normaler Gang bringt den Regisseur zum Weinen.
- Pointe: „Junge… du bist unser bester Zombie.“ (Sonnenbrille hoch), du verstehst es nicht („gar nicht geschminkt“),
  Drehbeginn um fünf ist kein Problem: Du bist eh noch wach. Zum Schluss schaut der Regisseur in die Kamera:
  „Und ihr? Folgt ihm.“ Hinter ihm folgen dir vier Zombies im Gänsemarsch (FOLGEN-Pfeil im Schnitt).
Kopfmitten (gemessen, Augenhöhe): stehend du 1,65, Zombies 1,64 (Zombie 3: 1,73), Maske 1,64, Regisseur 1,75;
sitzend du 1,29, Zombies 1,28 (Zombie 3: 1,35), Regisseur 1,36. Die Augen liegen 0,12 m vor der Wurzel.
Wer spricht (Maske, Regisseur), bewegt die Lippen: `lippen()` hängt jeder Einstellung die Hüllkurven an.
"""
import json
import math
import os

from mathutils import Vector

import set_casting as C

SHOTS = []
V = Vector
HERE = os.path.dirname(os.path.abspath(__file__))
_TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
SPRECHER = {"maske": ("Maske",), "regie": ("Regie", "Regie_s")}


def lippen(c):
    """Wer im Bild spricht, bewegt die Lippen (Lautstärke-Hüllkurve seiner Zeile)."""
    for l in _TL["lines"]:
        if l["who"] not in SPRECHER or l["start"] >= c.t1 + 0.1 or l["start"] + l["dur"] <= c.t0 - 0.1:
            continue
        for nm in SPRECHER[l["who"]]:
            if nm in c.a and c.a[nm].base_pos is not None:
                c.a[nm].say(c.S(l["id"]), c.env(l["id"]))


def shot(sid, set_, start, **kw):
    def deco(fn):
        def mit_lippen(c):
            fn(c)
            lippen(c)
        SHOTS.append(dict(id=sid, set=set_, start=start, fn=mit_lippen, **kw))
        return fn
    return deco


def heading(frm, to):
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    return math.degrees(math.atan2(dx, -dy))


def vorn(rot):
    r = math.radians(rot)
    return V((math.sin(r), -math.cos(r), 0.0))


KZ = {"Gamer": 1.65, "Gamer_s": 1.29, "Maske": 1.64, "Regie": 1.75, "Regie_s": 1.36,
      "Zombie1": 1.64, "Zombie2": 1.64, "Zombie3": 1.73, "Zombie4": 1.64,
      "Zombie1_s": 1.28, "Zombie2_s": 1.28, "Zombie3_s": 1.35, "Zombie4_s": 1.28}


def kopf(nm, pos, rot=None, z=0.0):
    """Augenmitte (mit rot: 0,12 m nach vorn, wo die Augen wirklich sitzen)."""
    p = V((pos[0], pos[1], KZ[nm] + z))
    if rot is not None:
        p = p + vorn(rot) * 0.12
    return p


def figur(c, nm, pos, rot, look="cam", mund=None, augen=None, braue=None, z=0.0):
    f = c.a[nm]
    f.place((pos[0], pos[1], z), rot)
    f.look(c.t0, look, 0.01)
    if mund:
        f.mund(c.t0, mund, 0.01)
    if augen:
        f.eyes(c.t0, augen, 0.01)
    if braue:
        f.brow(c.t0, braue, 0.01)
    return f


def refrain_schlag(c, g, t_h):
    g.eyes(t_h - 0.05, "riesig", 0.08)
    g.mund(t_h - 0.05, "grinsen", 0.1)
    c.pov.stoss(t_h, 0.012, 0.5)


def weg_aus_hand(c, nm, art):
    c.haende = [h for h in c.haende if not (h[0] == nm and h[2] == art)]


def humpeln(f, t0, t1, amp=6.0, periode=0.95):
    """Hinken: die ganze Figur kippt im Schritt stark zur einen, kaum zur anderen Seite."""
    t, k = t0, 0
    while t < t1:
        f.kipp(t, (0.0, amp if k % 2 == 0 else -0.35 * amp), periode * 0.42)
        t += periode / 2
        k += 1
    f.schwank = max(f.schwank, 2.0)


def pinseln(f, t0, t1, seite="r", takt=0.3):
    """Pinselstriche: der Arm wechselt zwischen zwei nahen Haltungen."""
    t, k = t0, 0
    while t < t1:
        f.arm(t, seite, "zeigen" if k % 2 == 0 else "hinhalten", takt * 0.85)
        t += takt
        k += 1


def papier(c, nm, tex, pos, cam, groesse=(0.21, 0.3), kipp=-8.0):
    """Zettel frei im Raum, Bild genau zur Kamera (die Hand dahinter hält ihn)."""
    pos = V(pos)
    c.halte(nm, "welt", "zettel", tex=tex, groesse=groesse, loc=tuple(pos), rot=(kipp, 0.0, heading(pos, cam)))


# ================================================================== Warteraum und Maske
GP = C.GAMER_PLATZ
SY = C.STUHL_Y
REIHE = {"Zombie4_s": C.STUHL_X[0], "Zombie1_s": C.STUHL_X[1], "Zombie2_s": C.STUHL_X[3], "Zombie3_s": C.STUHL_X[4]}
BLICK = {"Zombie4_s": (0.35, -0.25), "Zombie1_s": (-0.25, 0.05), "Zombie2_s": (0.3, -0.35), "Zombie3_s": (-0.35, 0.0)}
SCH0, SCH1 = C.SCHMINK
M0 = (2.72, -2.12)                 # Maske neben dem ersten Schminkstuhl
M1 = (2.7, -0.74)                  # … neben deinem
M_HINTER = (2.08, -0.56)           # … schräg hinter dir (im Spiegel zu sehen)
SP_CAM = V((3.42, -0.2, 1.33))     # Kamera im Spiegel vor dir (Blick −X)


def reihe(c, ohne=()):
    zs = {}
    for nm, x in REIHE.items():
        if nm in ohne:
            continue
        bx, bz = BLICK[nm]
        z = figur(c, nm, (x, SY), 0.0, look=V((x + bx, SY - 2.0, KZ[nm] + bz)), augen="leer")
        z.arm(c.t0, "beide", "sitzen", 0.01)
        z.idle = 0.3
        z.schwank = 0.8
        zs[nm] = z
    return zs


def warteraum(c, look_g="cam", ohne=()):
    g = figur(c, "Gamer_s", GP, 0.0, look=look_g, augen="halb")
    g.schwank = 1.2
    g.arm(c.t0, "beide", "sitzen", 0.01)
    return g, reihe(c, ohne)


@shot("01a_refrain", "casting", lambda T: 0.0, hq=True)
def s01a(c):
    """Erstes Bild: du zwischen zwei Zombies im Warteraum, alle drei starren in die Kamera, ihr seht gleich aus. Auf
    „high“ reißt du die Augen auf, die Kamera fährt an dich heran, die Zombies drehen sich zu dir."""
    g, zs = warteraum(c)
    g.eyes(c.t0, "leer", 0.01)
    for z in zs.values():
        z.look(c.t0, "cam", 0.01)
    t_h = c.W("p01", 4)
    refrain_schlag(c, g, t_h)
    gk = kopf("Gamer_s", GP, 0.0)
    for z in zs.values():
        z.look(t_h - 0.1, gk, 0.35)
    c.pov.at(c.t0, gk + V((0.1, -1.5, 0.06)), gk + V((0, 0, -0.16)), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, gk + V((0.04, -0.62, 0.02)), gk + V((0, 0, -0.07)), max(0.5, t_h - c.t0), lens=26)


@shot("01b_tag", "casting", lambda T: T.W("p01", 5))
def s01b(c):
    """„Tag siebzehn ohne Schlaf.“ – von unten: du unter der Wanduhr, die Augen fallen dir zu, du kippst nach vorn und
    schreckst hoch (Schild „408 STUNDEN“)."""
    g, zs = warteraum(c, look_g=V((GP[0] + 0.3, GP[1] - 2.0, 1.0)))
    t = c.t0
    g.eyes(t + 0.3, "zu", 0.35)
    g.bend(t + 0.25, (16, 0), 0.55)
    g.eyes(t + 1.02, "auf", 0.06)
    g.bend(t + 1.02, (-3, 0), 0.12)
    g.look(t + 1.02, "cam", 0.15)
    c.pov.at(c.t0, (-0.55, 0.7, 0.98), (-1.0, 2.35, 1.1), 0.01, lens=19)
    c.pov.at(c.t0 + 0.05, (-0.57, 0.8, 0.99), None, max(0.8, c.t1 - c.t0), lens=20)


@shot("01c_zettel", "casting", lambda T: T.W("p01", 9))
def s01c(c):
    """„Heute hast du ein Casting. Für die Hauptrolle. Keine Erfahrung nötig.“ – du hältst stolz den Zettel hoch:
    CASTING! HAUPTROLLE GESUCHT! Ganz unten klein: „Film: DIE UNTOTEN · Rolle: Zombie Nr. 1“."""
    g, zs = warteraum(c)
    g.eyes(c.t0, "wach", 0.01)
    g.mund(c.t0 + 0.2, "grinsen", 0.25)
    g.arm(c.t0, "l", "winken", 0.01)
    cam = V((-0.78, 0.93, 1.33))
    zp = V((-0.57, 2.04, 1.3))
    papier(c, "Gamer_s", "zettel_casting.png", zp, cam)   # Hand (winken) bei x −0,50 dahinter
    t_k = c.W("p01", 17) - 0.35      # „Keine Erfahrung nötig“: ran an den Zettel (Kleingedrucktes lesbar)
    c.pov.at(c.t0, cam, V((-0.78, 2.0, 1.24)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, cam + V((0.0, 0.1, -0.01)), V((-0.76, 2.0, 1.23)), max(0.5, t_k - c.t0 - 0.05), lens=23)
    vz = (cam - zp).normalized()
    c.pov.at(t_k, zp + vz * 0.68 + V((0, 0, 0.02)), zp + V((0, 0, -0.17)), 0.55, lens=26)


@shot("02a_warteraum", "casting", lambda T: T.S("p02"))
def s02a(c):
    """„Im Warteraum sitzen nur Leute wie du.“ – die ganze Stuhlreihe: vier Zombie-Komparsen und du in der Mitte. Alle
    drehen gleichzeitig langsam den Kopf zur Kamera. Rechts das Plakat „DIE UNTOTEN“ und die Tür zum Casting."""
    g, zs = warteraum(c, look_g=V((GP[0] - 0.4, GP[1] - 2.0, 1.1)))
    for f in [g] + list(zs.values()):
        f.look(c.t0 + 0.5, "cam", 0.9)
    c.pov.at(c.t0, (-0.35, -1.1, 1.55), (-0.45, 2.2, 0.55), 0.01, lens=16)
    c.pov.at(c.t0 + 0.05, (-0.35, -0.85, 1.55), None, max(0.8, c.t1 - c.t0), lens=16.5)


@shot("02b_haut", "casting", lambda T: T.W("p02", 7))
def s02b(c):
    """„Graue Haut. Rote Augen.“ – ganz nah: der Zombie neben dir (graue Haut), dann reißt die Kamera zu dir
    herüber: rote Augen. Ihr starrt beide gleich leer in die Kamera."""
    g, zs = warteraum(c)
    zs["Zombie2_s"].look(c.t0, "cam", 0.01)
    zk = kopf("Zombie2_s", (REIHE["Zombie2_s"], SY), 0.0)
    gk = kopf("Gamer_s", GP, 0.0)
    t_s = c.W("p02", 9) - 0.15
    c.pov.at(c.t0, zk + V((0.03, -0.5, 0.02)), zk + V((0, 0, -0.02)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, zk + V((0.02, -0.46, 0.02)), None, max(0.3, t_s - c.t0 - 0.05), lens=31)
    c.pov.at(t_s, gk + V((0.02, -0.5, 0.02)), gk + V((0, 0, -0.02)), 0.28, lens=30)
    c.pov.at(t_s + 0.3, gk + V((0.01, -0.44, 0.02)), None, max(0.3, c.t1 - t_s - 0.3), lens=32)


@shot("02c_humpeln", "casting", lambda T: T.W("p02", 11))
def s02c(c):
    """„Alle humpeln.“ – vorn humpelt ein Zombie mit ausgestreckten Armen durchs Bild, direkt hinter ihm du, genauso
    schief."""
    reihe(c, ohne=("Zombie3_s",))
    y = 0.75
    z = figur(c, "Zombie3", (1.5, y), -90.0, look=None, augen="leer")
    z.arm(c.t0, "beide", "zombie", 0.01)
    z.gang = 0.6
    z.move(c.t0 - 1.0, c.t0 + 1.7, (-0.1, y, 0.0), walk=True, rot=-90.0)
    humpeln(z, c.t0 - 0.5, c.t1 + 0.3, 7.0)
    g = figur(c, "Gamer", (2.55, y + 0.2), -90.0, look="cam", augen="halb")
    g.arm(c.t0, "beide", "schlurfen", 0.01)
    g.gang = 0.6
    g.move(c.t0 - 1.0, c.t0 + 1.7, (0.95, y + 0.2, 0.0), walk=True, rot=-90.0)
    humpeln(g, c.t0 - 0.25, c.t1 + 0.3, 7.0)
    c.pov.at(c.t0, (0.95, -1.65, 1.4), (0.95, 1.0, 1.22), 0.01, lens=21)
    c.pov.at(c.t0 + 0.05, (0.8, -1.65, 1.4), (0.7, 1.0, 1.22), max(0.6, c.t1 - c.t0), lens=21)


@shot("02d_leute", "casting", lambda T: T.W("p02", 13))
def s02d(c):
    """„Endlich deine Leute.“ – du sitzt wieder zwischen ihnen, grinst und legst dem Zombie neben dir den Arm um die
    Schulter; die beiden neben dir drehen langsam die Köpfe zu dir."""
    g, zs = warteraum(c)
    g.eyes(c.t0, "wach", 0.01)
    g.mund(c.t0 + 0.1, "grinsen", 0.2)
    g.arm(c.t0 + 0.05, "l", "tippen", 0.35)
    gk = kopf("Gamer_s", GP, 0.0)
    for nm in ("Zombie1_s", "Zombie2_s"):
        zs[nm].look(c.t0 + 0.3, gk, 0.6)
    zs["Zombie2_s"].brow(c.t0 + 0.4, "skeptisch", 0.3)
    c.pov.at(c.t0, (-0.72, 0.5, 1.38), (-0.72, 2.1, 1.18), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (-0.72, 0.62, 1.37), None, max(0.8, c.t1 - c.t0), lens=21)


@shot("03a_maske", "casting", lambda T: T.S("p03"))
def s03a(c):
    """„Die Maskenbildnerin braucht für jeden zwei Stunden.“ – am Schminkspiegel malt sie einem Zombie mühsam grüne
    Farbe ins Gesicht (Schild „2 STUNDEN“)."""
    zk = kopf("Zombie4_s", SCH0, 90.0)
    z = figur(c, "Zombie4_s", SCH0, 90.0, look=V((3.5, SCH0[1], 1.3)), augen="leer")
    z.arm(c.t0, "beide", "sitzen", 0.01)
    m = figur(c, "Maske", M0, heading(M0, zk), look=zk, augen="wach", braue="sorge")
    m.bend(c.t0, (8, 0), 0.01)
    c.halte("Maske", "r", "pinsel", farbe="#8fa384")
    pinseln(m, c.t0, c.t1 + 0.3)
    c.pov.at(c.t0, (3.36, -0.86, 1.78), (2.62, -1.82, 1.38), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (3.34, -0.9, 1.76), None, max(0.8, c.t1 - c.t0), lens=23)


@shot("03b_dran", "casting", lambda T: T.W("p03", 7))
def s03b(c):
    """„Dann bist du dran.“ – du sitzt im Schminkstuhl und grinst in die Kamera, sie kommt mit dem Pinsel."""
    z = figur(c, "Zombie4_s", SCH0, 90.0, look=V((3.5, SCH0[1], 1.3)), augen="leer")
    z.arm(c.t0, "beide", "sitzen", 0.01)
    g = figur(c, "Gamer_s", SCH1, 90.0, look="cam", augen="halb", mund="grinsen")
    g.arm(c.t0, "beide", "sitzen", 0.01)
    gk = kopf("Gamer_s", SCH1, 90.0)
    m = figur(c, "Maske", M1, heading(M1, gk), look=gk, augen="wach")
    c.halte("Maske", "r", "pinsel", farbe="#8fa384")
    m.arm(c.t0, "r", "hinhalten", 0.01)
    c.pov.at(c.t0, (1.25, 0.95, 1.5), (2.62, -0.42, 1.28), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (1.3, 0.9, 1.5), None, max(0.6, c.t1 - c.t0), lens=23)


def spiegel(c):
    g = figur(c, "Gamer_s", SCH1, 90.0, look="cam", augen="halb")
    g.arm(c.t0, "beide", "sitzen", 0.01)
    m = figur(c, "Maske", M_HINTER, 90.0, look="cam", augen="wach")
    return g, m


@shot("04a_nix", "casting", lambda T: T.S("m01"), fx=["spiegel"])
def s04a(c):
    """„Bei dir brauche ich nix.“ – Blick aus dem Spiegel: Sie schaut dich im Spiegel an und lässt den Pinsel
    sinken."""
    g, m = spiegel(c)
    c.halte("Maske", "r", "pinsel", farbe="#8fa384")
    m.arm(c.t0, "r", "hinhalten", 0.01)
    m.arm(c.t0 + 0.35, "r", "stehen", 0.4)
    m.eyes(c.t0 + 0.2, "schmal", 0.2)
    gk = kopf("Gamer_s", SCH1, 90.0)
    c.pov.at(c.t0, SP_CAM, gk + V((-0.3, -0.12, 0.1)), 0.01, lens=19)
    c.pov.at(c.t0 + 0.05, SP_CAM + V((-0.02, 0, 0)), None, max(0.8, c.t1 - c.t0), lens=20)


@shot("04b_schoen", "casting", lambda T: T.S("p04"), fx=["spiegel"])
def s04b(c):
    """„Natürliche Schönheit. Sagt Mama auch immer.“ – du fährst dir durchs Haar und zwinkerst dir im Spiegel zu, sie
    verschränkt die Arme und verdreht die Augen."""
    g, m = spiegel(c)
    g.eyes(c.t0, "wach", 0.01)
    g.mund(c.t0 + 0.1, "grinsen", 0.2)
    g.arm(c.t0 + 0.1, "r", "kreuz_stirn", 0.35)
    g.arm(c.t0 + 1.1, "r", "sitzen", 0.4)
    tz = c.W("p04", 3)
    g.zwinker.append((tz, tz + 0.3, 1))
    m.arm(c.t0, "beide", "verschraenkt", 0.3)
    m.eyes(c.t0 + 0.3, "schmal", 0.3)
    m.brow(c.t0 + 0.3, "skeptisch", 0.3)
    m.look(c.t0 + 0.7, V((2.6, -0.3, 2.4)), 0.35)
    m.look(c.t0 + 1.6, "cam", 0.4)
    gk = kopf("Gamer_s", SCH1, 90.0)
    c.pov.at(c.t0, SP_CAM, gk + V((-0.25, -0.1, 0.08)), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, SP_CAM + V((-0.05, 0, -0.01)), None, max(0.8, c.t1 - c.t0), lens=21)


@shot("04c_refrain", "casting", lambda T: T.W("p04", 6), fx=["spiegel"])
def s04c(c):
    """„Du bist so fucking high.“ – im Spiegel: du grinst dich selbst an, hinter dir schüttelt sie den Kopf. Auf
    „high“ fährt die Kamera an dich heran."""
    g, m = spiegel(c)
    g.eyes(c.t0, "wach", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    m.arm(c.t0, "beide", "verschraenkt", 0.01)
    m.brow(c.t0, "skeptisch", 0.01)
    m.eyes(c.t0, "schmal", 0.01)
    gk = kopf("Gamer_s", SCH1, 90.0)
    for k in range(4):   # Kopfschütteln
        m.look(c.t0 + 0.1 + 0.28 * k, gk + V((0, 0.35 if k % 2 == 0 else -0.35, 0.2)), 0.22)
    t_h = c.W("p04", 10)
    refrain_schlag(c, g, t_h)
    c.pov.at(c.t0, SP_CAM + V((-0.05, 0, -0.02)), gk + V((0, 0, 0.0)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, SP_CAM + V((-0.33, 0.0, -0.03)), None, max(0.5, t_h - c.t0), lens=28)


# ================================================================== Casting-Raum
XM = C.X_MARKE
RS = C.REGIESTUHL
FK = C.FILMKAMERA
TN = C.TUER_N
R_KAM = (21.42, 0.98)              # Regisseur steht hinter der Filmkamera (versteckt sich)
R_VORN = (19.05, 0.12)             # … steht nah vor dir (ab 10a)
DU_AUGE = V((17.95, -0.04, 1.63))  # deine Sicht (knapp vor deinen Augen)


def du_x(c, look=None, augen="halb"):
    g = figur(c, "Gamer", XM, 90.0, look=look if look is not None else kopf("Regie_s", RS, -90.0), augen=augen)
    g.schwank = 1.6
    g.arm(c.t0, "beide", "schlurfen", 0.01)
    return g


def regie_sitzt(c, look=None):
    r = figur(c, "Regie_s", RS, -90.0, look=look if look is not None else kopf("Gamer", XM, 90.0), augen="wach")
    r.arm(c.t0, "beide", "tisch", 0.01)
    r.idle = 0.45
    return r


def regie_steht(c, pos, look=None, rot=None):
    r = figur(c, "Regie", pos, heading(pos, XM) if rot is None else rot,
              look=look if look is not None else kopf("Gamer", XM, 90.0), augen="wach")
    r.idle = 0.45
    return r


def traenen(c, nm, t, dur=0.5):
    """Tränen laufen (wachsen aus dem Kopf heraus)."""
    c.halte(nm, "kopf", "traenen", x=0.072)
    c.skal(f"handtraenen_{nm}", [(c.t0, 0.001 if t > c.t0 else 1.0), (t, 0.001 if t > c.t0 else 1.0),
                                 (t + dur, 1.0)])


@shot("05a_regisseur", "casting", lambda T: T.S("p05"))
def s05a(c):
    """„Der Regisseur trägt Sonnenbrille. Drinnen.“ – aus deiner Sicht: Er thront hinter dem Regietisch, Arme
    verschränkt, Sonnenbrille, Kinn hoch."""
    du_x(c)
    rk = kopf("Regie_s", RS, -90.0)
    r = regie_sitzt(c, look=V((XM[0], XM[1], 2.3)))
    r.arm(c.t0, "beide", "verschraenkt", 0.01)
    c.pov.at(c.t0, DU_AUGE, rk + V((0, 0, -0.2)), 0.01, lens=46)
    c.pov.at(c.t0 + 0.05, DU_AUGE + V((0.3, 0, -0.02)), None, max(0.8, c.t1 - c.t0), lens=52)


@shot("05b_wichtig", "casting", lambda T: T.W("p05", 4))
def s05b(c):
    """„Drinnen. Im Dezember. Wichtiger Mann.“ – von unten: Er rückt mit einem Finger die Sonnenbrille zurecht."""
    du_x(c)
    rk = kopf("Regie_s", RS, -90.0)
    r = regie_sitzt(c, look=V((XM[0], XM[1], 2.2)))
    r.arm(c.t0, "l", "verschraenkt", 0.01)
    t_n = c.W("p05", 7) - 0.3
    r.arm(t_n, "r", "kreuz_stirn", 0.3)
    r.arm(t_n + 0.75, "r", "verschraenkt", 0.35)
    r.look(t_n, V((XM[0], XM[1], 2.6)), 0.4)
    c.pov.at(c.t0, rk + V((-0.95, 0.32, -0.3)), rk + V((0, 0, -0.05)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, rk + V((-0.85, 0.28, -0.28)), None, max(0.8, c.t1 - c.t0), lens=29)


@shot("06a_gang", "casting", lambda T: T.S("r01"))
def s06a(c):
    """„Zeig mir mal deinen Gang.“ – über seine Schulter (Regiestuhl „REGIE“): Er zeigt auf dich, du stehst auf dem
    gelben X zwischen den Lampen."""
    du_x(c)
    r = regie_sitzt(c)
    r.arm(c.t0 + 0.1, "r", "zeigen", 0.3)
    c.pov.at(c.t0, (22.75, 0.34, 1.62), (17.6, 0.0, 1.18), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (22.7, 0.32, 1.61), None, max(0.8, c.t1 - c.t0), lens=29)


@shot("06b_gehen", "casting", lambda T: T.S("p06"))
def s06b(c):
    """„Du gehst ganz normal.“ – aus seiner Sicht: Du schlurfst vor dem grauen Hintergrund quer durchs Bild,
    vornübergebeugt, die Arme hängen, du hinkst. Ganz normal."""
    y0, y1 = -1.25, 1.35
    g = figur(c, "Gamer", (17.5, y0), 180.0, look=None, augen="halb")
    g.arm(c.t0, "beide", "schlurfen", 0.01)
    g.bend(c.t0, (14, 0), 0.01)
    g.gang = 0.55
    g.move(c.t0 - 0.3, c.t0 + 2.6, (17.65, y1, 0.0), walk=True, rot=180.0)
    humpeln(g, c.t0 - 0.3, c.t1 + 0.4, 6.0)
    g.look(c.t0, V((17.6, 3.0, 1.0)), 0.01)
    c.pov.at(c.t0, (21.7, 0.0, 1.4), (17.6, -0.55, 1.15), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (21.6, 0.0, 1.4), (17.6, 0.25, 1.15), max(0.8, c.t1 - c.t0), lens=31)


@shot("06c_weinen", "casting", lambda T: T.W("p06", 4))
def s06c(c):
    """„Er fängt an zu weinen.“ – ganz nah: Unter der Sonnenbrille laufen ihm Tränen herunter, die Hand auf dem
    Herzen."""
    du_x(c)
    r = regie_sitzt(c)
    r.brow(c.t0, "sorge", 0.2)
    r.arm(c.t0 + 0.05, "r", "kreuz_brust", 0.35)
    r.mund(c.t0 + 0.2, "schock", 0.3)
    traenen(c, "Regie_s", c.t0 + 0.1, 0.6)
    rk = kopf("Regie_s", RS, -90.0)
    c.pov.at(c.t0, rk + V((-1.0, -0.12, -0.03)), rk + V((0, 0, -0.06)), 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, rk + V((-0.85, -0.1, -0.02)), None, max(0.8, c.t1 - c.t0), lens=36)


@shot("07a_lernen", "casting", lambda T: T.S("r02"))
def s07a(c):
    """„Das kann man nicht lernen.“ – aus deiner Sicht: Er zeigt auf dich, immer noch unter Tränen."""
    du_x(c)
    r = regie_sitzt(c)
    r.brow(c.t0, "sorge", 0.01)
    r.arm(c.t0, "l", "kreuz_brust", 0.01)
    r.arm(c.t0 + 0.1, "r", "zeigen", 0.3)
    traenen(c, "Regie_s", c.t0)
    rk = kopf("Regie_s", RS, -90.0)
    c.pov.at(c.t0, DU_AUGE + V((0.2, 0, 0)), rk + V((0, 0, -0.16)), 0.01, lens=48)
    c.pov.at(c.t0 + 0.05, DU_AUGE + V((0.32, 0, 0)), None, max(0.8, c.t1 - c.t0), lens=52)


@shot("07b_hunger", "casting", lambda T: T.S("r03"))
def s07b(c):
    """„Und jetzt: Du hast Hunger.“ – er hält sein belegtes Brötchen hoch: Spiel Hunger!"""
    du_x(c)
    r = regie_sitzt(c)
    r.arm(c.t0 + 0.05, "r", "hinhalten", 0.35)
    c.halte("Regie_s", "r", "broetchen", rot=(90, 0, 0))
    rk = kopf("Regie_s", RS, -90.0)
    c.pov.at(c.t0, DU_AUGE + V((0.3, 0, 0)), rk + V((0, 0, -0.2)), 0.01, lens=46)
    c.pov.at(c.t0 + 0.05, DU_AUGE + V((0.45, 0, 0)), None, max(0.8, c.t1 - c.t0), lens=50)


@shot("08a_drinks", "casting", lambda T: T.S("p07"))
def s08a(c):
    """„Seit gestern nur Energydrinks.“ – du schaust traurig in deine Dose und schüttelst sie: leer."""
    dose = V((17.86, -0.035, 1.31))
    g = du_x(c, look=dose)
    g.arm(c.t0, "r", "handy_schauen", 0.01)
    c.halte("Gamer", "r", "dose", kipp=110)
    c.wackel("Gamer_hand_r", 0, c.t0 + 0.2, c.t1, 14.0, 5.0)
    g.brow(c.t0, "sorge", 0.01)
    g.look(c.t1 - 0.45, kopf("Regie_s", RS, -90.0, z=-0.25), 0.3)
    gk = kopf("Gamer", XM, 90.0)
    c.pov.at(c.t0, gk + V((0.95, -0.38, -0.12)), gk + V((0, 0, -0.27)), 0.01, lens=23)
    c.pov.at(c.t0 + 0.05, gk + V((0.85, -0.34, -0.12)), None, max(0.8, c.t1 - c.t0), lens=24)


@shot("08b_starren", "casting", lambda T: T.W("p07", 4))
def s08b(c):
    """„Du starrst auf sein Brötchen.“ – ganz nah: riesige Augen, winzige Pupillen, du beugst dich langsam vor."""
    g = du_x(c, look=kopf("Regie_s", RS, -90.0, z=-0.25))
    g.eyes(c.t0, "riesig", 0.15)
    g.mund(c.t0 + 0.3, "schock", 0.4)
    g.bend(c.t0, (12, 0), max(0.8, c.t1 - c.t0))
    g.idle = 0.1
    g.schwank = 0.3
    gk = kopf("Gamer", XM, 90.0)
    c.pov.at(c.t0, gk + V((0.62, -0.05, 0.0)), gk + V((0, 0, -0.05)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, gk + V((0.48, -0.03, -0.03)), gk + V((0.08, 0, -0.08)), max(0.8, c.t1 - c.t0), lens=33)


@shot("08c_versteckt", "casting", lambda T: T.W("p07", 9))
def s08c(c):
    """„Er versteckt sich hinter der Kamera.“ – er duckt sich hinter die viel zu schmale Filmkamera und drückt das
    Brötchen an die Brust."""
    du_x(c)
    r = regie_steht(c, R_KAM, look=kopf("Gamer", XM, 90.0))
    r.bend(c.t0, (28, 0), 0.01)
    r.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Regie", "r", "broetchen", rot=(90, 0, 0))
    r.brow(c.t0, "schreck", 0.01)
    c.pov.at(c.t0, DU_AUGE, V((21.05, 0.92, 1.45)), 0.01, lens=36)
    c.pov.at(c.t0 + 0.05, DU_AUGE + V((0.2, 0.02, 0)), None, max(0.8, c.t1 - c.t0), lens=40)


@shot("09a_geraeusch", "casting", lambda T: T.S("r04"))
def s09a(c):
    """„Und jetzt ein Geräusch!“ – er lugt seitlich hinter der Kamera hervor und zeigt auf dich."""
    du_x(c)
    r = regie_steht(c, R_KAM, look=kopf("Gamer", XM, 90.0))
    r.bend(c.t0, (20, 0), 0.01)
    r.kipp(c.t0 + 0.05, (0, -9), 0.3)
    r.arm(c.t0, "r", "kalender", 0.01)
    c.halte("Regie", "r", "broetchen", rot=(90, 0, 0))
    r.arm(c.t0 + 0.1, "l", "zeigen", 0.3)
    rk = kopf("Regie", R_KAM)
    c.pov.at(c.t0, DU_AUGE + V((0.9, 0.2, 0)), rk + V((0, 0, -0.2)), 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, DU_AUGE + V((1.05, 0.22, 0)), None, max(0.8, c.t1 - c.t0), lens=36)


@shot("09b_gaehnen", "casting", lambda T: T.S("p08"))
def s09b(c):
    """„Du gähnst.“ – ein riesiges Gähnen: Mund weit auf, Arme hoch, Kopf in den Nacken (Schild „GÄÄÄHN“)."""
    g = du_x(c, look="cam")
    t = c.t0 + 0.05
    g.arm(t, "beide", "jubel", 0.45)
    g.mund(t, "schock", 0.3)
    g.eyes(t, "zu", 0.3)
    g.look(t, V((XM[0] + 0.5, XM[1], 3.2)), 0.45)
    gk = kopf("Gamer", XM, 90.0)
    c.pov.stoss(t + 0.3, 0.018, 0.8)
    c.pov.at(c.t0, gk + V((1.25, -0.3, -0.45)), gk + V((0, 0, 0.05)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, gk + V((1.1, -0.28, -0.45)), None, max(0.8, c.t1 - c.t0), lens=22)


@shot("09c_flucht", "casting", lambda T: T.W("p08", 2))
def s09c(c):
    """„Zwei Zombies rennen raus.“ – in der offenen Tür standen zwei Zombie-Komparsen und haben zugeschaut. Sie
    schreien und rennen im Flur davon."""
    du_x(c)
    t = c.t0 + 0.3
    for nm, p0, p1 in (("Zombie1", (16.78, 3.82), (13.4, 4.3)), ("Zombie2", (17.25, 3.95), (13.9, 4.75))):
        z = figur(c, nm, p0, 0.0, look="cam", augen="riesig", braue="schreck", mund="schock")
        z.arm(c.t0, "beide", "kopf_schutz", 0.01)
        z.gang = 1.8
        z.move(t, t + 1.5, (p1[0], p1[1], 0.0), walk=True, rot=-90.0)
        t += 0.12
    c.pov.at(c.t0, (17.75, 0.35, 1.52), (17.0, 3.9, 1.38), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (17.72, 0.45, 1.52), (16.8, 3.9, 1.38), max(0.8, c.t1 - c.t0), lens=27)


@shot("10a_geuebt", "casting", lambda T: T.S("r05"))
def s10a(c):
    """„Wie lange hast du dafür geübt?“ – er kommt hinter der Kamera hervor auf dich zu, die Arme offen vor Staunen."""
    du_x(c)
    p0 = (20.25, 0.45)
    r = regie_steht(c, p0)
    r.arm(c.t0, "beide", "singen", 0.3)
    c.halte("Regie", "r", "broetchen", rot=(90, 0, 0))
    r.move(c.t0, c.t0 + 1.4, (R_VORN[0] + 0.3, R_VORN[1], 0.0), walk=True, rot=heading(R_VORN, XM))
    rk = kopf("Regie", R_VORN)
    c.pov.at(c.t0, DU_AUGE, rk + V((0.9, 0.2, -0.15)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, DU_AUGE + V((0.05, 0, 0)), rk + V((0.3, 0.05, -0.1)), max(0.8, c.t1 - c.t0), lens=31)


@shot("10b_tage", "casting", lambda T: T.S("p09"))
def s10b(c):
    """„Siebzehn Tage. Ohne Pause.“ – du, stolz, Hände in die Hüften."""
    g = du_x(c, look="cam", augen="wach")
    g.arm(c.t0 + 0.05, "beide", "posen", 0.3)
    g.mund(c.t0 + 0.1, "grinsen", 0.2)
    g.bend(c.t0, (-4, 0), 0.3)
    gk = kopf("Gamer", XM, 90.0)
    c.pov.at(c.t0, gk + V((1.05, -0.45, -0.15)), gk + V((0, 0, -0.25)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, gk + V((0.95, -0.4, -0.12)), None, max(0.8, c.t1 - c.t0), lens=25)


@shot("10c_refrain", "casting", lambda T: T.W("p09", 4))
def s10c(c):
    """„Du bist so fucking high.“ – du grinst stolz in die Kamera, sie fährt auf „high“ an dich heran."""
    g = du_x(c, look="cam", augen="wach")
    g.arm(c.t0, "beide", "posen", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    t_h = c.W("p09", 8)
    refrain_schlag(c, g, t_h)
    gk = kopf("Gamer", XM, 90.0)
    c.pov.at(c.t0, gk + V((0.75, -0.2, -0.04)), gk + V((0, 0, -0.1)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, gk + V((0.5, -0.12, 0.0)), gk + V((0, 0, -0.05)), max(0.5, t_h - c.t0), lens=28)


@shot("11a_zombie", "casting", lambda T: T.S("r06"))
def s11a(c):
    """„Junge… du bist unser bester Zombie.“ – ganz nah: Er schiebt die Sonnenbrille hoch, die Augen voller Tränen,
    und legt die Hand aufs Herz."""
    du_x(c)
    r = regie_steht(c, R_VORN)
    t_b = c.t0 + 0.15
    r.arm(t_b - 0.1, "r", "kreuz_stirn", 0.3)
    r.arm(t_b + 0.45, "r", "kreuz_brust", 0.35)
    c.schieb_rel("Regie_brille", [(t_b, (0, 0, 0)), (t_b + 0.35, (0, 0.03, 0.088))])
    c.dreh("Regie_brille", 0, [(t_b, 0.0), (t_b + 0.35, -22.0)])
    r.eyes(t_b + 0.25, "hundeblick", 0.2)
    r.brow(t_b + 0.25, "sorge", 0.2)
    traenen(c, "Regie", c.t0)
    rk = kopf("Regie", R_VORN, heading(R_VORN, XM))
    c.pov.at(c.t0, DU_AUGE + V((0.1, 0.02, 0.04)), rk + V((0, 0, -0.06)), 0.01, lens=40)
    c.pov.at(c.t0 + 0.05, DU_AUGE + V((0.25, 0.03, 0.04)), None, max(0.8, c.t1 - c.t0), lens=44)


@shot("11b_geschminkt", "casting", lambda T: T.S("p10"))
def s11b(c):
    """„Zombie? Du bist doch gar nicht geschminkt.“ – über seine Schulter: Du schaust verwirrt auf deine Hände und
    fasst dir ins Gesicht."""
    g = du_x(c, look=kopf("Regie", R_VORN), augen="wach")
    g.brow(c.t0, "skeptisch", 0.2)
    g.arm(c.t0 + 0.1, "beide", "handy_schauen", 0.35)
    g.look(c.t0 + 0.1, V((XM[0] + 0.35, XM[1], 1.0)), 0.35)
    g.arm(c.t0 + 0.9, "r", "kreuz_stirn", 0.35)
    g.look(c.t0 + 0.9, kopf("Regie", R_VORN), 0.35)
    r = regie_steht(c, R_VORN)
    r.eyes(c.t0, "hundeblick", 0.01)
    c.schieb_rel("Regie_brille", [(c.t0, (0, 0.03, 0.088))])
    c.dreh("Regie_brille", 0, [(c.t0, -22.0)])
    c.pov.at(c.t0, (19.45, 0.7, 1.82), (17.7, -0.02, 1.48), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (19.38, 0.66, 1.81), None, max(0.8, c.t1 - c.t0), lens=31)


@shot("12a_drehplan", "casting", lambda T: T.S("p11"))
def s12a(c):
    """„Drehbeginn morgen früh um fünf. Kein Problem.“ – du hältst den Drehplan hoch: Morgen 5:00 Uhr, ZOMBIE NR. 1,
    Maske: nicht nötig (Schild „5:00 UHR“)."""
    g = du_x(c, look="cam", augen="wach")
    g.mund(c.t0 + 0.2, "grinsen", 0.25)
    g.arm(c.t0, "l", "winken", 0.01)
    cam = V((18.85, 0.24, 1.7))
    papier(c, "Gamer", "drehplan.png", (17.73, 0.42, 1.66), cam, groesse=(0.21, 0.287))   # Hand bei y 0,49 dahinter
    c.pov.at(c.t0, cam, V((17.72, 0.24, 1.58)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, cam + V((-0.1, 0.0, -0.01)), None, max(0.8, c.t1 - c.t0), lens=23)


@shot("12b_refrain", "casting", lambda T: T.W("p11", 7), hq=True)
def s12b(c):
    """„Du bist eh noch wach. Du bist so fucking high.“ – du drückst den Drehplan an die Brust und grinst. Auf „high“
    fährt die Kamera an dich heran."""
    g = du_x(c, look="cam", augen="wach")
    g.mund(c.t0, "grinsen", 0.01)
    g.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Gamer", "r", "zettel", tex="drehplan.png", groesse=(0.21, 0.287), loc=(0.1, -0.05, -0.1),
            rot=(90, 0, 0))
    t_h = c.W("p11", 16)
    refrain_schlag(c, g, t_h)
    gk = kopf("Gamer", XM, 90.0)
    c.pov.at(c.t0, gk + V((1.0, -0.15, -0.12)), gk + V((0, 0, -0.2)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, gk + V((0.82, -0.12, -0.1)), None, max(0.5, c.W("p11", 12) - c.t0), lens=25)
    c.pov.at(c.W("p11", 12), gk + V((0.5, -0.06, 0.0)), gk + V((0, 0, -0.06)), max(0.4, t_h - c.W("p11", 12)), lens=28)


@shot("13a_folgen", "casting", lambda T: T.S("r07"), hq=True)
def s13a(c):
    """„Und ihr? Folgt ihm. Jeder Zombie braucht eine Horde.“ – der Regisseur schaut in die Kamera und zeigt auf die
    Zuschauer, dann über die Schulter: Hinter ihm schlurfst du mit dem Drehplan vorbei, vier Zombies folgen dir im
    Gänsemarsch. Im Schnitt erscheint der FOLGEN-Pfeil zum Profilbild."""
    cam = V((21.45, -0.32, 1.4))
    rp = (19.81, -0.44)
    r = figur(c, "Regie", rp, heading(rp, cam), look="cam", augen="wach")
    r.idle = 0.5
    c.schieb_rel("Regie_brille", [(c.t0, (0, 0.03, 0.088))])
    c.dreh("Regie_brille", 0, [(c.t0, -22.0)])
    r.arm(c.t0 + 0.05, "r", "zeigen", 0.3)
    t_f = c.W("r07", 2)
    r.arm(t_f - 0.1, "r", "zeigen_hinten", 0.35)
    r.look(t_f + 0.05, V((17.2, 0.6, 1.5)), 0.3)
    r.look(t_f + 0.7, "cam", 0.3)
    r.arm(c.W("r07", 4) - 0.1, "beide", "singen", 0.4)
    r.arm(c.W("r07", 4) - 0.1, "r", "singen", 0.4)
    x = 16.7
    t0 = c.t0 - 0.6
    dauer = c.t1 - t0 + 1.0
    weg = 2.9
    y0 = 0.0
    g = figur(c, "Gamer", (x, y0), 180.0, look=None, augen="wach", mund="grinsen")
    g.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Gamer", "r", "zettel", tex="drehplan.png", groesse=(0.21, 0.287), loc=(0.1, -0.05, -0.1),
            rot=(90, 0, 0))
    g.gang = 0.6
    g.move(t0, t0 + dauer, (x, y0 + weg, 0.0), walk=True, rot=180.0)
    humpeln(g, t0, c.t1 + 0.5, 5.0)
    for k in range(1, 5):
        nm = f"Zombie{k}"
        yz = y0 - 0.75 * k
        z = figur(c, nm, (x + 0.04 * (k % 2), yz), 180.0, look=None, augen="leer")
        z.arm(c.t0, "beide", "zombie", 0.01)
        z.gang = 0.6
        z.move(t0, t0 + dauer, (x + 0.04 * (k % 2), yz + weg, 0.0), walk=True, rot=180.0)
        humpeln(z, t0 + 0.13 * k, c.t1 + 0.5, 6.0)
    c.pov.at(c.t0, cam, V((17.6, 0.35, 0.6)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, cam + V((-0.1, 0.0, 0.0)), None, max(0.8, c.t1 - c.t0), lens=24.5)
