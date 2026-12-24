"""gesamt.py <abschnitt> <wav>… : Aufnahme komplett bewerten (Laute, Vokal-Gegenprobe, Tonhöhe je Zeile, Tempo). Ergebnis -> build/urteil/<name>.json"""
import json, os, sys, time
S = os.environ["WERKZEUG"]; HIER = os.path.dirname(os.path.abspath(__file__)); PROJEKT = os.path.dirname(os.path.dirname(HIER)); sys.path[:0] = [HIER, PROJEKT]
import numpy as np, parselmouth
from aussprache import Pruefer
from takepruefung import laden, EGAL
import story as ST
O = PROJEKT + "/build/urteil"; os.makedirs(O, exist_ok=True)
P = Pruefer()
def st(a, b): return 12 * np.log2(a / b)
def bewerte(p, zeilen, texte):
    y = laden(p); woerter = [w for l in zeilen for w in texte[l].split() if any(c.isalpha() for c in w)]
    text = " ".join(texte[l] for l in zeilen) + (" Schluss." if os.path.splitext(p)[0].endswith(("g", "h", "G")) else " Ende."); L = P.zeile(y, text); Z = P.zeiten
    s = parselmouth.Sound(y.astype(np.float64), 16000); fm = s.to_formant_burg(.005, 5, 5000, .025); pi = s.to_pitch_ac(time_step=.01, pitch_floor=60, pitch_ceiling=350)
    f, tt = pi.selected_array["frequency"], pi.xs(); aus, i = {}, 0
    for l in zeilen:
        n = len([w for w in texte[l].split() if any(c.isalpha() for c in w)]); q = []
        for w, laute, fe in L[i:i + n]:
            fe = [e for e in fe if e[1] not in EGAL.get(e[0], ()) and not (e[0] == "+" and len(fe) == 1 and e[1] in ("ə", "t", "n", "d", "h", "ɪ", "ʔ"))]
            if fe: q.append(f"{w} [{' '.join(e[1] for e in laute)}] " + ",".join(f"{a}→{b}" for a, b, _ in fe))
        t = [z[3] for z in Z if i <= z[0] < i + n]; a, b = min(t) - .05, max(t) + .08
        for wi, soll, ist, t0 in Z:                                              # Vokale messen: ü darf nicht wie u, u nicht wie a klingen
            if i <= wi < i + n and soll in ("yː", "ʏ", "ʊ") and soll != "":
                u = np.arange(t0 - .03, t0 + .035, .005); F = np.array([[fm.get_value_at_time(k, x) or np.nan for k in (1, 2)] for x in u], float); F1, F2 = np.nanmedian(F, 0)
                if (soll == "yː" and F2 < 1400) or (soll == "ʏ" and F2 < 1230) or (soll == "ʊ" and F1 > 430): q.append(f"{L[wi][0]}:{soll} F1 {F1:.0f} F2 {F2:.0f}")
        v = f[(tt >= a) & (tt <= b) & (f > 0)]; e = f[(tt >= b - .30) & (tt <= b) & (f > 0)]
        aus[l] = dict(von=round(a, 2), bis=round(b, 2), f0=round(float(np.median(v)), 1), umfang=round(float(st(np.percentile(v, 90), np.percentile(v, 10))), 1), ende=round(float(st(np.median(e), np.median(v))) if len(e) else 0, 1), fehler=q)
        i += n
    return aus
if __name__ == "__main__":
    k = sys.argv[1]; zeilen = ST.abschnitt(k) if len(k) == 1 else k.split(",")
    texte = dict(ST.SAY)
    for a in os.environ.get("TEXT", "").split("|"):
        if "=" in a: l, _, t = a.partition("="); texte[l] = t
    for p in sys.argv[2:]:
        A = bewerte(p, zeilen, texte); n = os.path.splitext(os.path.basename(p))[0]; json.dump(A, open(f"{O}/{n}.json", "w"), ensure_ascii=False, indent=0)
        F = np.array([z["f0"] for z in A.values()])
        print(f"== {n}: {sum(len(z['fehler']) for z in A.values())} Auffälligkeiten, Tonhöhe {np.median(F):.0f} Hz, Streuung {np.std(st(F, np.median(F))):.2f} HT, {A[zeilen[-1]]['bis']-A[zeilen[0]]['von']:.1f} s", flush=True)
        print("   ", " ".join(f"{l}:{z['f0']:.0f}/{z['umfang']:.0f}/{z['ende']:+.0f}" for l, z in A.items()))
        for l, z in A.items():
            if z["fehler"]: print("   ", l, " | ".join(z["fehler"]), flush=True)
