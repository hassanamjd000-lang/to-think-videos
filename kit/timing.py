"""python3 timing.py  -> reads script.json, writes timing.json (no narration: reading-time based)
script.json: {"clips":[{"id","cap","hi","gap"}]}  hi = highlighted words, gap = pause after (s)"""
import json
T=.15;o=[]
for c in json.load(open('script.json'))['clips']:
    n=len(c['cap'].split());d=max(1.3,.32*n+.5)
    o.append(dict(id=c['id'],s=round(T,3),e=round(T+d,3),cap=c['cap'],hi=c.get('hi','').split()));T+=d+c.get('gap',.6)
json.dump(dict(dur=round(T,3),clips=o),open('timing.json','w'),ensure_ascii=False)
for c in o:print(c['id'],c['s'],c['e'])
print('duration',round(T,1))
