"""weiter.py <gewählt.wav> <Zeilen Vorspann, z.B. l03,l04> <neue Zeilen, z.B. l05,l06,…> <zielordner> [samen] [anzahl]
Schreibt den Auftrag für den nächsten Abschnitt: Das Modell bekommt seine eigenen Klangrahmen der letzten Sätze (aus <gewählt.wav>.pt)
und spricht direkt dahinter weiter. Als Vorspann taugen ruhig gesprochene Zeilen besser als die letzten: Nach hinten wird das Modell schneller,
und ein schneller Vorspann macht den nächsten Abschnitt hastig (gemessen: 7,3 statt 6,1 Silben/s). Schnittstellen liegen in den Sprechpausen. Dazu <zielordner>/schnitt.json mit den Rahmennummern."""
import json, math, os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); PROJEKT = os.environ.get("PROJEKT") or os.path.dirname(os.path.dirname(HIER)); sys.path[:0] = [HIER, PROJEKT]
import numpy as np, soundfile as sf
import story as ST
RATE = 7.5


def pause(wav, a, b):
    """Rahmengrenze in der Pause zwischen den Lauten bei a und b (s): die leiseste, möglichst früh. Kurze Pause ohne Grenze: ganze Lücke nehmen."""
    x, sr = sf.read(wav, dtype="float32"); best = None
    for k in range(math.ceil((a + .06) * RATE), math.floor((b - .02) * RATE) + 1) or range(math.ceil(a * RATE), math.floor(b * RATE) + 1):
        t = k / RATE; q = x[int(max(0, t - .02) * sr):int((t + .02) * sr)]; h = float(np.sqrt(np.mean(q ** 2)) + 1e-6); w = 20 * math.log10(h) + 6 * (t - a)
        if best is None or w < best[0]: best = (w, k)
    assert best, f"keine Rahmengrenze in der Pause {a:.2f}–{b:.2f} s"
    return best[1]


def grenze(wav, W, text, zeile_vorher, zeile_danach):
    """Rahmengrenze zwischen zwei Zeilen; W = Wortzeiten der Aufnahme, text = Liste der (Zeile, Wortzahl) in dieser Aufnahme."""
    i = 0
    for k, n in text:
        if k == zeile_danach: return pause(wav, W[i - 1][2], W[i][1])
        i += n
    raise SystemExit(f"{zeile_danach} kommt in {wav} nicht vor")


if __name__ == "__main__":
    wav, vor, neu, ziel = sys.argv[1], sys.argv[2].split(","), sys.argv[3].split(","), sys.argv[4]; samen = int(sys.argv[5]) if len(sys.argv) > 5 else 7000; n = int(sys.argv[6]) if len(sys.argv) > 6 else 6
    J = json.load(open(wav[:-4] + ".json", encoding="utf8")); W = J["woerter"]; plan = J["plan"]; os.makedirs(ziel, exist_ok=True)
    folgt = [k for k, _ in plan][[k for k, _ in plan].index(vor[-1]) + 1]; a, b = grenze(wav, W, plan, None, vor[0]), grenze(wav, W, plan, None, folgt); versatz = J.get("versatz", 0)
    text = " ".join([*(ST.SAY[k] for k in vor + neu), ST.NACHSATZ]); print(f"Vorspann Rahmen {a}–{b} ({(b - a) / RATE:.1f} s), {len(text.split())} Wörter")
    json.dump(dict(samen=samen, schritte=15, cfg=3.0, max=int(sys.argv[7]) if len(sys.argv) > 7 else 330, ab=sum(len(ST.SAY[k].split()) for k in vor), schluss=len(ST.NACHSATZ.split()), vorspann=dict(datei=J["pt"], von=a - versatz, bis=b - versatz), plan=[[k, len(ST.SAY[k].split())] for k in vor + neu] + [["ende", len(ST.NACHSATZ.split())]],
              stapel=[dict(stimme="eigen_km_3", samen=samen + k, text=text, ziel=f"{ziel}/v{k}.wav") for k in range(1, n + 1)]), open(ziel + "/auftrag.json", "w"), ensure_ascii=False, indent=1)
