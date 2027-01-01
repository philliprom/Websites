"""Regie-Werkzeuge für alle Kurzfolgen: Einstellungen anmelden, Figuren stellen, Arme, Laufen, Kamerafahrten, Lippen.

Maße in Metern; rot 0 = Blick −Y, 90 = +X, 180 = +Y, −90 = −X. Zeiten kommen aus der Zeitleiste (T.W = Wortbeginn, T.WE = Wortende).
"""
import json
import math
import os
import random

import numpy as np
from mathutils import Matrix, Vector

import anim as AN
import pfad

V = Vector
SHOTS = []
TL = json.load(open(os.path.join(pfad.EP, "timeline.json"), encoding="utf-8"))
SPRECHER = {}            # wer spricht -> Figuren, deren Lippen sich bewegen (füllt shots.py der Folge)


def lippen(c):
    """Wer im Bild spricht, bewegt die Lippen (Lautstärke-Hüllkurve seiner Zeile)."""
    for l in TL["lines"]:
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


def auge(c, nm):
    """Augenmitte einer schon aufgestellten Figur (Weltkoordinaten, Ruhelage)."""
    p = [e.matrix_world.translation for e in c.a[nm].o["augen"]]
    return sum(p, V((0, 0, 0))) / len(p)


def arme(c, f, arm, t=None, dur=0.01):
    t = c.t0 if t is None else t
    if isinstance(arm, str):
        f.arm(t, "beide", arm, dur)
    else:
        f.arm(t, "l", arm[0], dur)
        f.arm(t, "r", arm[1], dur)


def figur(c, nm, pos, rot, look="cam", mund=None, augen=None, braue=None, arm=None, z=0.0, bend=None, schwank=None):
    f = c.a[nm]
    f.place((pos[0], pos[1], z), rot)
    f.look(c.t0, look, 0.01)
    if mund:
        f.mund(c.t0, mund, 0.01)
    if augen:
        f.eyes(c.t0, augen, 0.01)
    if braue:
        f.brow(c.t0, braue, 0.01)
    if bend:
        f.bend(c.t0, bend, 0.01)
    if schwank is not None:
        f.schwank = schwank
    if arm:
        arme(c, f, arm)
    return f


def lauf(c, f, v, gang=1.0):
    """Gleichmäßig in Blickrichtung laufen (v m/s ab Bildbeginn)."""
    f.gang = gang
    f.move(c.t0 - 2.0, c.t1 + 2.0, f.base_pos, walk=True)
    r, t0 = vorn(f.base_rot), c.t0
    f.follow = lambda t: r * (v * (t - t0))
    return f.follow


def mit(c, f, r, v):
    """Figur gleitet ohne eigene Schritte mit (sitzt im Wagen, wird getragen)."""
    d, t0 = vorn(r), c.t0
    f.follow = lambda t: d * (v * (t - t0))


def fahrt(c, r, v):
    """Kamera fährt gleichmäßig mit: Richtung r (Grad), v m/s."""
    d, t0 = vorn(r), c.t0
    c.pov.follow = lambda t: d * (v * (t - t0))


def gleiten(c, name, pos, r, v):
    """Gegenstand gleitet ab pos gleichmäßig in Richtung r."""
    d = vorn(r) * (v * (c.t1 + 0.2 - c.t0))
    c.schieb(name, [(c.t0, tuple(pos)), (c.t1 + 0.2, tuple(V(pos) + d))], "linear")


def arm_ruhig(f, seite):
    """Dieser Arm schwingt beim Laufen nicht mit (er hält etwas, das sonst vors Gesicht fliegt)."""
    def fn(a, t):
        sx = 1 if seite == "l" else -1
        p = a._blend_list(a.arms[seite], t, lambda e: AN.ARM[e[1]], lambda x, y, w: tuple(u + (v - u) * w for u, v in zip(x, y)))
        a.o[f"schulter_{seite}"].rotation_euler = (math.radians(p[0]), math.radians(-sx * p[1]), math.radians(sx * p[2]))
        a.o[f"ellbogen_{seite}"].rotation_euler = (math.radians(p[3]), 0, 0)
    f.extra.append(fn)


def refrain_schlag(c, g, t_h):
    g.eyes(t_h - 0.05, "riesig", 0.08)
    c.pov.stoss(t_h, 0.012, 0.5)


def knien(f, tief=0.40):
    """Auf die Knie: Unterschenkel nach hinten geklappt, Becken entsprechend tiefer."""
    def fn(a, t):
        for s in ("l", "r"):
            a.o[f"huefte_{s}"].rotation_euler = (0, 0, 0)
            a.o[f"knie_{s}"].rotation_euler = (math.radians(92), 0, 0)
        a.o["root"].location.z -= tief
    f.extra.append(fn)


def hand_ort(f, seite, t, loc=(0.0, 0.0, -0.06), cam=(0.0, -6.0, 1.5)):
    """Weltpunkt der Hand zur Zeit t (erst aufrufen, wenn Arme, Laufen und Neigung der Figur feststehen)."""
    f.pose_at(t, V(cam))
    ob, m = f.o[f"hand_{seite}"], Matrix.Translation(V(loc))
    while ob is not None:
        m = (ob.matrix_parent_inverse @ ob.matrix_basis if ob.parent is not None else ob.matrix_basis) @ m
        ob = ob.parent
    return m.translation.copy()


def seil(c, name, von, nach, n=8, durchhang=0.06):
    """Leine aus n beweglichen Stücken (name_0 …, Länge 1 nach −Y) zwischen zwei bewegten Punkten; von, nach: fn(t) -> Vector."""
    keys = [dict(loc=[], yaw=[], nick=[], lang=[]) for _ in range(n)]
    t = c.t0 - 1 / 30
    while t <= c.t1 + 2 / 30:
        a, b = V(von(t)), V(nach(t))
        h = durchhang(t) if callable(durchhang) else durchhang
        p = [a.lerp(b, k / n) - V((0, 0, 4 * h * (k / n) * (1 - k / n))) for k in range(n + 1)]
        for k in range(n):
            d = p[k + 1] - p[k]
            yaw = math.degrees(math.atan2(d.x, -d.y))
            if keys[k]["yaw"]:
                alt = keys[k]["yaw"][-1][1]
                yaw += 360 * round((alt - yaw) / 360)
            keys[k]["loc"].append((t, tuple(p[k])))
            keys[k]["yaw"].append((t, yaw))
            keys[k]["nick"].append((t, -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))))
            keys[k]["lang"].append((t, (1.0, d.length, 1.0)))
        t += 1 / 30
    for k in range(n):
        c.schieb(f"{name}_{k}", keys[k]["loc"], "linear")
        c.dreh(f"{name}_{k}", 2, keys[k]["yaw"], "linear")
        c.dreh(f"{name}_{k}", 0, keys[k]["nick"], "linear")
        c.skal(f"{name}_{k}", keys[k]["lang"], "linear")


def klatscht(f, t0, t1, takt=0.27, phase=0.0):
    """Klatschen: beide Hände im Takt auseinander und zusammen."""
    f.arm(t0, "beide", "klatsch_auf", 0.01)
    t = t0 + 0.02 + phase
    while t < t1:
        f.arm(t, "beide", "klatsch_zu", 0.09)
        f.arm(t + 0.11, "beide", "klatsch_auf", 0.12)
        t += takt


def plappern(f, t0, t1, seed=4, staerke=1.0):
    """Redet ohne Ton (Hintergrund, Nebenfigur): Mund geht im Sprechtempo auf und zu."""
    n = int((t1 - t0) * AN.FPS) + 2
    u = np.arange(n) / AN.FPS
    w = np.abs(np.sin(2 * np.pi * 2.6 * u + seed)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.9 * u + seed * 2))
    f.say(t0, staerke * np.clip(w, 0, 1))


__all__ = ["AN", "SHOTS", "SPRECHER", "TL", "V", "arm_ruhig", "arme", "auge", "fahrt", "figur", "gleiten", "hand_ort", "heading", "klatscht", "knien", "lauf", "lippen", "math", "mit",
           "np", "plappern", "random", "refrain_schlag", "seil", "shot", "vorn"]
