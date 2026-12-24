"""umlaut.py <auswahl.json> : klingt das ü wie ü oder wie u? Zweiter Formant im Vokal (Mann: ü etwa 1500–2100 Hz, u etwa 700–1100 Hz; Frau rund 15 % höher). Zeiten aus der Auswahl (ausrichten.py)."""
import json, sys, numpy as np, parselmouth
A = json.load(open(sys.argv[1], encoding="utf8"))
for a in A["stimmen"]:
    s = parselmouth.Sound(a["datei"]); s = s.convert_to_mono(); frau = a["name"].endswith("frau"); f = s.to_formant_burg(time_step=.005, max_number_of_formants=5, maximum_formant=5500 if frau else 5000); I = s.to_intensity(); W = a["woerter"]; aus = []
    for w, von, bis in W:
        k = w.lower().strip(".,:")
        if k not in ("überall", "überfälle", "stäbchen", "wattestäbchen", "täterin", "jagt", "spur", "zu", "und"): continue
        d = bis - von; u, v = (von + .02, von + min(.12, d * .3)) if k.startswith("ü") else ((von + d * .35, bis - .05) if k == "spur" else (von + d * .3, bis - .01) if k == "zu" else (None, None))
        if u is None: continue
        t = np.arange(u, v, .005); F1 = [f.get_value_at_time(1, x) for x in t]; F2 = [f.get_value_at_time(2, x) for x in t]; aus.append(f"{w} F1 {np.nanmedian(F1):.0f} F2 {np.nanmedian(F2):.0f}")
    print(a["nr"], " | ".join(aus))
