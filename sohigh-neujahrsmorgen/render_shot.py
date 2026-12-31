"""Eine Einstellung von SO HIGH rendern (Blender Workbench, Toon-Look).

  EGL_PLATFORM=surfaceless bl/bin/python render_shot.py <shot-id[,id…]|alle|liste> <base-ordner> <frames-ordner> [test]
  EGL_PLATFORM=surfaceless bl/bin/python render_shot.py standbild <shot:t> <base-ordner> <bild.png>

test: drei Bilder (Anfang, Mitte, Ende) in halber Auflösung -> <frames-ordner>/test_<shot>_<bild>.png
Je Einstellung entsteht zusätzlich punkte_<shot>.json: Bildposition der Sonne (für Glanz und Strahlen im Schnitt).
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import soundfile as sf  # noqa: E402
from mathutils import Vector  # noqa: E402

import anim as AN  # noqa: E402
import shots as SH  # noqa: E402
import toon as T  # noqa: E402

FPS = AN.FPS
TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
LINE = {l["id"]: l for l in TL["lines"]}
SETLOOK = {
    "zimmer": dict(bg="#0c0b16", light=(0.35, -0.55, 0.75), shadow=0.45),
    "strasse": dict(bg="#b9d3ea", light=(0.3, -0.45, 0.8), shadow=0.3),    # Folge 3: Wintertag, heller Himmel
    "kiosk": dict(bg="#f4ead2", light=(0.25, -0.5, 0.8), shadow=0.28),
    "flur": dict(bg="#1a1410", light=(0.25, -0.5, 0.8), shadow=0.35),
    "eltern": dict(bg="#b9d3ea", light=(0.3, -0.45, 0.8), shadow=0.3),    # Folge 4: Vormittag, Wintertag
    "markt": dict(bg="#b9d3ea", light=(0.3, -0.45, 0.8), shadow=0.3),     # Folge 6: Weihnachtsmarkt, Wintertag
    "schlange": dict(bg="#b9d3ea", light=(0.3, -0.45, 0.8), shadow=0.3),  # Folge 7: Markt mit Weihnachtsmann-Hütte
    "nachbarn": dict(bg="#c6d8ea", light=(0.3, -0.45, 0.8), shadow=0.3),  # Folge 8: Nachbarhaus, Adventsnachmittag
    "praxis": dict(bg="#c6d8ea", light=(0.3, -0.45, 0.8), shadow=0.28),   # Staffel 2, Folge 1: Tierarztpraxis, Wintertag
    "bus": dict(bg="#c6d8ea", light=(0.3, -0.45, 0.8), shadow=0.28),      # Staffel 2, Folge 2: Bus und Haltestelle
    "zimmer2": dict(bg="#0c0b16", light=(0.35, -0.55, 0.75), shadow=0.45),  # Folge 2: abends im Zimmer
    "casting": dict(bg="#1c1a26", light=(0.3, -0.45, 0.8), shadow=0.3),    # Staffel 2, Folge 3: Warteraum, Casting
    "aufzug": dict(bg="#1c1a26", light=(0.25, -0.5, 0.82), shadow=0.28),    # Staffel 2, Folge 4: Aufzug, Hausflur
    "heiligabend": dict(bg="#1d2a4c", light=(0.3, -0.45, 0.8), shadow=0.3),  # Weihnachts-Special: Heiligabend, abends
    # „In dieser Stadt schläft keiner“: alles nachts
    "stadt": dict(bg="#0b1330", light=(0.3, -0.45, 0.8), shadow=0.32),
    "zimmernacht": dict(bg="#0c0b16", light=(0.35, -0.55, 0.75), shadow=0.45),
    "kiosknacht": dict(bg="#0b1330", light=(0.25, -0.5, 0.8), shadow=0.28),
    "busnacht": dict(bg="#0b1330", light=(0.3, -0.45, 0.8), shadow=0.28),
    "praxisnacht": dict(bg="#0b1330", light=(0.3, -0.45, 0.8), shadow=0.28),
    "omanacht": dict(bg="#101a36", light=(0.3, -0.45, 0.8), shadow=0.3),
    # „Das Last-Minute-Geschenk“: Tankstelle nachts, Zimmer nachts, Bescherung am Heiligabend
    "tanke": dict(bg="#0b1330", light=(0.25, -0.5, 0.8), shadow=0.28),
    "zimmerpack": dict(bg="#0c0b16", light=(0.35, -0.55, 0.75), shadow=0.45),
    "bescherung": dict(bg="#1d2a4c", light=(0.3, -0.45, 0.8), shadow=0.3),
    # „Neujahrsmorgen“: Straße im Böllerqualm (Dunst nach Tiefe: Farbe, Beginn in m, Weglänge in m, Höchstwert),
    # Rückblick um Mitternacht, Mama im Videoanruf
    "neujahr": dict(bg="#d3cdc6", light=(0.3, -0.45, 0.8), shadow=0.24, dunst=("#d3cdc6", 3.0, 13.0, 0.97)),
    "mitternacht": dict(bg="#0b1330", light=(0.35, -0.55, 0.75), shadow=0.4),
    "mama": dict(bg="#f3d9b8", light=(0.3, -0.45, 0.8), shadow=0.28),
}


def dunst(sc, farbe, beginn, laenge, hoechst, verlauf=None):
    """Qualm nach Tiefe: mischt im Compositor die Dunstfarbe nach Abstand zur Kamera ein (Z-Kanal von Workbench).
    verlauf: [(t, (farbe, beginn, laenge, hoechst)), …] = der Qualm ändert sich im Bild (klart auf)."""
    bpy.context.view_layer.use_pass_z = True
    ng = bpy.data.node_groups.new("Dunst", "CompositorNodeTree")
    sc.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl, go = ng.nodes.new("CompositorNodeRLayers"), ng.nodes.new("NodeGroupOutput")

    def m(op, a, b=None):
        n = ng.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            elif v is not None:
                ng.links.new(v, n.inputs[i])
        letzter.append(n)
        return n.outputs[0]
    letzter = []
    ab = m("SUBTRACT", rl.outputs["Depth"], beginn)
    n_beginn = letzter[-1].inputs[1]
    ex = m("MULTIPLY", m("MAXIMUM", ab, 0.0), -1.0 / laenge)
    n_laenge = letzter[-1].inputs[1]
    f = m("MULTIPLY", m("SUBTRACT", 1.0, m("EXPONENT", ex)), hoechst)
    n_hoechst = letzter[-1].inputs[1]
    mix = ng.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    ng.links.new(f, mix.inputs[0])
    ng.links.new(rl.outputs["Image"], mix.inputs[6])
    mix.inputs[7].default_value = (*T.srgb(farbe), 1.0)
    ng.links.new(mix.outputs[2], go.inputs[0])
    for t, (fa, be, la, ho) in verlauf or ():
        fr = t * FPS + 1
        for sock, wert in ((n_beginn, be), (n_laenge, -1.0 / la), (n_hoechst, ho), (mix.inputs[7], (*T.srgb(fa), 1.0))):
            sock.default_value = wert
            sock.keyframe_insert("default_value", frame=fr)
    sc.render.use_compositing = True


class Times:
    def S(self, i):
        return LINE[i]["start"]

    def E(self, i):
        return LINE[i]["end"]

    def W(self, i, k):
        """Beginn des k-ten Worts (0-basiert) eines Abschnitts; ohne Wortzeiten anteilig geschätzt."""
        l = LINE[i]
        ws = l.get("words") or []
        if k < len(ws):
            return l["start"] + ws[k][0]
        n = max(1, len(l["sub"].split()))
        return l["start"] + l["dur"] * k / n

    def WE(self, i, k):
        """Ende des k-ten Worts."""
        l = LINE[i]
        ws = l.get("words") or []
        if k < len(ws):
            return l["start"] + ws[k][1]
        n = max(1, len(l["sub"].split()))
        return l["start"] + l["dur"] * (k + 1) / n

    def ev(self, kind):
        return [e["t"] for e in TL["events"] if e["kind"] == kind][0]


def shot_times():
    tm = Times()
    st = sorted(((max(0.0, s["start"](tm)), k, s) for k, s in enumerate(SH.SHOTS)), key=lambda x: (x[0], x[1]))
    out = []
    for k, (a, _, s) in enumerate(st):
        t1 = st[k + 1][0] if k + 1 < len(st) else TL["total"]
        out.append((s, a, t1))
    return out


def prop_wert(keys, t, ease):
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


class Ctx(Times):
    def __init__(self, shot, t0, t1):
        self.id = shot["id"]
        self.set = shot["set"]
        self.t0, self.t1 = t0, t1
        self.a = {}
        self.pov = None
        self.props = []          # (art, name, achse, keys, ease)
        self.haende = []         # (figur, seite, art, extra): Dose/Handy/Tüte in der Hand
        self.punkte = {}         # {"sonne": Objektname}: Bildposition je Bild für den Schnitt
        self.ausrichten = []     # (Drehpunkt, Hand, Vorgabe): Requisite in Weltlage ausrichten (kw welt=…)
        self._env = {}

    def env(self, i):
        """Lautstärke-Hüllkurve eines Abschnitts (Lippen); fehlt der Ton, bleibt der Mund zu."""
        if i not in self._env:
            import numpy as np
            p = os.path.join(HERE, "tts_cache", "trim", f"{i}.wav")
            if not os.path.exists(p):
                self._env[i] = np.zeros(int(LINE[i]["dur"] * FPS) + 2 if i in LINE else 2)
            else:
                w, sr = sf.read(p, dtype="float32")
                self._env[i] = AN.envelope(w, sr)
        return self._env[i]

    def env_teil(self, i, k0, k1):
        """Hüllkurve nur für die Wörter k0…k1 eines Abschnitts (Figur spricht ein Zitat des Erzählers mit)."""
        import numpy as np
        e = self.env(i).copy()
        a = int((self.W(i, k0) - self.S(i)) * FPS) - 1
        b = int((self.WE(i, k1) - self.S(i)) * FPS) + 2
        m = np.zeros_like(e)
        m[max(0, a):max(0, b)] = 1.0
        return e * m

    def schieb(self, name, keys, ease="inout"):
        self.props.append(("loc", name, None, sorted(keys, key=lambda k: k[0]), ease))

    def schieb_rel(self, name, keys, ease="inout"):
        """Verschiebung relativ zur gebauten Lage (Bart rutscht)."""
        self.props.append(("rel", name, None, sorted(keys, key=lambda k: k[0]), ease))

    def dreh(self, name, achse, keys, ease="inout"):
        self.props.append(("rot", name, achse, sorted(keys), ease))

    def wackel(self, name, achse, t0, t1, amp, freq=11.0):
        self.props.append(("wackel", name, achse, (t0, t1, amp, freq), None))

    def skal(self, name, keys, ease="inout"):
        """Folge 3: Skalierung über die Zeit (Kapuze klappt hoch, Kritzel erscheint, Blitz). Werte: Zahl oder (x, y, z)."""
        self.props.append(("skal", name, None, sorted(keys, key=lambda k: k[0]), ease))

    def huepf(self, name, t0, t1, amp, freq=6.0):
        """Gruppe hüpft auf und ab (Vögel schreien)."""
        self.props.append(("huepf", name, None, (t0, t1, amp, freq), None))

    def halte(self, figur, seite, art, **kw):
        self.haende.append((figur, seite, art, kw))


def _tex_mat(name, datei):
    m = T.mat(name, "#ffffff", tex=os.path.join(HERE, "assets", datei))
    return m


def hand_props(c):
    """Dinge in der Hand (an die Hand der Figur gehängt; Hand zeigt mit −Z vom Ellbogen weg, Handfläche −Y)."""
    for nm, seite, art, kw in c.haende:
        if nm not in c.a:
            continue
        piv = None
        if seite == "welt":
            hand = None
        elif seite.startswith("obj:"):   # an ein Objekt des Sets gehängt (z. B. obj:dackel_kopf)
            hand = bpy.data.objects[seite[4:]]
        else:
            hand = c.a[nm].o[seite if seite in ("kopf", "hals", "torso") else f"hand_{seite}"]
        if art == "dose":
            piv = T.empty(f"handdose_{nm}_{seite}", (0.0, -0.045, -0.07), hand)
            piv.rotation_euler = (math.radians(kw.get("kipp", 0)), 0, 0)
            T.cylinder(f"handdose_{nm}_{seite}_k", 0.036, 0.13, T.mat("Dose_gruen", "#4fe04a"), parent=piv, line=0.004,
                       segs=16)
            T.cylinder(f"handdose_{nm}_{seite}_b", 0.0365, 0.032, T.mat("Dose_band", "#f4f4f0"), loc=(0, 0, 0.013),
                       parent=piv, line=0, segs=16)
            T.cylinder(f"handdose_{nm}_{seite}_d", 0.03, 0.01, T.mat("Dose_deckel", "#b9bec6"), loc=(0, 0, 0.068),
                       parent=piv, line=0.003, segs=16)
        elif art == "handy":
            piv = T.empty(f"handhandy_{nm}_{seite}", kw.get("loc", (0.0, -0.035, -0.075)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            T.box(f"handhandy_{nm}_{seite}_k", (0.075, 0.011, 0.155), T.mat("HandySchwarz", "#151518"), parent=piv,
                  line=0.003, bevel=0.005)
            if kw.get("bild"):
                T.plane(f"handhandy_{nm}_{seite}_bild", (0.066, 0.138), _tex_mat(f"Handybild_{kw['bild']}", kw["bild"]),
                        loc=(0, -0.0062, 0), parent=piv)
            if kw.get("blitz"):   # Folge 3: Blitz auf der Rückseite (oben), im Schnitt per skal aufblitzen
                import props as P
                P.blitzlicht(kw["blitz"], piv, (0.022, 0.008, 0.058))
        elif art == "kuchen":    # Folge 8: Stück Kirschtorte in der Hand
            import props as P
            piv = T.empty(f"handkuchen_{nm}_{seite}", kw.get("loc", (0.0, -0.04, -0.06)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            P.kuchenstueck(f"handkuchen_{nm}_{seite}_s", piv, (-0.057, 0, -0.04), s=kw.get("s", 1.0))
        elif art == "kanne":     # Folge 8: Kaffeekanne am Henkel
            import props as P
            piv = T.empty(f"handkanne_{nm}_{seite}", kw.get("loc", (0.0, -0.03, -0.05)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            P.kaffeekanne(f"handkanne_{nm}_{seite}_k", piv, (0, 0, 0), s=kw.get("s", 1.0))
        elif art == "stiefel":   # Nikolausstiefel (Schaft in der Hand, Spitze nach vorn/unten)
            import props as P
            piv = T.empty(f"handstiefel_{nm}_{seite}", kw.get("loc", (0.0, -0.02, -0.12)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            P.stiefel(f"handstiefel_{nm}_{seite}_s", piv, (0, 0, -0.17), voll=kw.get("voll", True), s=kw.get("s", 0.9))
        elif art == "schoko":    # Schoko-Nikolaus (angebissen: ohne Kopf, wenn kopflos=True)
            import props as P
            piv = T.empty(f"handschoko_{nm}_{seite}", kw.get("loc", (0.0, -0.045, -0.09)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            P.schoko_nikolaus(f"handschoko_{nm}_{seite}_s", piv, (0, 0, -0.06), s=1.15)
        elif art == "stift":     # Folge 3: dicker schwarzer Edding (Spitze nach vorn/unten)
            piv = T.empty(f"handstift_{nm}_{seite}", kw.get("loc", (0.0, -0.03, -0.08)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (70, 0, 0)))
            T.cylinder(f"handstift_{nm}_{seite}_k", 0.014, 0.14, T.mat("Edding_koerper", "#1a1a1e"), parent=piv,
                       line=0.003, segs=12)
            T.cylinder(f"handstift_{nm}_{seite}_s", 0.006, 0.02, T.mat("Edding_spitze", "#0a0a0a"), loc=(0, 0, -0.078),
                       parent=piv, line=0, segs=8)
            T.cylinder(f"handstift_{nm}_{seite}_r", 0.0145, 0.02, T.mat("Edding_ring", "#f4f4f0"), loc=(0, 0, 0.04),
                       parent=piv, line=0, segs=12)
        elif art == "dosen12":   # Folge 3: Zwölferpack vor dem Bauch (an der rechten Hand, ruht auf beiden Unterarmen)
            import props as P
            P.dosen12(f"handdosen_{nm}_{seite}", kw.get("loc", (0.12, -0.12, -0.06)), hand)
        elif art == "kaffee":   # Folge 4: Kaffeebecher zum Mitnehmen (Deckel oben)
            piv = T.empty(f"handkaffee_{nm}_{seite}", (0.0, -0.045, -0.075), hand)
            piv.rotation_euler = (math.radians(kw.get("kipp", 0)), 0, 0)
            T.cylinder(f"handkaffee_{nm}_{seite}_k", 0.04, 0.13, T.mat("Becher_weiss", "#f4f1ea"), parent=piv,
                       line=0.004, segs=16, r2=0.032)
            T.cylinder(f"handkaffee_{nm}_{seite}_b", 0.039, 0.05, T.mat("Becher_band", "#8a5a36"), loc=(0, 0, 0.0),
                       parent=piv, line=0, segs=16, r2=0.036)
            T.cylinder(f"handkaffee_{nm}_{seite}_d", 0.043, 0.018, T.mat("Becher_deckel", "#2a2a2e"), loc=(0, 0, 0.072),
                       parent=piv, line=0.003, segs=16)
        elif art in ("duftbaum", "schokostueck", "tuete4", "chips", "kalender"):   # Folge 4
            import props as P
            piv = T.empty(kw.get("name", f"hand{art}_{nm}_{seite}"), kw.get("loc", (0.0, -0.04, -0.09)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            if art == "duftbaum":
                P.duftbaum(f"hand{art}_{nm}_{seite}_s", piv, s=kw.get("s", 1.3))
            elif art == "schokostueck":
                P.schokostueck(f"hand{art}_{nm}_{seite}_s", piv, s=kw.get("s", 1.3))
            elif art == "tuete4":
                P.tuete4(f"hand{art}_{nm}_{seite}_s", piv, loc=(0, 0, -0.18))
            elif art == "chips":
                P.chipstuete(f"hand{art}_{nm}_{seite}_s", piv, s=kw.get("s", 1.0))
            else:
                P.adventskalender(f"hand{art}_{nm}_{seite}_s", piv, s=kw.get("s", 0.9), tex=kw.get("tex",
                                                                                                  "adventskalender.png"))
        elif art in ("schein", "netzrolle", "socke5", "lametta", "kopfdeko", "netzumhang"):   # Folge 5
            import props as P
            piv = T.empty(f"hand{art}_{nm}_{seite}", kw.get("loc", (0.0, -0.04, -0.09)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            lm = T.mat("L_lametta", "#e4e8f0")
            if art == "schein":
                P.schein(f"hand{art}_{nm}_{seite}_s", rot=(90, 0, 0), tex=os.path.join(HERE, "assets", "schein50.png"),
                         parent=piv)
            elif art == "netzrolle":
                P.netzrolle(f"hand{art}_{nm}_{seite}_s", piv)
            elif art == "socke5":
                P.socke(f"hand{art}_{nm}_{seite}_s", parent=piv, s=kw.get("s", 1.0))
            elif art == "lametta":   # ein Büschel Lametta (hängt aus der Hand)
                for k in range(8):
                    P._stab(f"hand{art}_{nm}_{seite}_{k}", (-0.035 + 0.01 * k, 0, 0),
                            (-0.06 + 0.017 * k, 0.012 * (k % 3 - 1), -0.32 + 0.03 * (k % 2)), 0.004, lm, piv, 0)
            elif art == "kopfdeko":   # Kassierer: Socke quer über dem Kopf, Lametta im Haar und über der Stirn
                P.socke(f"hand{art}_{nm}_{seite}_s", (0.03, 0.01, 0.335), rot=(0, -78, 0), parent=piv, s=0.85)
                for k in range(9):
                    a = -0.1 + 0.025 * k
                    P._stab(f"hand{art}_{nm}_{seite}_{k}", (a, -0.02, 0.34), (a * 1.6, -0.15, 0.2 - 0.02 * (k % 3)),
                            0.0035, lm, piv, 0)
                for k in range(4):
                    sx = 1 if k % 2 == 0 else -1
                    P._stab(f"hand{art}_{nm}_{seite}_seite_{k}", (sx * 0.1, 0.02 * k, 0.32),
                            (sx * 0.17, 0.03 * k - 0.02, 0.12), 0.0035, lm, piv, 0)
            else:   # netzumhang: Baumnetz um Schultern und Brust
                P.netz(f"hand{art}_{nm}_{seite}_s", (0, 0, 0), r=kw.get("r", 0.27), h=kw.get("h", 0.5), parent=piv)
        elif art == "sahne":   # Folge 6: Sahnebart unter der Nase und ein Klecks auf der Nasenspitze (an „kopf“)
            piv = T.empty(f"handsahne_{nm}", kw.get("loc", (0.0, 0.0, 0.0)), hand)
            sm = T.mat("Sahne", "#fbfaf6")
            T.ellipsoid(f"handsahne_{nm}_bart", (0.1, 0.035, 0.03), sm, loc=(0, -0.15, 0.108), parent=piv, line=0.002,
                        segs=14, rings=7)
            for k, (x, z) in enumerate(((-0.035, 0.1), (0.03, 0.098), (0.0, 0.095))):
                T.ellipsoid(f"handsahne_{nm}_tupf_{k}", (0.032, 0.028, 0.026), sm, loc=(x, -0.158, z), parent=piv,
                            line=0.002, segs=10, rings=6)
            T.ellipsoid(f"handsahne_{nm}_nase", (0.03, 0.022, 0.022), sm, loc=(0.005, -0.178, 0.145), parent=piv,
                        line=0.002, segs=10, rings=6)
            for k, f in enumerate(("#e8483f", "#4f7fd9", "#f0c64a", "#5bbf72")):
                T.box(f"handsahne_{nm}_streusel_{k}", (0.012, 0.004, 0.004), T.mat(f"Streusel_{k}", f),
                      loc=(-0.03 + 0.02 * k, -0.17, 0.112 + 0.006 * (k % 2)), parent=piv, line=0)
        elif art in ("tasse", "nadeln"):   # Folge 6: Riesentasse „mit allem“, Tannennadeln im Bart (an „kopf“)
            import props as P
            piv = T.empty(f"hand{art}_{nm}_{seite}", kw.get("loc", (0.0, -0.05, -0.1)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            if art == "tasse":
                P.tasse(f"hand{art}_{nm}_{seite}_s", piv, s=kw.get("s", 1.4))
            else:
                P.nadeln(f"hand{art}_{nm}_{seite}_s", piv)
        elif art == "zettel":   # Folge 7: Wunschzettel / sein Kassenbon (Bild zur Kamera, kw tex, groesse)
            piv = T.empty(f"handzettel_{nm}_{seite}", kw.get("loc", (0.0, -0.05, -0.1)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            w, h = kw.get("groesse", (0.15, 0.2))
            T.box(f"handzettel_{nm}_{seite}_papier", (w + 0.006, 0.002, h + 0.006), T.mat("Papier_rand", "#e8e4d8"),
                  parent=piv, line=0.002)
            T.plane(f"handzettel_{nm}_{seite}_bild", (w, h), _tex_mat(f"Zettel_{kw['tex']}", kw["tex"]),
                    loc=(0, -0.0016, 0), parent=piv)
            if kw.get("hinten"):   # Rückseite ebenfalls bedruckt (wenn er ihn umdreht)
                T.plane(f"handzettel_{nm}_{seite}_hinten", (w, h), _tex_mat(f"Zettel_{kw['tex']}", kw["tex"]),
                        loc=(0, 0.0016, 0), rot=(90, 0, 180), parent=piv)
        elif art == "lolli":    # Folge 7: Riesenlolli (Scheibe rot mit weißen Ringen, Stiel nach unten)
            piv = T.empty(f"handlolli_{nm}_{seite}", kw.get("loc", (0.0, -0.04, -0.08)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            sk = kw.get("s", 1.0)
            T.cylinder(f"handlolli_{nm}_{seite}_stiel", 0.007 * sk, 0.2 * sk, T.mat("Lolli_stiel", "#f6f4ee"),
                       loc=(0, 0, -0.02 * sk), parent=piv, line=0.002, segs=8)
            kopf = T.empty(f"handlolli_{nm}_{seite}_kopf", (0, 0, 0.13 * sk), piv)
            farbe = kw.get("farbe", "#e23a48")
            T.cylinder(f"handlolli_{nm}_{seite}_scheibe", 0.075 * sk, 0.024 * sk, T.mat(f"Lolli_{farbe}", farbe),
                       parent=kopf, line=0.003, axis="Y", segs=28)
            for j, r in enumerate((0.058, 0.038, 0.018)):
                for sd in (-1, 1):   # Ringe auf beiden Seiten der Scheibe (halb eingesenkt)
                    T.torus(f"handlolli_{nm}_{seite}_ring_{j}_{'ab'[sd > 0]}", r * sk, 0.0062 * sk,
                            T.mat("Lolli_weiss", "#fbfaf6"), loc=(0, sd * 0.0125 * sk, 0), parent=kopf, line=0,
                            segs=28, rsegs=6, axis="Y")
        elif art == "leckerli":   # Staffel 2, Folge 1: Leckerli-Knochen quer in der Hand
            import set_praxis as PX
            piv = T.empty(f"handleckerli_{nm}_{seite}", kw.get("loc", (0.0, -0.035, -0.1)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            PX._knochen(f"handleckerli_{nm}_{seite}_k", (0, 0, 0), s=kw.get("s", 1.5), parent=piv)
        elif art == "halsband":   # Staffel 2, Folge 1: rotes Zeckenhalsband mit goldener Marke (an „hals“)
            piv = T.empty(f"handhalsband_{nm}", kw.get("loc", (0.0, -0.004, 0.035)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (-8, 0, 0)))
            T.torus(f"handhalsband_{nm}_ring", kw.get("r", 0.083), 0.019, T.mat("Halsband_rot", "#d8343f"), parent=piv,
                    line=0.003, axis="Z", segs=28, rsegs=8)
            T.cylinder(f"handhalsband_{nm}_marke", 0.024, 0.006, T.mat("Halsband_marke", "#e3b53c"),
                       loc=(0, -0.1, -0.035), parent=piv, line=0.002, axis="Y", segs=14)
            T.torus(f"handhalsband_{nm}_oese", 0.012, 0.004, T.mat("Halsband_marke", "#e3b53c"), loc=(0, -0.1, -0.008),
                    parent=piv, line=0, axis="X", segs=10, rsegs=4)
        elif art == "geraet":   # Staffel 2, Folge 2: Prüfgerät des Kontrolleurs (Bildschirm nach −Y, kw tex)
            # gelber Griff in der Faust, das Gerät ragt wie ein Handy über die Finger hinaus (Bildschirm zur Handfläche)
            piv = T.empty(f"handgeraet_{nm}_{seite}", kw.get("loc", (0.0, -0.035, -0.045)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            T.box(f"handgeraet_{nm}_{seite}_k", (0.1, 0.03, 0.17), T.mat("Geraet_schwarz", "#23262c"),
                  loc=(0, 0, -0.1), parent=piv, line=0.003, bevel=0.008)
            T.box(f"handgeraet_{nm}_{seite}_griff", (0.075, 0.038, 0.06), T.mat("Geraet_gelb", "#f2c230"),
                  loc=(0, 0, -0.005), parent=piv, line=0.003, bevel=0.01)
            T.plane(f"handgeraet_{nm}_{seite}_bild", (0.084, 0.098), _tex_mat(f"Geraet_{kw['tex']}", kw["tex"]),
                    loc=(0, -0.0158, -0.125), rot=(90, 0, 0) if kw.get("gegenueber") else (-90, 0, 180),
                    parent=piv)   # Bild-Oben zum fernen Ende (er liest) bzw. zum Griff (zeigt es dir)
        elif art == "pinsel":   # Staffel 2, Folge 3: Schminkpinsel (Stiel in der Faust, Borsten mit Farbe nach −Z)
            piv = T.empty(f"handpinsel_{nm}_{seite}", kw.get("loc", (0.0, -0.03, -0.06)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (70, 0, 0)))
            T.cylinder(f"handpinsel_{nm}_{seite}_stiel", 0.007, 0.15, T.mat("Pinsel_stiel", "#1e1f24"), loc=(0, 0, 0.02),
                       parent=piv, line=0.002, segs=10, r2=0.005)
            T.cylinder(f"handpinsel_{nm}_{seite}_zwinge", 0.009, 0.03, T.mat("Pinsel_zwinge", "#c9ced6"),
                       loc=(0, 0, -0.068), parent=piv, line=0.002, segs=10)
            T.cylinder(f"handpinsel_{nm}_{seite}_borsten", 0.011, 0.04, T.mat(f"Pinsel_farbe_{kw.get('farbe', 'g')}",
                                                                              kw.get("farbe", "#8fa384")),
                       loc=(0, 0, -0.1), parent=piv, line=0.002, segs=10, r2=0.004)
        elif art == "broetchen":   # Staffel 2, Folge 3: belegtes Brötchen (Salat, Käse, Tomate), flach in der Hand
            piv = T.empty(f"handbroetchen_{nm}_{seite}", kw.get("loc", (0.0, -0.06, -0.07)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            s = kw.get("s", 1.0)
            teig = T.mat("Broetchen", "#d9a05a")
            T.ellipsoid(f"handbroetchen_{nm}_{seite}_u", (0.13 * s, 0.1 * s, 0.045 * s), teig, loc=(0, 0, -0.02 * s),
                        parent=piv, line=0.003, segs=18, rings=8)
            T.ellipsoid(f"handbroetchen_{nm}_{seite}_salat", (0.145 * s, 0.112 * s, 0.018 * s),
                        T.mat("Salat", "#6fbf4a"), loc=(0, 0, 0.002), parent=piv, line=0.002, segs=16, rings=6)
            T.box(f"handbroetchen_{nm}_{seite}_kaese", (0.1 * s, 0.1 * s, 0.008 * s), T.mat("Kaese", "#f2c84b"),
                  loc=(0.006, 0, 0.012 * s), parent=piv, line=0.0015).rotation_euler[2] = math.radians(45)
            T.cylinder(f"handbroetchen_{nm}_{seite}_tomate", 0.035 * s, 0.01 * s, T.mat("Tomate", "#e0493a"),
                       loc=(-0.03 * s, 0.02 * s, 0.02 * s), parent=piv, line=0.0015, segs=14)
            T.ellipsoid(f"handbroetchen_{nm}_{seite}_o", (0.13 * s, 0.1 * s, 0.07 * s), teig, loc=(0, 0, 0.04 * s),
                        parent=piv, line=0.003, segs=18, rings=8, cut=lambda v: v.z < -0.1)
            for k in range(7):
                a = k * 0.9
                T.ellipsoid(f"handbroetchen_{nm}_{seite}_sesam_{k}", (0.008 * s, 0.005 * s, 0.004 * s),
                            T.mat("Sesam", "#f6ecd2"), loc=(0.03 * s * math.cos(a), 0.024 * s * math.sin(a),
                                                            0.073 * s), parent=piv, line=0, segs=6, rings=4)
        elif art == "traenen":   # Staffel 2, Folge 3: Tränen laufen unter den Augen über die Wangen (an „kopf“)
            piv = T.empty(f"handtraenen_{nm}", kw.get("loc", (0.0, 0.0, 0.0)), hand)
            tm = T.mat("Traene", "#8fd3ff")
            for sx in (-1, 1):
                x = sx * kw.get("x", 0.068)
                for k in range(4):   # Bach aus kleinen Tropfen, nach unten breiter
                    z = 0.17 - 0.026 * k
                    T.ellipsoid(f"handtraenen_{nm}_{sx}_{k}", (0.016 + 0.003 * k, 0.012, 0.03), tm,
                                loc=(x + sx * 0.004 * k, -0.142 + 0.004 * k, z), parent=piv, line=0.0015, segs=10,
                                rings=6)
                T.ellipsoid(f"handtraenen_{nm}_{sx}_tropfen", (0.024, 0.018, 0.03), tm,
                            loc=(x + sx * 0.02, -0.128, 0.06), parent=piv, line=0.0015, segs=10, rings=6)
        elif art in ("keksdose", "deckel"):   # Staffel 2, Folge 4: offene blaue Plätzchendose bzw. nur ihr Deckel
            piv = T.empty(f"hand{art}_{nm}_{seite}", kw.get("loc", (0.0, -0.07, -0.07)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (90, 0, 0)))
            blau = T.mat("Keksdose_blau", "#2f5fb8")
            gold = T.mat("Keksdose_gold", "#e8c35a")
            if art == "keksdose":
                T.cylinder(f"handkeksdose_{nm}_{seite}_k", 0.1, 0.07, blau, loc=(0, 0, 0.0), parent=piv, line=0.003,
                           segs=28)
                T.cylinder(f"handkeksdose_{nm}_{seite}_rand", 0.101, 0.012, gold, loc=(0, 0, 0.03), parent=piv,
                           line=0.002, segs=28)
                n_keks = kw.get("n", 9)
                farben = ("#d9a35a", "#7a4a2a", "#f0d9a8", "#c4122a")
                for j in range(n_keks):
                    a = 2 * math.pi * j / max(n_keks, 1) + 0.3
                    rr = 0.06 if j % 3 else 0.022
                    T.cylinder(f"handkeksdose_{nm}_{seite}_keks_{j}", 0.025, 0.012,
                               T.mat(f"Keks_{j % 4}", farben[j % 4]),
                               loc=(math.cos(a) * rr, math.sin(a) * rr, 0.03 + 0.006 * (j % 2)), parent=piv,
                               line=0.0015, segs=10)
            else:
                T.cylinder(f"handdeckel_{nm}_{seite}_k", 0.104, 0.016, blau, loc=(0, 0, 0.0), parent=piv, line=0.003,
                           segs=28)
                T.cylinder(f"handdeckel_{nm}_{seite}_stern", 0.05, 0.004, gold, loc=(0, 0, 0.009), parent=piv,
                           line=0.0015, segs=5)
        elif art == "keks":   # Staffel 2, Folge 4: ein Plätzchen zwischen den Fingern
            piv = T.empty(f"handkeks_{nm}_{seite}", kw.get("loc", (0.0, -0.04, -0.08)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            T.cylinder(f"handkeks_{nm}_{seite}_k", 0.028, 0.012, T.mat("Keks_0", "#d9a35a"), parent=piv, line=0.0015,
                       axis="Y", segs=10)
        elif art == "werkzeug":   # Staffel 2, Folge 4: roter Werkzeugkoffer hängt am Griff in der Hand
            piv = T.empty(f"handwerkzeug_{nm}_{seite}", kw.get("loc", (0.0, -0.02, -0.06)), hand)
            T.box(f"handwerkzeug_{nm}_{seite}_k", (0.46, 0.2, 0.22), T.mat("Werkzeug_rot", "#c8322e"),
                  loc=(0, 0, -0.17), parent=piv, line=0.004, bevel=0.02)
            T.box(f"handwerkzeug_{nm}_{seite}_d", (0.47, 0.21, 0.04), T.mat("Werkzeug_dunkel", "#8e201d"),
                  loc=(0, 0, -0.06), parent=piv, line=0.003, bevel=0.01)
            T.box(f"handwerkzeug_{nm}_{seite}_g", (0.14, 0.03, 0.03), T.mat("Werkzeug_griff", "#1b1b1f"),
                  loc=(0, 0, -0.01), parent=piv, line=0.002)
            for sx in (-1, 1):
                T.box(f"handwerkzeug_{nm}_{seite}_v{sx}", (0.04, 0.215, 0.03), T.mat("Az_chrom", "#d5dae2"),
                      loc=(sx * 0.16, 0, -0.06), parent=piv, line=0.002)
        elif art == "knaeuel":   # Weihnachts-Special: Papas wirres Lichterketten-Knäuel (vor der Brust, beide Hände)
            # Kabelschlingen kreuz und quer, Birnen dunkel; leuchtende Birnen in zwei Gruppen <piv>_a / _b (Skalierung)
            from mathutils import Euler
            import figur as FG
            import props as P
            piv = T.empty(f"handknaeuel_{nm}_{seite}", kw.get("loc", (0.0, -0.12, -0.08)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            ga = T.empty(f"handknaeuel_{nm}_{seite}_a", (0, 0, 0), piv)
            gb = T.empty(f"handknaeuel_{nm}_{seite}_b", (0, 0, 0), piv)
            km = T.mat("Kabel", "#141418")
            sk = kw.get("s", 1.0)
            schlingen = ((0.11, (20, 0, 10)), (0.1, (70, 30, 0)), (0.12, (-40, 60, 20)), (0.09, (10, -70, 45)),
                         (0.1, (95, 10, 80)), (0.08, (-60, -20, -30)))
            ib = 0
            for j, (R, eul) in enumerate(schlingen):
                R *= sk
                ctr = Vector((0.012 * ((j % 3) - 1), 0.01 * ((j % 2) * 2 - 1), 0.01 * (j % 3))) * sk
                m3 = Euler(tuple(math.radians(v) for v in eul)).to_matrix()
                pts = [ctr + m3 @ Vector((R * math.cos(2 * math.pi * k / 18), R * math.sin(2 * math.pi * k / 18), 0))
                       for k in range(19)]
                for k in range(18):
                    P._stab(f"handknaeuel_{nm}_{seite}_kabel_{j}_{k}", tuple(pts[k]), tuple(pts[k + 1]), 0.0065 * sk, km,
                            piv, 0)
                for k in range(0, 18, 3):
                    p = pts[k] + (pts[k] - ctr).normalized() * 0.012 * sk
                    col = FG.LICHTER_FARBEN[ib % 4]
                    T.ellipsoid(f"handknaeuel_{nm}_{seite}_birne_{ib}", (0.016 * sk, 0.016 * sk, 0.022 * sk),
                                T.mat(f"Birne_aus_{col}", FG._shade(col, 0.42)), loc=tuple(p), parent=piv, line=0.0015,
                                segs=8, rings=5)
                    T.ellipsoid(f"handknaeuel_{nm}_{seite}_licht_{ib}", (0.022 * sk, 0.022 * sk, 0.029 * sk),
                                T.mat(f"L_birne_{col}", col), loc=tuple(p), parent=ga if ib % 2 == 0 else gb, line=0.0,
                                segs=8, rings=5)
                    ib += 1
        elif art == "loeffel":   # Weihnachts-Special: Omas großer Holzlöffel mit einem Berg Kartoffelsalat
            import set_eltern as EL
            piv = T.empty(f"handloeffel_{nm}_{seite}", kw.get("loc", (0.0, -0.04, -0.06)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            holz = T.mat("E_holz_loeffel", "#c99a5a")
            T.cylinder(f"handloeffel_{nm}_{seite}_stiel", 0.012, 0.3, holz, loc=(0, 0, -0.1), parent=piv, line=0.002,
                       segs=10)
            T.ellipsoid(f"handloeffel_{nm}_{seite}_kelle", (0.06, 0.03, 0.075), holz, loc=(0, -0.012, -0.29), parent=piv,
                        line=0.002, segs=14, rings=7)
            EL.salat(f"handloeffel_{nm}_{seite}_salat", (0, -0.045, -0.3), r=0.055, h=0.05, parent=piv, stuecke=5)
        elif art == "ketchup":   # Weihnachts-Special: rote Quetschflasche ohne Etikett (Deckel nach oben)
            piv = T.empty(f"handketchup_{nm}_{seite}", kw.get("loc", (0.0, -0.04, -0.07)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            rot_m = T.mat("Ketchup_rot", "#d22b2b")
            T.cylinder(f"handketchup_{nm}_{seite}_k", 0.04, 0.17, rot_m, loc=(0, 0, 0.02), parent=piv, line=0.003,
                       segs=18, r2=0.034)
            T.cylinder(f"handketchup_{nm}_{seite}_schulter", 0.034, 0.03, rot_m, loc=(0, 0, 0.12), parent=piv,
                       line=0.002, segs=18, r2=0.022)
            T.cylinder(f"handketchup_{nm}_{seite}_deckel", 0.023, 0.035, T.mat("Ketchup_deckel", "#f4f2ec"),
                       loc=(0, 0, 0.15), parent=piv, line=0.002, segs=14, r2=0.012)
        elif art == "geschenk":   # Weihnachts-Special: Geschenk mit Schleife (vor der Brust, beide Hände)
            import set_eltern as EL
            piv = T.empty(f"handgeschenk_{nm}_{seite}", kw.get("loc", (0.0, -0.12, -0.06)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            w, d, h = kw.get("groesse", (0.3, 0.22, 0.2))
            EL._geschenk(f"handgeschenk_{nm}_{seite}_g", 0.0, 0.0, w, d, h, kw.get("papier", "#c8242e"),
                         kw.get("schleife", "#f2c84a"), z0=-h / 2, parent=piv)
        elif art == "sockenhand":   # Weihnachts-Special: Socke über die Hand gezogen (Finger stecken im Fuß)
            piv = T.empty(f"handsockenhand_{nm}_{seite}", kw.get("loc", (0.0, 0.0, 0.0)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            wm, rm = T.mat("Socke5", "#f4f4f0"), T.mat("Socke5_rot", "#d23f3f")
            T.ellipsoid(f"handsockenhand_{nm}_{seite}_k", (0.125, 0.085, 0.2), wm, loc=(0, 0, -0.045), parent=piv, line=0.004,
                        segs=16, rings=8)
            T.cylinder(f"handsockenhand_{nm}_{seite}_schaft", 0.05, 0.08, wm, loc=(0, 0, 0.055), parent=piv, line=0.004,
                       segs=16)
            for k, z in enumerate((0.075, 0.05)):
                T.cylinder(f"handsockenhand_{nm}_{seite}_ring_{k}", 0.0515, 0.013, rm, loc=(0, 0, z), parent=piv, line=0,
                           segs=16)
            T.ellipsoid(f"handsockenhand_{nm}_{seite}_spitze", (0.07, 0.07, 0.09), wm, loc=(0, 0.012, -0.15), parent=piv,
                        line=0.004, segs=12, rings=6)
        elif art == "umwickelt":   # Weihnachts-Special: Lichterkette mehrmals um Papas Bauch gewickelt (an „torso“)
            from mathutils import Euler
            import figur as FG
            import props as P
            piv = T.empty(f"handumwickelt_{nm}", kw.get("loc", (0.0, 0.0, 0.0)), hand)
            ga = T.empty(f"handumwickelt_{nm}_a", (0, 0, 0), piv)
            gb = T.empty(f"handumwickelt_{nm}_b", (0, 0, 0), piv)
            km = T.mat("Kabel", "#141418")
            rx, ry = kw.get("r", (0.25, 0.2))
            ib = 0
            for j, (z, kx, ky) in enumerate(kw.get("schlingen", ((0.16, 12, 0), (0.27, -10, 8), (0.36, 6, -12)))):
                m3 = Euler((math.radians(kx), math.radians(ky), 0)).to_matrix()
                n = 24
                pts = [V3 for V3 in (Vector((0, 0, z)) + m3 @ Vector((rx * math.cos(2 * math.pi * k / n),
                                                                      ry * math.sin(2 * math.pi * k / n), 0))
                                     for k in range(n + 1))]
                for k in range(n):
                    P._stab(f"handumwickelt_{nm}_kabel_{j}_{k}", tuple(pts[k]), tuple(pts[k + 1]), 0.006, km, piv, 0)
                for k in range(0, n, 2):
                    p = pts[k] + (pts[k] - Vector((0, 0, pts[k].z))).normalized() * 0.012
                    if p.y > 0.05:   # hinten (vom Rücken verdeckt) keine Birnen
                        continue
                    col = FG.LICHTER_FARBEN[ib % 4]
                    T.ellipsoid(f"handumwickelt_{nm}_birne_{ib}", (0.024, 0.024, 0.032),
                                T.mat(f"Birne_aus_{col}", FG._shade(col, 0.42)), loc=tuple(p), parent=piv, line=0.0015,
                                segs=8, rings=5)
                    T.ellipsoid(f"handumwickelt_{nm}_licht_{ib}", (0.031, 0.031, 0.041), T.mat(f"L_birne_{col}", col),
                                loc=tuple(p), parent=ga if ib % 2 == 0 else gb, line=0.0, segs=8, rings=5)
                    ib += 1
        elif art == "controller":   # Weihnachts-Special: einfacher Gamepad (ohne Marke), quer in den Händen
            piv = T.empty(f"handcontroller_{nm}_{seite}", kw.get("loc", (0.0, -0.06, -0.06)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            gm = T.mat("Controller", "#2a2b33")
            T.box(f"handcontroller_{nm}_{seite}_k", (0.15, 0.06, 0.035), gm, loc=(0, 0, 0), parent=piv, line=0.003,
                  bevel=0.012)
            for sx in (-1, 1):
                T.ellipsoid(f"handcontroller_{nm}_{seite}_griff_{sx}", (0.04, 0.05, 0.03), gm, loc=(sx * 0.065, 0.03, -0.004),
                            parent=piv, line=0.003, segs=12, rings=6)
                T.cylinder(f"handcontroller_{nm}_{seite}_stick_{sx}", 0.011, 0.014, T.mat("Controller_stick", "#4a4c56"),
                           loc=(sx * 0.03, 0.012, 0.022), parent=piv, line=0.0015, segs=10)
            for k, (dx, dy, col) in enumerate(((0.052, -0.012, "#3fbf5a"), (0.064, -0.0, "#e0443c"),
                                                (0.04, -0.0, "#3f7fe0"), (0.052, 0.012, "#f0c23a"))):
                T.cylinder(f"handcontroller_{nm}_{seite}_knopf_{k}", 0.0055, 0.008, T.mat(f"Controller_knopf_{k}", col),
                           loc=(dx, dy - 0.01, 0.019), parent=piv, line=0.001, segs=8)
            for k, (dx, dy) in enumerate(((-0.052, -0.012), (-0.064, 0.0), (-0.04, 0.0), (-0.052, 0.012))):
                T.box(f"handcontroller_{nm}_{seite}_kreuz_{k}", (0.009, 0.009, 0.006), T.mat("Controller_stick", "#4a4c56"),
                      loc=(dx, dy - 0.01, 0.019), parent=piv, line=0.001)
        elif art == "salatgesicht":   # Weihnachts-Special: Kartoffelsalat im Gesicht (an „kopf“), nach dem Reinfallen
            piv = T.empty(f"handsalatgesicht_{nm}", kw.get("loc", (0.0, 0.0, 0.0)), hand)
            sm = T.mat("E_kartoffelsalat", "#ecd27a")
            for k, (x, y, z, r) in enumerate(((0.0, -0.172, 0.14, 0.03), (-0.07, -0.15, 0.1, 0.028), (0.075, -0.15, 0.09, 0.03),
                                              (0.02, -0.165, 0.06, 0.026), (-0.04, -0.16, 0.2, 0.024), (0.06, -0.15, 0.22, 0.022),
                                              (0.0, -0.14, 0.27, 0.026))):
                T.ellipsoid(f"handsalatgesicht_{nm}_{k}", (r * 1.3, r * 0.8, r), sm, loc=(x, y, z), parent=piv, line=0.0015,
                            segs=10, rings=6)
            T.ellipsoid(f"handsalatgesicht_{nm}_gurke", (0.026, 0.008, 0.026), T.mat("E_gurke", "#7fbf5a"),
                        loc=(0.035, -0.178, 0.16), parent=piv, line=0.0015, segs=10, rings=5)
        elif art == "strickzeug":   # „In dieser Stadt“: zwei Stricknadeln mit Strickstück, Schal hängt bis zum Boden
            piv = T.empty(f"handstrick_{nm}_{seite}", kw.get("loc", (0.0, -0.05, -0.08)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            nm_ = T.mat("Stricknadel", "#d9dde3")
            for k, (dx, a) in enumerate(((-0.03, 28), (0.03, -28))):
                o = T.cylinder(f"handstrick_{nm}_{seite}_nadel_{k}", 0.0045, 0.26, nm_, loc=(dx, 0.0, 0.04), parent=piv,
                               line=0.001, segs=8)
                o.rotation_euler[1] = math.radians(a)
                T.ellipsoid(f"handstrick_{nm}_{seite}_kugel_{k}", (0.012, 0.012, 0.012), T.mat("Nadelkugel", "#e8434f"),
                            loc=(dx + math.sin(math.radians(a)) * 0.13, 0.0, 0.04 + math.cos(math.radians(a)) * 0.13),
                            parent=piv, line=0.001, segs=8, rings=5)
            farben = ("#e8434f", "#f4efe6", "#3f8f57")
            b_, h_ = kw.get("breite", 0.16), kw.get("hoehe", 0.07)
            for k in range(kw.get("streifen", 9)):     # Schal: Streifen, der nach unten hängt
                T.box(f"handstrick_{nm}_{seite}_schal_{k}", (b_, 0.022, h_), T.mat(f"Schal_{k % 3}", farben[k % 3]),
                      loc=(0.0, 0.004, -0.02 - h_ * k), parent=piv, line=0.0015, bevel=0.008)
        elif art == "stecker":     # „In dieser Stadt“: Netzstecker mit Kabel (Oma hält ihn hoch)
            piv = T.empty(f"handstecker_{nm}_{seite}", kw.get("loc", (0.0, -0.04, -0.08)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            T.box(f"handstecker_{nm}_{seite}_k", (0.05, 0.035, 0.06), T.mat("Stecker", "#f2f2ee"), parent=piv, line=0.002,
                  bevel=0.008)
            for sx in (-1, 1):
                T.cylinder(f"handstecker_{nm}_{seite}_stift_{sx}", 0.004, 0.03, T.mat("Steckerstift", "#c9ced6"),
                           loc=(sx * 0.0095, 0.0, 0.044), parent=piv, line=0, segs=8)
            km = T.mat("Kabel", "#141418")
            pts = [(0.0, 0.0, -0.03), (0.02, 0.03, -0.25), (0.05, 0.05, -0.55), (0.03, 0.08, -0.9), (-0.05, 0.1, -1.3)]
            import props as P_
            for k in range(len(pts) - 1):
                P_._stab(f"handstecker_{nm}_{seite}_kabel_{k}", pts[k], pts[k + 1], 0.007, km, piv)
        elif art == "powerbank":   # „In dieser Stadt“: Powerbank mit Kabel zum Handy (in der anderen Hand)
            piv = T.empty(f"handpower_{nm}_{seite}", kw.get("loc", (0.0, -0.035, -0.07)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            T.box(f"handpower_{nm}_{seite}_k", (0.07, 0.022, 0.13), T.mat("Powerbank", "#2b2f3a"), parent=piv, line=0.003,
                  bevel=0.008)
            for k in range(4):   # Ladeanzeige: vier grüne Punkte
                T.cylinder(f"handpower_{nm}_{seite}_led_{k}", 0.004, 0.004, T.mat("L_led", "#39f08a"),
                           loc=(-0.018 + 0.012 * k, -0.012, 0.045), parent=piv, line=0, axis="Y", segs=8)
            T.cylinder(f"handpower_{nm}_{seite}_kabel", 0.005, 0.16, T.mat("Kabel_weiss", "#e8e8e8"),
                       loc=(0.0, 0.0, 0.14), parent=piv, line=0, segs=8)
        elif art == "kerze":       # „In dieser Stadt“: Kerze mit Tropfschutz und Flamme (Nachbarn singen)
            piv = T.empty(f"handkerze_{nm}_{seite}", kw.get("loc", (0.0, -0.045, -0.05)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            T.cylinder(f"handkerze_{nm}_{seite}_k", 0.022, 0.2, T.mat("Kerze", "#f6f1e2"), loc=(0, 0, 0.08), parent=piv,
                       line=0.002, segs=14)
            T.cylinder(f"handkerze_{nm}_{seite}_schutz", 0.05, 0.006, T.mat("Tropfschutz", "#e8434f"), loc=(0, 0, -0.01),
                       parent=piv, line=0.002, segs=16)
            T.ellipsoid(f"handkerze_{nm}_{seite}_flamme", (0.018, 0.018, 0.04), T.mat("L_flamme", "#ffcf4a"),
                        loc=(0, 0, 0.21), parent=piv, line=0, segs=10, rings=6)
            T.ellipsoid(f"handkerze_{nm}_{seite}_kern", (0.008, 0.008, 0.02), T.mat("L_flammenkern", "#fff6d6"),
                        loc=(0, -0.012, 0.2), parent=piv, line=0, segs=8, rings=5)
        elif art == "bruststueck":   # „In dieser Stadt“: Bruststück des Stethoskops (silberne Scheibe) in der Hand
            piv = T.empty(f"handbrust_{nm}_{seite}", kw.get("loc", (0.0, -0.04, -0.09)), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            T.cylinder(f"handbrust_{nm}_{seite}_k", 0.028, 0.014, T.mat("Stetho_silber", "#cfd5dc"), parent=piv,
                       line=0.002, axis="Y", segs=18)
            T.cylinder(f"handbrust_{nm}_{seite}_s", 0.006, 0.06, T.mat("Stetho_schlauch", "#2a2c32"), loc=(0, 0, 0.04),
                       parent=piv, line=0, segs=8)
        elif art in ("kanister", "kabel", "wurst", "nackenkissen", "klebeband", "tapepaket", "muenzen"):
            # „Das Last-Minute-Geschenk“: Tankstellen-Ware in der Hand (Nackenkissen an „hals“)
            import props as P
            std = {"kanister": (0.0, -0.05, -0.2), "kabel": (0.0, -0.04, -0.06), "wurst": (0.0, -0.035, -0.07),
                   "nackenkissen": (0.0, 0.02, 0.03), "klebeband": (0.0, -0.04, -0.07),
                   "tapepaket": (0.0, -0.13, -0.18), "muenzen": (0.0, -0.035, -0.06)}[art]
            pn = kw.get("name", f"hand{art}_{nm}_{seite}")
            piv = T.empty(pn, kw.get("loc", std), hand)
            piv.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            pre = f"{pn}_s"
            if art == "kanister":
                P.kanister(pre, piv, s=kw.get("s", 1.0))
            elif art == "kabel":
                P.starthilfekabel(pre, piv, s=kw.get("s", 1.0))
            elif art == "wurst":
                P.bockwurst(pre, piv, s=kw.get("s", 1.15))
            elif art == "nackenkissen":
                P.nackenkissen(pre, piv, s=kw.get("s", 1.0), farbe=kw.get("farbe", "#ff9f1c"))
            elif art == "klebeband":
                P.klebebandrolle(pre, piv, s=kw.get("s", 1.0), voll=kw.get("voll", True))
            elif art == "tapepaket":
                P.tapepaket(pre, piv, groesse=kw.get("groesse", (0.24, 0.14, 0.3)), seed=kw.get("seed", 1))
            else:   # eine Handvoll Kleingeld (flach auf der Handfläche)
                import random as _r
                rnd = _r.Random(7)
                for k in range(kw.get("n", 7)):
                    P.muenze(f"{pre}_{k}", piv, (rnd.uniform(-0.03, 0.03), rnd.uniform(-0.012, 0.012),
                                                 rnd.uniform(-0.03, 0.03)),
                             rot=(90 + rnd.uniform(-25, 25), rnd.uniform(-30, 30), 0), gold=k % 3 != 0)
        elif art == "handtasche":        # „Neujahrsmorgen“: Omas Handtasche (Griff in der Hand)
            import props as P
            piv = P.handtasche(kw.get("name", f"handtasche_{nm}"), hand, kw.get("loc", (0.0, -0.02, -0.07)), kw.get("rot", (0, 0, 0)),
                               s=kw.get("s", 1.0))
        elif art == "besen":
            import props as P
            piv = P.besen(kw.get("name", f"besen_{nm}"), hand, kw.get("loc", (0.0, -0.03, -0.06)), kw.get("rot", (0, 0, 0)), s=kw.get("s", 1.0))
        elif art in ("dackel", "objekt"):   # ein bewegliches Teil des Sets (Dackel, Leinenrest) wird getragen
            d = bpy.data.objects[kw.get("name", "dackel")]
            d.parent = hand
            d.matrix_parent_inverse.identity()
            d.location = kw.get("loc", (0.0, -0.2, 0.2))
            d.rotation_euler = tuple(math.radians(v) for v in kw.get("rot", (0, 0, 0)))
            piv = None
        elif art == "tuete":
            piv = T.empty(f"handtuete_{nm}_{seite}", (0.0, -0.02, -0.2), hand)
            T.box(f"handtuete_{nm}_{seite}_k", (0.3, 0.16, 0.34), T.mat("Tuete", "#f3efe4"), parent=piv, line=0.004,
                  bevel=0.02)
            for k in range(3):
                T.cylinder(f"handtuete_{nm}_{seite}_d{k}", 0.036, 0.13, T.mat("Dose_gruen", "#4fe04a"),
                           loc=(-0.09 + 0.09 * k, 0, 0.2), parent=piv, line=0.004, segs=12)
        if kw.get("welt") and hand is not None and piv is not None:
            c.ausrichten.append((piv, hand, kw["welt"]))


def ausrichten(c, cam, t_std):
    """„Das Last-Minute-Geschenk“: Requisiten in der Hand so drehen, dass sie zur Zeit t (Vorgabe welt["t"], sonst
    t_std) in Weltlage stehen: oben = welt["oben"] (Standard +Z), Vorderseite (−Y der Requisite) zeigt nach welt["vorn"]
    ("kamera": waagerecht zur Kamera, oder ein Weltvektor), der Punkt welt["griff"] (lokal in der Requisite) sitzt im
    Griffpunkt der Hand (Handwurzel + a · Fingerrichtung + b · Handflächennormale, welt["hand"] = (a, b))."""
    for piv, hand, w in c.ausrichten:
        t = w.get("t", t_std)
        c.pov.pose_at(t)
        cp = cam.location.copy()
        for a in c.a.values():
            if a.base_pos is not None:
                a.pose_at(t, cp)
        bpy.context.view_layer.update()
        mh = hand.matrix_world.copy()
        r3 = mh.to_3x3().normalized()
        palm, tip = (r3 @ Vector((0, -1, 0))).normalized(), (r3 @ Vector((0, 0, -1))).normalized()
        ha, hb = w.get("hand", (0.05, 0.025))
        griff = mh.translation + tip * ha + palm * hb
        z = Vector(w.get("oben", (0, 0, 1))).normalized()
        vorn = w.get("vorn", "kamera")
        n = (cp - griff) if vorn == "kamera" else Vector(vorn)
        n = (n - z * n.dot(z)).normalized()
        y = -n
        x = y.cross(z).normalized()
        y = z.cross(x).normalized()
        from mathutils import Matrix
        d = Matrix((x, y, z)).transposed()
        pos = griff - d @ Vector(w.get("griff", (0, 0, 0)))
        wm = d.to_4x4()
        wm.translation = pos
        piv.matrix_basis = mh.inverted() @ wm
        if os.environ.get("HAENDE"):
            print(f"AUSRICHTEN {piv.name} t={t:.2f} griff=({griff.x:.3f},{griff.y:.3f},{griff.z:.3f}) "
                  f"pivot=({pos.x:.3f},{pos.y:.3f},{pos.z:.3f})")
    bpy.context.view_layer.update()


def projektion(c, sc, cam, frames, zeit):
    """Bildposition (0..1, y nach unten) und Größe der markierten Punkte je Bild, mit Sichtprüfung."""
    from bpy_extras.object_utils import world_to_camera_view
    out = {}
    if not c.punkte:
        return out
    O = bpy.data.objects
    for f in frames:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        cp = cam.matrix_world.translation.copy()
        rec = {}
        for key, nm in c.punkte.items():
            ob = O.get(nm)
            if ob is None:
                continue
            p = ob.matrix_world.translation.copy()
            co = world_to_camera_view(sc, cam, p)
            if co.z <= 0:
                continue
            d = p - cp
            hit, loc, _n, _i, hob, _m = sc.ray_cast(dg, cp, d.normalized(), distance=d.length - 20.0)
            frei = not hit
            # Größe: Radius der Scheibe in Bildbreiten (Brennweite, Abstand)
            r = 16.0 / d.length * cam.data.lens / cam.data.sensor_width
            rec[key] = [round(co.x, 4), round(1 - co.y, 4), round(r, 4), 1 if frei else 0]
        if rec:
            out[str(f)] = rec
    return out


def gesichter(c, sc, cam, frames):
    """Bildposition (0..1, y nach unten) von Mund und Augenhöhe jeder sichtbaren Figur: damit kein Untertitel einen
    Mund verdeckt und kein Gesicht unter den TikTok-Knöpfen liegt (Prüfung: koepfe.py)."""
    from bpy_extras.object_utils import world_to_camera_view
    O = bpy.data.objects
    out = {}
    for f in frames:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        cp = cam.matrix_world.translation.copy()
        rec = {}
        for nm, a in c.a.items():
            ob = O.get(f"{nm}_mund")
            if a.base_pos is None or ob is None:
                continue
            p = ob.matrix_world.translation.copy()
            co = world_to_camera_view(sc, cam, p)
            if co.z <= 0.05 or not (-0.1 < co.x < 1.1 and -0.1 < co.y < 1.1):
                continue
            oben = world_to_camera_view(sc, cam, ob.matrix_world @ Vector((0, 0, 0.18)))
            d = p - cp
            hit, loc, _n, _i, hob, _m = sc.ray_cast(dg, cp, d.normalized(), distance=max(0.02, d.length - 0.07))
            rec[nm] = [round(co.x, 4), round(1 - co.y, 4), round(1 - oben.y, 4), round(d.length, 2), 0 if hit else 1]
        out[str(f)] = rec
    return out


def run(shot, t0, t1, base_dir, out_dir, test=False, only=None, out_path=None):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(base_dir, f'{shot["set"]}.blend'))
    fehlt = [im.name for im in bpy.data.images if im.filepath and not im.packed_file and not os.path.exists(bpy.path.abspath(im.filepath))]
    if fehlt:      # sonst rechnet Blender kommentarlos mit knallpinken Flächen (Pfade gelten ab dem Ordner der .blend-Datei)
        sys.exit("FEHLER: Texturen fehlen: " + ", ".join(sorted(fehlt)))
    names = json.load(open(os.path.join(base_dir, f'{shot["set"]}.json')))
    sc = bpy.context.scene
    look = SETLOOK[shot["set"]]
    hq = shot["id"].startswith("00") or shot.get("hq", False)
    guete = os.environ.get("GUETE", "1080:8" if hq else "720:FXAA").split(":")      # Breite:Kantenglättung, für alle Einstellungen erzwingbar
    T.setup(res=(int(guete[0]), int(guete[0]) * 16 // 9), aa=guete[1], bg=look["bg"], shadow=look["shadow"], light=look["light"])
    if test and only is None:
        sc.render.resolution_percentage = 50
    if only is not None:
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
        sc.display.render_aa = "8"
    c = Ctx(shot, int(round(t0 * FPS)) / FPS - 0.02, t1)
    seeds = {"Gamer": 3, "Gamer_s": 3, "Nikolaus": 5, "Muellmann": 5, "Kassierer": 7, "Oma": 2, "Kind1": 4,
             "Kind2": 6, "Mutter": 8, "Typ": 9, "Polizist": 11, "Polizistin": 12, "Mama": 13, "Papa": 14,
             "Joggerin": 15, "Oma_s": 2, "Typ_s": 9, "Empfang": 16, "Tierarzt": 17, "Kontrolleur": 18,
             "Kontrolleur_s": 18, "Mutter_s": 8, "Maske": 19, "Regie": 20, "Regie_s": 20, "Zombie1": 21,
             "Zombie1_s": 21, "Zombie2": 22, "Zombie2_s": 22, "Zombie3": 23, "Zombie3_s": 23, "Zombie4": 24,
             "Zombie4_s": 24, "Anzug": 25, "Anzug_s": 25, "Techniker": 26, "Opa_s": 27, "Bernd_s": 28, "Gabi_s": 29,
             "Buerger": 30, "Gabi": 29, "Bernd": 28, "Kind3": 31, "Nachbar1": 41, "Nachbar2": 42, "Nachbar3": 43,
             "Nachbar4": 44, "Nachbar5": 45}
    for nm, rn in names.items():
        c.a[nm] = AN.Actor(rn, seated=nm.endswith("_s"), seed=seeds.get(nm, 1))
    cam = sc.camera
    cam.data.clip_end = 4000.0
    cam.data.clip_start = 0.03
    c.pov = AN.POV(cam, seed=hash(shot["id"]) % 97)
    shot["fn"](c)
    hand_props(c)
    if look.get("dunst") or getattr(c, "dunst", None):   # Folge kann den Dunst je Einstellung ändern: c.dunst = (…)
        dunst(sc, *(getattr(c, "dunst", None) or look["dunst"]), verlauf=getattr(c, "dunst_verlauf", None))
    O = bpy.data.objects
    mond = O.get("mond")
    if mond is not None:   # Scheibe dreht sich immer zur Kamera
        con = mond.constraints.new("TRACK_TO")
        con.target = cam
        con.track_axis = "TRACK_NEGATIVE_Y"
        con.up_axis = "UP_Z"
    unused = [a for a in c.a.values() if a.base_pos is None]
    for a in unused:
        a.o["root"].location = (0, -80, -40)
    f0 = int(round(t0 * FPS)) + 1
    f1 = max(f0, int(round(t1 * FPS)))
    frames = list(range(f0, f1 + 1))
    if test:
        frames = sorted(set([f0, (f0 + f1) // 2, f1]))
    if os.environ.get("NURKOEPFE"):          # nur Gesichter vermessen, kein Bild rechnen (koepfe.py)
        frames = sorted(set(list(range(f0, f1 + 1, 5)) + [f1]))
    if only is not None:
        frames = [int(round(only * FPS)) + 1]
    zeit = getattr(c, "zeit", None) or (lambda x: x)
    if c.ausrichten:
        ausrichten(c, cam, zeit((f0 - 1) / FPS) + 0.02)
    for f in frames:
        t = zeit((f - 1) / FPS)
        c.pov.pose_at(t)
        c.pov.keys(f)
        cp = cam.location.copy()
        for a in c.a.values():
            if a.base_pos is not None:
                a.pose_at(t, cp)
                a.keys(f)
        if os.environ.get("HAENDE"):   # Prüfhilfe: Lage der Hände (Handfläche −Y, Finger −Z) in Weltkoordinaten
            bpy.context.view_layer.update()
            for nm_, a in c.a.items():
                if a.base_pos is None:
                    continue
                for s_ in ("l", "r"):
                    m = a.o[f"hand_{s_}"].matrix_world
                    p, r3 = m.translation, m.to_3x3()
                    pa, ti = (r3 @ Vector((0, -1, 0))).normalized(), (r3 @ Vector((0, 0, -1))).normalized()
                    print(f"HAND {shot['id']} f{f} {nm_} {s_} pos=({p.x:.3f},{p.y:.3f},{p.z:.3f}) "
                          f"palm=({pa.x:.2f},{pa.y:.2f},{pa.z:.2f}) tip=({ti.x:.2f},{ti.y:.2f},{ti.z:.2f})")
        wackeln = {}
        for kind, name, achse, keys, ease in c.props:
            ob = O.get(name)
            if ob is None:
                continue
            if kind == "wackel":   # mehrere Wackler am selben Objekt addieren sich
                a_, b_, amp, fq = keys
                w = 0.0
                if a_ <= t <= b_:
                    w = amp * math.sin(2 * math.pi * fq * (t - a_)) * math.sin(math.pi * (t - a_) / max(b_ - a_, 1e-3))
                wackeln[(name, achse)] = wackeln.get((name, achse), 0.0) + w
                continue
            if kind == "huepf":
                a_, b_, amp, fq = keys
                base = ob.get("_ruhe_z")
                if base is None:
                    ob["_ruhe_z"] = base = ob.location.z
                w = 0.0
                if a_ <= t <= b_:
                    w = amp * abs(math.sin(2 * math.pi * fq * (t - a_)))
                ob.location.z = base + w
                ob.keyframe_insert("location", frame=f)
                continue
            val = prop_wert(keys, t, ease)
            if kind == "rel":
                base = ob.get("_ruhe_loc")
                if base is None:
                    ob["_ruhe_loc"] = base = tuple(ob.location)
                ob.location = Vector(base) + Vector(val)
                ob.keyframe_insert("location", frame=f)
                continue
            if kind == "skal":
                v = (val, val, val) if isinstance(val, (int, float)) else val
                ob.scale = tuple(max(0.001, x) for x in v)
                ob.keyframe_insert("scale", frame=f)
                continue
            if kind == "rot":
                ob.rotation_euler[achse] = math.radians(val)
                ob.keyframe_insert("rotation_euler", frame=f)
            else:
                ob.location = Vector(val)
                ob.keyframe_insert("location", frame=f)
        gedreht = {(nm_, ax_) for kind_, nm_, ax_, *_ in c.props if kind_ == "rot"}
        for (name, achse), w in wackeln.items():
            ob = O.get(name)
            if (name, achse) in gedreht:      # Drehung dieser Achse ist animiert: um den aktuellen Wert wackeln
                base = math.degrees(ob.rotation_euler[achse])
            else:                             # Ruhelage je Achse merken (nicht je Objekt)
                base = ob.get(f"_ruhe{achse}")
                if base is None:
                    ob[f"_ruhe{achse}"] = base = math.degrees(ob.rotation_euler[achse])
            ob.rotation_euler[achse] = math.radians(base + w)
            ob.keyframe_insert("rotation_euler", frame=f)
    for a in unused:
        a.o["root"].keyframe_insert("location", frame=f0)
    os.makedirs(out_dir, exist_ok=True)
    if test:
        sc.render.image_settings.file_format = "PNG"
    else:
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 95
    sc.render.image_settings.color_mode = "RGB"
    t_start = time.time()
    pkt = projektion(c, sc, cam, frames, zeit)
    if out_path is None:
        json.dump(pkt, open(os.path.join(out_dir, f'punkte_{shot["id"]}.json'), "w"))
        gf = frames if test else sorted(set(list(range(f0, f1 + 1, 6)) + [f1]))
        json.dump(gesichter(c, sc, cam, gf), open(os.path.join(out_dir, f'gesicht_{shot["id"]}.json'), "w"))
        if os.environ.get("NURKOEPFE"):
            return
    else:
        json.dump(pkt, open(os.path.join(out_dir, "punkte_standbild.json"), "w"))
    if test or only is not None:
        for f in frames:
            sc.frame_set(f)
            if os.environ.get("ORTE"):     # nur zum Einrichten: Weltpositionen ausgeben
                print("KAMERA", tuple(round(v, 3) for v in cam.matrix_world.translation))
                for ob in O:
                    if any(ob.name.startswith(p_) for p_ in os.environ["ORTE"].split(",")):
                        m3 = ob.matrix_world.to_3x3()
                        print("ORT", ob.name, tuple(round(v, 3) for v in ob.matrix_world.translation), "skal", tuple(round(v, 3) for v in ob.matrix_world.to_scale()),
                              "z-achse", tuple(round(v, 2) for v in m3.col[2].normalized()))
                        if os.environ.get("MATRIX"):
                            print("MAT", ob.name, [[round(m3.normalized()[i][j], 4) for j in range(3)] for i in range(3)])
            sc.render.filepath = out_path or os.path.join(out_dir, f'test_{shot["id"]}_{f:05d}.png')
            bpy.ops.render.render(write_still=True)
    else:
        sc.frame_start, sc.frame_end = f0, f1
        sc.render.filepath = os.path.join(out_dir, "f_#####")
        bpy.ops.render.render(animation=True)
    print(f'{shot["id"]}: {len(frames)} Bilder ({t0:.2f}-{t1:.2f}s) in {time.time() - t_start:.0f}s', flush=True)


def main():
    if sys.argv[-4] == "standbild":
        sid, t = sys.argv[-3].split(":")
        for s, a, b in shot_times():
            if s["id"] == sid:
                run(s, a, b, sys.argv[-2], os.path.dirname(sys.argv[-1]), test=True, only=float(t),
                    out_path=sys.argv[-1])
        return
    which, base_dir, out_dir = sys.argv[-4:-1] if sys.argv[-1] == "test" else sys.argv[-3:]
    test = sys.argv[-1] == "test"
    allt = shot_times()
    if which == "liste":
        os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
        json.dump([dict(id=s["id"], set=s["set"], t0=round(a, 3), t1=round(b, 3), fx=s.get("fx", []),
                        rueckblick=s.get("rueckblick", False)) for s, a, b in allt],
                  open(os.path.join(HERE, "build", "shots.json"), "w"), indent=1)
        for s, a, b in allt:
            print(f'{s["id"]:22} {s["set"]:8} {a:7.2f} {b:7.2f} {b - a:5.2f}s')
        return
    ids = [s["id"] for s, _, _ in allt] if which == "alle" else which.split(",")
    for s, a, b in allt:
        if s["id"] in ids:
            run(s, a, b, base_dir, out_dir, test)


if __name__ == "__main__":
    main()
