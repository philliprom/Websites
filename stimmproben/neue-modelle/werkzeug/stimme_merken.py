"""stimme_merken.py <name> <aufnahme.wav.pt> <von> <bis> : macht aus einer Aufnahme, die KugelAudio selbst erzeugt hat, eine Stimmdatei, damit dieselbe künstliche Stimme einen neuen Text spricht.
Quelle sind die Klanglatenten des Modells (kugel.py legt sie neben die WAV), keine Aufnahme einer echten Person. Ergebnis: $WERKZEUG/models/kugel_stimmen/<name>.pt, im Auftrag als "stimme": "<name>"."""
import json, os, sys, torch
from safetensors import safe_open
S = os.environ["WERKZEUG"]; K = json.load(open(S + "/models/kugel/model.safetensors.index.json"))["weight_map"]
def wert(k): return safe_open(S + "/models/kugel/" + K[k], "pt").get_tensor(k).float()
name, quelle, von, bis = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
l = torch.load(quelle, weights_only=True)[round(von * 7.5):round(bis * 7.5)]; ziel = f"{S}/models/kugel_stimmen/{name}.pt"
torch.save({"acoustic_mean": (l / wert("model.speech_scaling_factor") - wert("model.speech_bias_factor"))[None], "acoustic_std": 0.0}, ziel); print(ziel, f"{len(l) / 7.5:.1f} s")
