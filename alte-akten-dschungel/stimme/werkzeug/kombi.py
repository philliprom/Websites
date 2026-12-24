"""kombi.py <abschnitt1-ordner> <abschnitt2-ordner> … [--gegen aufnahme.wav] [--ohne teil1/v3,…] : welche Fassungen passen am besten zusammen?
Probiert alle Kombinationen (je Abschnitt eine Fassung) und misst wie satzfarbe.py, ob in der zusammengesetzten Aufnahme eine Zeile anders klingt.
Dazu Tempo und Tonhöhe je Zeile. So wird die Gleichmäßigkeit vor dem Verbinden geprüft, nicht erst danach. Braucht die .json aus teil_pruefen.py."""
import itertools, json, os, re, sys, warnings
warnings.filterwarnings("ignore")
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HIER]
import numpy as np, parselmouth, torch
import stimmfarbe as SF
from satzfarbe import abstand
from aussprache import Pruefer
arg = sys.argv[1:]; opt = lambda n: arg.pop(arg.index(n) + 1) if n in arg else None
gegen, ohne = opt("--gegen"), (opt("--ohne") or "").split(","); ordner = [a.rstrip("/") for a in arg if not a.startswith("--")]
torch.set_num_threads(int(os.environ.get("THREADS", 4))); P = SF.einbauen(Pruefer()); silben = lambda t: len(re.findall(r"eu|äu|ei|ai|au|ie|[aeiouyäöü]", t.lower()))


def laden(wav, plan=None):
    """Klangschritte der Textzeilen einer Fassung: (Zeile, Laut, Spektrum) und je Zeile Tempo und Tonhöhe"""
    y = SF.lade(wav, 16000); t, l, B = SF.stuecke(y, P.emission(y), P.blank); J = json.load(open(wav[:-4] + ".json", encoding="utf8")); W, i = J["woerter"], 0; f = parselmouth.Sound(y, 16000).to_pitch(.01, 60, 400); F, T = f.selected_array["frequency"], f.xs(); z = np.full(len(t), "", object); werte = {}
    for k, n in plan or J["plan"]:
        w = W[i:i + n]; i += n
        if k in ("vor", "ende"): continue
        a, b = w[0][1] - .03, w[-1][2] + .06; z[(t >= a) & (t <= b)] = k; g = F[(T >= a) & (T <= b) & (F > 0)]; werte[k] = (silben(" ".join(q[0] for q in w)) / (b - a), float(np.median(g)))
    m = z != ""; return z[m], l[m], B[m], werte


def bewerten(teile):
    z, l, B = (np.concatenate([q[k] for q in teile]) for k in range(3)); ids = [p for p in set(l) if (l == p).sum() >= 12]; g = np.isin(l, ids); z, l, B = z[g], l[g], B[g].copy()
    for p in ids: B[l == p] -= np.median(B[l == p], 0)
    B = np.clip(B, -18, 18); return {k: abstand(B, z == k)[1] for k in dict.fromkeys(z) if (z == k).sum() >= 20}


if __name__ == "__main__":
    D = []
    for o in ordner:
        n = os.path.basename(o); D.append({f"{n}/{f[:-4]}": laden(f"{o}/{f}") for f in sorted(os.listdir(o)) if re.fullmatch(r"v\d+\.wav", f) and f"{n}/{f[:-4]}" not in ohne and os.path.exists(f"{o}/{f[:-4]}.json")})
    R = []
    if gegen:                                                                              # Bezug: eine fertige Aufnahme derselben Stimme zählt wie eine weitere, sehr lange Zeile
        J = json.load(open(gegen[:-4] + ".json", encoding="utf8")); n = len(J["woerter"]); v, e = J["vorsatz"], J["nachsatz"]; R = [laden(gegen, [["vor", v], ["bezug", n - v - e], ["ende", e]])]
    aus = []
    for k in itertools.product(*D):
        T = [d[q] for d, q in zip(D, k)]; f = bewerten(T + R); b = f.pop("bezug", 0); w = {a: c for q in T for a, c in q[3].items()}; te, h = (np.array([c[i] for c in w.values()]) for i in (0, 1)); st = 12 * np.log2(h / np.median(h)); s = sorted(f.values())
        aus.append((sum(x >= .4 for x in s), round(s[-1], 2), round(float(np.mean(s)), 3), k, round(b, 2), max(f, key=f.get), round(float(st.std()), 2), round(float(te.std()), 2), round(float(te.mean()), 2)))
    aus.sort(key=lambda a: a[0] * .5 + a[1] + 1.5 * a[2] + .25 * a[6] + .15 * a[7]); print("Zeilen ab 0,4 dB | stärkste | Mittel | gegen Bezug | Tonhöhe je Zeile (Halbtöne) | Tempo Streuung, Mittel")
    for a in aus[:int(os.environ.get("ZEIGE", 12))]: print(f"{' + '.join(a[3])}: {a[0]} | {a[1]:.2f} ({a[5]}) | {a[2]:.3f} | {a[4]:.2f} | {a[6]:.2f} | {a[7]:.2f}, {a[8]:.2f}")
