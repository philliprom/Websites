"""stimmfarbe.py: kippt die Klangfarbe der Stimme irgendwo?  (schärfer als stimmbild.py, das den Wechsel in Fall 04 nicht gemeldet hat)

1. Klangfarbe unabhängig vom Laut: Spektrum jedes 20-ms-Stücks minus Mittel desselben Lauts im ganzen Text. Was übrig bleibt, ist die
   Farbe der Stimme an dieser Stelle. Verglichen werden die 10 s vor und nach jedem Punkt (Sprung, dB) und das hellste mit dem dumpfsten Stück.
2. Sprecher-Erkenner aus ZONOS3 (192 Werte): Ähnlichkeit derselben 10-s-Fenster (1 = gleiche Stimme).

  stimmfarbe.py <projekt>:<ton.wav> …     fertige Spur (Zeilen aus timeline.json)
"""
import json, os, sys, warnings
warnings.filterwarnings("ignore")
S = os.environ["WERKZEUG"]; HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HIER]
import numpy as np, soundfile as sf, torch
from scipy.signal import resample_poly
BAND = np.geomspace(120, 7600, 25); MITTE = np.sqrt(BAND[1:] * BAND[:-1])
FENSTER = 10.0


def lade(p, sr2):
    x, sr = sf.read(p, dtype="float64"); x = x.mean(1) if x.ndim > 1 else x; g = np.gcd(sr, sr2); return resample_poly(x, sr2 // g, sr // g)


def emission_lang(P, y, stueck=22.0):
    """Laut-Erkenner auf langen Aufnahmen: in Stücke an stillen Stellen teilen (Vielfache von 20 ms), wieder zusammensetzen.
    Ergebnis wie P.emission: 10 Schritte Vorlauf, dann alle 20 ms ein Schritt."""
    n = len(y); e = np.sqrt(np.convolve(y ** 2, np.ones(800) / 800, "same")); schnitt = [0]
    while n - schnitt[-1] > stueck * 1.35 * 16000:
        a = int(schnitt[-1] + (stueck - 5) * 16000); b = int(a + 9 * 16000); k = a + int(np.argmin(e[a:min(b, n)])); schnitt.append(k // 320 * 320)
    schnitt.append(n); aus = []
    for i, (a, b) in enumerate(zip(schnitt, schnitt[1:])):
        E = P._kurz(y[a:b]); T = (b - a) // 320; aus.append(E[:10 + T] if i == 0 else E[10:10 + T])
    leer = np.zeros((12, aus[0].shape[1]), aus[0].dtype); leer[:, P.blank] = 1
    return np.concatenate(aus + [leer])


def einbauen(P):
    P._kurz = P.emission; P.emission = lambda y: emission_lang(P, y) if len(y) > 30 * 16000 else P._kurz(y); return P


def stuecke(y, E, blank):
    """Je 20-ms-Schritt: Zeit, Laut, Spektrum (24 Bänder, dB, Pegel abgezogen); nur laute Stellen."""
    n = 640; fr = np.fft.rfftfreq(n, 1 / 16000); H = np.hanning(n); lab = E.argmax(-1)[10:]; T = min(len(lab), (len(y) - n) // 320)
    L = np.abs(np.fft.rfft(np.stack([y[t * 320:t * 320 + n] for t in range(T)]) * H)) ** 2; e = 10 * np.log10(L.sum(1) + 1e-12)
    B = np.stack([10 * np.log10(L[:, (fr >= u) & (fr < v)].mean(1) + 1e-12) for u, v in zip(BAND, BAND[1:])], 1)
    l = lab[:T].copy()
    for t in range(1, T):                                        # zwischen den Spitzen des Erkenners gilt der letzte Laut weiter
        if l[t] == blank: l[t] = l[t - 1]
    ok = (e > np.percentile(e, 95) - 24) & (l != blank); B = B - B.mean(1, keepdims=True)
    return (np.arange(T) * .02 + .02)[ok], l[ok], B[ok]


def farbe(y, E, blank):
    """Rest nach Abzug des Laut-Mittels je Schritt -> (Zeiten, Rest)."""
    t, l, B = stuecke(y, E, blank); ids = [p for p in set(l) if (l == p).sum() >= 12]; g = np.isin(l, ids); t, l, B = t[g], l[g], B[g]
    for p in ids: B[l == p] -= np.median(B[l == p], 0)
    return t, np.clip(B, -18, 18)


def fenster(t, R, von, bis, w=FENSTER):
    """Farbe vor und nach jedem Punkt (Schritt 0,5 s): Sprung in dB, dazu das 10-s-Mittel."""
    p = np.arange(von + w * .6, bis - w * .6, .5); d, m = [], []
    for q in p:
        a, b = R[(t >= q - w) & (t < q)], R[(t >= q) & (t < q + w)]
        d.append(np.sqrt(((b.mean(0) - a.mean(0)) ** 2).mean())); c = R[(t >= q - w / 2) & (t < q + w / 2)]; m.append(c.mean(0))
    return p, np.array(d), np.array(m)


def sprecher():
    """nur der kleine Sprecher-Erkenner aus der Modelldatei, nicht das ganze Sprachmodell"""
    from safetensors import safe_open
    from transformers import AutoConfig, AutoModel
    from transformers.models.zonos3_mini.feature_extraction_zonos3_mini import Zonos3MiniFeatureExtractor
    M = S + "/models/Zonos3"; c = AutoConfig.from_pretrained(M); e = AutoModel.from_config(c.speaker_encoder_config, dtype=torch.float32).eval(); W = {}
    with safe_open(M + "/model.safetensors", "pt") as f:
        for k in f.keys():
            if "speaker_encoder." in k: W[k.split("speaker_encoder.", 1)[1]] = f.get_tensor(k).float()
    assert not e.load_state_dict(W, strict=False).missing_keys; fe = Zonos3MiniFeatureExtractor()

    def emb(q):
        x = fe(q.astype(np.float32), sampling_rate=44100, return_tensors="pt"); k = [k for k in x if "mask" not in k][0]; mk = [k for k in x if "mask" in k]
        with torch.inference_mode(): v = e(x[k].float(), input_features_mask=x[mk[0]] if mk else None).speaker_embeddings[0].numpy()
        return v / np.linalg.norm(v)
    return emb


def auswerten(y16, y44, E, blank, von, bis, emb=None, schritt=2.5):
    t, R = farbe(y16, E, blank); p, d, m = fenster(t, R, von, bis); i = int(d.argmax())
    lu = m[:, MITTE >= 4000].mean(1); ho = m[:, (MITTE >= 1500) & (MITTE < 4000)].mean(1); ti = m[:, MITTE < 400].mean(1)
    aus = dict(sprung=float(d.max()), bei=float(p[i]), mittel=float(d.mean()), weit=float(max(np.sqrt(((a - b) ** 2).mean()) for a in m[::4] for b in m[::4])),
               hell=float(np.ptp(lu)), praesenz=float(np.ptp(ho)), tief=float(np.ptp(ti)), kurve=[round(float(q), 2) for q in d[::4]])
    if emb:
        q = np.arange(von + 5, bis - 5, schritt); V = [(emb(y44[int(max(0, a - 8) * 44100):int(a * 44100)]), emb(y44[int(a * 44100):int((a + 8) * 44100)])) for a in q]
        s = np.array([float(a @ b) for a, b in V]); aus.update(stimme=float(s.min()), stimme_bei=float(q[s.argmin()]), stimme_mittel=float(s.mean()))
    return aus


def zeige(n, a):
    s = f"  Stimme {a['stimme']:.3f} bei {a['stimme_bei']:.0f} s (Mittel {a['stimme_mittel']:.3f})" if "stimme" in a else ""
    print(f"{n:34s} größter Sprung {a['sprung']:.2f} dB bei {a['bei']:.0f} s (Mittel {a['mittel']:.2f}), weitester Abstand {a['weit']:.2f}, Höhen {a['hell']:.1f} dB, Präsenz {a['praesenz']:.1f}, Tiefen {a['tief']:.1f}{s}", flush=True)


if __name__ == "__main__":
    from aussprache import Pruefer
    torch.set_num_threads(int(os.environ.get("THREADS", 3))); P = einbauen(Pruefer()); emb = sprecher()
    for arg in sys.argv[1:]:
        o, w = arg.split(":", 1); Z = list(json.load(open(o + "/timeline.json"))["zeilen"].values()); y = lade(w, 16000)
        a = auswerten(y, lade(w, 44100), P.emission(y), P.blank, Z[0]["start"], Z[-1]["ende"], emb); zeige(os.path.basename(o.rstrip("/")) + " " + os.path.basename(w), a)
        print("    Sprungkurve alle 2 s:", a["kurve"])
