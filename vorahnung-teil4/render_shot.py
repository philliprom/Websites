"""Eine Einstellung rendern.

  EGL_PLATFORM=surfaceless bl/bin/python render_shot.py <shot-id|alle|liste> <base-ordner> <frames-ordner> [test]

test: nur 3 Bilder (Anfang, Mitte, Ende) in halber Auflösung -> <frames-ordner>/test_<shot>_*.png
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
from mathutils import Vector  # noqa: E402

import anim as AN  # noqa: E402
import set_hof as HOF  # noqa: E402
import shots as SH  # noqa: E402
import toon as T  # noqa: E402

FPS = AN.FPS
TL = json.load(open(os.path.join(HERE, "timeline.json")))
LINE = {l["id"]: l for l in TL["lines"]}
SETLOOK = {
    "strasse": dict(bg="#9aa4b0", light=(0.3, -0.4, 0.85), shadow=0.3),
    "turnhalle": dict(bg="#3e4754", light=(0.05, -0.75, 0.65), shadow=0.42),
    "halle": dict(bg="#10141b", light=(0.25, 0.55, 0.8), shadow=0.38),
    "hof": dict(bg="#7f8996", light=(0.2, -0.3, 0.9), shadow=0.25),
    "auto": dict(bg="#b9c4cf", light=(0.3, -0.4, 0.85), shadow=0.3),
    "klasse": dict(bg="#bcd9ee", light=(-0.75, -0.25, 0.62), shadow=0.32),
    "flur": dict(bg="#d8d4cc", light=(0.35, -0.2, 0.9), shadow=0.3),
    "keller": dict(bg="#151515", light=(0.1, 0.25, 0.95), shadow=0.42),
    "geraete": dict(bg="#10141b", light=(0.25, 0.55, 0.8), shadow=0.38),
    "flur5": dict(bg="#d8d4cc", light=(0.35, -0.2, 0.9), shadow=0.3),
    "klasse5": dict(bg="#bcd9ee", light=(-0.75, -0.25, 0.62), shadow=0.32),
    "nacht": dict(bg="#1c2433", light=(-0.75, -0.25, 0.62), shadow=0.45),
    "bus": dict(bg="#a9cbe8", light=(-0.5, -0.4, 0.75), shadow=0.35, cavity=True),
    "bahn": dict(bg="#a9cbe8", light=(0.45, -0.5, 0.72), shadow=0.35, cavity=True),
    "schule": dict(bg="#a9cbe8", light=(-0.5, -0.4, 0.75), shadow=0.35, cavity=True),
}
BLINK_AN, BLINK_AUS = (1.0, 0.07, 0.04), (0.16, 0.035, 0.03)


class Times:
    def S(self, i):
        return LINE[i]["start"]

    def E(self, i):
        return LINE[i]["end"]

    def buzz(self, n, zweite=False):
        """Zeitpunkt der Vibration zu Regel n (zweite=True: zweite Nachricht mit derselben Nummer, Teil 5)."""
        ev = [e["t"] for e in TL["events"] if e["kind"] == "buzz" and e.get("regel") == n
              and bool(e.get("zweite")) == zweite]
        return ev[0]

    def ev(self, kind):
        """Zeitpunkt eines Ereignisses aus der Zeitleiste (Teil 2: schranke_v, handbremse, zug1 …)."""
        return [e["t"] for e in TL["events"] if e["kind"] == kind][0]

    def W(self, i, k):
        """Beginn des k-ten Worts (0-basiert) einer Zeile; ohne Wortzeiten anteilig geschätzt."""
        l = LINE[i]
        ws = l.get("words") or []
        if k < len(ws):
            return l["start"] + ws[k][0]
        n = max(1, len(l["sub"].split()))
        return l["start"] + l["dur"] * k / n


def shot_times():
    tm = Times()
    # nach Startzeit sortieren, nicht nach der Reihenfolge in shots.py (sonst läuft eine weiter unten
    # definierte Einstellung bis zum Start der nächsten in der Datei und überschreibt andere Bilder)
    st = sorted(((max(0.0, s["start"](tm)), k, s) for k, s in enumerate(SH.SHOTS)), key=lambda x: (x[0], x[1]))
    out = []
    for k, (a, _, s) in enumerate(st):
        t1 = st[k + 1][0] if k + 1 < len(st) else TL["total"]
        out.append((s, a, t1))
    return out


class Ctx(Times):
    def __init__(self, shot, t0, t1, allt):
        self.id = shot["id"]
        self.set = shot["set"]
        self.t0, self.t1 = t0, t1
        self._all = {s["id"]: (a, b) for s, a, b in allt}
        self.a = {}
        self.pov = None
        self.phone_plan = None
        self.list_prop = False
        self.phone_prop = None
        self._env = {}
        self.props = []
        self.auto_fn = None       # Teil 2: fn(t) -> Weltlage von blaues_auto
        self.auto_nick = None     # fn(t) -> Grad um X (Bremsnicken)
        self.mitfahrer = []       # Figuren, die mit dem Auto mitfahren (Positionen relativ zum Auto)
        self.pov_im_auto = False
        self.blink = None         # fn(t) -> bool: Blinklichter (Andreaskreuz) aktiv
        self.schranke_licht = None
        self.flare = {}           # {"zug1": Stärke}: Lichtsterne vor den Spitzenlichtern
        self.uhr = None           # "0818": Textur des Displays im Auto
        self.uhr_wechsel = None   # (t, "0821"): Display springt um
        self.finnhand = False     # Finns Hand an der Handbremse sichtbar
        self.jeder_frame = []     # Teil 3: fn(t, f) je Bild (Draht, Funken, Lichtbögen: effekte.py)
        self.mat_fn = {}          # {Materialname: fn(t) -> lineares RGB}: Farbe je Bild (z. B. platzende Lampen)
        self.leuchten = None      # fn(t) -> [(punkt, art, stärke)]: zusätzliche Lichtscheine (glanz.py)

    def loc_fn(self, name, fn):
        """Objekt folgt fn(t) -> (x, y, z)."""
        self.props.append(("locfn", name, None, fn, None))

    def rot_fn(self, name, achse, fn):
        """Objekt dreht nach fn(t) -> Grad um achse."""
        self.props.append(("rotfn", name, achse, fn, None))

    def shot_start(self, sid):
        return self._all[sid][0]

    def env(self, i):
        if i not in self._env:
            p = os.path.join(HERE, "tts_cache", "trim", f"{i}.wav")
            if not os.path.exists(p):      # Probe ohne Stimmen: Mund bleibt zu
                import numpy as np
                self._env[i] = np.zeros(int(LINE[i]["dur"] * FPS) + 2 if i in LINE else 2)
            else:
                w, sr = sf.read(p, dtype="float32")
                self._env[i] = AN.envelope(w, sr)
        return self._env[i]

    def phone(self, state, raise_at=None, lower_at=None, low=False, nah=None):
        self.phone_plan = dict(state=state, raise_at=raise_at, lower_at=lower_at, low=low, nah=nah)

    def dreh(self, name, achse, keys, ease="inout"):
        """Teil 5: Objekt (Drehpunkt) drehen. achse 0/1/2 = X/Y/Z, keys = [(t, grad), …] (linear interpoliert,
        je Abschnitt mit Ease); ein einzelner Schlüssel = fester Wert für die ganze Einstellung."""
        self.props.append(("rot", name, achse, sorted(keys), ease))

    def schieb(self, name, keys, ease="inout"):
        """Teil 5: Objekt verschieben, keys = [(t, (x, y, z)), …]."""
        self.props.append(("loc", name, None, sorted(keys, key=lambda k: k[0]), ease))

    def wackel(self, name, achse, t0, t1, amp, freq=11.0):
        """Teil 5: rütteln (Tür/Stuhl), amp in Grad um achse, zwischen t0 und t1."""
        self.props.append(("wackel", name, achse, (t0, t1, amp, freq), None))


AMPEL = {"rot": ("rot",), "rotgelb": ("rot", "gelb"), "gruen": ("gruen",)}   # deutsche Folge: rot, rot-gelb, grün
AMPEL_AN = {"rot": (1.0, 0.04, 0.03), "gelb": (1.0, 0.62, 0.0), "gruen": (0.1, 0.95, 0.3)}
AMPEL_AUS = {"rot": (0.14, 0.02, 0.02), "gelb": (0.1, 0.08, 0.01), "gruen": (0.01, 0.07, 0.03)}


def car_y_fn(allt):
    """y-Position des blauen Autos über die Zeit: anfahren, Stadttempo, Bremsen bis zur Haltelinie der roten Ampel."""
    starts = {s["id"].split("_", 1)[1]: a for s, a, b in allt}   # ohne Nummer, damit Umnummerieren nichts bricht
    t_go = starts["anschnallen"] + 0.9
    t_stop = starts["finger_weg"] - 0.4
    y0, y1 = 0.0, HOF.STOP_Y
    ta, td = 2.5, 4.5
    dur = t_stop - t_go
    v = (y1 - y0) / (dur - (ta + td) / 2)

    def y(t):
        if t <= t_go:
            return y0
        if t >= t_stop:
            return y1
        u = t - t_go
        if u < ta:
            return y0 + 0.5 * v / ta * u * u
        if u < dur - td:
            return y0 + 0.5 * v * ta + v * (u - ta)
        r = dur - u
        return y1 - 0.5 * v / td * r * r
    return y, v


def hand_nah(plan, t):
    """Teil 4: Finn holt das Handy näher heran (plan["nah"] = (ab_zeit, hoch, näher) in Kamerakoordinaten)."""
    nah = plan.get("nah") if plan else None
    if not nah:
        return 0.0, 0.0
    k = AN.smooth(nah[0], nah[0] + 0.55, t)
    return nah[1] * k, nah[2] * k


def hand_offset(plan, t, t0):
    """y-Versatz des Hand-Rigs (0 = Handy im Bild, -0.6 = weg)."""
    hidden, shown = -0.6, (-0.07 if plan and plan.get("low") else 0.0)
    if plan is None:
        return hidden
    st = plan["state"]
    ra, lo = plan["raise_at"], plan["lower_at"]
    if st is None and lo is None:
        return hidden
    v = shown
    if ra is not None:
        v = hidden + (shown - hidden) * AN.smooth(ra, ra + 0.35, t)
    if lo is not None:
        v = v + (hidden - v) * AN.smooth(lo, lo + 0.35, t)
    return v


def prop_wert(keys, t, ease):
    """Wert aus [(t, v), …] zur Zeit t (v: Zahl oder Tupel), je Abschnitt geglättet (inout), beschleunigt (in, fallen)
    oder abbremsend (out)."""
    if len(keys) == 1 or t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            u = (t - ta) / max(tb - ta, 1e-4)
            if ease == "in":
                u = u * u
            elif ease == "out":
                u = 1 - (1 - u) ** 2
            elif ease == "inout":
                u = u * u * (3 - 2 * u)
            if isinstance(va, (int, float)):
                return va + (vb - va) * u
            return tuple(a + (b - a) * u for a, b in zip(va, vb))
    return keys[-1][1]


def _tex_setzen(m, datei):
    img = bpy.data.images.load(os.path.join(HERE, "assets", datei), check_existing=True)
    nt = m.node_tree
    tn = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
    if tn is None:
        tn = nt.nodes.new("ShaderNodeTexImage")
        bsdf = nt.nodes.get("Principled BSDF")
        if bsdf:
            nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
    tn.image = img
    nt.nodes.active = tn


AK = [(4.95, SH.BA.SCHRANKE_S - 0.9), (-4.95, SH.BA.SCHRANKE_S - 0.9), (-4.95, SH.BA.SCHRANKE_N + 0.9),
      (4.95, SH.BA.SCHRANKE_N + 0.9)]


def lichtquellen(c, O, t):
    """(Weltpunkt, Leuchtrichtung oder None, Art, Stärke) aller Lampen, die gerade leuchten."""
    q = []
    for z in ("zug1", "zug2"):
        zo = O.get(z)
        k = (c.flare or {}).get(z, 0.0)
        k = k(t) if callable(k) else k
        if zo is None or k <= 0:
            continue
        M = zo.matrix_world
        fwd = (M.to_3x3() @ Vector((1.0, 0.0, 0.0))).normalized()
        for loc, g in (((0.12, -0.95, 1.3), 1.0), ((0.12, 0.95, 1.3), 1.0), ((-1.22, 0.0, 4.15), 0.7)):
            q.append((M @ Vector(loc), fwd, "zug", k * g))
    if "Blink_a" in bpy.data.materials and c.blink is not None and c.blink(t):
        ph = int(t * 2.0) % 2
        for (x, y) in AK:
            for sy in (-1, 1):
                for k_, sx in enumerate((-1, 1)):
                    if k_ == ph:
                        q.append((Vector((x + sx * 0.27, y + sy * 0.24, 2.25)), Vector((0.0, sy, 0.0)), "rot", 1.0))
    if c.schranke_licht is not None and c.schranke_licht(t):
        for nm, d in (("schranke_s_r", -1), ("schranke_s_l", 1), ("schranke_n_r", -1), ("schranke_n_l", 1)):
            ob = O.get(nm)
            if ob is None:
                continue
            if nm == "schranke_s_l" and "SchrankeLicht_sl" in c.mat_fn and \
                    c.mat_fn["SchrankeLicht_sl"](t)[1] < 0.06 and c.mat_fn["SchrankeLicht_sl"](t)[0] < 0.5:
                continue                     # Teil 3: Lampen dieses Baums sind geplatzt
            for a in (1.0, 2.3, 3.6):
                q.append((ob.matrix_world @ Vector((d * a, 0.0, 0.17)), None, "lampe", 1.0))
    if c.leuchten is not None:
        for p, art, k in c.leuchten(t):
            q.append((Vector(tuple(float(v) for v in p)), None, art, k))
    return q


def sichtbar(sc, dg, von, nach):
    """Freie Sicht von der Kamera zur Lampe? Autoscheiben zählen nicht."""
    d = nach - von
    rest = d.length
    if rest < 1e-3:
        return True
    rich = d / rest
    p = von.copy()
    for _ in range(5):
        hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, p, rich, distance=max(0.0, rest - 0.06))
        if not hit:
            return True
        if ob is not None and "glas" in ob.name.lower():
            schritt = (loc - p).length + 0.01
            p = loc + rich * 0.01
            rest -= schritt
            if rest <= 0.06:
                return True
            continue
        return False
    return True


def glanz_bild(c, O, sc, cam, t):
    """Lichtschein-Liste für das aktuelle Bild (nach sc.frame_set)."""
    from bpy_extras.object_utils import world_to_camera_view
    import glanz as GL
    q = lichtquellen(c, O, t)
    if not q:
        return []
    dg = bpy.context.evaluated_depsgraph_get()
    cpos = cam.matrix_world.translation.copy()
    out = []
    for p, rich, art, k in q:
        co = world_to_camera_view(sc, cam, p)
        if co.z <= 0.05 or not (-0.25 < co.x < 1.25 and -0.25 < co.y < 1.25):
            continue
        zur = cpos - p
        d = zur.length
        f = 1.0
        if rich is not None:
            f = rich.dot(zur.normalized())
            if f <= 0.05:
                continue
            f = f ** (1.5 if art == "zug" else 1.0)
        if not sichtbar(sc, dg, cpos, p):
            continue
        s = k * f * GL.staerke(d)
        out.append([round(co.x, 4), round(1.0 - co.y, 4), round(GL.radius(art, d, cam.data.lens), 4), round(s, 3), art])
    return out


def run(shot, t0, t1, allt, base_dir, out_dir, test=False, only=None, out_path=None):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(base_dir, f'{shot["set"]}.blend'))
    names = json.load(open(os.path.join(base_dir, f'{shot["set"]}.json')))
    sc = bpy.context.scene
    look = SETLOOK[shot["set"]]
    hq = shot["id"].startswith("00")                   # Haken: volle Auflösung, 8×AA
    T.setup(res=(1080, 1920) if hq else (720, 1280), aa="8" if hq else "FXAA", bg=look["bg"], shadow=look["shadow"],
            light=look["light"], cavity=look.get("cavity", False))
    if test and only is None:
        sc.render.resolution_percentage = 50
    if only is not None:
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
        sc.display.render_aa = "8"
    # Startwerte einer Einstellung (look/bend/arm mit Dauer 0,01 bei c.t0) müssen schon im ersten Bild voll gelten.
    # Das erste Bild liegt auf dem Bildraster und kann bis zu einem halben Bild VOR t0 liegen; dort galt bisher die
    # Grundhaltung (1-Bild-Sprung). Deshalb beginnt c.t0 knapp vor dem ersten Bild.
    c = Ctx(shot, int(round(t0 * FPS)) / FPS - 0.02, t1, allt)
    seeds = {"Ben": 3, "Lina": 7, "Sander": 11, "Pohl": 5}
    for nm, rn in names.items():
        if nm.startswith("_"):
            continue
        seated = (shot["set"] == "klasse" and nm in ("Ben", "Lina")) or (shot["set"] == "nacht" and nm in ("Mo", "Sophie", "Schatten")) or (shot["set"] == "bus" and nm in ("Emil", "Lara", "Fahrer")) or nm.endswith("_s")
        c.a[nm] = AN.Actor(rn, seated=seated, seed=seeds.get(nm, 1))
    cam = sc.camera
    cam.data.clip_end = 4000.0                         # Vorahnung: Fluss 50 m tief, Ufer 300 m weit
    c.pov = AN.POV(cam, seed=hash(shot["id"]) % 97)
    shot["fn"](c)
    # Requisiten
    if c.list_prop and "Sander" in c.a:
        hand = c.a["Sander"].o["hand_l"]
        T.box("liste_blatt", (0.21, 0.30, 0.004), T.mat("Papier", "#fbfbf6"), loc=(0.06, -0.12, -0.08), parent=hand,
              line=0.003)
    if c.phone_prop and c.phone_prop in c.a:
        hand = c.a[c.phone_prop].o["hand_r"]
        o = T.box("fremdes_handy", (0.07, 0.012, 0.145), T.mat("HandySchwarz", "#151518"), loc=(0.0, -0.04, -0.07),
                  parent=hand, line=0.003, bevel=0.006)
        o.rotation_euler[2] = math.radians(15)
    # Handy-Bildschirm
    plan = c.phone_plan
    bildfolge = []      # Teil 4: [(ab_zeit, Bildschirm-Objekt)] – das Display wechselt innerhalb der Einstellung
    if plan and plan["state"]:
        folge = plan["state"] if isinstance(plan["state"], (list, tuple)) else [(-1e9, plan["state"])]
        m = bpy.data.materials.get("Handy_bild")
        _tex_setzen(m, f"handy_{folge[0][1]}.png")
        b0 = bpy.data.objects.get("handy_bild")
        bildfolge.append((folge[0][0], b0))
        for k, (tk, st) in enumerate(folge[1:], 1):
            ob = b0.copy()
            ob.data = b0.data.copy()
            bpy.context.scene.collection.objects.link(ob)
            m2 = m.copy()
            _tex_setzen(m2, f"handy_{st}.png")
            ob.data.materials.clear()
            ob.data.materials.append(m2)
            ob.location.z += 0.0002 * k
            bildfolge.append((tk, ob))
    O = bpy.data.objects
    if getattr(c, "glas_aus", False):   # Workbench kann kein durchsichtiges Glas: innen ausblenden, Glanzstreifen bleiben
        for o in O:
            if "_glas_" in o.name and o.name.startswith("blaues_auto"):
                o.hide_render = True
    for pre in getattr(c, "aus_namen", ()):   # einzelne Objekte ausblenden (z. B. Glanzstreifen vor Wolffs Gesicht)
        for o in O:
            if o.name.startswith(pre):
                o.hide_render = True
    if c.uhr and "Uhr_bild" in bpy.data.materials:
        _tex_setzen(bpy.data.materials["Uhr_bild"], f"uhr_{c.uhr}.png")
    uhr2 = None
    if c.uhr_wechsel and O.get("blaues_auto_uhr") is not None:   # zweites Display mit neuer Zeit, Umschalten per hide_render
        u1 = O["blaues_auto_uhr"]
        uhr2 = u1.copy()
        uhr2.data = u1.data.copy()
        bpy.context.scene.collection.objects.link(uhr2)
        m2 = bpy.data.materials["Uhr_bild"].copy()
        _tex_setzen(m2, f"uhr_{c.uhr_wechsel[1]}.png")
        uhr2.data.materials.clear()
        uhr2.data.materials.append(m2)
        uhr2.location.y -= 0.0008
    hand_fb = O.get("blaues_auto_finnhand")
    if hand_fb is not None:
        for o in hand_fb.children_recursive:
            o.hide_render = not c.finnhand
    zuege = [z for z in ("zug1", "zug2") if O.get(z) is not None]
    ampel_plan = sorted(getattr(c, "ampel", [(0.0, "rot")])) if "Ampel_rot" in bpy.data.materials else None
    flares = [o for o in O if o.name.startswith("blaues_auto_flare_") and o.type == "EMPTY"]
    hupe = getattr(c, "lichthupe", [])
    fenster = O.get("blaues_auto_fenster_hr")
    fenster_plan = getattr(c, "fenster", None)     # (t_start, t_ende): Scheibe hinten rechts fährt herunter
    fenster_z0 = fenster.location.z if fenster is not None else 0.0
    if getattr(c, "fahrerhandy", None) and "Fahrerhandy_bild" in bpy.data.materials:
        m = bpy.data.materials["Fahrerhandy_bild"]
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                n.image = bpy.data.images.load(os.path.join(HERE, "assets", c.fahrerhandy), check_existing=True)
    car = O.get("blaues_auto")
    follow = None
    if getattr(c, "im_auto", False) and car is not None:
        if getattr(c, "auto_steht", False):   # Teil 3: Auto steht an der Ampel
            def fy(t):
                return HOF.STOP_Y
        else:
            fy, v = car_y_fn(allt)

        def follow(t, fy=fy):
            return Vector((HOF.SPUR_X, fy(t), 0.0))
        for a in c.a.values():
            a.follow = follow
        c.pov.follow = follow
    if c.auto_fn is not None and car is not None:
        def auto_vec(t, af=c.auto_fn):
            return Vector(af(t))
        for nm in c.mitfahrer:
            c.a[nm].follow = auto_vec
        if c.pov_im_auto:
            c.pov.follow = auto_vec
    rig = bpy.data.objects["pov_rig"]
    unused = [a for a in c.a.values() if a.base_pos is None]
    for a in unused:
        a.o["root"].location = (0, -80, -40)
    f0 = int(round(t0 * FPS)) + 1
    f1 = max(f0, int(round(t1 * FPS)))
    frames = list(range(f0, f1 + 1))
    if test:
        frames = sorted(set([f0, (f0 + f1) // 2, f1]))
    if only is not None:
        frames = [int(round(only * FPS)) + 1]
    zeit = getattr(c, "zeit", None) or (lambda x: x)      # Zeitlupe (zeitlupe.py): Bildzeit -> Animationszeit
    for f in frames:
        t = zeit((f - 1) / FPS)
        c.pov.pose_at(t)
        c.pov.keys(f)
        cp = cam.location.copy()
        for a in c.a.values():
            if a.base_pos is not None:
                a.pose_at(t, cp)
                a.keys(f)
        _dy, _dz = hand_nah(plan, t)
        rig.location = (0, hand_offset(plan, t, t0) + _dy, _dz)
        rig.keyframe_insert("location", frame=f)
        if len(bildfolge) > 1:
            akt = max(k for k, (tk, _) in enumerate(bildfolge) if tk <= t or k == 0)
            for k, (_, ob) in enumerate(bildfolge):
                ob.hide_render = k != akt
                ob.keyframe_insert("hide_render", frame=f)
        if follow is not None:
            car.location = follow(t)
            car.keyframe_insert("location", frame=f)
        if c.auto_fn is not None and car is not None:
            car.location = c.auto_fn(t)
            car.keyframe_insert("location", frame=f)
            if c.auto_nick is not None:
                car.rotation_euler[0] = math.radians(c.auto_nick(t))
                car.keyframe_insert("rotation_euler", frame=f)
        if c.blink is not None:
            an = c.blink(t)
            ph = int(t * 2.0) % 2        # Wechselblinken, je 0,5 s
            for mn, k in (("Blink_a", 0), ("Blink_b", 1)):
                m = bpy.data.materials.get(mn)
                if m is not None:
                    m.diffuse_color = (*(BLINK_AN if an and ph == k else BLINK_AUS), 1)
                    m.keyframe_insert("diffuse_color", frame=f)
        if c.schranke_licht is not None:
            m = bpy.data.materials.get("SchrankeLicht")
            if m is not None:
                m.diffuse_color = (*(BLINK_AN if c.schranke_licht(t) else BLINK_AUS), 1)
                m.keyframe_insert("diffuse_color", frame=f)
        for z in zuege:
            zo = O[z]
            k = c.flare.get(z, 0.0)
            k = k(t) if callable(k) else k
            for fl in [o for o in zo.children if o.name.startswith(f"{z}_flare")]:
                fl.scale = (0.001, 0.001, 0.001)       # 3D-Stern aus: der Schein kommt im Schnitt (glanz.py)
                fl.keyframe_insert("scale", frame=f)
        if uhr2 is not None:
            neu = t >= c.uhr_wechsel[0]
            O["blaues_auto_uhr"].hide_render = neu
            uhr2.hide_render = not neu
            O["blaues_auto_uhr"].keyframe_insert("hide_render", frame=f)
            uhr2.keyframe_insert("hide_render", frame=f)
        if flares:
            an = any(a <= t < b for a, b in hupe)
            for fl in flares:
                k = 1.0 if an else 0.001
                fl.scale = (k, k, k)
                fl.keyframe_insert("scale", frame=f)
            m = bpy.data.materials.get("Scheinwerfer")
            if m is not None:
                m.diffuse_color = (1.0, 0.98, 0.85, 1) if an else (0.55, 0.53, 0.45, 1)
                m.keyframe_insert("diffuse_color", frame=f)
        bahn = getattr(c, "auto_bahn", None)          # Teil 4: (t0, t1, von, nach) – Auto rollt herein und bremst
        if bahn is not None and car is not None:
            a, b, p0, p1 = bahn
            w = min(1.0, max(0.0, (t - a) / max(b - a, 1e-3)))
            w = 1 - (1 - w) ** 2.2
            car.location = Vector(p0).lerp(Vector(p1), w)
            car.keyframe_insert("location", frame=f)
        if fenster is not None and fenster_plan:
            a, b = fenster_plan
            w = min(1.0, max(0.0, (t - a) / max(b - a, 1e-3)))
            fenster.location.z = fenster_z0 - 0.62 * w
            fenster.keyframe_insert("location", frame=f)
        for kind, name, achse, keys, ease in c.props:
            ob = O.get(name)
            if ob is None:
                continue
            if kind == "locfn":
                ob.location = Vector(keys(t))
                ob.keyframe_insert("location", frame=f)
                continue
            if kind == "rotfn":
                ob.rotation_euler[achse] = math.radians(keys(t))
                ob.keyframe_insert("rotation_euler", frame=f)
                continue
            if kind == "wackel":
                a, b, amp, fq = keys
                w = 0.0
                if a <= t <= b:
                    w = amp * math.sin(2 * math.pi * fq * (t - a)) * math.sin(math.pi * (t - a) / max(b - a, 1e-3))
                base = ob.get("_ruhe")
                if base is None:
                    ob["_ruhe"] = base = math.degrees(ob.rotation_euler[achse])
                ob.rotation_euler[achse] = math.radians(base + w)
                ob.keyframe_insert("rotation_euler", frame=f)
                continue
            val = prop_wert(keys, t, ease)
            if kind == "rot":
                ob.rotation_euler[achse] = math.radians(val)
                ob.keyframe_insert("rotation_euler", frame=f)
            else:
                ob.location = Vector(val)
                ob.keyframe_insert("location", frame=f)
        for mn, fn in c.mat_fn.items():
            m = bpy.data.materials.get(mn)
            if m is not None:
                m.diffuse_color = (*fn(t), 1)
                m.keyframe_insert("diffuse_color", frame=f)
        for fn in c.jeder_frame:
            fn(t, f)
        if ampel_plan:
            zustand = [z for tz, z in ampel_plan if tz <= t + 1e-6]
            an = AMPEL[zustand[-1] if zustand else ampel_plan[0][1]]
            for n in ("rot", "gelb", "gruen"):
                m = bpy.data.materials[f"Ampel_{n}"]
                m.diffuse_color = (*(AMPEL_AN[n] if n in an else AMPEL_AUS[n]), 1)
                m.keyframe_insert("diffuse_color", frame=f)
    for a in unused:
        a.o["root"].keyframe_insert("location", frame=f0)
    os.makedirs(out_dir, exist_ok=True)
    if test:
        sc.render.image_settings.file_format = "PNG"
    else:  # JPEG 95 spart Platz (4000 Bilder), Qualität reicht für TikTok locker
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 95
    sc.render.image_settings.color_mode = "RGB"
    t_start = time.time()
    glanz = {}
    if not test:
        for f in frames:
            sc.frame_set(f)
            g = glanz_bild(c, O, sc, cam, zeit((f - 1) / FPS))
            if g:
                glanz[f] = g
    if test:
        for f in frames:
            sc.frame_set(f)
            g = glanz_bild(c, O, sc, cam, zeit((f - 1) / FPS))
            if g:
                glanz[f] = g
            if os.environ.get("FA_DEBUG"):
                print("DEBUG", f, "lens", round(cam.data.lens, 1), "cam", tuple(round(v, 2) for v in cam.location),
                      "anim", cam.data.animation_data is not None, flush=True)
            sc.render.filepath = out_path or os.path.join(out_dir, f'test_{shot["id"]}_{f:05d}.png')
            bpy.ops.render.render(write_still=True)
    else:
        sc.frame_start, sc.frame_end = f0, f1
        sc.render.filepath = os.path.join(out_dir, "f_#####")
        bpy.ops.render.render(animation=True)
    if out_path is None:
        json.dump({str(k): v for k, v in glanz.items()}, open(os.path.join(out_dir, f'glanz_{shot["id"]}.json'), "w"))
    else:   # Standbild: Lichtschein daneben ablegen (make_cover.py <bild> <ordner> <bildnummer>)
        json.dump({str(k): v for k, v in glanz.items()}, open(os.path.join(out_dir, "glanz_standbild.json"), "w"))
        print("Standbild: Bildnummer", list(glanz.keys()) or frames, flush=True)
    print(f'{shot["id"]}: {len(frames)} Bilder ({t0:.2f}-{t1:.2f}s) in {time.time() - t_start:.0f}s', flush=True)


def still(shot_id, t, base_dir, path):
    """Einzelbild in voller Auflösung (1080x1920, 8-fach geglättet) für das Titelbild."""
    allt = shot_times()
    for s, a, b in allt:
        if s["id"] == shot_id:
            run(s, a, b, allt, base_dir, os.path.dirname(path), test=True, only=t, out_path=path)


def main():
    if sys.argv[-4] == "standbild":
        shot_id, t, path = sys.argv[-3].split(":")[0], float(sys.argv[-3].split(":")[1]), sys.argv[-1]
        still(shot_id, t, sys.argv[-2], path)
        return
    which, base_dir, out_dir = sys.argv[-4:-1] if sys.argv[-1] == "test" else sys.argv[-3:]
    test = sys.argv[-1] == "test"
    allt = shot_times()
    if which == "liste":
        os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
        json.dump([dict(id=s["id"], set=s["set"], t0=round(a, 3), t1=round(b, 3)) for s, a, b in allt],
                  open(os.path.join(HERE, "build", "shots.json"), "w"), indent=1)
        for s, a, b in allt:
            print(f'{s["id"]:24} {s["set"]:7} {a:7.2f} {b:7.2f} {b - a:5.2f}s')
        P = SH.plan(Times())       # Teil 3: Ton-Ereignisse (Riss, Aufschlag, Knistern, Lampen) für sound.py
        if hasattr(P, "ton_ereignisse"):
            json.dump([dict(t=round(float(a), 3), art=k, s=float(g)) for a, k, g in P.ton_ereignisse()],
                      open(os.path.join(HERE, "build", "ton.json"), "w"), indent=1)
            print("build/ton.json geschrieben")
        return
    ids = [s["id"] for s, _, _ in allt] if which == "alle" else which.split(",")
    for s, a, b in allt:
        if s["id"] in ids:
            run(s, a, b, allt, base_dir, out_dir, test)


if __name__ == "__main__":
    main()
