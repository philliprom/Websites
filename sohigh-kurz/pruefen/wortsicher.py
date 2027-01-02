"""FOLGE=x python -B pruefen/wortsicher.py [aufnahme …]: undeutliche Wörter finden.

Ohne Angabe werden die gewählten Aufnahmen (wahl.json) gehört. Ausgegeben wird je Aufnahme jedes Wort, bei dem sich die Spracherkennung zu weniger
als 70 % sicher ist. „nimmt dich“ klang in der Paket-Folge fast wie „nehm dich“ (38 %), obwohl der ganze Satz als richtig erkannt galt.
"""
import json, os, sys
import soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import asr
F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "folgen", os.environ["FOLGE"], "tts_cache")
GRENZE = 0.70
nam = sys.argv[1:] or [v["take"] for v in json.load(open(os.path.join(F, "wahl.json"))).values()]
for n in nam:
    w, sr = sf.read(os.path.join(F, "takes", n + ".wav"), dtype="float32")
    ws, hyp = asr.words(w if w.ndim == 1 else w.mean(1), sr)
    tief = [f"{x[0]} {x[3]:.2f}" for x in ws if x[3] < GRENZE]
    print(f"{n:22} {'unsicher: ' + ', '.join(tief) if tief else 'alle Wörter klar':44} | {hyp}", flush=True)
print("WORTSICHER FERTIG")
