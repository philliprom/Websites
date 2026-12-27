"""Frische Videos aus den Themenseiten (themenseiten.js), nach Likes sortiert. Das Datum steckt in der Video-ID.

  python3 -I frisch.py [--deutsch] <tage> <mindestlikes> <json…>"""
import datetime as D
import json
import re
import sys
import time

W = re.compile(r"\b(der|die|das|und|ist|ich|nicht|ein|eine|wir|euch|ihr|du|wenn|mit|für|auf|was|warum|dein|mein|deutsch\w*|silvester|böller\w*|weihnacht\w*)\b", re.I)


def zahl(s):
    m = re.match(r"([\d.,]+)([KM]?)(?=\s|$)", s)
    if not m: return 0
    z, f = m.group(1), {"K": 1e3, "M": 1e6, "": 1}[m.group(2)]
    return float(z.replace(",", ".")) * f if f > 1 else float(re.sub(r"[.,]", "", z))


def main():
    a = [x for x in sys.argv[1:] if x != "--deutsch"]; nur = "--deutsch" in sys.argv; tage, mind = float(a[0]), float(a[1]); jetzt, G = time.time(), {}
    for p in a[2:]:
        for t, x in json.load(open(p)).items():
            for h, txt in x.get("v", []):
                m = re.search(r"@([\w.\-]+)/video/(\d+)", h)
                if not m: continue
                u, i = m.groups(); e = G.setdefault(i, dict(u=u, ts=int(i) >> 32, likes=0, txt="", t=set())); e["t"].add(t); e["likes"] = max(e["likes"], zahl(txt)); e["txt"] = max(e["txt"], txt, key=len)
    R = [(i, e) for i, e in G.items() if jetzt - e["ts"] < tage * 86400 and e["likes"] >= mind and (not nur or len(W.findall(e["txt"])) >= 2)]
    print(len(G), "Videos gesamt,", len(R), f"davon jünger als {tage:g} Tage mit mindestens {mind:g} Likes" + (" und deutschem Text" if nur else ""))
    for i, e in sorted(R, key=lambda q: -q[1]["likes"]):
        print(f"{e['likes']:>9.0f} {D.datetime.fromtimestamp(e['ts'], D.timezone.utc):%d.%m.} @{e['u']}/video/{i} [{','.join(sorted(e['t']))[:40]}] {re.sub(r'^[0-9.,KM]+ ', '', e['txt'])[:170]}")


if __name__ == "__main__":
    main()
