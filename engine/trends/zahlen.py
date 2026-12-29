"""zahlen.py <user/video/id>… : öffentliche Zahlen einzelner Videos von der Videoseite (ohne Login)"""
import datetime as D
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
def eins(a):
    u, i = re.search(r"@?([\w.\-]+)/video/(\d+)", a).groups()
    for k in range(3):
        with tempfile.TemporaryDirectory() as d:
            j = os.path.join(d, "c"); h = subprocess.run(["curl", "-sSL", "--max-time", "25", "-A", UA, "-H", "Accept-Language: de-DE,de;q=0.9", "-c", j, "-b", j, f"https://www.tiktok.com/@{u}/video/{i}"], capture_output=True).stdout.decode("utf8", "replace")
        m = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', h, re.S)
        it = json.loads(m.group(1))["__DEFAULT_SCOPE__"].get("webapp.video-detail", {}).get("itemInfo", {}).get("itemStruct", {}) if m else {}
        if it.get("stats"): return a, it
        time.sleep(2 + 2 * k)
    return a, {}
with ThreadPoolExecutor(3) as ex:
    for a, it in ex.map(eins, sys.argv[1:]):
        if not it: print("—", a); continue
        s = it["stats"]; f = (it.get("authorStats") or {}).get("followerCount")
        print("WERBUNG" if it.get("isAd") else "       ", f"{s['playCount']:>10} Aufr {s['diggCount']:>8} Likes {s['commentCount']:>6} Komm {s['shareCount']:>7} Shares {s['collectCount']:>7} gesp | {it['video'].get('duration')}s {D.datetime.fromtimestamp(int(it['createTime']), D.timezone.utc):%d.%m. %H:%M} | {f} Follower | {it.get('locationCreated')} {it.get('aigcLabelType')} | @{it['author']['uniqueId']}/video/{it['id']} | {it.get('desc','')[:100]!r} | {(it.get('music') or {}).get('title','')[:30]}", flush=True)
