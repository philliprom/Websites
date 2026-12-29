"""siegel.py <wav>… : setzt das unhörbare AudioSeal-Wasserzeichen des KugelAudio-Projekts (gleicher Ablauf wie dort: 16 kHz, Generator ohne Botschaft, Zeichen zurück auf die Rate der Datei addiert).
Stereo: Das Zeichen wird aus der Mitte (Mittel beider Kanäle) berechnet und auf beide Kanäle gleich addiert.
Die Gewichtsdatei wird mit einer festen Liste harmloser Datenklassen geöffnet, alles andere bricht ab."""
import os, pickle, sys
from math import gcd
from pathlib import Path
S = Path(os.environ["WERKZEUG"]); sys.path.insert(0, str(S / "siegel"))
import numpy as np, soundfile as sf, torch
from scipy.signal import resample_poly
import audioseal.loader as L
ERLAUBT = {("omegaconf.base", "Metadata"), ("omegaconf.base", "ContainerMetadata"), ("omegaconf.dictconfig", "DictConfig"), ("omegaconf.listconfig", "ListConfig"), ("omegaconf.nodes", "AnyNode"), ("collections", "defaultdict"), ("collections", "OrderedDict"),
           ("typing", "Any"), ("builtins", "dict"), ("builtins", "list"), ("builtins", "int"), ("torch._utils", "_rebuild_tensor_v2"), ("torch", "FloatStorage"), ("torch", "LongStorage")}
class Streng(pickle.Unpickler):
    def find_class(s, m, n):
        m = "builtins" if m == "__builtin__" else m; n = "int" if (m, n) == ("builtins", "long") else n                         # alte Namen derselben Grundtypen
        if (m, n) not in ERLAUBT: raise pickle.UnpicklingError(f"nicht erlaubt: {m}.{n}")
        return super().find_class(m, n)
class strenges_pickle: Unpickler = Streng; load = staticmethod(lambda f, **k: Streng(f, **k).load()); __name__ = "strenges_pickle"
L._safe_load_checkpoint = lambda p, device="cpu": torch.load(p, map_location=device, weights_only=False, pickle_module=strenges_pickle)
_lade = L.load_model_checkpoint; L.load_model_checkpoint = lambda p, device="cpu": _lade(S / "models/siegel" / str(p).rsplit("/", 1)[-1], device)                                    # nur die schon geladene örtliche Datei
def um(x, a, b): g = gcd(a, b); return resample_poly(x, b // g, a // g)
if __name__ == "__main__":
    torch.set_num_threads(int(os.environ.get("FAEDEN", "2"))); G = L.AudioSeal.load_generator("audioseal_wm_16bits").eval()
    for p in sys.argv[1:]:
        x, sr = sf.read(p, dtype="float32"); y = torch.from_numpy(um(x if x.ndim == 1 else x.mean(1), sr, 16000).astype(np.float32))[None, None]
        with torch.no_grad(): w = G.get_watermark(y, 16000)[0, 0].numpy()
        w = um(w, 16000, sr)[:len(x)]; w = np.pad(w, (0, len(x) - len(w))); z = x + (w if x.ndim == 1 else w[:, None]); m = np.abs(z).max(); z = z * (.95 / m) if m > 1 else z; sf.write(p, z.astype(np.float32), sr, subtype="FLOAT"); print(os.path.basename(p), f"Wasserzeichen {20 * np.log10(np.sqrt(np.mean(w ** 2)) / np.sqrt(np.mean(x ** 2))):.1f} dB unter der Stimme", flush=True)
