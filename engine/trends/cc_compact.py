# Fasst eine cc_sweep-Ausgabe zu einer Tabelle je Hashtag zusammen (Aufrufe, Videos, Verlauf, Filter, Top-Creator).
# Aufruf: python3 -I cc_compact.py sweep.json kompakt.json
import json, sys
src, dst = sys.argv[1], sys.argv[2]
d = json.load(open(src))
tags = {}
for q in d:
    if 'error' in q: continue
    ind, per = q['label']
    lab = ind.split(' ')[0] + '/' + per.split(' ')[1]
    for it in q['items']:
        n = it['hashtagName']
        c = [p['value'] for p in it.get('popularityCurve', [])]
        if c:
            last = sum(c[-3:]) / len(c[-3:]); mx = max(c) or 1; first = sum(c[:len(c)//3]) / max(1, len(c)//3)
            tr = 'fällt' if last < 0.5 * mx else ('steigt' if first < 0.6 * last else 'hoch')
        else:
            tr = '?'
        e = tags.setdefault(n, {'tag': n, 'posts': 0, 'vv': 0, 'trend': tr, 'labels': [], 'creators': [], 'industry': it.get('industryIDs', [])})
        e['posts'] = max(e['posts'], int(it.get('publishCnt') or 0))
        e['vv'] = max(e['vv'], int(it.get('vv') or 0))
        e['labels'].append(lab)
        for cr in it.get('topCreators', [])[:3]:
            h = cr.get('handleName')
            if h and h not in e['creators']:
                e['creators'].append(h)
        e.setdefault('creator_f', {})
        for cr in it.get('topCreators', [])[:3]:
            e['creator_f'][cr.get('handleName')] = int(cr.get('followedCnt') or 0)
out = sorted(tags.values(), key=lambda e: -e['vv'])
json.dump(out, open(dst, 'w'), ensure_ascii=False, indent=0)
for e in out:
    print(f"{e['tag'][:28]:28} {e['vv']/1e6:9.1f}M {e['posts']:>8} {e['trend']:6} {','.join(e['labels'])[:40]:40} {' '.join(e['creators'][:3])[:60]}")
