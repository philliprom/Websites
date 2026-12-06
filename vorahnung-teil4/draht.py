"""Fahrdraht über Gleis A (Teil 3): hängt nach dem Lichtbogen durch, knistert, reißt, peitscht herunter.

Der Draht zwischen den Stützen bei x = −9 und x = +9 (über Gleis A, z = 5,5) besteht aus zwei Stücken, je eine
Verlet-Kette (Schwerkraft, feste Gliedlänge, Boden, Schrankenbäume, Motorhaube, Zugdach):
  links:  Stütze S_L bis Bruchstelle,   rechts: Bruchstelle bis Stütze S_R.
Vor dem Riss hängen die Bruchenden aneinander (ein Draht). Mit `t_sack` werden die Glieder länger: Der Draht sackt in
der Mitte durch und schwingt aus. Bei `t_riss` trennen sich die Stücke; jede Spitze folgt einem geplanten Bogen
(quadratische Bézierkurve, beschleunigt wie im freien Fall) bis zu ihrem Ziel, prallt kurz ab und bleibt liegen; der
Rest der Kette hängt sich physikalisch dazwischen.

Rein numpy (ohne bpy), damit es auch außerhalb von Blender getestet werden kann:
  python3 draht.py            # Kurzbericht und Seitenansichten als PNG in build/draht_*.png
"""
import math

import numpy as np

S_L = np.array([-9.0, 0.0, 5.5])
S_R = np.array([9.0, 0.0, 5.5])
R_DRAHT = 0.016
N_L, N_R = 34, 38
G = 9.81
FPS = 30

BAUM_Y, BAUM_Z, BAUM_R = -3.2, 0.95, 0.07           # geschlossene Südschranke (Mitte des Baums)
BAUM_L_X = (-4.3, -0.15)
BAUM_R_X = (0.15, 4.3)
BAUM_OBEN = BAUM_Z + 0.06 + R_DRAHT                  # Oberkante, auf der der Draht liegt
HAUBE = dict(x=(0.85, 2.65), y=(-4.72, -3.42), z=0.90)   # Wolffs Auto (Wirklichkeit): Motorhaube
ZUG_L, ZUG_HALB, ZUG_DACH = 52.6, 1.47, 4.32         # Zug 2 (zwei Wagen): Länge, halbe Breite, Dachhöhe

# Wirklichkeit: Glieder +1,5 %, Bruch links der Mitte; Spitzen auf Emils Schrankenbaum und auf Wolffs Haube
REAL = dict(bx=-0.53, sigma=1.03,
            ziel_l=(-2.8, BAUM_Y, BAUM_OBEN), ctrl_l=(-1.6, -2.4, 3.4), fall_l=0.78,
            ziel_r=(1.9, -3.95, HAUBE["z"] + R_DRAHT), ctrl_r=(0.9, -2.6, 3.2), fall_r=0.9)
# Vision: der Stromabnehmer reißt den straffen Draht bei x = +1,2; links auf das Ende des Baums, rechts auf den rechten
VISION = dict(bx=1.2, sigma=1.0,
              ziel_l=(-1.0, BAUM_Y, BAUM_OBEN), ctrl_l=(0.6, -2.5, 4.9), fall_l=0.72,
              ziel_r=(4.0, BAUM_Y, BAUM_OBEN), ctrl_r=(2.0, -2.6, 4.6), fall_r=0.8)


def _ease(a, b, t):
    u = min(1.0, max(0.0, (t - a) / max(b - a, 1e-6)))
    return u * u * (3 - 2 * u)


def _bez(p0, c, p1, u):
    return (1 - u) ** 2 * p0 + 2 * u * (1 - u) * c + u * u * p1


class Draht:
    """Simulation eines Ablaufs. zug: fn(t) -> x der Zugspitze (Front nach −x) oder None; knister: Zeiten kleiner
    Stöße am Bruch (Lichtbögen)."""

    def __init__(self, cfg, t_riss, t_sack=None, t_start=None, t_end=None, zug=None, knister=(), auto=True, seed=7,
                 rutsch=None):
        self.c = dict(cfg)
        self.t_riss, self.t_sack = t_riss, t_sack
        self.t_start = (t_sack if t_sack is not None else t_riss) - 0.2 if t_start is None else t_start
        self.t_end = t_riss + 4.0 if t_end is None else t_end
        self.zug, self.auto = zug, auto
        self.rutsch = rutsch      # Teil 4: dict(t, kante, boden, dauer=(rutschen, fallen)) für die rechte Spitze
        self.knister = sorted(knister)
        self.rng = np.random.default_rng(seed)
        bx = self.c["bx"]
        pl = np.linspace(S_L, [bx, 0.0, 5.5], N_L)
        pr = np.linspace([bx, 0.0, 5.5], S_R, N_R)
        self.l0 = np.r_[np.full(N_L - 1, (bx - S_L[0]) / (N_L - 1)), np.full(N_R - 1, (S_R[0] - bx) / (N_R - 1))]
        self.p0 = np.r_[pl, pr]
        self.frames = {}
        self.landung = {}       # "l"/"r" -> Zeit des Aufschlags
        self.riss_pos = None
        self._rechnen()

    # ---------------------------------------------------------------- Simulation
    def _rechnen(self):
        c = self.c
        sub = 20
        dt = 1.0 / (FPS * sub)
        n = N_L + N_R
        pos = self.p0.copy()
        prev = pos.copy()
        inv = np.ones(n)
        inv[0] = inv[-1] = 0.0
        seg_i = np.r_[np.arange(N_L - 1), N_L + np.arange(N_R - 1)]          # Glieder (i, i+1)
        gruppen = [(seg_i[::2], np.arange(0, len(seg_i), 2)), (seg_i[1::2], np.arange(1, len(seg_i), 2))]
        tip_l, tip_r = N_L - 1, N_L
        ziel = {"l": np.array(c["ziel_l"], float), "r": np.array(c["ziel_r"], float)}
        ctrl = {"l": np.array(c["ctrl_l"], float), "r": np.array(c["ctrl_r"], float)}
        fall = {"l": c["fall_l"], "r": c["fall_r"]}
        start = {}
        f0 = int(math.floor(self.t_start * FPS))
        f1 = int(math.ceil(self.t_end * FPS)) + 1
        kn = list(self.knister)
        t = f0 / FPS
        gerissen = False
        for f in range(f0, f1 + 1):
            for _ in range(sub if f > f0 else 0):
                t += dt
                # Glieder werden länger (Durchhängen)
                k = 1.0
                if self.t_sack is not None:
                    k = 1.0 + (c["sigma"] - 1.0) * _ease(self.t_sack, self.t_sack + 1.4, t)
                rest = self.l0 * k
                if self.rutsch is not None and t >= self.rutsch["t"]:     # Teil 4: Draht gibt nach (Nachspannung)
                    R = self.rutsch
                    rest[N_L - 1:] *= 1.0 + R.get("dehnung", 0.0) * _ease(R["t"] - 0.1, R["t"] + R["dauer"][0], t)
                if not gerissen and t >= self.t_riss:
                    gerissen = True
                    self.riss_pos = pos[tip_l].copy()
                    for s, i in (("l", tip_l), ("r", tip_r)):
                        start[s] = pos[i].copy()
                        inv[i] = 0.0
                # Verlet
                vel = (pos - prev) * 0.9985
                if self.rutsch is not None and t >= self.rutsch["t"] + sum(self.rutsch["dauer"]):
                    vel[N_L:] *= self.rutsch.get("daempfung", 0.996)    # liegt: Schwingen klingt schnell ab
                prev = pos.copy()
                pos = pos + vel
                pos[:, 2] -= G * dt * dt * inv
                while kn and kn[0] <= t:          # Lichtbogen-Stoß am Bruch
                    kn.pop(0)
                    if not gerissen:
                        kick = self.rng.normal(0, 1.0, 3) * np.array([0.6, 1.2, 1.5])
                        for i in (tip_l, tip_r):
                            prev[i] -= kick * dt
                # Spitzen nach dem Riss: Bahn
                if gerissen:
                    for s, i in (("l", tip_l), ("r", tip_r)):
                        if s == "r" and self.rutsch is not None and t >= self.rutsch["t"]:
                            p = self._rutsch_pos(t)          # Teil 4: rutscht von der Haube auf den Asphalt
                            prev[i] = pos[i] if "r2" not in self.landung else p
                            pos[i] = p
                            continue
                        u = min(1.0, (t - self.t_riss) / fall[s])
                        p = _bez(start[s], ctrl[s], ziel[s], u ** 1.7)
                        if u >= 1.0:
                            self.landung.setdefault(s, t)
                            tl = t - self.landung[s]
                            p = ziel[s] + np.array([0, 0, 0.13 * math.exp(-tl / 0.09)
                                                    * abs(math.sin(2 * math.pi * 5.5 * tl))])
                        prev[i] = pos[i] if u < 1.0 else p
                        pos[i] = p
                # Längen (rot-schwarz Gauss-Seidel)
                for _it in range(14):
                    for idx, ri in gruppen:
                        a, b = idx, idx + 1
                        d = pos[b] - pos[a]
                        dist = np.linalg.norm(d, axis=1) + 1e-9
                        wa, wb = inv[a], inv[b]
                        ws = wa + wb + 1e-9
                        corr = ((dist - rest[ri]) / dist / ws)[:, None] * d
                        pos[a] += corr * wa[:, None]
                        pos[b] -= corr * wb[:, None]
                    if not gerissen:                   # Bruchenden hängen noch aneinander
                        m = 0.5 * (pos[tip_l] + pos[tip_r])
                        pos[tip_l] = m
                        pos[tip_r] = m
                self._kollision(pos, prev, inv, t, dt)
            if f >= f0:
                self.frames[f] = (pos[:N_L].copy(), pos[N_L:].copy())

    def _rutsch_pos(self, t):
        """Teil 4: Die rechte Spitze rutscht über die Haube zur Kante (immer schneller) und fällt auf den Asphalt."""
        R = self.rutsch
        a = np.array(self.c["ziel_r"], float)
        k = np.array(R["kante"], float)
        b = np.array(R["boden"], float)
        d1, d2 = R["dauer"]
        u = t - R["t"]
        if u < d1:
            return a + (k - a) * (u / d1) ** 2
        u -= d1
        if u < d2:
            ctrl = k + np.array(R.get("schub", (-0.22, -0.08, 0.05)))
            return _bez(k, ctrl, b, (u / d2) ** 1.7)
        self.landung.setdefault("r2", R["t"] + d1 + d2)
        tl = u - d2
        return b + np.array([0.0, 0.0, 0.07 * math.exp(-tl / 0.08) * abs(math.sin(2 * math.pi * 6.0 * tl))])

    def _kollision(self, pos, prev, inv, t, dt):
        frei = inv > 0
        r = R_DRAHT
        # Boden
        z = pos[:, 2]
        unter = frei & (z < r)
        if unter.any():
            pos[unter, 2] = r
            prev[unter, :2] = pos[unter, :2] - (pos[unter, :2] - prev[unter, :2]) * 0.5
            prev[unter, 2] = r
        # Schrankenbäume (Kapseln entlang x)
        for x0, x1 in (BAUM_L_X, BAUM_R_X):
            inx = frei & (pos[:, 0] > x0) & (pos[:, 0] < x1)
            if not inx.any():
                continue
            dy = pos[:, 1] - BAUM_Y
            dz = pos[:, 2] - BAUM_Z
            d = np.sqrt(dy * dy + dz * dz) + 1e-9
            hit = inx & (d < BAUM_R + r)
            if hit.any():
                s = (BAUM_R + r) / d[hit]
                pos[hit, 1] = BAUM_Y + dy[hit] * s
                pos[hit, 2] = BAUM_Z + dz[hit] * s
                prev[hit] = pos[hit] - (pos[hit] - prev[hit]) * 0.4
        # Motorhaube
        if self.auto:
            h = HAUBE
            ina = frei & (pos[:, 0] > h["x"][0]) & (pos[:, 0] < h["x"][1]) & (pos[:, 1] > h["y"][0]) & \
                (pos[:, 1] < h["y"][1]) & (pos[:, 2] < h["z"] + r) & (pos[:, 2] > h["z"] - 0.35)
            if ina.any():
                # von oben: auf die Haube legen; von der Seite (Teil 4, Draht hängt über die Kante): seitlich hinaus
                oben = ina & (prev[:, 2] >= h["z"] + r - 0.03)
                pos[oben, 2] = h["z"] + r
                seite = ina & ~oben
                if seite.any():
                    d = np.stack([pos[:, 0] - h["x"][0], h["x"][1] - pos[:, 0], pos[:, 1] - h["y"][0],
                                  h["y"][1] - pos[:, 1]], axis=1)
                    k = np.argmin(d, axis=1)
                    for j, (ax, ziel) in enumerate(((0, h["x"][0] - r), (0, h["x"][1] + r), (1, h["y"][0] - r),
                                                    (1, h["y"][1] + r))):
                        m = seite & (k == j)
                        pos[m, ax] = ziel
                prev[ina] = pos[ina] - (pos[ina] - prev[ina]) * 0.4
        # Zugdach (der fahrende Zug nimmt den Draht ein Stück mit)
        if self.zug is not None:
            xf = self.zug(t)
            if xf is not None:
                v = (self.zug(t + dt) - xf) / dt
                inz = frei & (pos[:, 0] > xf) & (pos[:, 0] < xf + ZUG_L) & (np.abs(pos[:, 1]) < ZUG_HALB) & \
                    (pos[:, 2] < ZUG_DACH + r)
                if inz.any():
                    pos[inz, 2] = ZUG_DACH + r
                    vx = (pos[inz, 0] - prev[inz, 0]) / dt
                    prev[inz, 0] = pos[inz, 0] - (0.5 * vx + 0.5 * v) * dt
                    prev[inz, 2] = pos[inz, 2]

    # ---------------------------------------------------------------- Abfrage
    def punkte(self, t):
        """(links (N_L, 3), rechts (N_R, 3)) zur Zeit t (nächstes Bild); vor dem Ablauf straff, danach Endlage."""
        f = int(round(t * FPS))
        if f in self.frames:
            return self.frames[f]
        ks = sorted(self.frames)
        if f < ks[0]:
            return self.p0[:N_L].copy(), self.p0[N_L:].copy()
        return self.frames[ks[-1]]

    def bruch(self, t):
        """Lage des Bruchs (vor dem Riss: tiefster Punkt der Mitte)."""
        pl, _pr = self.punkte(t)
        return pl[-1]


if __name__ == "__main__":
    import os
    import time
    t0 = time.time()
    D = Draht(REAL, t_riss=10.0, t_sack=2.0, knister=[4.0, 5.1, 6.3, 7.0, 8.2, 9.1], t_end=13.0)
    print(f"Wirklichkeit: {len(D.frames)} Bilder in {time.time() - t0:.1f} s, Landung {D.landung}")
    for tt in (1.9, 5.0, 9.9, 10.4, 10.8, 11.5, 13.0):
        pl, pr = D.punkte(tt)
        print(f"t={tt:5.1f}  tiefster Punkt z={min(pl[:, 2].min(), pr[:, 2].min()):.2f}  Spitze L {np.round(pl[-1], 2)}"
              f"  Spitze R {np.round(pr[0], 2)}")
    zug_v = lambda t: 1.2 - 49.6 - 10.0 * (t - 3.0)        # noqa: E731  Stromabnehmer bei x=+1,2 um t=3
    t0 = time.time()
    V = Draht(VISION, t_riss=3.0, zug=zug_v, auto=False, t_end=5.0)
    print(f"Vision: {len(V.frames)} Bilder in {time.time() - t0:.1f} s, Landung {V.landung}")
    for tt in (3.0, 3.3, 3.6, 3.8, 4.5):
        pl, pr = V.punkte(tt)
        print(f"t={tt:4.1f}  L-Spitze {np.round(pl[-1], 2)}  L min z {pl[:, 2].min():.2f}  R-Spitze {np.round(pr[0], 2)}")
    try:
        from PIL import Image, ImageDraw
        os.makedirs("build", exist_ok=True)
        for name, sim, ts in (("real", D, (1.9, 5.0, 9.9, 10.3, 10.6, 10.9, 11.5, 13.0)),
                              ("vision", V, (2.9, 3.2, 3.4, 3.6, 3.75, 4.2))):
            W, H = 1400, 1200
            im = Image.new("RGB", (W, H), (245, 245, 240))
            dr = ImageDraw.Draw(im)

            def xz(p, oy):     # Ansicht von Süden (x nach rechts, z nach oben)
                return (W / 2 + p[0] * 60, oy - p[2] * 60)

            def xy(p, oy):     # Draufsicht (x nach rechts, y nach oben)
                return (W / 2 + p[0] * 60, oy - p[1] * 60)
            dr.line([xz((-12, 0, 0), 420), xz((12, 0, 0), 420)], fill=(120, 120, 120))
            dr.line([xz((BAUM_L_X[0], 0, BAUM_Z), 420), xz((BAUM_L_X[1], 0, BAUM_Z), 420)], fill=(200, 0, 0), width=4)
            dr.line([xz((BAUM_R_X[0], 0, BAUM_Z), 420), xz((BAUM_R_X[1], 0, BAUM_Z), 420)], fill=(200, 0, 0), width=4)
            dr.line([xy((BAUM_L_X[0], BAUM_Y, 0), 900), xy((BAUM_R_X[1], BAUM_Y, 0), 900)], fill=(200, 0, 0), width=3)
            dr.rectangle([xy((HAUBE["x"][0], HAUBE["y"][1], 0), 900), xy((HAUBE["x"][1], HAUBE["y"][0], 0), 900)],
                         outline=(40, 80, 200))
            for k, tt in enumerate(ts):
                pl, pr = sim.punkte(tt)
                col = (int(255 * k / len(ts)), 60, int(255 * (1 - k / len(ts))))
                for pts in (pl, pr):
                    dr.line([xz(p, 420) for p in pts], fill=col, width=2)
                    dr.line([xy(p, 900) for p in pts], fill=col, width=2)
                dr.text((10, 10 + 16 * k), f"t={tt}", fill=col)
            im.save(f"build/draht_{name}.png")
        print("Bilder: build/draht_real.png, build/draht_vision.png")
    except ImportError:
        pass
