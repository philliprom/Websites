"""siegel_pruefen.py <wav>… : findet der AudioSeal-Prüfer das Wasserzeichen? (Anteil der Proben mit Zeichen, 0…1); lädt mit derselben strengen Klassenliste wie siegel.py.
Prüfmodell: huggingface.co/facebook/audioseal, detector_base.pth, abgelegt in $WERKZEUG/models/siegel_d/"""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import siegel as Z, numpy as np, soundfile as sf, torch
Z.L.load_model_checkpoint = lambda p, device="cpu": Z._lade(Z.S / "models/siegel_d" / str(p).rsplit("/", 1)[-1], device)
torch.set_num_threads(4); D = Z.L.AudioSeal.load_detector("audioseal_detector_16bits").eval()
for p in sys.argv[1:]:
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x; y = Z.um(x, sr, 16000).astype(np.float32); R = []
    for a in range(0, len(y) - 16000, 160000):
        with torch.no_grad(): r, _ = D.detect_watermark(torch.from_numpy(y[a:a + 160000])[None, None], 16000)
        R.append(float(r))
    print(os.path.basename(p), "Zeichen je 10 s:", " ".join(f"{r:.2f}" for r in R), flush=True)
