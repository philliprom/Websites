"""mix.py : beste Mischung aus ganzen Abschnitten und einzelnen Zeilen (höchstens ein zusätzlicher Wechsel je Abschnitt, in einer Satzpause)"""
import itertools, json, os, pickle, sys, time
S = os.environ["WERKZEUG"]; D = "/home/user/Websites/alte-akten-dschungel/stimme/werkzeug/"; q = open(D + "kombi.py", encoding="utf8").read().split('if __name__ == "__main__":')[0]
sys.argv = ["kombi.py", "x"]; exec(compile(q.replace("__file__", repr(D + "kombi.py")), "kombi", "exec"))
C = S + "/f8/mix.pkl"; FASS = {t: [v for v in range(1, 14) if os.path.exists(f"{S}/f8/teil{t}/v{v}.json")] for t in (1, 2, 3)}; print(FASS)
if not os.path.exists(C):
    A = {f"teil{t}/v{v}": laden(f"{S}/f8/teil{t}/v{v}.wav") for t in (1, 2, 3) for v in FASS[t]}
    g = "/home/user/Websites/alte-akten-dschungel/stimme/aufnahmen/b_ganz.wav"; J = json.load(open(g[:-4] + ".json", encoding="utf8")); n = len(J["woerter"]); v, e = J["vorsatz"], J["nachsatz"]
    A["bezug"] = laden(g, [["vor", v], ["bezug", n - v - e], ["ende", e]]); pickle.dump(A, open(C, "wb"))
A = pickle.load(open(C, "rb")); R = A["bezug"]; T1, T2, T3 = [f"l{i:02d}" for i in range(1, 10)], [f"l{i:02d}" for i in range(10, 19)], [f"l{i:02d}" for i in range(19, 27)]
Z = {(k, z): tuple(A[k][i][A[k][0] == z] for i in range(3)) + ({z: A[k][3][z]},) for k in A if k != "bezug" for z in A[k][3]}
def stueck(teil, w):                                                      # w = ((von-Index, Fassung), …)
    L = {1: T1, 2: T2, 3: T3}[teil]; aus = []
    for (a, f), (b, _) in zip(w, w[1:] + ((len(L), 0),)): aus += [(f"teil{teil}/v{f}", z) for z in L[a:b]]
    return aus
def note(wahl):
    P_ = [Z[p] for t, w in zip((1, 2, 3), wahl) for p in stueck(t, w)]; f = bewerten([tuple(np.concatenate([p[i] for p in P_]) for i in range(3)), R]); b = f.pop("bezug", 0); w = {a: c for p in P_ for a, c in p[3].items()}
    te, h = (np.array([c[i] for c in w.values()]) for i in (0, 1)); st = 12 * np.log2(h / np.median(h)); s = sorted(f.values()); wechsel = sum(len(x) - 1 for x in wahl)
    n = sum(x >= .4 for x in s); return n * .5 + s[-1] + 1.5 * float(np.mean(s)) + .25 * float(st.std()) + .15 * float(te.std()) + .10 * wechsel + .15 * b, n, round(s[-1], 2), max(f, key=f.get), round(b, 2), round(float(st.std()), 2), round(float(te.std()), 2), round(float(te.mean()), 2)
def optionen(teil, erlaubt, sperre):
    L = {1: T1, 2: T2, 3: T3}[teil]; o = [((0, f),) for f in erlaubt] + [((0, f), (k, g)) for f in erlaubt for g in erlaubt if f != g for k in range(1, len(L))]
    return [w for w in o if not any(p in sperre for p in stueck(teil, w)) and sauber(teil, w)]
import math
JJ = {(t, v): json.load(open(f"{S}/f8/teil{t}/v{v}.json", encoding="utf8")) for t in (1, 2, 3) for v in FASS[t]}
def luecke(t, v, zeile):
    """Pause vor der Zeile (oder vor 'ende'): (a, b, Rahmengrenzen mit Abstand zu beiden Lauten)"""
    J = JJ[t, v]; i = 0
    for k, n in J["plan"]:
        if k == zeile: a, b = J["woerter"][i - 1][2], J["woerter"][i][1]; return a, b, [r / 7.5 for r in range(math.ceil((a + .045) * 7.5), math.floor((b - .025) * 7.5) + 1)]
        i += n
def sauber(teil, w):
    L = {1: T1, 2: T2, 3: T3}[teil]; t = teil
    if teil > 1 and not luecke(t, w[0][1], L[0])[2]: return False                          # Vorsatz weg
    if teil < 3 and not luecke(t, w[-1][1], "ende")[2]: return False                       # Nachsatz weg
    return all(luecke(t, f, L[k])[2] and luecke(t, g, L[k])[2] for (_, f), (k, g) in zip(w, w[1:]))
if __name__ == "__main__":
    sperre = {tuple(x.split("@")) for x in os.environ.get("SPERRE", "").split(",") if x}; O = {t: optionen(t, FASS[t], sperre) for t in (1, 2, 3)}; print({t: len(o) for t, o in O.items()}, flush=True)
    t0 = time.time(); fertig = {}
    for s_ in [(O[1][i], O[2][j], O[3][k]) for i, j, k in ((0, 0, 0), (len(O[1]) // 3, len(O[2]) // 2, len(O[3]) // 2), (2 * len(O[1]) // 3, -1, -1), (-1, len(O[2]) // 3, len(O[3]) // 3))][int(os.environ.get('REIHE', 0))::4]:
        w, start, alt = list(s_), '', None
        while alt != w:
            alt = list(w)
            for t in (1, 2, 3): w[t - 1] = min(O[t], key=lambda o: note(w[:t - 1] + [o] + w[t:])[0])
        fertig[tuple(w)] = note(w); print(round(time.time() - t0), "s", start, "→", *(" + ".join(f"v{f}ab{z[a]}" for a, f in x) for x, z in zip(w, (T1, T2, T3))), "|", [round(float(q), 3) if not isinstance(q, str) else q for q in fertig[tuple(w)]], flush=True)
        if time.time() - t0 > float(os.environ.get("ZEIT", 100)): break
