"""Einstellungen für SO HIGH · Folge 3 „Die Hose“ (schnelle Schnitte, etwa ein Bild je Satz, viele Gesichter nah).

Regel dieser Folge: Bis zur Auflösung („Du guckst runter.“) sind seine Beine NIE im Bild (Nahaufnahmen bis zur Brust,
Untersicht, Theke davor, Ich-Sicht). Die Bildunterkante bleibt bei ihm über 1,0 m (Boxershorts 0,64–0,94 m).
Erst dann: Herzchen-Boxershorts, Tennissocken, Badelatschen.
Kopfmitten: Gamer 1,65 (sitzend 1,29), Oma 1,58, Müllmann 1,76, Kassierer 1,71, Kinder 1,27, Mutter 1,64,
Typ 1,64, Polizist 1,73, Polizistin 1,64.
fx: Effekte im Schnitt („glitzer“: Sterne um ihn, „viral“: Handy mit Aufrufzähler über dem Bild).
"""
import math

from mathutils import Vector

import set_kiosk as K
import set_zimmer as Z

SHOTS = []
V = Vector
WEG = (0.0, -80.0, -40.0)


def shot(sid, set_, start, **kw):
    def deco(fn):
        SHOTS.append(dict(id=sid, set=set_, start=start, fn=fn, **kw))
        return fn
    return deco


def heading(frm, to):
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    return math.degrees(math.atan2(dx, -dy))


def vorn(pos, rot, d, z):
    """Punkt d Meter vor einer Figur (Blickrichtung rot) in Höhe z."""
    a = math.radians(rot)
    return V((pos[0] + d * math.sin(a), pos[1] - d * math.cos(a), z))


def rechts(rot):
    """Richtung zur rechten Hand einer Figur mit Drehung rot (Blick (sin, −cos))."""
    a = math.radians(rot)
    return V((-math.cos(a), -math.sin(a), 0.0))


KZ = {"Gamer": 1.65, "Gamer_s": 1.29, "Oma": 1.58, "Muellmann": 1.76, "Kassierer": 1.71, "Kind1": 1.27,
      "Kind2": 1.27, "Mutter": 1.64, "Typ": 1.64, "Polizist": 1.73, "Polizistin": 1.64}


def kopf(nm, pos):
    return V((pos[0], pos[1], KZ[nm]))


# ------------------------------------------------------------------ Positionen
SITZ = Z.SITZ                                   # Gamer_s, rot 180 (Blick zum Schreibtisch)
G_RAUM = (0.0, -0.35)                           # stehend im Zimmer (Blick −Y)
G_TUER = (0.0, -0.5)                            # vor seiner Haustür
G_WEG = (1.5, -1.9)                             # unterwegs, Höhe Mülltonnen (Ich-Sicht)
G_WEG2 = (4.55, -2.15)                          # an der Oma vorbei, vor den Kindern
G_QUEEN = (4.9, -2.1)
G_AUTO = (6.35, -1.75)                          # beim Kind (Autogramm)
OMA = (4.25, -1.35)
DACKEL = (3.85, -1.85)                          # Blick −X (rot −90)
KIND1 = (5.55, -1.6)
KIND2 = (6.0, -1.2)
MUTTER = (6.65, -0.95)
TYP = (4.6, -10.5)                              # gegenüber auf dem Gehweg
G_KIOSK = (9.2, -0.75)                          # vor der Kiosktür (Blick −Y)
POL1 = (8.85, -2.0)                             # Polizei direkt vor ihm (passt ins Hochformat)
POL2 = (9.6, -2.05)
POL1_SEITE = (8.35, -1.35)                      # in der Totale neben ihm
POL2_SEITE = (10.05, -1.4)
MUELL = (9.55, -0.3)                            # links hinter ihm (tippt auf die Schulter)
# Kiosk innen
G_THEKE = (0.3, 0.52)                           # vor der Theke (Blick +Y: rot 180)
KASS = K.KASSIERER


def gamer_s(c, look="cam", schwank=1.5):
    g = c.a["Gamer_s"]
    g.place((SITZ[0], SITZ[1], 0.0), 180)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    return g


def gamer(c, pos, rot, look=None, schwank=1.0, kapuze=True, brille=True):
    """Der Gamer im Straßen-Outfit (Kapuze auf, Sonnenbrille)."""
    g = c.a["Gamer"]
    g.place((pos[0], pos[1], 0.0), rot)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    c.skal("Gamer_kapuze", [(c.t0, 1.0 if kapuze else 0.0)])
    c.skal("Gamer_kapuze_unten", [(c.t0, 0.0 if kapuze else 1.0)])
    c.skal("Gamer_brille", [(c.t0, 1.0 if brille else 0.0)])
    return g


def figur(c, nm, pos, rot, look="cam", mund=None, augen=None, braue=None):
    f = c.a[nm]
    f.place((pos[0], pos[1], 0.0), rot)
    f.look(c.t0, look, 0.01)
    if mund:
        f.mund(c.t0, mund, 0.01)
    if augen:
        f.eyes(c.t0, augen, 0.01)
    if braue:
        f.brow(c.t0, braue, 0.01)
    return f


PASSANTEN = {"Oma": OMA, "Kind1": KIND1, "Kind2": KIND2, "Mutter": MUTTER, "Typ": TYP}


def leute(c, ausser=(), gpos=G_WEG, umdrehen=False):
    """Passanten auf ihren Plätzen, Blick auf seinen Kopf. umdrehen: erst abgewandt, dann drehen sie sich nacheinander um."""
    ziel = kopf("Gamer", gpos)
    out = {}
    for k, (nm, p) in enumerate(PASSANTEN.items()):
        if nm in ausser:
            continue
        r = heading(p, gpos)
        if umdrehen and nm != "Typ":
            f = figur(c, nm, p, r + 160.0, look=None, augen="wach")
            tu = c.t0 + 0.2 + 0.18 * k
            f.move(tu, tu + 0.45, (p[0], p[1], 0.0), walk=False, rot=r)
            f.look(tu + 0.1, ziel, 0.3)
        else:
            f = figur(c, nm, p, r, look=ziel, augen="wach")
        f.idle = 0.6
        out[nm] = f
    if "Dackel" not in ausser:
        c.schieb("dackel", [(c.t0, (DACKEL[0], DACKEL[1], 0.0))])
        c.dreh("dackel", 2, [(c.t0, -90.0)])
    return out


FOTO_HANDY = (18, -152, -12)    # Handy in der Foto-Pose: aufrecht, Rückseite (Blitz) zum Motiv (aus reach.py)


def kritzel(c, an=True):
    c.skal("Kind2_kritzel", [(c.t0, 1.0 if an else 0.0)])


def lacht(f, t0, t1, amp=9.0, takt=0.22):
    """Lachen: Oberkörper wippt vor und zurück, Augen zu, Grinsen."""
    f.mund(t0, "grinsen", 0.08)
    f.eyes(t0, "zu", 0.08)
    t, k = t0, 0
    while t < t1:
        f.bend(t, (amp if k % 2 == 0 else -amp * 0.3, 0.0), takt * 0.9)
        t += takt
        k += 1


def bekreuzigen(f, t0, seite_="r", dt=0.24):
    for k, pose in enumerate(("kreuz_stirn", "kreuz_brust", "kreuz_gegen", "kreuz_selbst")):
        f.arm(t0 + k * dt, seite_, pose, dt * 0.8)
    f.arm(t0 + 4 * dt + 0.1, seite_, "stehen", 0.35)


# ================================================================== ZIMMER
@shot("01a_refrain", "zimmer", lambda T: 0.0)
def s01a(c):
    """„Du bist so fucking high.“ – Gesicht nah im Monitorlicht, leerer Blick; auf „high“ reißt er die Augen auf und grinst."""
    g = gamer_s(c, look="cam", schwank=1.8)
    g.eyes(c.t0, "leer", 0.01)
    g.arm(c.t0, "beide", "tisch", 0.01)
    t_h = c.W("p01", 4)
    g.eyes(t_h - 0.05, "riesig", 0.08)
    g.mund(t_h - 0.05, "grinsen", 0.1)
    g.bend(t_h - 0.05, (-6.0, 0.0), 0.12)
    c.pov.shake = 0.5
    k = kopf("Gamer_s", SITZ)
    c.pov.at(c.t0, (0.1, 1.58, 1.36), k + V((0, 0, 0.02)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (0.08, 1.45, 1.34), None, max(0.5, t_h - c.t0), lens=30)
    c.pov.stoss(t_h, 0.012, 0.5)


@shot("01b_zimmer", "zimmer", lambda T: T.W("p01", 5))
def s01b(c):
    """„Tag sieben ohne Schlaf.“ – flach über den Schreibtisch: Dosen vorn, er hängt im Stuhl (Tisch verdeckt den Schoß)."""
    g = gamer_s(c, look=(0.36, 1.78, 1.13), schwank=2.2)
    g.bend(c.t0, (-10.0, 6.0), 0.01)
    g.arm(c.t0, "beide", "tisch", 0.01)
    g.eyes(c.t0, "leer", 0.01)
    c.pov.shake = 0.5
    c.pov.at(c.t0, (0.3, 1.68, 0.93), (-0.03, 0.9, 1.1), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (0.27, 1.62, 0.94), None, 2.0)


@shot("01c_leer", "zimmer", lambda T: T.W("p01", 9))
def s01c(c):
    """„Und die letzte scheiß Dose ist leer.“ – Dose kopfüber am Mund, Kopf im Nacken, schüttelt. Dann leerer Blick."""
    g = gamer_s(c, look=(0.0, 1.3, 2.3))
    g.bend(c.t0, (-12.0, 0.0), 0.01)
    g.arm(c.t0, "r", "essen", 0.01)
    c.halte("Gamer_s", "r", "dose", kipp=0)
    g.mund(c.t0, "schock", 0.01)
    g.eyes(c.t0, "zu", 0.01)
    t_l = c.W("p01", 15)
    c.wackel("Gamer_s_hand_r", 0, c.t0 + 0.1, t_l - 0.1, 16.0, 8.0)
    g.arm(t_l - 0.12, "r", "tisch", 0.25)
    g.bend(t_l - 0.12, (0.0, 0.0), 0.25)
    g.look(t_l - 0.1, "cam", 0.2)
    g.eyes(t_l, "leer", 0.1)
    g.mund(t_l, "normal", 0.15)
    c.pov.shake = 0.3
    k = kopf("Gamer_s", SITZ)
    c.pov.at(c.t0, (-0.62, 1.42, 1.38), k + V((0.0, 0.05, 0.08)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (-0.55, 1.4, 1.37), None, 1.8)


@shot("02a_kiosk", "zimmer", lambda T: T.S("p02"))
def s02a(c):
    """„Du musst zum Kiosk.“ – Entschlossen: böse Brauen, Siegerfaust."""
    g = gamer_s(c, look="cam", schwank=0.5)
    g.bend(c.t0, (4.0, 0.0), 0.01)
    g.brow(c.t0, "boese", 0.01)
    g.eyes(c.t0, "wach", 0.01)
    g.arm(c.t0, "beide", "tisch", 0.01)
    g.arm(c.W("p02", 3) - 0.15, "r", "faust", 0.15)
    c.pov.shake = 0.4
    k = kopf("Gamer_s", SITZ)
    c.pov.at(c.t0, (0.05, 1.5, 1.32), k, 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (0.05, 1.42, 1.31), None, 1.0, lens=30)
    c.pov.stoss(c.W("p02", 3), 0.012, 0.35)


@shot("02b_inkognito", "zimmer", lambda T: T.W("p02", 4))
def s02b(c):
    """„Aber inkognito.“ – zusammengekniffene Augen, Blick nach links, nach rechts: niemand darf es wissen."""
    g = gamer_s(c, look=(-0.42, 1.6, 1.3), schwank=0.3)
    g.brow(c.t0, "skeptisch", 0.01)
    g.eyes(c.t0, "schmal", 0.01)
    g.look(c.t0 + 0.3, (0.42, 1.6, 1.3), 0.22)
    g.look(c.t0 + 0.65, "cam", 0.18)
    c.pov.shake = 0.3
    k = kopf("Gamer_s", SITZ)
    c.pov.at(c.t0, (0.0, 1.4, 1.3), k, 0.01, lens=32)


@shot("02c_stream", "zimmer", lambda T: T.W("p02", 6))
def s02c(c):
    """„Du bist schließlich Streamer. Mit sieben fucking Zuschauern.“ – sein Stream: LIVE, Auge, 7. Ranfahrt auf die 7."""
    g = gamer_s(c, look=(0.36, 1.78, 1.13))
    g.arm(c.t0, "beide", "tisch", 0.01)
    mx, my, rz = Z.MONI[1]
    a = math.radians(rz)
    mitte = V((mx, my, 1.13))
    vor = V((math.sin(a), -math.cos(a), 0.0))
    rechts_ = V((math.cos(a), math.sin(a), 0.0))
    ziel_7 = mitte + rechts_ * (-0.3 + 0.6 * 190 / 640) + V((0, 0, 0.355 * (0.5 - 35 / 380)))
    c.pov.shake = 0.25
    c.pov.at(c.t0, mitte + vor * 0.98 + V((0, 0, 0.03)), mitte, 0.01, lens=30)
    c.pov.at(c.W("p02", 11) - 0.05, mitte + vor * 0.24 + rechts_ * (ziel_7 - mitte).dot(rechts_) + V((0, 0, 0.12)),
             ziel_7, 0.3)


@shot("03a_anziehen", "zimmer", lambda T: T.S("p03"))
def s03a(c):
    """„Hoodie an. Kapuze auf. Sonnenbrille.“ – er steht im Zimmer: Hoodie zurechtzupfen, Kapuze klappt hoch, Brille."""
    g = gamer(c, G_RAUM, 0.0, look="cam", schwank=0.4, kapuze=False, brille=False)
    g.arm(c.t0, "beide", "brust_zeigen", 0.01)
    g.arm(c.t0 + 0.35, "beide", "stehen", 0.25)
    g.brow(c.t0, "boese", 0.01)
    g.eyes(c.t0, "wach", 0.01)
    t_k = c.W("p03", 2)
    t_b = c.W("p03", 4)
    c.skal("Gamer_kapuze", [(c.t0, 0.0), (t_k - 0.02, 0.0), (t_k + 0.12, 1.12), (t_k + 0.22, 1.0)], ease="out")
    c.skal("Gamer_kapuze_unten", [(c.t0, 1.0), (t_k, 1.0), (t_k + 0.06, 0.0)])
    c.skal("Gamer_brille", [(c.t0, 0.0), (t_b - 0.02, 0.0), (t_b + 0.1, 1.15), (t_b + 0.18, 1.0)], ease="out")
    g.brow(t_b + 0.1, "skeptisch", 0.1)
    c.pov.shake = 0.35
    k = kopf("Gamer", G_RAUM)
    c.pov.at(c.t0, (0.16, -1.5, 1.62), k + V((0, 0, -0.06)), 0.01, lens=38)
    c.pov.at(c.t0 + 0.05, (0.14, -1.4, 1.62), None, 1.6)
    c.pov.stoss(t_k + 0.05, 0.006, 0.25)
    c.pov.stoss(t_b + 0.05, 0.006, 0.25)


@shot("03b_keiner", "zimmer", lambda T: T.W("p03", 5))
def s03b(c):
    """„Keiner wird dich erkennen.“ – ganz nah: Kapuze, Sonnenbrille, breites Grinsen, Fingerpistolen."""
    g = gamer(c, G_RAUM, 0.0, look="cam", schwank=0.3)
    g.mund(c.t0, "grinsen", 0.08)
    g.brow(c.t0, "skeptisch", 0.01)
    g.arm(c.t0 + 0.1, "beide", "zeigen", 0.2)
    g.bend(c.t0, (-4.0, 0.0), 0.01)
    c.pov.shake = 0.3
    k = kopf("Gamer", G_RAUM)
    c.pov.at(c.t0, (0.08, -1.05, 1.6), k, 0.01, lens=36)
    c.pov.at(c.t0 + 0.05, (0.06, -0.98, 1.6), None, 1.4)


# ================================================================== STRASSE: Weg zum Kiosk
@shot("04_draussen", "strasse", lambda T: T.S("p04"))
def s04(c):
    """„Draußen: minus drei fucking Grad. Komisch frisch. Untenrum.“ – vor der Haustür, kurzer Blick nach unten."""
    c.dreh("haustuer", 2, [(c.t0, 75.0)])
    g = gamer(c, G_TUER, 0.0, look=(0.0, -8.0, 4.0), schwank=0.6)
    g.eyes(c.t0, "wach", 0.01)
    g.brow(c.W("p04", 5), "sorge", 0.15)
    g.mund(c.W("p04", 5), "schock", 0.12)
    g.look(c.W("p04", 7) - 0.05, (0.0, -1.6, 1.05), 0.18)      # kurzer Blick runter, Gesicht bleibt sichtbar
    g.look(c.W("p04", 7) + 0.55, (0.0, -8.0, 1.8), 0.25)
    g.mund(c.W("p04", 7) + 0.55, "normal", 0.15)
    c.pov.shake = 0.45
    k = kopf("Gamer", G_TUER)
    c.pov.at(c.t0, (0.25, -1.75, 1.66), k + V((0, 0, -0.12)), 0.01, lens=40)   # Kopf im oberen Drittel (sicherer Bereich)
    c.pov.at(c.t0 + 0.05, (0.22, -1.6, 1.66), None, 2.4)
    c.pov.stoss(c.W("p04", 5), 0.004, 0.6)


@shot("05a_jeder", "strasse", lambda T: T.S("p05"))
def s05a(c):
    """„Trotzdem erkennt dich jeder.“ – Ich-Sicht beim Gehen: alle drehen sich nacheinander zu dir um."""
    leute(c, umdrehen=True)
    c.pov.linear = True
    c.pov.shake = 0.8
    c.pov.run.append((c.t0, c.t1))
    c.pov.at(c.t0, (0.7, -1.95, 1.62), (8.0, -1.4, 1.3), 0.01, lens=24)
    c.pov.at(c.t0 + 0.01, (1.5, -1.9, 1.62), None, max(0.5, c.t1 - c.t0))


@shot("05b_oma", "strasse", lambda T: T.W("p05", 4))
def s05b(c):
    """„Eine Oma bekreuzigt sich.“ – Oma nah: riesige Augen, Mund offen, bekreuzigt sich hastig."""
    leute(c, ausser=("Oma",))
    o = figur(c, "Oma", OMA, heading(OMA, G_WEG), look=kopf("Gamer", G_WEG), mund="schock", augen="riesig",
              braue="schreck")
    bekreuzigen(o, c.W("p05", 6) - 0.1, "r", 0.2)
    o.bend(c.t0, (-5.0, 0.0), 0.01)
    c.pov.shake = 0.45
    k = kopf("Oma", OMA)
    c.pov.at(c.t0, vorn(OMA, heading(OMA, G_WEG), 1.3, 1.56), k + V((0, 0, -0.12)), 0.01, lens=36)
    c.pov.at(c.t0 + 0.05, vorn(OMA, heading(OMA, G_WEG), 1.18, 1.56), None, 1.4)


@shot("05c_dackel", "strasse", lambda T: T.W("p05", 8))
def s05c(c):
    """„Und hält ihrem Dackel die Augen zu.“ – unten beim Dackel: von oben kommt Omas Hand und deckt ihm die Augen zu."""
    leute(c, ausser=("Oma",))
    o = figur(c, "Oma", OMA, heading(OMA, DACKEL), look=(DACKEL[0] - 0.4, DACKEL[1], 0.3))
    o.bend(c.t0, (22.0, 0.0), 0.01)
    # Augen des Dackels (Blick −X): 0,395 m vor der Wurzel, Augenhöhe 0,34
    auge = V((DACKEL[0] - 0.395, DACKEL[1], 0.34))
    t_hand = c.W("p05", 13) - 0.25
    oben = auge + V((0.12, 0.0, 0.55))
    zu = auge + V((-0.03, 0.0, 0.025))     # Handfläche direkt vor den Augen (liegt auf dem Nasenrücken)
    c.schieb("omaarm", [(c.t0, tuple(oben)), (t_hand, tuple(oben)), (t_hand + 0.28, tuple(zu))], ease="out")
    c.dreh("omaarm", 2, [(c.t0, -90.0)])
    c.pov.shake = 0.3
    c.pov.at(c.t0, (DACKEL[0] - 1.2, DACKEL[1] - 0.22, 0.42), auge + V((0.05, 0, 0.02)), 0.01, lens=32)
    c.pov.at(c.t0 + 0.05, (DACKEL[0] - 1.1, DACKEL[1] - 0.2, 0.41), None, 1.6)


@shot("06_kinder", "strasse", lambda T: T.S("p06"))
def s06(c):
    """„Zwei Kinder zeigen auf dich und lachen sich fucking tot.“ – zeigen, dann wiehern sie vor Lachen."""
    out = leute(c, ausser=("Kind1", "Kind2"), gpos=G_WEG2)
    k1p, k2p = (5.5, -2.0), (5.45, -1.45)          # nebeneinander (aus seiner Sicht)
    beine = V((G_WEG2[0], G_WEG2[1], 0.75))
    k1 = figur(c, "Kind1", k1p, heading(k1p, G_WEG2), look=kopf("Gamer", G_WEG2), mund="schock", augen="riesig",
               braue="schreck")
    k2 = figur(c, "Kind2", k2p, heading(k2p, G_WEG2), look=kopf("Gamer", G_WEG2), mund="schock", augen="riesig",
               braue="schreck")
    tz, tl = c.W("p06", 2), c.W("p06", 6)
    for f, seite_ in ((k1, "r"), (k2, "l")):
        f.idle = 0.4
        f.arm(tz - 0.12, seite_, "runter_zeigen", 0.15)
        f.look(tz - 0.1, beine, 0.2)
        f.look(tl - 0.05, kopf("Gamer", G_WEG2), 0.2)
    lacht(k1, tl, c.t1 + 0.2, 10.0, 0.21)
    lacht(k2, tl + 0.05, c.t1 + 0.2, 8.0, 0.24)
    k1.arm(tl + 0.2, "l", "bauch", 0.2)
    k2.arm(tl + 0.25, "r", "bauch", 0.2)
    c.pov.shake = 0.4
    mitte = V(((k1p[0] + k2p[0]) / 2, (k1p[1] + k2p[1]) / 2, 1.08))
    c.pov.at(c.t0, (4.35, -2.2, 1.5), mitte, 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (4.43, -2.18, 1.49), None, 2.0)


@shot("07_foto", "strasse", lambda T: T.S("p07"))
def s07(c):
    """„Ein Typ macht ein Foto. Mit fucking Blitz.“ – gegenüber hält einer das Handy hoch: Blitz, Blitz."""
    leute(c, ausser=("Typ",), gpos=G_WEG2)
    t = figur(c, "Typ", TYP, heading(TYP, G_WEG2), look=kopf("Gamer", G_WEG2), mund="grinsen")
    t.arm(c.t0, "r", "foto", 0.01)
    c.halte("Typ", "r", "handy", loc=(0.0, -0.04, -0.08), rot=FOTO_HANDY, blitz="typ_blitz")
    tb1, tb2 = c.W("p07", 4), c.W("p07", 7)
    c.skal("typ_blitz", [(c.t0, 0.0), (tb1 - 0.01, 0.0), (tb1 + 0.02, 6.0), (tb1 + 0.14, 0.0), (tb2 - 0.01, 0.0),
                         (tb2 + 0.02, 7.0), (tb2 + 0.16, 0.0)], ease="linear")
    c.pov.shake = 0.5
    k = kopf("Typ", TYP)
    c.pov.at(c.t0, kopf("Gamer", G_WEG2), k + V((0, 0, -0.16)), 0.01, lens=135)
    c.pov.at(c.t0 + 0.05, None, None, 1.8, lens=165)


@shot("08_star", "strasse", lambda T: T.S("p08"), fx=["glitzer"])
def s08(c):
    """„Klar. Das sind Fans. Du bist ein fucking Star.“ – Erkenntnis: Brauen hoch, Grinsen, Brille runter auf die Nase."""
    leute(c, ausser=("Typ",), gpos=G_WEG2)
    g = gamer(c, G_WEG2, 90.0, look="cam", schwank=0.3)
    g.brow(c.t0, "skeptisch", 0.01)
    g.brow(c.W("p08", 1), "schreck", 0.12)
    g.mund(c.W("p08", 1), "grinsen", 0.12)
    t_b = c.W("p08", 4)
    c.schieb_rel("Gamer_brille", [(c.t0, (0, 0, 0)), (t_b, (0, 0, 0)), (t_b + 0.25, (0.0, -0.012, -0.034))], ease="out")
    g.brow(t_b + 0.2, "skeptisch", 0.15)
    g.eyes(t_b, "halb", 0.01)
    c.pov.shake = 0.3
    k = kopf("Gamer", G_WEG2)
    c.pov.at(c.t0, vorn(G_WEG2, 90.0, 1.05, 1.64), k, 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, vorn(G_WEG2, 90.0, 0.82, 1.64), None, 2.0)


@shot("09a_queen", "strasse", lambda T: T.S("p09"))
def s09a(c):
    """„Du winkst wie die Queen.“ – Untersicht: königliches Winken, Nase hoch, Grinsen (aus Sicht der Kinder)."""
    leute(c, ausser=("Kind1", "Kind2", "Typ"), gpos=G_QUEEN)
    r = heading(G_QUEEN, KIND1)
    g = gamer(c, G_QUEEN, r, look=vorn(G_QUEEN, r, 3.0, 2.3), schwank=0.2)
    g.mund(c.t0, "grinsen", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    g.arm(c.t0, "r", "queen", 0.2)
    c.wackel("Gamer_hand_r", 2, c.t0 + 0.2, c.t1, 32.0, 2.6)
    c.pov.shake = 0.35
    k = kopf("Gamer", G_QUEEN)
    ziel = k + rechts(r) * 0.14 + V((0, 0, 0.02))
    c.pov.at(c.t0, vorn(G_QUEEN, r, 1.15, 1.22) + rechts(r) * 0.22, ziel, 0.01, lens=36)
    c.pov.at(c.t0 + 0.05, vorn(G_QUEEN, r, 1.05, 1.24) + rechts(r) * 0.2, None, 1.6)


STIFT = (0.196, 0.705)   # Stiftspitze in Pose „autogramm“ (10° vorgebeugt): 0,196 m rechts, 0,705 m vor ihm (reach.py)


def autogramm_platz():
    """Wo er stehen muss, damit die Edding-Spitze auf der Stirn von Kind2 liegt (Kind schaut ihn an)."""
    g = V((G_AUTO[0], G_AUTO[1], 0.0))
    for _ in range(6):
        rg = heading(g, KIND2)
        stirn = vorn(KIND2, heading(KIND2, g), 0.10, 0.0)
        g = stirn - vorn((0.0, 0.0), rg, STIFT[1], 0.0) - rechts(rg) * STIFT[0]
    return (g.x, g.y), heading(g, KIND2)


@shot("09b_stirn", "strasse", lambda T: T.W("p09", 5))
def s09b(c):
    """„Und gibst einem Kind ein Autogramm. Auf die Stirn.“ – Ich-Sicht: der Edding kommt von rechts unten,
    auf „Auf die Stirn“ entsteht die Unterschrift Strich für Strich; das Kind erstarrt."""
    leute(c, ausser=("Kind1", "Kind2", "Typ"), gpos=G_AUTO)
    gp, rg = autogramm_platz()
    figur(c, "Kind2", KIND2, heading(KIND2, gp), look=(gp[0], gp[1], 1.3), mund="schock", augen="riesig",
          braue="schreck")
    g = gamer(c, gp, rg, look=(KIND2[0], KIND2[1], 1.3), schwank=0.0)
    g.bend(c.t0, (10.0, 0.0), 0.01)
    g.arm(c.t0, "r", "stehen", 0.01)
    g.arm(c.t0 + 0.15, "r", "autogramm_l", 0.45)
    c.halte("Gamer", "r", "stift")
    c.skal("Gamer_kopf", [(c.t0, 0.0)])      # Ich-Sicht: sein Kopf liegt an der Kamera
    t0 = c.W("p09", 11)                      # „Auf“
    t1 = min(c.W("p09", 13) + 0.3, c.t1 - 0.12)   # nach „Stirn“, fertig vor dem Schnitt
    g.arm(t0, "r", "autogramm_r", t1 - t0)
    c.wackel("Gamer_hand_r", 0, t0, t1, 9.0, 9.0)
    n_ = 13
    c.skal("Kind2_kritzel", [(c.t0, 0.001), (t0 - 0.02, 0.001), (t0, 1.0)], ease="linear")
    for k in range(n_):
        ta = t0 + (t1 - t0) * k / n_
        c.skal(f"Kind2_kritzel_s{k}", [(c.t0, 0.001), (ta, 0.001), (ta + (t1 - t0) / n_, 1.0)], ease="linear")
    c.pov.shake = 0.3
    stirn = vorn(KIND2, heading(KIND2, gp), 0.10, 1.41)
    kam = vorn(gp, rg, 0.15, 1.52) - rechts(rg) * 0.04
    c.pov.at(c.t0, kam, stirn + V((0, 0, -0.08)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, kam + (stirn - kam) * 0.06, None, 2.0)


@shot("10a_mutter", "strasse", lambda T: T.S("p10"))
def s10a(c):
    """„Die Mutter ruft die fucking Polizei.“ – Handy am Ohr, böser Blick, das Kind mit Autogramm auf der Stirn grinst."""
    leute(c, ausser=("Kind1", "Kind2", "Mutter", "Typ"), gpos=G_AUTO)
    m = figur(c, "Mutter", MUTTER, heading(MUTTER, G_AUTO), look=kopf("Gamer", G_AUTO), braue="boese", augen="schmal")
    m.arm(c.t0, "l", "telefon", 0.01)
    m.mund(c.t0, "schock", 0.01)
    c.halte("Mutter", "l", "handy", loc=(0.0, -0.035, -0.075), rot=(0, 0, 90))
    figur(c, "Kind2", KIND2, heading(KIND2, G_AUTO), look="cam", mund="grinsen", augen="wach")   # Stirn zur Kamera
    kritzel(c)
    c.pov.shake = 0.35
    mitte = V(((KIND2[0] + MUTTER[0]) / 2, (KIND2[1] + MUTTER[1]) / 2, 1.36))
    c.pov.at(c.t0, (6.3, -2.62, 1.5), mitte, 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (6.3, -2.5, 1.5), None, 1.6)


@shot("10b_refrain", "strasse", lambda T: T.W("p10", 6))
def s10b(c):
    """„Du bist so fucking high.“ – Untersicht, er reißt den Arm hoch: Jubel."""
    g = gamer(c, G_AUTO, 0.0, look="cam", schwank=0.4)
    g.mund(c.t0, "grinsen", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    g.arm(c.t0 + 0.05, "r", "jubel", 0.2)
    c.pov.shake = 0.3
    k = kopf("Gamer", G_AUTO)
    c.pov.at(c.t0, vorn(G_AUTO, 0.0, 1.05, 1.22), k + rechts(0.0) * 0.12 + V((0, 0, 0.1)), 0.01, lens=30)


# ================================================================== KIOSK
@shot("11a_kling", "kiosk", lambda T: T.S("p11"))
def s11a(c):
    """„Im Kiosk …“ – Glöckchen über der Tür bimmelt, die Tür schwingt auf."""
    c.dreh("kiosk_tuer", 2, [(c.t0, 0.0), (c.t0 + 0.05, 0.0), (c.t0 + 0.45, -55.0)], ease="out")
    c.wackel("gloeckchen", 1, c.t0, c.t1 + 0.4, 24.0, 5.0)
    figur(c, "Kassierer", KASS, 0.0, look=(K.TUER[0], K.TUER[1], 1.6))
    tx, ty = K.TUER
    c.pov.shake = 0.3
    c.pov.at(c.t0, (tx + 0.5, ty + 0.95, 1.8), (tx, ty + 0.12, 2.28), 0.01, lens=42)


@shot("11b_starrt", "kiosk", lambda T: T.W("p11", 2))
def s11b(c):
    """„… starrt dich der Kassierer an. Lange. Sehr lange.“ – er beugt sich über die Theke und guckt runter. Und hoch."""
    k = figur(c, "Kassierer", KASS, 0.0, look=kopf("Gamer", G_THEKE), augen="wach")
    k.idle = 0.2
    t_r = c.W("p11", 7)
    t_h = c.W("p11", 8)
    k.bend(t_r - 0.15, (16.0, 0.0), 0.35)
    k.look(t_r - 0.1, (G_THEKE[0], G_THEKE[1] + 0.1, 0.55), 0.3)
    k.eyes(t_r, "riesig", 0.15)
    k.look(t_h + 0.1, kopf("Gamer", G_THEKE), 0.9)
    k.bend(t_h + 0.1, (0.0, 0.0), 0.9)
    k.eyes(t_h + 0.3, "wach", 0.4)
    k.brow(t_h, "sorge", 0.3)
    c.pov.shake = 0.3
    kk = kopf("Kassierer", KASS)
    c.pov.at(c.t0, (G_THEKE[0] + 0.05, G_THEKE[1] + 0.05, 1.62), kk + V((0, 0, -0.1)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (G_THEKE[0] + 0.05, G_THEKE[1] + 0.2, 1.62), None, max(0.5, c.t1 - c.t0), lens=36)


@shot("12_kalt", "kiosk", lambda T: T.S("k01"))
def s12(c):
    """Kassierer: „Junge… ist dir nicht kalt?“ – nah, besorgt."""
    k = figur(c, "Kassierer", KASS, 0.0, look=kopf("Gamer", G_THEKE), braue="sorge", augen="wach")
    k.say(c.S("k01"), c.env("k01"))
    k.bend(c.t0, (6.0, 0.0), 0.01)
    c.pov.shake = 0.25
    kk = kopf("Kassierer", KASS)
    c.pov.at(c.t0, (KASS[0] + 0.1, KASS[1] - 1.05, 1.62), kk, 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, (KASS[0] + 0.1, KASS[1] - 0.95, 1.62), None, 1.6)


@shot("13_hoodie", "kiosk", lambda T: T.S("p12"))
def s13(c):
    """„Kalt? Du hast doch einen Hoodie an. Idiot.“ – über die Theke: er zeigt stolz mit beiden Daumen auf den Hoodie."""
    g = gamer(c, G_THEKE, 180.0, look="cam", schwank=0.3)
    g.brow(c.t0, "skeptisch", 0.01)
    g.mund(c.W("p12", 1), "grinsen", 0.12)
    g.arm(c.W("p12", 1), "beide", "brust_zeigen", 0.2)
    g.look(c.W("p12", 7), (G_THEKE[0] + 0.3, G_THEKE[1] + 1.0, 2.8), 0.15)
    g.mund(c.W("p12", 7), "normal", 0.1)
    g.brow(c.W("p12", 7), "boese", 0.1)
    c.pov.shake = 0.3
    kg = kopf("Gamer", G_THEKE)
    c.pov.at(c.t0, (G_THEKE[0] - 0.05, 1.55, 1.3), kg + V((0, 0, -0.05)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (G_THEKE[0] - 0.05, 1.5, 1.3), None, 1.6)


@shot("14a_dosen", "kiosk", lambda T: T.S("p13"))
def s14a(c):
    """„Du kaufst zwölf Dosen.“ – zwölf Dosen knallen auf die Theke."""
    figur(c, "Kassierer", KASS, 0.0, look=K.DOSEN12, braue="sorge")
    t_d = c.W("p13", 2)
    c.schieb("dosen12", [(c.t0, K.VERSTECK), (t_d - 0.05, K.VERSTECK), (t_d - 0.04, (K.DOSEN12[0], K.DOSEN12[1],
                                                                                    K.DOSEN12[2] + 0.25)),
                         (t_d + 0.08, K.DOSEN12)], ease="in")
    c.pov.stoss(t_d + 0.08, 0.01, 0.3)
    c.pov.shake = 0.25
    d = V(K.DOSEN12)
    c.pov.at(c.t0, d + V((-0.75, -0.55, 0.28)), d + V((0.05, 0.1, 0.05)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, d + V((-0.68, -0.5, 0.26)), None, 1.4)


@shot("14b_rabatt", "kiosk", lambda T: T.W("p13", 4))
def s14b(c):
    """„Er gibt dir Rabatt, wenn du sofort gehst.“ – er schiebt die Dosen hastig rüber, gequältes Grinsen."""
    k = figur(c, "Kassierer", KASS, 0.0, look=kopf("Gamer", G_THEKE), braue="sorge", mund="grinsen")
    k.arm(c.t0, "beide", "schieben", 0.2)
    k.bend(c.t0, (10.0, 0.0), 0.2)
    d0 = V(K.DOSEN12)
    d1 = d0 + V((0.0, -0.32, 0.0))
    c.schieb("dosen12", [(c.t0, tuple(d0)), (c.t0 + 0.1, tuple(d0)), (c.t0 + 0.45, tuple(d1))], ease="out")
    c.pov.shake = 0.3
    kk = kopf("Kassierer", KASS)
    c.pov.at(c.t0, (G_THEKE[0] + 0.35, G_THEKE[1] - 0.25, 1.5), kk + V((0, 0, -0.28)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (G_THEKE[0] + 0.3, G_THEKE[1] - 0.15, 1.5), None, 1.8)


# ================================================================== STRASSE: Polizei, Müllmann, Auflösung
def vor_dem_kiosk(c, ausser=(), pol=(POL1, POL2), menge=None):
    """Alle vor dem Kiosk: Polizei vor ihm, Müllmann links hinter ihm, Passanten drumherum.
    menge: eigene Plätze der Passanten (Totale)."""
    gk = kopf("Gamer", G_KIOSK)
    plaetze = {"Polizist": pol[0], "Polizistin": pol[1], "Muellmann": MUELL, "Oma": (7.35, -1.75),
               "Kind1": (10.85, -1.55), "Kind2": (11.3, -1.2), "Mutter": (11.85, -1.0), "Typ": (6.75, -2.35)}
    plaetze.update({k: v for k, v in (menge or {}).items() if k != "Dackel"})
    out = {}
    for nm, p in plaetze.items():
        if nm in ausser:
            continue
        f = figur(c, nm, p, heading(p, G_KIOSK), look=gk, augen="wach")
        f.idle = 0.5
        out[nm] = f
    if "Polizist" in out:
        out["Polizist"].arm(c.t0, "beide", "verschraenkt", 0.01)
    if "Polizistin" in out:
        out["Polizistin"].arm(c.t0, "beide", "posen", 0.01)
    if "Kind2" in out:
        kritzel(c)
    if "Dackel" not in ausser:
        d = (menge or {}).get("Dackel", (7.0, -2.15))
        c.schieb("dackel", [(c.t0, (d[0], d[1], 0.0))])
        c.dreh("dackel", 2, [(c.t0, heading(d, G_KIOSK))])
    return out


@shot("15a_polizei", "strasse", lambda T: T.S("p14"))
def s15a(c):
    """„Draußen wartet schon die Polizei.“ – Ich-Sicht aus der Kiosktür: zwei Beamte, Arme verschränkt."""
    out = vor_dem_kiosk(c, ausser=("Muellmann",))
    for nm in ("Polizist", "Polizistin"):
        out[nm].brow(c.t0, "boese", 0.01)
    c.pov.shake = 0.4
    mitte = V(((POL1[0] + POL2[0]) / 2, (POL1[1] + POL2[1]) / 2, 1.48))
    c.pov.at(c.t0, (G_KIOSK[0], G_KIOSK[1] + 0.15, 1.62), mitte, 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (G_KIOSK[0], G_KIOSK[1] - 0.05, 1.62), None, 1.4)


@shot("15b_endlich", "strasse", lambda T: T.W("p14", 5))
def s15b(c):
    """„Personenschutz. Endlich.“ – er nickt zufrieden, Grinsen (Dosen im Arm)."""
    vor_dem_kiosk(c, ausser=("Muellmann",))
    g = gamer(c, G_KIOSK, 0.0, look="cam", schwank=0.3)
    g.arm(c.t0, "beide", "dosen_tragen", 0.01)
    c.halte("Gamer", "r", "dosen12")
    g.mund(c.t0, "grinsen", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    g.bend(c.W("p14", 6), (8.0, 0.0), 0.12)
    g.bend(c.W("p14", 6) + 0.2, (0.0, 0.0), 0.2)
    c.pov.shake = 0.3
    k = kopf("Gamer", G_KIOSK)
    c.pov.at(c.t0, (G_KIOSK[0] + 0.15, G_KIOSK[1] - 0.95, 1.68), k, 0.01, lens=34)


@shot("16_blick", "strasse", lambda T: T.S("p15"))
def s16(c):
    """„Die gucken dich an. Dann runter. Dann langsam wieder hoch.“ – beide Beamte synchron: hoch, runter, hoch."""
    out = vor_dem_kiosk(c, ausser=("Muellmann",))
    gk = kopf("Gamer", G_KIOSK)
    knie = V((G_KIOSK[0], G_KIOSK[1] - 0.05, 0.45))
    for nm in ("Polizist", "Polizistin"):
        f = out[nm]
        f.idle = 0.1
        f.look(c.t0, gk, 0.01)
        f.look(c.W("p15", 4), knie, 0.22)
        f.eyes(c.W("p15", 5), "riesig", 0.12)
        f.brow(c.W("p15", 5), "schreck", 0.12)
        f.look(c.W("p15", 6) + 0.1, gk, 1.1)
    c.pov.shake = 0.3
    mitte = V(((POL1[0] + POL2[0]) / 2, (POL1[1] + POL2[1]) / 2, 1.55))
    c.pov.at(c.t0, (G_KIOSK[0], G_KIOSK[1] + 0.12, 1.64), mitte, 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (G_KIOSK[0], G_KIOSK[1] + 0.04, 1.64), None, 2.4)


ALLEIN = ("Polizist", "Polizistin", "Oma", "Kind1", "Kind2", "Mutter", "Typ", "Dackel")


@shot("17a_tipp", "strasse", lambda T: T.S("p16"))
def s17a(c):
    """„Dann tippt dir der Müllmann auf die Schulter.“ – Brusthöhe: Hand auf der Schulter, er dreht sich zum Müllmann."""
    out = vor_dem_kiosk(c, ausser=ALLEIN)
    g = gamer(c, G_KIOSK, 0.0, look=(G_KIOSK[0], -3.0, 1.7), schwank=0.2)
    g.arm(c.t0, "beide", "dosen_tragen", 0.01)
    c.halte("Gamer", "r", "dosen12")
    g.mund(c.t0, "grinsen", 0.01)
    m = out["Muellmann"]
    t1 = c.W("p16", 1)
    m.arm(c.t0, "l", "stehen", 0.01)
    m.arm(t1 - 0.3, "l", "tippen", 0.25)
    c.wackel("Muellmann_hand_l", 0, t1, t1 + 0.5, 12.0, 6.0)
    g.look(t1 + 0.25, kopf("Muellmann", MUELL), 0.3)
    g.mund(t1 + 0.3, "normal", 0.2)
    c.pov.shake = 0.3
    ziel = (kopf("Gamer", G_KIOSK) + kopf("Muellmann", MUELL)) / 2
    c.pov.at(c.t0, (9.5, -2.3, 1.64), ziel, 0.01, lens=50)
    c.pov.at(c.t0 + 0.05, (9.48, -2.2, 1.65), None, 1.6)


@shot("17b_ernst", "strasse", lambda T: T.W("p16", 8))
def s17b(c):
    """„Er lächelt nicht. Zum ersten fucking Mal.“ – Müllmann nah: ernst, kein Grinsen."""
    out = vor_dem_kiosk(c, ausser=ALLEIN)
    m = out["Muellmann"]
    m.idle = 0.1
    m.brow(c.t0, "sorge", 0.01)
    m.mouth_closed = 0.18
    c.pov.shake = 0.2
    km = kopf("Muellmann", MUELL)
    r = heading(MUELL, G_KIOSK)
    c.pov.at(c.t0, vorn(MUELL, r, 0.95, 1.72), km, 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, vorn(MUELL, r, 0.82, 1.72), None, 2.0, lens=40)


@shot("18_hose", "strasse", lambda T: T.S("m01"))
def s18(c):
    """Müllmann: „Junge… deine Hose.“ – leise; erst Blickkontakt, dann ein Blick nach unten, Zeigefinger runter."""
    out = vor_dem_kiosk(c, ausser=ALLEIN)
    m = out["Muellmann"]
    m.idle = 0.1
    m.brow(c.t0, "sorge", 0.01)
    m.say(c.S("m01"), c.env("m01"))
    m.look(c.W("m01", 1) - 0.05, (G_KIOSK[0], G_KIOSK[1], 1.5), 0.3)
    m.arm(c.W("m01", 1) - 0.1, "l", "runter_zeigen", 0.25)
    c.pov.shake = 0.2
    km = kopf("Muellmann", MUELL)
    r = heading(MUELL, G_KIOSK)
    c.pov.at(c.t0, vorn(MUELL, r, 0.85, 1.52), km + V((0, 0, -0.05)), 0.01, lens=32)


@shot("19a_runter", "strasse", lambda T: T.S("p17"))
def s19a(c):
    """„Du guckst runter. Herzchen-Boxershorts.“ – Ich-Sicht: Blick kippt nach unten. Zwölferpack, Herzchen, nackte Beine."""
    vor_dem_kiosk(c, ausser=("Oma", "Kind1", "Kind2", "Mutter", "Typ", "Dackel"))
    g = gamer(c, G_KIOSK, 0.0, look=(G_KIOSK[0], -4.0, 1.6), schwank=0.0)
    g.arm(c.t0, "beide", "stehen", 0.01)
    c.skal("Gamer_kopf", [(c.t0, 0.0)])      # Kopf (mit Kapuze, Brille) liegt hinter der Kamera: weg damit
    c.pov.shake = 0.25
    auge = V((G_KIOSK[0], G_KIOSK[1] - 0.2, 1.68))
    t_r, t_b = c.W("p17", 1), c.W("p17", 3)
    c.pov.at(c.t0, auge, (G_KIOSK[0], -4.0, 1.55), 0.01, lens=24)
    # steil nach unten: Kapuzensaum bis Badelatschen liegen ganz im sicheren Bereich (y ≈ 560…1215 von 1920)
    c.pov.at(t_r, (G_KIOSK[0], G_KIOSK[1] - 0.85, 1.6), (G_KIOSK[0], G_KIOSK[1] - 0.05, 0.37),
             max(0.35, t_b - t_r - 0.05), lens=30)
    c.pov.stoss(t_b, 0.008, 0.4)


TOTALE = {"Oma": (8.05, -2.1), "Dackel": (7.72, -2.3), "Kind1": (10.4, -2.05), "Kind2": (10.75, -1.75),
          "Mutter": (11.0, -1.4), "Typ": (7.85, -1.35)}


@shot("19b_total", "strasse", lambda T: T.W("p17", 4))
def s19b(c):
    """„Tennissocken. Badelatschen.“ – die Totale: er in Herzchen-Boxershorts vor dem Kiosk, alle starren."""
    out = vor_dem_kiosk(c, pol=(POL1_SEITE, POL2_SEITE), menge=TOTALE)
    g = gamer(c, G_KIOSK, 0.0, look="cam", schwank=0.0)
    g.arm(c.t0, "beide", "dosen_tragen", 0.01)
    c.halte("Gamer", "r", "dosen12")
    g.mund(c.t0, "schock", 0.01)
    g.brow(c.t0, "schreck", 0.01)
    c.schieb_rel("Gamer_brille", [(c.t0, (0.0, -0.012, -0.034))])
    g.eyes(c.t0, "riesig", 0.01)
    for nm in ("Kind1", "Kind2"):
        lacht(out[nm], c.t0 + 0.2, c.t1 + 0.5, 8.0, 0.23)
    out["Oma"].mund(c.t0, "schock", 0.01)
    out["Oma"].eyes(c.t0, "riesig", 0.01)
    out["Mutter"].arm(c.t0, "l", "telefon", 0.01)
    out["Typ"].arm(c.t0, "r", "foto", 0.01)
    c.halte("Typ", "r", "handy", loc=(0.0, -0.04, -0.08), rot=FOTO_HANDY)
    c.pov.shake = 0.2
    # Augenhöhe eines Passanten, leicht nach unten: Kapuze bis Badelatschen im sicheren Bereich (y ≈ 500…1210)
    c.pov.at(c.t0, (G_KIOSK[0] + 0.1, -4.25, 1.68), (G_KIOSK[0], G_KIOSK[1], 0.7), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (G_KIOSK[0] + 0.1, -3.85, 1.65), None, max(1.0, c.t1 - c.t0))


@shot("20a_viral", "strasse", lambda T: T.S("p18"), fx=["viral"])
def s20a(c):
    """„Das Foto mit Blitz? Zwei Millionen Aufrufe.“ – der Typ guckt aufs Handy und lacht; im Schnitt: Handy mit Zähler."""
    out = vor_dem_kiosk(c, ausser=("Muellmann",))
    t = out["Typ"]
    t.look(c.t0, (6.75, -2.6, 1.2), 0.01)
    t.arm(c.t0, "r", "handy_schauen", 0.01)
    c.halte("Typ", "r", "handy", loc=(0.0, -0.035, -0.075), rot=(0, 0, 0))
    lacht(t, c.t0 + 0.3, c.t1, 7.0, 0.24)
    c.pov.shake = 0.3
    kt = kopf("Typ", (6.75, -2.35))
    # Ziel etwas rechts vom Kopf: der Typ steht links im Bild, rechts ist Platz für das Handy im Schnitt
    c.pov.at(c.t0, kt + V((0.6, -1.0, 0.0)), kt + V((0.146, 0.087, -0.15)), 0.01, lens=32)


@shot("20b_star", "strasse", lambda T: T.W("p18", 7), fx=["glitzer"])
def s20b(c):
    """„Jetzt bist du wirklich ein fucking Star. Du bist so fucking high.“ – Schock wird Stolz: Hände in die Hüften."""
    vor_dem_kiosk(c, ausser=("Oma", "Kind1", "Kind2", "Mutter", "Typ", "Dackel", "Muellmann"),
                  pol=(POL1_SEITE, POL2_SEITE))
    g = gamer(c, G_KIOSK, 0.0, look="cam", schwank=0.4)
    c.schieb_rel("Gamer_brille", [(c.t0, (0.0, -0.012, -0.034))])
    g.mund(c.t0, "schock", 0.01)
    g.eyes(c.t0, "riesig", 0.01)
    t_w = c.W("p18", 10)
    g.mund(t_w, "grinsen", 0.2)
    g.eyes(t_w, "halb", 0.2)
    g.brow(t_w, "skeptisch", 0.2)
    g.arm(c.W("p18", 12), "beide", "posen", 0.3)
    t_h = c.W("p18", 18)
    g.bend(t_h - 0.05, (-8.0, 0.0), 0.12)
    g.bend(t_h + 0.3, (0.0, 0.0), 0.3)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (G_KIOSK[0] + 0.1, -2.75, 1.32), (G_KIOSK[0], G_KIOSK[1], 0.95), 0.01, lens=22)   # Kapuze unter der Kopfleiste
    c.pov.at(c.t0 + 0.05, (G_KIOSK[0] + 0.08, -2.55, 1.3), None, 3.0)
    c.pov.stoss(t_h, 0.01, 0.5)
