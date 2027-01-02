import sys, math
sys.path.insert(0, "/tmp/claude-0/s/893064892206/scratchpad/z34")
from arm_richtung import A
import random
def loese(H, d, seite, bei, n=14000, w=0.3, seed=2, aussen=0.16, gew=0.0012):
    L = math.sqrt(sum(v * v for v in d)); d = [v / L for v in d]; sx = 1 if seite == "l" else -1
    rnd = random.Random(seed); best = None
    for i in range(n):
        s = 45 * (1 - i / n) ** 1.3 + 0.3; q = best[1] if best else bei
        p = tuple(q[k] + rnd.gauss(0, s) for k in range(4)); p = (max(-175, min(40, p[0])), max(-15, min(95, p[1])), max(-95, min(75, p[2])), min(-2, max(-142, p[3])))
        E, h = A.fk(p, seite); r = [(h[k] - E[k]) / 0.25 for k in range(3)]
        k = 10 * math.dist(h, H) + w * 10 * (1 - sum(a * b for a, b in zip(r, d))) + 6 * max(0, aussen - sx * E[0]) + 4 * max(0, E[1] - 0.05) + gew * sum(abs(a - b) for a, b in zip(p, bei))
        if best is None or k < best[0]: best = (k, p, E, h, r)
    return best
def zeig(nm, H, d, s, bei, **kw):
    k, p, E, h, r = loese(H, d, s, bei, **kw)
    print(f'    "{nm}": ({", ".join(str(round(v)) for v in p)}),  Kosten {k:.2f} Ellbogen {[round(v,2) for v in E]} Hand {[round(v,2) for v in h]} Richtung {[round(v,2) for v in r]}', flush=True)
    return p
for nm, p in (("trinken", (-92, 14, -48, -130)), ("moehre_vor", None), ("zeigzettel", (-62, 26, -4, -66))):
    if p: print(nm, A.fk(p))
a = zeig("klatsch_auf", (-0.20, -0.36, 1.30), (0.25, -0.85, 0.45), "r", (-45, 15, 10, -85))
zeig("klatsch_zu", (-0.035, -0.40, 1.30), (0.75, -0.60, 0.25), "r", a)
zeig("uhr_halten", (0.02, -0.38, 1.28), (-0.92, -0.25, 0.10), "l", (-55, 20, 40, -80))
zeig("uhr_tippen", (-0.05, -0.42, 1.38), (0.66, -0.35, -0.55), "r", (-60, 50, 30, -60))
h = zeig("stempel_hoch", (-0.22, -0.26, 1.80), (0.0, -0.60, 0.75), "r", (-150, 5, 0, -40))
zeig("stempel_zu", (-0.22, -0.217, 1.436), (0, -0.90, -0.42), "r", (-150, 20, 0, -110), w=0.8)
zeig("stuetzen", (-0.20, -0.36, 0.98), (0.1, -0.5, -0.85), "r", (-40, 5, 0, -25))
