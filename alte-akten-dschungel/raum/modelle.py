"""Modelle für Fall 06: viermotoriges Propellerflugzeug der sechziger Jahre (ganz und zerbrechend), Dreiersitz mit Mädchen im freien Fall.

Alles aus Zahlen gebaut. Maße des Flugzeugs nach öffentlichen Typdaten: Länge 31,8 m, Spannweite 30,2 m, Rumpf 3,45 m, Propeller 4,1 m.
Flugzeug: x von der Nase (0) nach hinten, y quer, z hoch. Sitzreihe: x = Blickrichtung, y quer, z hoch, Ursprung am Boden unter dem mittleren Sitz."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import bau as B

ZM, RR = 0.0, 1.725                                                       # Rumpfachse und Rumpfradius
RX = np.array([0, .08, .3, .8, 1.5, 2.4, 3.4, 4.6, 21.0, 23.5, 26.0, 28.5, 30.5, 31.7])
RH = np.array([.03, .25, .52, .88, 1.18, 1.42, 1.60, 1.725, 1.725, 1.66, 1.42, 1.02, .55, .12])
RZ = np.array([-.35, -.35, -.34, -.30, -.24, -.16, -.08, 0, 0, .05, .22, .52, .80, .95])


def rumpf_r(x):
    from scipy.interpolate import PchipInterpolator as Q
    return Q(RX, RH)(x), Q(RX, RZ)(x) + ZM


def aluminium(name="alu", hell=.60, fenster=True):
    """Blankes Blech der sechziger Jahre: Felder, Nietenreihen, Schmutzfahnen, dunkler Streifen auf Fensterhöhe, erleuchtete Fenster."""
    k = B.Knoten(name, .5)
    x, y, z = k.xyz()
    w = k.re("DIVIDE", k.re("ARCTAN2", y, z), math.radians(20)) if fenster else k.re("DIVIDE", y, 1.0)
    fx = k.re("DIVIDE", x, 1.6 if fenster else 1.1)
    cb = k.n.new("ShaderNodeCombineXYZ")
    k.l.new(k.re("FLOOR", fx), cb.inputs[0]); k.l.new(k.re("FLOOR", w), cb.inputs[1])
    wn = k.n.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "2D"; k.l.new(cb.outputs[0], wn.inputs["Vector"])
    feld = k.bereich(wn.outputs["Value"], 0, 1, .76, 1.12)
    rx, rw = (k.re("ABSOLUTE", k.re("SUBTRACT", k.re("FRACT", q), .5)) for q in (fx, w))
    fuge = k.re("MINIMUM", k.bereich(rx, .491, .496, 1, 0), k.bereich(rw, .480, .491, 1, 0))
    schmutz = k.bereich(k.rauschen(.8, 9, (.35, 1, 1.6)), .36, .66, .55, 1.08)
    fahne = k.bereich(k.rauschen(2.4, 7, (.16, 2.2, 2.2)), .40, .64, .72, 1.05)
    h = k.re("MULTIPLY", k.re("MULTIPLY", feld, schmutz), k.re("MULTIPLY", fahne, hell)); h = k.re("MULTIPLY", h, k.bereich(fuge, 0, 1, .30, 1))
    rauh = k.bereich(k.rauschen(3.2, 6), .3, .7, .24, .48)
    if fenster:
        oben = k.bereich(z, .98, 1.02, 0, 1); h = k.re("ADD", k.re("MULTIPLY", h, k.bereich(oben, 0, 1, 1, .15)), k.re("MULTIPLY", oben, .66))      # weiß lackiertes Dach
        streif = k.re("MULTIPLY", k.bereich(z, .02, .05, 0, 1), k.bereich(z, .93, .96, 1, 0)); h = k.re("MULTIPLY", h, k.bereich(streif, 0, 1, 1, .32))
        px = k.re("DIVIDE", k.re("MULTIPLY", k.re("SUBTRACT", k.re("FRACT", k.re("DIVIDE", x, .96)), .5), .96), .20); pz = k.re("DIVIDE", k.re("SUBTRACT", z, .50), .27)
        oval = k.re("ADD", k.re("POWER", k.re("ABSOLUTE", px), 4.0), k.re("POWER", k.re("ABSOLUTE", pz), 4.0))
        da = k.re("MULTIPLY", k.bereich(x, 4.75, 4.77, 0, 1), k.bereich(x, 22.9, 22.92, 1, 0)); fe = k.re("MULTIPLY", k.bereich(oval, .90, 1.10, 1, 0), da)
        h = k.re("MULTIPLY", h, k.bereich(k.re("MULTIPLY", k.bereich(oval, 1.9, 2.3, 1, 0), da), 0, 1, 1, .70)); h = k.re("MULTIPLY", h, k.bereich(fe, 0, 1, 1, .10))
        k.b.inputs["Emission Color"].default_value = (1, 1, 1, 1); k.setze("Emission Strength", k.re("MULTIPLY", fe, 1.5))
        k.setze("Metallic", k.re("MULTIPLY", k.bereich(fe, 0, 1, .75, 0), k.bereich(oben, 0, 1, 1, .1)))
    else:
        k.setze("Metallic", .78)
    k.l.new(k.grau(h), k.b.inputs["Base Color"]); k.setze("Roughness", rauh); k.beule(fuge, .30, .006)
    return k.m


def leerobjekt(name, eltern=None, ort=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); o.location = ort; bpy.context.scene.collection.objects.link(o)
    if eltern:
        o.parent = eltern
    return o


def _haut(name, xs, eltern, ma, zack=(None, None), K=72, dicke=1.0, seed=1, um=False):
    """Rumpfstück zwischen xs[0] und xs[-1]; zack = (vorn, hinten): Kante ausgefranst."""
    r, z = rumpf_r(xs); q = np.stack([B.kreis(x, 0, zz, rr * dicke, rr * dicke, K) for x, rr, zz in zip(xs, r, z)]); g = np.random.default_rng(seed)
    for k, tief in zip((0, -1), zack):
        if tief:
            n = np.interp(np.arange(K), np.arange(0, K + 1, 3), np.r_[(w := g.uniform(-1, 1, K // 3)), w[0]]) * tief + g.uniform(-.25, .25, K) * tief
            q[k, :, 0] += n
    if um:
        q = q[:, ::-1]
    return B.ringe(name, q, ma, (False, False), True, eltern, 50)


def propeller(x, y, z, e, ma, dunkel, drehen=0.0, r=2.05):
    """Vier breite Blätter mit eckigen Spitzen, Nabe; dazu eine durchscheinende Scheibe (Drehunschärfe)."""
    v, f = [], []
    for k in range(4):
        a = k * math.pi / 2 + drehen
        for q, b, w in ((.22, .16, .95), (.6, .22, .70), (1.2, .25, .48), (r * .97, .24, .30), (r, .22, .30)):
            for s in (-1, 1):
                dx, dq = s * b * math.sin(w), s * b * math.cos(w)
                v.append((x + dx, y + q * math.cos(a) - dq * math.sin(a), z + q * math.sin(a) + dq * math.cos(a)))
        o = 10 * k; f += [(o + 2 * j, o + 2 * j + 1, o + 2 * j + 3, o + 2 * j + 2) for j in range(4)]
    B.netz("blatt", v, f, dunkel, True, e)
    B.ringe("nabe", [B.kreis(x + u, y, z, q, q, 28) for u, q in ((-.62, .01), (-.52, .12), (-.30, .24), (.0, .31), (.12, .32))], ma, eltern=e)


def scheibe(x, y, z, e, r=2.05, drehen=0.0, deck=.20):
    """Drehkreis des laufenden Propellers mit verwischten Blättern."""
    k = B.Knoten("prop", .1); s = k.n.new("ShaderNodeSeparateXYZ"); k.l.new(k.ort(True), s.inputs["Vector"])
    a = k.re("ARCTAN2", s.outputs["Z"], s.outputs["Y"]); welle = k.re("POWER", k.re("ABSOLUTE", k.re("SINE", k.re("ADD", k.re("MULTIPLY", a, 2.0), drehen))), 3.0)
    k.setze("Alpha", k.bereich(welle, 0, 1, deck * .15, deck * 2.2)); k.b.inputs["Base Color"].default_value = (.55, .55, .55, 1); k.setze("Roughness", .5)
    w = np.linspace(0, 2 * np.pi, 64, endpoint=False); o = B.netz("scheibe", np.r_[[(0, 0, 0)], np.c_[np.zeros(64), r * np.cos(w), r * np.sin(w)]], [(0, i + 1, (i + 1) % 64 + 1) for i in range(64)], k.m, eltern=e)
    o.location = (x, y, z); return o


def fluegel(s, e, al, stahl, dunkel, drehen, laeuft=True, wurzel=1.05, deck=.20):
    """Gerade Tragfläche der Seite s mit zwei Triebwerken."""
    B.flaeche("fluegel", [(s * wurzel, 10.15, 5.8, -1.02), (s * 4.9, 10.75, 4.9, -.66), (s * 9.6, 11.55, 3.7, -.20), (s * 15.1, 12.55, 2.25, .34)], al, e, dick=.14)
    B.flaeche("spitze", [(s * 15.1, 12.55, 2.25, .34), (s * 15.32, 12.95, 1.45, .37)], al, e, dick=.10)
    for y, zz, xv in ((4.75, -.42, 7.35), (9.55, .02, 8.15)):
        pr = ((0, .36), (.08, .46), (.6, .56), (1.8, .60), (3.4, .60), (5.0, .50), (6.3, .30), (6.9, .10))
        B.ringe("gondel", [B.kreis(xv + u, s * y, zz + .10 * min(1, u / 2), q, q * 1.12, 36) for u, q in pr], al, (True, True), True, e, 60)
        B.ringe("einlauf", [B.kreis(xv + .02 + u, s * y, zz - .30, q, q * .8, 24) for u, q in ((0, .20), (.5, .22), (1.6, .10))], dunkel, eltern=e)
        B.rohr("auspuff", xv + 5.9, xv + 7.5, s * y, zz + .34, .20, .16, stahl, 20, e)
        if laeuft:
            propeller(xv - .12, s * y, zz, e, stahl, dunkel, drehen + y); scheibe(xv - .12, s * y, zz, e, drehen=(drehen + y) * 2, deck=deck)
        else:
            propeller(xv - .12, s * y, zz, e, stahl, dunkel, drehen)


def flugzeug(drehen=0.0, hell=.60, bruch=None, laeuft=True, deck=.20):
    """Ganzes Flugzeug (bruch=None) oder in Teilen; gibt {Teil: Leerobjekt} zurück: vorn, hinten, links, rechts."""
    al, fl = aluminium("alu", hell), aluminium("alu2", hell * .92, False); stahl, dunkel = B.mat("stahl", .42, .30, .9), B.mat("dunkel", .03, .4, .3)
    glas, rahmen, innen = B.mat("glas", .012, .05, spiegel=.9), B.mat("rahmen", .10, .4, .4), B.mat("innen", .22, .8)
    alles = leerobjekt("flugzeug"); T = {n: leerobjekt(n, alles) for n in ("vorn", "hinten", "links", "rechts")}; bx = bruch or 14.4
    x1 = np.r_[np.linspace(0, 1, 9) ** 2 * 4.6, np.linspace(4.6, bx, 26)[1:]]; x2 = np.r_[np.linspace(bx, 21, 18), np.linspace(21, 31.7, 26)[1:]]; z = .55 if bruch else None
    _haut("rumpf", x1, T["vorn"], al, (None, z), seed=3); _haut("rumpf", x2, T["hinten"], al, (z, None), seed=4)
    if bruch:                                                             # Innenleben an der Bruchstelle: Innenhaut, Spanten, Boden, Sitzreihen, Kabel
        for n, a, b, sd in (("vorn", bx - 6.5, bx - .10, 5), ("hinten", bx + .10, bx + 6.5, 6)):
            _haut("innenhaut", np.linspace(a, b, 14), T[n], innen, ((None, .3) if n == "vorn" else (.3, None)), dicke=.93, seed=sd, um=True)
            for x in np.arange(a + .3, b, .55):
                B.ringe("spant", [B.kreis(x + u, 0, 0, RR * d, RR * d, 48) for u, d in ((-.03, .93), (-.03, .87), (.03, .87), (.03, .93))], stahl, (False, False), eltern=T[n])
            B.quader("boden", a, b - .2 if n == "vorn" else b, -1.45, 1.45, -.72, -.66, innen, eltern=T[n])
            v, f = sitz_grob(); M = []
            for x in np.arange(a + .5, b - .3, .92):
                for y in (-1.38, .34):
                    M.append((v * (-1, 1, 1) + (x, y, -.66), f[:, ::-1]))
            B.netz("sitze", np.concatenate([p for p, _ in M]), np.concatenate([g + len(v) * i for i, (_, g) in enumerate(M)]), B.mat("polster", .30, .8), eltern=T[n])
            r = np.random.default_rng(sd)
            for _ in range(16):                                           # heraushängende Kabel und Streben
                w = r.uniform(0, 6.28); u = np.linspace(0, 1, 9); s_ = 1 if n == "vorn" else -1; l_ = r.uniform(.5, 1.7); kx = (b if n == "vorn" else a) + s_ * l_ * u
                ky, kz = RR * .9 * math.cos(w) * (1 - .35 * u ** 2) + .16 * np.sin(u * 5 + w), RR * .9 * math.sin(w) - .5 * u ** 2 + .1 * np.cos(u * 6 + w)
                B.ringe("kabel", [B.kreis(p, q, h_, .022, .022, 6) for p, q, h_ in zip(kx, ky, kz)], dunkel, eltern=T[n])
    B.ringe("bauch", [B.kreis(x, 0, -1.02, q * 1.75, q * .95, 36) for x, q in ((8.6, .05), (9.6, .62), (11, .95), (min(15.4, bx - .1), 1.0))], fl, eltern=T["vorn"])
    def winkel(x, zz):
        rr, zc = rumpf_r(x); return math.acos(max(-1.0, min(1.0, (zz - zc) / rr)))
    m = math.radians(2.5)
    scheiben = [((1.05, m), (1.60, winkel(1.60, .34)), (2.02, winkel(2.02, .86)), (1.62, m)), ((1.70, winkel(1.70, .34)), (2.42, winkel(2.42, .34)), (2.62, winkel(2.62, .90)), (2.12, winkel(2.12, .88))),
                ((2.52, winkel(2.52, .34)), (3.15, winkel(3.15, .36)), (3.15, winkel(3.15, .84)), (2.74, winkel(2.74, .90)))]
    for s in (-1, 1):
        for q in scheiben:
            q = np.array(q)
            for skal, heb, ma in ((1.13, 1.004, rahmen), (1.0, 1.009, glas)):
                c = q.mean(0); p = c + (q - c) * skal; p[:, 1] = np.maximum(p[:, 1], math.radians(.4)); u, w = np.meshgrid(np.linspace(0, 1, 8), np.linspace(0, 1, 8))
                g = (1 - w)[..., None] * ((1 - u)[..., None] * p[0] + u[..., None] * p[1]) + w[..., None] * ((1 - u)[..., None] * p[3] + u[..., None] * p[2]); v = []
                for x, a in g.reshape(-1, 2):
                    rr, zc = rumpf_r(x); v.append((x - (heb - 1) * 1.2, rr * heb * math.sin(a) * s, zc + rr * heb * math.cos(a)))
                i = np.arange(64).reshape(8, 8); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); B.netz("scheibe", v, f if s > 0 else f[:, ::-1], ma, True, T["vorn"])
        fluegel(s, T["links" if s < 0 else "rechts"], fl, stahl, dunkel, drehen * s, laeuft, deck=deck)
        B.flaeche("hoehe", [(s * .3, 26.6, 3.3, .72), (s * 6.6, 28.1, 1.55, 1.45)], fl, T["hinten"], dick=.10)
    B.flaeche("seite", [(1.0, 24.9, 6.0, 0), (2.4, 26.6, 4.4, 0), (5.7, 29.0, 2.5, 0)], fl, T["hinten"], senkrecht=True, dick=.10)
    B.flaeche("flosse", [(1.35, 21.4, 7.0, 0), (1.95, 25.6, 3.0, 0)], fl, T["hinten"], senkrecht=True, dick=.035)
    return alles, T


def sitz_grob():
    v, f = [], []
    for k in range(2):
        y = k * .52
        for a in ((-.02, .44, y, y + .46, .30, .46), (-.16, -.02, y, y + .46, .42, 1.12)):
            w, g = B.quader_vf(*a); o = sum(len(q) for q in v); v.append(w); f.append(g + o)
    return np.concatenate(v), np.concatenate(f)


def truemmer(t, n=150, seed=8, ort=(14.4, 0, 0), weite=1.0):
    """Blechfetzen, Streben, Papier: fliegen mit eigener Richtung und Drehung auseinander (t in Sekunden)."""
    r = np.random.default_rng(seed); hell, dunk, papier = B.mat("fetzen", .55, .35, .8), B.mat("fetzen2", .06, .6), B.mat("papier", .85, .8); V = {0: [], 1: [], 2: []}; F = {0: [], 1: [], 2: []}
    for i in range(n):
        a, b, v = r.uniform(0, 6.28), r.uniform(-1, 1), r.uniform(1.5, 13) * weite; d = np.array([b * 1.1 + .5, math.cos(a), math.sin(a)]); art = 2 if r.random() < .22 else int(r.random() < .35)
        g = r.uniform(.06, .30) if art == 2 else abs(r.normal(0, .42)) + .08; p = np.array([(-1, -.6, 0), (1, -.7, 0), (.8, .6, .12), (-.7, .8, -.1)]) * g * r.uniform(.6, 1.4, (4, 1))
        w = r.uniform(-9, 9, 3) * t + r.uniform(0, 6.28, 3); R = np.array(Matrix.Rotation(w[0], 3, "X") @ Matrix.Rotation(w[1], 3, "Y") @ Matrix.Rotation(w[2], 3, "Z"))
        q = np.array(ort) + r.normal(0, .8, 3) + d * v * (1 - math.exp(-1.6 * t)) / 1.6 + np.array([3.5 * t * t, 0, -2.2 * t * t]); o = 4 * len(V[art]); V[art].append(p @ R.T + q); F[art] += [(o, o + 1, o + 2, o + 3)]
    for k, ma in enumerate((hell, dunk, papier)):
        if V[k]:
            B.netz("truemmer", np.concatenate(V[k]), F[k], ma)


# ------------------------------------------------------------------ Sitzreihe und Mädchen
SB = .53                                                                  # Abstand der Sitze


def _kasten(name, mitte, mass, ma, e, kipp=0.0, fase=.035):
    o = B.quader(name, -mass[0] / 2, mass[0] / 2, -mass[1] / 2, mass[1] / 2, -mass[2] / 2, mass[2] / 2, ma, fase, e)
    if fase:
        o.modifiers["fase"].segments = 4; o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    o.location = mitte; o.rotation_euler = (0, kipp, 0); return o


def schlauch(name, P, r, ma, e, K=8):
    """Rohr entlang der Punkte P (n,3); r = Halbmesser (Zahl oder je Punkt)."""
    P = np.asarray(P, float); n = len(P); r = np.broadcast_to(r, n); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
    h = np.array([0, 0, 1.0]) if abs(T[0, 2]) < .9 else np.array([1.0, 0, 0]); q, a = [], np.linspace(0, 2 * np.pi, K, endpoint=False)
    for i in range(n):
        u = np.cross(T[i], h); u /= max(np.linalg.norm(u), 1e-9); w = np.cross(T[i], u); q.append(P[i] + r[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w)); h = w
    return B.ringe(name, q, ma, (True, True), True, e)


def stoff(name, hell, streif=0.0):
    k = B.Knoten(name, .2); x, y, z = k.xyz(); h = k.re("MULTIPLY", k.bereich(k.rauschen(16, 6), .3, .7, .75, 1.2), hell)
    if streif:
        h = k.re("MULTIPLY", h, k.bereich(k.re("ABSOLUTE", k.re("SINE", k.re("MULTIPLY", y, 62))), .55, .75, 1, streif))
    k.l.new(k.grau(h), k.b.inputs["Base Color"]); k.setze("Roughness", .92); k.beule(k.rauschen(220, 3), .35, .002); return k.m


def sitzreihe(e, wind, t, gurt=.60):
    """Dreiersitz der sechziger Jahre, aus dem Boden gerissen; die Gurte der leeren Plätze flattern im Wind."""
    po, le, tu, me, gu = stoff("polster", .19, 1.7), stoff("lehne", .155, 1.7), stoff("tuch", .82), B.mat("rohr", .55, .28, .9), B.mat("gurt", gurt, .7)
    for k in range(3):
        y = (k - 1) * SB
        _kasten("kissen", (.21, y, .40), (.48, .49, .15), po, e, .06, .05); _kasten("lehne", (-.12, y, .80), (.14, .49, .74), le, e, -.20, .055)
        _kasten("kopf", (-.225, y, 1.22), (.13, .38, .24), le, e, -.20, .055); _kasten("tuch", (-.222, y, 1.245), (.146, .34, .20), tu, e, -.20, .05)
        _kasten("rueck", (-.205, y, .74), (.02, .40, .40), B.mat("tasche", .10, .8), e, -.20, .008)
    for k in range(4):
        y = (k - 1.5) * SB; _kasten("lehnarm", (.12, y, .655), (.42, .055, .05), B.mat("arm", .10, .5), e, 0, .02); _kasten("stuetze", (-.02, y, .53), (.05, .04, .24), me, e, 0, .01)
    for x in (.02, .36):
        schlauch("traeger", [(x, -1.5 * SB, .30), (x, 1.5 * SB, .30)], .020, me, e)
    r = np.random.default_rng(5)
    for y in (-.40, .40):
        schlauch("bein", [(.36, y, .30), (.40, y, .04)], .018, me, e); schlauch("bein", [(.02, y, .30), (-.02, y, .04)], .018, me, e); schlauch("strebe", [(.36, y, .28), (.0, y, .06)], .012, me, e)
        v = [(x + r.uniform(-.05, .05), y + s * r.uniform(.05, .17), r.uniform(.0, .03)) for x, s in ((-.18, -1), (.1, -1), (.34, -1), (.56, -1), (.52, 1), (.3, 1), (.05, 1), (-.14, 1))]
        B.netz("bodenfetzen", v, [tuple(range(8))], B.mat("bodenblech", .40, .4, .7), eltern=e)
    w = np.array(wind)
    for k in (1, 2):                                                       # lose Gurte: zwei Hälften je leerem Sitz
        for s in (-1, 1):
            p = np.array([.06, (k - 1) * SB + s * .22, .47]); u = np.linspace(0, 1, 14); ph = k * 1.7 + s
            q = p + w * (.52 * u[:, None]) + np.c_[.05 * np.sin(9 * u - 17 * t + ph) * u, .07 * np.sin(7 * u - 13 * t + ph) * u + s * .05 * u, .03 * np.sin(8 * u + ph) * u]
            seite = np.array([0, 0, 1.0]) if abs(w[2]) < .7 else np.array([1.0, 0, 0]); seite = seite * .022
            B.netz("gurt", np.r_[q - seite, q + seite], [(i, i + 1, i + 15, i + 14) for i in range(13)], gu, True, e); _kasten("schnalle", tuple(q[-1]), (.05, .05, .02), me, e, 0, .006)


def _kugeln(name, teile, ma, e, fein=.022):
    """Weich verschmolzene Körperform: teile = [(Punkte (n,3), Halbmesser (n))…]."""
    mb = bpy.data.metaballs.new(name); mb.resolution = mb.render_resolution = fein; mb.threshold = .6
    for P, R in teile:
        P, R = np.atleast_2d(np.asarray(P, float)), np.atleast_1d(np.asarray(R, float)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        n = 1 if len(P) == 1 else max(2, int(L[-1] / (R.min() * .55)) + 1); s = np.linspace(0, L[-1], n) if n > 1 else np.zeros(1)
        for q in s:
            el = mb.elements.new(type="BALL"); el.co = [np.interp(q, L, P[:, j]) if n > 1 else P[0, j] for j in range(3)]; el.radius = (np.interp(q, L, R) if n > 1 else R[0]) / .66; el.stiffness = 2.0
    o = bpy.data.objects.new(name, mb); mb.materials.append(ma); bpy.context.scene.collection.objects.link(o); o.parent = e; return o


def _einheit(v):
    return np.asarray(v, float) / max(1e-9, np.linalg.norm(v))


def _hand(wurzel, a, c, daumen, krumm=.16, spreiz=.17, g=1.12, t=0.0):
    """Teile einer Hand für _kugeln: a = Richtung der Finger, c = Seite der Handfläche, daumen = ±1, krumm = Beugung je Gelenk."""
    a = _einheit(a); c = _einheit(np.asarray(c, float) - a * np.dot(a, c)); b = np.cross(c, a) * daumen; T = [([wurzel - a * .022 * g, wurzel + a * .016 * g], [.0205 * g, .0190 * g])]
    for f, (vor, lang) in enumerate(((.079, .90), (.084, 1.0), (.080, .93), (.071, .74))):      # Zeigefinger bis kleiner Finger
        q = f - 1.5; kn = wurzel + (a * vor - b * q * .0190) * g; T.append(([wurzel + (a * .014 - b * q * .0095) * g, kn], [.0112 * g, .0098 * g]))
        w = -q * spreiz + .05 * math.sin(9 * t + 1.7 * f); d0 = math.cos(w) * a + math.sin(w) * b; k = krumm * (.6 + .25 * abs(q)) + .06 * math.sin(7 * t + 2.1 * f); P = [kn]
        for l_ in (.043, .027, .021):
            P.append(P[-1] + (math.cos(k) * d0 + math.sin(k) * c) * l_ * lang * g); k += krumm
        T.append((P, [.0076 * g, .0072 * g, .0066 * g, .0054 * g]))
    d = _einheit(a * .60 + b * .80 + c * .22); P = [wurzel + (a * .016 + b * .017) * g]
    for l_, zu in ((.040, .0), (.031, .22), (.024, .16)):
        d = _einheit(d + a * zu); P.append(P[-1] + d * l_ * g)
    T.append((P, [.0125 * g, .0094 * g, .0080 * g, .0062 * g])); return T


def maedchen(e, wind, t, platz=-1, haare=420, griff=(), blick=None):
    """Angeschnallt auf dem Fensterplatz, Gesicht nur angedeutet (glatt): Arme, Unterschenkel, Kleid und Haare folgen dem Fahrtwind.
    griff: Seiten (-1, 1), auf denen sich die Hand an der Armlehne festhält. blick: Richtung zur Kamera, ihr zeigt sich die freie Hand."""
    w, y0 = _einheit(wind), platz * SB; ha, kl, hr, sh = B.mat("haut", .50, .55), stoff("kleid", .80), B.mat("haar", .66, .38, 0, spiegel=.7), B.mat("schuhe", .86, .5)
    P = lambda x, y, z: np.array([x, y0 + y, z]); huefte, brust, hals, kopf = P(.05, 0, .56), P(.0, 0, .84), P(.015, 0, 1.05), P(.05, 0, 1.205)
    wank = .05 * math.sin(6.1 * t)
    _kugeln("kopfform", [([kopf + (-.012, 0, .015)], [.102]), ([kopf + (.028, 0, -.055)], [.070]), ([hals - (0, 0, .05), hals + (.01, 0, .06)], [.046, .044])], ha, e)
    teile, schuhe, haende = [], [], []
    for s in (-1, 1):                                                     # Arme: Schulter, Ellbogen, Hand; der Wind zieht sie nach oben
        sch = P(-.01, s * .165, .975); ko = max(0.0, -w[2]) ** 2; ri = _einheit(w * (.95 - .62 * ko) + np.array([.28 + .42 * ko, s * (.42 + .50 * ko), .10 * (1 - ko)])); el = sch + ri * .27; ri2 = _einheit(w * (1.1 - .15 * ko) + np.array([.30 + .22 * ko + .1 * math.sin(5 * t + s), s * (-.05 + .40 * ko) + .16 * math.sin(4.3 * t + 2 * s), .0])); hand = el + ri2 * .24
        if s in griff:
            el = P(-.02, s * .262, .735); hand = P(.225, s * .247, .712); ri2 = _einheit([.94, 0, -.34])
        teile += [([sch, el], [.043, .036]), ([el, hand], [.035, .024])]
        haende += _hand(hand, ri2, (0, 0, -1), s, 1.05, .05, t=t) if s in griff else _hand(hand, ri2, (0, s, 0) if blick is None else -np.asarray(blick, float), -s, t=t)
        knie = P(.50, s * .095, .55); un = _einheit(w * .75 + np.array([.62, s * .10, -.55 + .1 * math.sin(4 * t + s)])); fuss = knie + un * .40; zeh = fuss + _einheit(un * .35 + np.array([.8, 0, .25])) * .17
        teile += [([P(.40, s * .09, .55), knie], [.070, .058]), ([knie, knie + un * .16, fuss], [.056, .054, .034]), ([fuss, zeh], [.036, .026])]
        B_ = _einheit(zeh - fuss)                                          # im Fall trägt sie noch beide Schuhe
        schuhe.append(([fuss - B_ * .035 + un * .012, fuss + B_ * .05 + un * .016, zeh + B_ * .012 + un * .008], [.047, .046, .034]))
    _kugeln("glieder", teile, ha, e, .016)
    _kugeln("handform", haende, ha, e, .0045)
    _kugeln("schuhform", schuhe, sh, e, .014)
    _kugeln("kleidform", [([huefte + (.0, 0, .02), brust, P(-.005, 0, .985)], [.135, .118, .100]), ([P(-.01, -.12, .985), P(-.01, .12, .985)], [.062, .062]), ([P(.06, -.085, .555), P(.38, -.095, .56)], [.100, .092]), ([P(.06, .085, .555), P(.38, .095, .56)], [.100, .092])], kl, e)
    a = np.linspace(0, 2 * np.pi, 44, endpoint=False); q = []                # Rocksaum flattert
    for u in np.linspace(0, 1, 7):
        m = P(.24 + .35 * u, 0, .553); r1, r2 = .190 + .012 * u, .108 + .010 * u; fl = u * u * (.016 * np.sin(5 * a + 9 * t) + .012 * np.sin(9 * a - 13 * t))
        q.append(np.c_[np.full(44, m[0]) + .02 * np.sin(4 * a + 7 * t) * u, m[1] + (r1 + fl) * np.cos(a), m[2] + (r2 + fl) * np.sin(a)] + w * (.03 * u * u))
    B.ringe("rock", q, kl, (False, False), True, e)
    schlauch("beckengurt", [P(.02, -.23, .50), P(.10, -.17, .64), P(.17, -.05, .685), P(.17, .05, .685), P(.10, .17, .64), P(.02, .23, .50)], .017, B.mat("gurt2", .20, .6), e); _kasten("schloss", tuple(P(.185, 0, .69)), (.03, .075, .055), B.mat("schloss", .8, .2, .9), e, 0, .008)
    r = np.random.default_rng(11); K = kopf + np.array([-.012, 0, .015]); V, F, k = [], [], 0      # Haare: schmale Bänder von der Kopfhaut in den Wind
    kappe = []
    for i in range(haare):
        d = _einheit(r.normal(0, 1, 3)); d = _einheit(d * np.array([1, 1, 1.0]) + np.array([-.45, 0, .35]))
        if d[0] > .55 and d[2] < .55:
            continue
        p = K + d * .108; l_ = r.uniform(.34, .74); u = np.linspace(0, 1, 9); ph, a1, a2 = r.uniform(0, 6.28), r.uniform(.5, 1.3), r.uniform(.5, 1.3); quer = _einheit(np.cross(w, r.normal(0, 1, 3))); quer2 = np.cross(w, quer)
        b = p + np.outer(u, d) * .07 * (1 - .4 * u[:, None]) + np.outer(u ** 1.15, w) * l_ + np.outer(.075 * a1 * u ** 1.3 * np.sin(5.2 * u - 15 * t + ph), quer) + np.outer(.075 * a2 * u ** 1.3 * np.cos(4.4 * u - 12 * t + ph), quer2)
        s = _einheit(np.cross(w, d) + 1e-3) * r.uniform(.0020, .0042); br = np.interp(u, (0, .7, 1), (1, .85, .15))[:, None]; V.append(np.r_[b - s * br, b + s * br]); F += [(k + j, k + j + 1, k + j + 10, k + j + 9) for j in range(8)]; k += 18
    B.netz("haare", np.concatenate(V), F, hr, True, e)
    _kugeln("haarkappe", [([K + (-.020, 0, .018)], [.106]), ([K + (-.05, 0, -.045)], [.080])], B.mat("haar2", .50, .5, 0, spiegel=.6), e)
