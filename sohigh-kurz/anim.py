"""Animation: Figuren (Blickrichtung, Lippen, Blinzeln, Gesten, Gehen) und POV-Kamera (Handkamera, Blickwechsel).

Alles wird pro Bild als Schlüsselbild eingetragen (dicht, robust). Zeiten in Sekunden der Gesamtzeitleiste.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

FPS = 30


def smooth(a, b, x):
    if b == a:
        return 1.0 if x >= b else 0.0
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def noise1(t, seed, freq=0.5):
    """glattes Rauschen -1..1 (Summe von Sinus mit festen Phasen)."""
    s = 0.0
    for k, (f, a) in enumerate(((1.0, 0.55), (2.13, 0.3), (4.37, 0.15))):
        ph = (seed * 12.9898 + k * 78.233) % (2 * math.pi)
        s += a * math.sin(2 * math.pi * freq * f * t + ph)
    return s


def envelope(wav, sr, fps=FPS):
    """Lautstärke je Bild (0..1) für Lippenbewegung."""
    hop = sr / fps
    n = int(len(wav) / hop) + 1
    out = np.zeros(n)
    for i in range(n):
        a, b = int(i * hop), int((i + 1) * hop)
        seg = wav[a:b]
        if len(seg):
            out[i] = np.sqrt((seg ** 2).mean())
    if out.max() > 0:
        out = out / np.percentile(out[out > 0], 95)
    out = np.clip(out, 0, 1.2)
    # leicht glätten, Mund öffnet schneller als er schließt
    sm = np.zeros_like(out)
    v = 0.0
    for i, x in enumerate(out):
        v = v + (x - v) * (0.75 if x > v else 0.45)
        sm[i] = v
    return sm


# ---------------------------------------------------------------- Posen
# Arme (linke Seite, rechts gespiegelt): (Heben x, Abspreizen, Drehen um den Oberarm, Ellbogen) in Grad
ARM = {  # Schulter: Euler ZXY (erst Drehen um den Oberarm, dann heben, dann abspreizen)
    "stehen": (-6, 6, 0, -14),
    "sitzen": (-30, 8, -25, -60),
    "tisch": (-40, 10, -20, -65),
    "zeigen": (-80, 0, 0, -5),
    "telefon": (-20, 110, 90, -130),
    "liste": (-25, 10, -35, -95),
    "verschraenkt": (-25, 8, -75, -105),
    "bauch": (-10, 5, -70, -95),
    "abwehr": (-40, 25, -30, -100),
    "hand_hoch": (-160, 10, 0, -30),
    "schluessel": (-55, 0, -15, -35),
    "greifen": (-55, 5, -20, -35),
    "kabel": (-160, 15, 0, -20),
    "fenster": (-60, 10, -15, -40),
    "huefte": (-5, 14, 0, -30),
    "schranke": (-47, 10, -12, -26),       # Teil 3: beide Hände auf dem Schrankenbaum (mit Vorbeugen)
    "rudern": (-120, 35, 0, -40),          # Teil 3: nach hinten gerissen, Arme fliegen hoch
    # SO HIGH
    "dose": (-62, 14, -38, -100),          # Dose vor dem Gesicht
    "kopf_schutz": (-168, 32, -8, -112),   # Arme über dem Kopf (Vogelangriff)
    "rennen": (-22, 12, 0, -92),           # Arme angewinkelt beim Rennen
    "winken": (-15, 95, 90, -85),          # Oberarm seitlich raus, Unterarm hoch (wie „telefon“, Ellbogen offener)
    "augen_schutz": (-118, 18, -55, -118), # Unterarm vor den Augen (Sonne)
    "handy_schauen": (-28, 8, -40, -105),  # Handy vor der Brust, Blick drauf
    "tuete": (-8, 12, 0, -20),             # Tüte hängt in der Hand
    # Folge 2
    "klingeln": (-66, 4, 0, -10),          # Arm nach vorn, Finger auf dem Klingelknopf
    "headset": (-110, 70, 60, -140),       # Hände an den Ohrmuscheln (Headset festhalten)
    "schleich": (-48, 16, -32, -98),       # Schleichen: Hände vor der Brust, Unterarme hoch
    "sack": (-25, 12, -20, -135),          # Nikolaus: Hand an der Schulter, hält die Sackkordel
    "faust": (-150, 18, -10, -128),        # Siegerfaust neben dem Kopf
    "stiefel_ohr": (-22, 100, 90, -128),   # Stiefel ans Ohr halten (wie Telefon)
    "essen": (-70, 16, -45, -122),         # Schoko-Nikolaus vor dem Mund
    # Folge 3
    "kreuz_stirn": (-105, 0, -40, -130),   # Bekreuzigen: Hand an die Stirn
    "kreuz_brust": (-46, 6, -58, -122),    # … an die Brust
    "kreuz_gegen": (-50, 0, -90, -115),    # … an die andere Schulter
    "kreuz_selbst": (-82, 26, -18, -148),  # … an die eigene Schulter
    "kreuz_gegen2": (-56, 2, -74, -118),   # S2F1: andere Schulter, weniger weit (breite Oma: Hand sonst im Pulli)
    "queen": (-20, 40, 90, -135),          # königliches Winken: Hand auf Kopfhöhe, Handgelenk dreht
    "foto": (-95, -10, -40, -70),          # Handy aufrecht vor dem rechten Auge (Foto machen; Handy-Drehung FOTO_HANDY)
    "tippen": (-78, 34, -6, -18),          # Arm ausgestreckt zur Schulter des Nachbarn
    "brust_zeigen": (-36, 18, -62, -132),  # mit beiden Daumen auf den eigenen Hoodie zeigen
    "posen": (8, 40, -90, -95),            # Hände in die Hüften (Ellbogen raus)
    "autogramm": (-97, -5, -25, -25),      # Edding-Spitze 0,70 m vor ihm auf 1,41 m (Kinderstirn), 10° vorgebeugt
    "autogramm_l": (-97, 14, -35, -25),    # … 7 cm weiter links (Anfang der Unterschrift)
    "autogramm_r": (-97, -24, -15, -25),   # … 7 cm weiter rechts (Ende)
    "dosen_tragen": (-38, 14, -42, -78),   # Zwölferpack vor dem Bauch
    "schieben": (-66, 12, -12, -24),       # Dosen über die Theke schieben
    "jubel": (-160, -40, 0, -10),          # Arm schräg nach oben gestreckt (Jubel; bei gehobenem Arm heißt ab < 0 „nach außen“)
    "runter_zeigen": (-45, 10, 0, -5),    # Zeigefinger schräg nach unten (deine Hose)
    # Folge 4
    "umarmen": (-78, 12, -80, -80),        # Arme nach vorn und um den anderen herum
    "singen": (-35, 55, 10, -35),          # Arme weit offen, leicht gehoben (Ständchen)
    "hochhalten": (-100, 8, -20, -50),     # etwas auf Kopfhöhe vor sich hochhalten (zeigen)
    "geben": (-62, 6, -10, -30),           # Hand nach vorn ausgestreckt (etwas überreichen)
    "kalender": (-30, 8, -38, -88),        # Adventskalender mit beiden Händen vor dem Bauch
    "pokal": (-145, 4, 0, -30),            # etwas wie einen Pokal über die Schulter hochstemmen (Hand neben dem Kopf)
    # Folge 6
    "hinhalten": (-98, 25, 0, -15),        # Arm gestreckt nach vorn, Hand auf Schulterhöhe, etwas zur Seite (Handy zeigen)
    # Folge 7
    "fluestern": (-96, 2, -46, -136),      # Hand neben dem Mund (Flüstern hinter vorgehaltener Hand)
    "steif": (-8, 34, 0, -4),              # Folge 8: Arme steif vom Körper weg (umarmt werden, erstarrt)
    "zeigen_hinten": (-62, 48, 0, -8),     # Folge 8: Daumen/Arm seitlich nach hinten zeigen (zur Küche)
    "schlurfen": (-26, 5, -8, -24),        # S2F3: Arme hängen schlaff etwas nach vorn (müde schlurfen)
    "zombie_eng": (-79, -12, -70, -12),      # Titelbild Neujahrsmorgen: Arme enger und tiefer, Gesichter daneben bleiben frei
    "zombie": (-84, 6, 0, -12),            # S2F3: Zombie-Arme: beide gerade nach vorn, leicht gebeugt
    "trinken": (-92, 14, -48, -130),       # S2F3: Dose hoch an den Mund (Kopf im Nacken, letzte Tropfen)
    # „Neujahrsmorgen“
    "simba": (-152, 6, 0, -10),            # beide Arme steil nach vorn oben (Dackel in den Himmel halten)
    "zeigzettel": (-62, 26, -4, -66),      # Zettel seitlich vor der Schulter hochhalten (Gesicht bleibt frei)
    "letzte": (-142, 2, -18, -20),         # Dose kopfüber über dem offenen Mund (letzter Tropfen)
    "handy_vor": (-86, -6, -14, -50),       # Handy vor dem Gesicht (Blick durch die eigenen Augen)
    "tragen": (-30, 12, -52, -92),         # beide Unterarme quer vor dem Bauch (Dackel unterm Arm)
    "fegen_o": (-38, 8, -30, -78),         # obere Hand am Besenstiel
    "fegen_u": (-34, 4, -24, -28),         # untere Hand am Besenstiel
    "ausholen": (-172, 24, 0, -38),        # Handtasche über dem Kopf
    "hauen": (-78, 4, -10, -8),            # … und zuschlagen (nach vorn)
    "druecken": (-58, -8, -4, -5),         # Kurzfolge „Schneemann“: Herzmassage, beide Arme gestreckt nach unten-vorn
    "braut": (-34, 10, -6, -62),           # … jemanden auf beiden Unterarmen vor sich her tragen
    "becher": (-20, 2, -14, -66),          # … Becher vor dem Bauch hinhalten
    "moehre_vor": (-104, 51, -2, -40),      # … Möhre eine Armlänge vor dem Gesicht halten
    "abbeissen": (-66, 14, -7, -116),      # … Hand eine Möhrenlänge seitlich vom Mund
    "moehre_nase": (-84, 20, -30, -112),   # … Hand vor der eigenen Nase (hält sich eine Möhre an)
    "gutschein": (-16, 9, -36, -80),       # … großer Gutschein mit beiden Händen vor dem Bauch (Mund bleibt frei)
    "scannen": (-92, 0, 0, -4),            # … Handscanner auf Schulterhöhe ausgestreckt
    "puppe": (-5, 15, 0, -5),              # … steht wie eine Puppe im Karton
    "zettel_tief": (-36, 22, -4, -64),     # … Zettel auf Brusthöhe seitlich zeigen (Gesicht und Mund bleiben frei)
    "klatsch_auf": (-40, 13, -8, -91),     # Vorrat Januar: klatschen, Hände auseinander …
    "klatsch_zu": (-65, -3, -58, -62),     # … und zusammen (regie.klatscht wechselt zwischen beiden)
    "uhr_halten": (-73, 10, -70, -66),     # … Unterarm quer vor der Brust (Armbanduhr zeigen)
    "uhr_tippen": (-103, 19, -95, -49),    # … mit dem Finger der anderen Hand darauf tippen
    "stempel_hoch": (0, 150, -14, -35),    # … Stempel über dem Kopf
    "stempel_zu": (4, 131, -13, -119),     # … und von oben auf die Stirn des anderen (Ellbogen hoch, Oberkörper etwa 34° vorgebeugt)
    "zucken": (-19, 5, 52, -85),           # … Schulterzucken, Hände offen zur Seite
    "leine": (-52, -15, -6, -30),          # … Leine halten, vom Hund nach vorn gezogen
    "streicheln": (-51, -4, -12, -2),      # … Hand nach vorn unten
    "teller": (-34, 0, -3, -55),           # … beide Hände halten eine Scheibe waagerecht vor dem Bauch
    "teller_hoch": (-39, 0, -2, -74),      # … dasselbe auf Brusthöhe
    "drueber_zeigen": (38, 62, 0, -4),     # Kurzfolge „Umtausch“: Arm schräg nach hinten-außen („der da hinten“)
    "zeigen_seite": (-72, 48, 0, -6),      # Weihnachts-Special: Arm schräg nach vorn-außen (zum Folgen-Knopf)
}
# SO HIGH: Augen-Zustände (Augengröße, Höhe für Zukneifen, Lider sichtbar, Pupillengröße)
AUGEN = {
    "halb": (1.0, 1.0, 1.0, 1.0),     # Schlafaugen (Grundzustand des Gamers)
    "auf": (1.2, 1.0, 0.0, 0.8),      # Schreck: Lider weg, Augen groß, Pupillen klein
    "zu": (1.0, 0.25, 1.0, 1.0),      # zugekniffen (Sonne)
    "leer": (1.04, 1.0, 1.0, 0.42),   # leerer Blick: winzige Pupillen
    "wach": (1.0, 1.0, 0.0, 1.0),     # normale Augen ohne Lider
    "riesig": (1.38, 1.0, 0.0, 0.55), # Folge 3: Schock (sehr groß, winzige Pupillen)
    "schmal": (1.0, 0.45, 1.0, 1.0),  # Folge 3: misstrauisch zusammengekniffen
    "hundeblick": (1.25, 1.0, 0.0, 1.45),  # Folge 4: große Augen, riesige Pupillen (traurig, Mitleid)
}
# Folge 3: Mundformen (normal = sprechender Mund; grinsen und schock an eigenen Drehpunkten, nur bei gesicht=True)
MUNDFORM = {"normal": (1.0, 0.0, 0.0), "grinsen": (0.0, 1.0, 0.0), "schock": (0.0, 0.0, 1.0)}
BRAUE = {  # (Neigung innen, Höhe)
    "neutral": (0, 0.0),
    "boese": (16, -0.006),
    "sorge": (-14, 0.006),
    "schreck": (-6, 0.014),
    "skeptisch": (10, 0.0),
}


class Actor:
    def __init__(self, names, seated=False, seed=1):
        O = bpy.data.objects

        def get(v):
            return [O[x] for x in v] if isinstance(v, list) else O[v]
        self.o = {k: get(v) for k, v in names.items()}
        self.brow_z0 = [bp.location.z for bp in self.o["brauen"]]
        self.o.setdefault("lider", [])
        for s_ in ("l", "r"):
            self.o[f"schulter_{s_}"].rotation_mode = "ZXY"
        self.becken_z0 = self.o["becken"].location.z
        self.seated = seated
        self.seed = seed
        self.tracks = []          # (t0, t1, fn) Ebenen
        self.looks = []           # (t, target|None, dauer)
        self.arms = {"l": [], "r": []}  # (t, pose, dauer)
        self.brows = []           # (t, name, dauer)
        self.speech = []          # (t0, env array)
        self.moves = []           # (t0, t1, p0, p1, gehen)
        self.extra = []           # (fn) beliebige Zusatzfunktionen fn(self, t)
        self.base_pos = None
        self.follow = None        # fn(t) -> Vector: Versatz (z. B. fahrendes Auto)
        self.drehen = None        # Folge 6: fn(t) -> Grad, zusätzliche Drehung um Z (Karussell)
        self.base_rot = 0.0
        self.blink_off = False
        self.mouth_closed = 0.3
        self.idle = 1.0
        self.lean = []            # (t, (x, z) Grad, dauer) Oberkörper
        self.augen = [(-1e9, "halb", 0.0)]   # SO HIGH: (t, Zustand, dauer)
        self.gang = 1.0           # 1 = gehen, ~1,8 = rennen (Schrittfrequenz und Ausschlag)
        self.schwank = 0.0        # Grad: träges Schwanken des Oberkörpers (müde/high)
        self.mundformen = [(-1e9, "normal", 0.0)]   # Folge 3: (t, Form, dauer)
        self.kipps = [(-1e9, (0.0, 0.0), 0.0)]      # Folge 4: Neigung der ganzen Figur (x, y) in Grad (liegen)
        self.zwinker = []         # Folge 7: (t0, t1, Auge 0|1) ein Auge zu (Zwinkern)
        rest = "sitzen" if seated else "stehen"
        for s in ("l", "r"):
            self.arms[s].append((-1e9, rest, 0.0))
        self.brows.append((-1e9, "neutral", 0.0))
        self.lean.append((-1e9, (0.0, 0.0), 0.0))
        self.looks.append((-1e9, None, 0.0))

    # ---- Planung
    def place(self, pos, rot):
        self.base_pos = Vector(pos)
        self.base_rot = rot
        r = self.o["root"]
        r.location = self.base_pos
        r.rotation_euler = (0, 0, math.radians(rot))
        bpy.context.view_layer.update()
        self.head_local = r.matrix_world.inverted() @ self.o["kopf"].matrix_world.translation + Vector((0, 0, 0.15))

    def look(self, t, target, dur=0.35):
        """target: Weltpunkt, 'cam' oder None (geradeaus)."""
        self.looks.append((t, target, dur))

    def arm(self, t, side, pose, dur=0.4):
        for s in (("l", "r") if side == "beide" else (side,)):
            self.arms[s].append((t, pose, dur))

    def brow(self, t, name, dur=0.25):
        self.brows.append((t, name, dur))

    def say(self, t0, env):
        self.speech.append((t0, env))

    def move(self, t0, t1, p1, walk=True, rot=None):
        self.moves.append((t0, t1, None, Vector(p1), walk, rot))

    def bend(self, t, xz, dur=0.4):
        self.lean.append((t, xz, dur))

    def eyes(self, t, state, dur=0.12):
        self.augen.append((t, state, dur))

    def kipp(self, t, xy, dur=0.4):
        """Folge 4: ganze Figur um die Füße neigen (x = −90: liegt auf dem Rücken, Kopf nach +Y vor der Drehung)."""
        self.kipps.append((t, xy, dur))

    def mund(self, t, form, dur=0.1):
        """Folge 3: Mundform umschalten (normal / grinsen / schock)."""
        self.mundformen.append((t, form, dur))

    # ---- Auswertung
    @staticmethod
    def _blend_list(lst, t, value_of, mix):
        lst = sorted(lst, key=lambda e: e[0])
        cur = value_of(lst[0])
        for e in lst[1:]:
            if t < e[0]:
                break
            w = smooth(e[0], e[0] + max(e[2], 1e-3), t)
            cur = mix(cur, value_of(e), w)
        return cur

    def pose_at(self, t, cam_pos):
        o = self.o
        # Position / Gehen
        pos = Vector(self.base_pos)
        rot = self.base_rot
        walking = 0.0
        for (t0, t1, _p0, p1, walk, r1) in sorted(self.moves, key=lambda m: m[0]):
            if t >= t0:
                w = smooth(t0, t1, t) if walk else smooth(t0, t1, t)
                p0 = pos.copy()
                pos = p0.lerp(p1, w)
                if r1 is not None:
                    rot = rot + (r1 - rot) * smooth(t0, t0 + min(0.4, t1 - t0), t)
                if walk and t0 <= t <= t1:
                    walking = min(smooth(t0, t0 + 0.2, t), 1 - smooth(t1 - 0.2, t1, t))
        if self.follow is not None:
            pos = pos + self.follow(t)
        if self.drehen is not None:
            rot = rot + self.drehen(t)
        o["root"].location = pos
        kx, ky = self._blend_list(self.kipps, t, lambda e: e[1],
                                  lambda a, b, w: (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w))
        o["root"].rotation_euler = (math.radians(kx), math.radians(ky), math.radians(rot))
        # Blick
        yaw = pitch = 0.0

        def look_val(e):
            tgt = e[1]
            if tgt is None:
                return (0.0, 0.0)
            p = Vector(cam_pos) if tgt == "cam" else Vector(tgt) + (self.follow(t) if self.follow else Vector())
            # in Wurzelraum der Figur
            ca, sa = math.cos(math.radians(-rot)), math.sin(math.radians(-rot))
            d = p - pos
            lx, ly = d.x * ca - d.y * sa, d.x * sa + d.y * ca
            v = Vector((lx, ly, d.z)) - self.head_local
            yw = math.degrees(math.atan2(v.x, -v.y))
            pt = -math.degrees(math.atan2(v.z, math.hypot(v.x, v.y)))
            return (max(-110, min(110, yw)), max(-35, min(35, pt)))
        yaw, pitch = self._blend_list(self.looks, t, look_val,
                                      lambda a, b, w: (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w))
        # Sprechen: Mund + kleines Nicken
        talk = 0.0
        for (t0, env) in self.speech:
            i = int(round((t - t0) * FPS))
            if 0 <= i < len(env):
                talk = max(talk, float(env[i]))
        idle = self.idle
        nx = noise1(t, self.seed, 0.23) * idle
        ny = noise1(t, self.seed + 5, 0.17) * idle
        yaw += 3.0 * nx
        pitch += 2.0 * ny - 2.5 * talk * (0.5 + 0.5 * math.sin(t * 9.0 + self.seed))
        lean_x, lean_z, lean_y = self._blend_list(       # (x vor/zurück, z drehen[, y seitlich]) – „In dieser Stadt“
            self.lean, t, lambda e: tuple(e[1]) + (0.0,) * (3 - len(e[1])),
            lambda a, b, w: tuple(a[i] + (b[i] - a[i]) * w for i in range(3)))
        # Verteilung: Rumpf 20 %, Hals 30 %, Kopf 50 %
        breath = 0.8 * math.sin(2 * math.pi * 0.27 * t + self.seed)
        sw = self.schwank * noise1(t, self.seed + 11, 0.3)
        o["torso"].rotation_euler = (math.radians(0.2 * pitch * 0.2 + breath * 0.5 + lean_x), math.radians(sw + lean_y),
                                     math.radians(0.2 * yaw + lean_z))
        o["hals"].rotation_euler = (math.radians(0.4 * pitch), 0, math.radians(0.3 * yaw))
        o["kopf"].rotation_euler = (math.radians(0.6 * pitch), math.radians(1.5 * nx), math.radians(0.5 * yaw))
        # Pupillen leicht in Blickrichtung
        for pp in o["pupillen"]:
            pp.location.x = max(-0.012, min(0.012, -yaw * 0.0002))
            pp.location.z = -0.004 + max(-0.008, min(0.008, -pitch * 0.0003))
        # Mund (Folge 3: Formen überblenden; die gerade nicht gezeigte Form schrumpft auf fast 0)
        m = self.mouth_closed + (1.05 - self.mouth_closed) * min(1.0, talk)
        wn, wg, ws = self._blend_list(self.mundformen, t, lambda e: MUNDFORM[e[1]],
                                      lambda a, b, w: tuple(x + (y - x) * w for x, y in zip(a, b)))
        if "mund_grinsen" not in o:
            wn = 1.0
        kn = max(0.001, wn)
        o["mund"].scale = ((1.0 - 0.12 * min(1.0, talk)) * kn, kn, m * kn)
        if "mund_grinsen" in o:
            kg = max(0.001, wg)
            o["mund_grinsen"].scale = (kg, kg, kg * (0.88 + 0.3 * min(1.0, talk)))
            kz = max(0.001, ws)
            o["mund_schock"].scale = (kz * (1.0 - 0.1 * min(1.0, talk)), kz, kz * (0.9 + 0.3 * min(1.0, talk)))
        # Blinzeln
        blink = 1.0
        if not self.blink_off:
            period = 2.6 + 1.7 * ((self.seed * 0.37) % 1)
            ph = (t + self.seed * 0.71) % period
            if ph < 0.13:
                blink = 0.1 + 0.9 * abs(ph - 0.065) / 0.065
        es, ez, lid, pup = self._blend_list(self.augen, t, lambda e: AUGEN[e[1]],
                                            lambda a, b, w: tuple(x + (y - x) * w for x, y in zip(a, b)))
        wz = [1.0] * max(len(o["augen"]), len(o["pupillen"]))
        for z0, z1, kk in self.zwinker:
            if z0 <= t <= z1 and kk < len(wz):
                w = max(0.0, min(1.0, (t - z0) / 0.07, (z1 - t) / 0.07))
                wz[kk] = min(wz[kk], 1.0 - 0.9 * w)
        for k, e in enumerate(o["augen"]):
            e.scale = (es, 1, es * ez * blink * wz[k])
        for lp in o["lider"]:
            k = max(0.001, lid)
            lp.scale = (k, k, k)
        for k, pp in enumerate(o["pupillen"]):
            pp.scale = (pup, 1, pup * wz[k])
        # Brauen
        bt, bz = self._blend_list(self.brows, t, lambda e: BRAUE[e[1]],
                                  lambda a, b, w: (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w))
        for k, bp in enumerate(o["brauen"]):
            sx = 1 if k == 0 else -1
            bp.rotation_euler[1] = math.radians(-sx * bt)
            bp.location.z = self.brow_z0[k] + bz + 0.004 * talk
        # Arme
        for s, sx in (("l", 1), ("r", -1)):
            a = self._blend_list(self.arms[s], t, lambda e: ARM[e[1]],
                                 lambda a_, b_, w: tuple(x + (y - x) * w for x, y in zip(a_, b_)))
            sxr, ab, sz, el = a
            if walking > 0:
                ph = 2 * math.pi * 1.9 * self.gang * t + (0 if s == "l" else math.pi)
                sxr += walking * 28 * self.gang * math.sin(ph)
                el += walking * -25 * self.gang
            o[f"schulter_{s}"].rotation_euler = (math.radians(sxr), math.radians(-sx * ab), math.radians(sx * sz))
            o[f"ellbogen_{s}"].rotation_euler = (math.radians(el), 0, 0)
        # Beine beim Gehen
        if not self.seated:
            ph = 2 * math.pi * 1.9 * self.gang * t
            for s, off in (("l", 0), ("r", math.pi)):
                hip = walking * 26 * min(1.6, self.gang) * math.sin(ph + off)
                knee = walking * 38 * min(1.8, self.gang) * max(0.0, math.sin(ph + off + 1.3))
                o[f"huefte_{s}"].rotation_euler = (math.radians(-hip), 0, 0)
                o[f"knie_{s}"].rotation_euler = (math.radians(knee), 0, 0)
            o["becken"].location.z = self.becken_z0 + walking * 0.025 * self.gang * abs(math.sin(ph))
        for fn in self.extra:
            fn(self, t)

    def keys(self, f):
        o = self.o
        for k in ("torso", "hals", "kopf", "schulter_l", "schulter_r", "ellbogen_l", "ellbogen_r", "huefte_l", "huefte_r",
                  "knie_l", "knie_r", "root"):
            o[k].keyframe_insert("rotation_euler", frame=f)
        o["root"].keyframe_insert("location", frame=f)
        o["becken"].keyframe_insert("location", frame=f)
        o["mund"].keyframe_insert("scale", frame=f)
        for k in ("mund_grinsen", "mund_schock"):
            if k in o:
                o[k].keyframe_insert("scale", frame=f)
        for e in o["augen"]:
            e.keyframe_insert("scale", frame=f)
        for pp in o["pupillen"]:
            pp.keyframe_insert("location", frame=f)
            pp.keyframe_insert("scale", frame=f)
        for lp in o["lider"]:
            lp.keyframe_insert("scale", frame=f)
        for bp in o["brauen"]:
            bp.keyframe_insert("rotation_euler", frame=f)
            bp.keyframe_insert("location", frame=f)


class POV:
    """Ich-Kamera: Position/Blickziel über die Zeit, Handkamera-Wackeln, Atmen, Laufen."""

    def __init__(self, cam, seed=3):
        self.cam = cam
        self.keys_pos = []   # (t, pos, dur)
        self.keys_tgt = []
        self.keys_lens = []
        self.shake = 1.0
        self.run = []        # (t0, t1)
        self.seed = seed
        self.roll = []       # (t, grad, dur)
        self.linear = False  # True: Position gleichmäßig (Laufen)
        self.follow = None   # fn(t) -> Vector: Versatz (fahrendes Auto)
        self.stoesse = []    # (t, amp in m, dauer): Ruck/Aufprall, abklingendes Rütteln

    def stoss(self, t, amp=0.03, dur=0.6):
        self.stoesse.append((t, amp, dur))

    def at(self, t, pos=None, target=None, dur=0.6, lens=None):
        if pos is not None:
            self.keys_pos.append((t, Vector(pos), dur))
        if target is not None:
            self.keys_tgt.append((t, Vector(target), dur))
        if lens is not None:
            self.keys_lens.append((t, lens, dur))

    def tilt(self, t, deg, dur=0.4):
        self.roll.append((t, deg, dur))

    def _val(self, lst, t, default, linear=False):
        lst = sorted(lst, key=lambda e: e[0])
        if not lst:
            return default
        cur = lst[0][1]
        for e in lst[1:]:
            if t < e[0]:
                break
            if linear:
                w = min(1.0, max(0.0, (t - e[0]) / max(e[2], 1e-3)))
            else:
                w = smooth(e[0], e[0] + max(e[2], 1e-3), t)
            cur = cur.lerp(e[1], w) if hasattr(cur, "lerp") else cur + (e[1] - cur) * w
        return cur

    def pose_at(self, t):
        p = self._val(self.keys_pos, t, self.cam.location.copy(), self.linear)
        g = self._val(self.keys_tgt, t, p + Vector((0, 1, 0)), self.linear)
        if self.follow is not None:
            off = self.follow(t)
            p, g = p + off, g + off
        lens = self._val(self.keys_lens, t, self.cam.data.lens)
        run = 0.0
        for (t0, t1) in self.run:
            run = max(run, min(smooth(t0, t0 + 0.3, t), 1 - smooth(t1 - 0.3, t1, t)))
        sh = self.shake
        p = p + Vector((0.004 * noise1(t, self.seed, 0.4) * sh, 0.004 * noise1(t, self.seed + 2, 0.35) * sh,
                        0.003 * math.sin(2 * math.pi * 0.27 * t) * sh))
        if run > 0:
            p = p + Vector((0.025 * math.sin(2 * math.pi * 1.5 * t) * run, 0, 0.04 * abs(math.sin(2 * math.pi * 1.5 * t))
                            * run))
        ruck = 0.0
        for (t0, amp, dur) in self.stoesse:
            if t0 <= t < t0 + dur:
                u = t - t0
                k = amp * math.exp(-u / (0.3 * dur))
                p = p + Vector((0.7 * k * math.sin(2 * math.pi * 13 * u), 0.5 * k * math.sin(2 * math.pi * 9 * u + 1.0),
                                k * math.sin(2 * math.pi * 11 * u + 0.5)))
                g = g + Vector((0.0, 0.0, 3.0 * k * math.sin(2 * math.pi * 8 * u + 0.3)))
                ruck += 60.0 * k * math.sin(2 * math.pi * 7 * u)
        d = g - p
        q = d.to_track_quat("-Z", "Y")
        e = q.to_euler()
        e.rotate_axis("X", math.radians(0.5 * noise1(t, self.seed + 7, 0.5) * sh))
        e.rotate_axis("Y", math.radians(0.6 * noise1(t, self.seed + 9, 0.45) * sh))
        roll = 0.0
        if self.roll:
            roll = self._val([(e_[0], e_[1], e_[2]) for e_ in self.roll], t, 0.0)
        e.rotate_axis("Z", math.radians(roll + ruck + 2.5 * run * math.sin(2 * math.pi * 0.75 * t)))
        self.cam.location = p
        self.cam.rotation_euler = e
        self.cam.data.lens = lens

    def keys(self, f):
        self.cam.keyframe_insert("location", frame=f)
        self.cam.keyframe_insert("rotation_euler", frame=f)
        self.cam.data.keyframe_insert("lens", frame=f)
