import json,wave,re,sys
from pathlib import Path
import numpy as np

rate=22050
cfg=json.loads(Path('rubrics/rules.json').read_text(encoding='utf-8-sig'))
def detect(x,sr=rate,cfg=cfg):
    step=round(sr/100)
    f=x[:len(x)//step*step].astype(float).reshape(-1,step)
    if not len(f): return []
    rms=np.sqrt((f*f).mean(1))
    silent=rms<=max(1,rms.max()*cfg['relative'])
    indices=np.flatnonzero(np.diff(np.r_[False,silent,False])).reshape(-1,2)
    return [(round(int(a)*step*1000/sr),round(int(b)*step*1000/sr)) for a,b in indices if a and b<len(f) and (b-a)*step*1000/sr>=cfg['min_ms']]
def judge(row,k,x,events):
    text=row[k]
    starts=[m.start() for m in re.finditer(r'\S+',text)]
    times=dict(events)
    target=row['target']
    slot=text.replace(',','').index(row['slot'])
    start=len(text.replace(',','')[:slot].split())
    protected=range(start+1,start+len(row['slot'].split()))
    flags=[]
    gaps=[]
    if starts[target] not in times or any(starts[z] not in times for z in protected):
        flags.append('对齐待查')
    for a,b in detect(x):
        delta,pos=min([(abs(times[s]-b),i) for i,s in enumerate(starts) if i and s in times],default=(999,None))
        if delta>cfg['tol_ms']:
            pos=None
            flags.append('对齐待查')
        if pos in protected and b-a>=cfg['protected_ms']:
            flags.append('字段断裂')
        if pos!=target and b-a>cfg['max_ms']: flags.append('额外长停')
        gaps.append(dict(begin=a,end=b,after=pos))
    ms=max([g['end']-g['begin'] for g in gaps if g['after']==target],default=0)
    if not ms: flags.append('未检出目标静音')
    elif ms<cfg['low_ms']: flags.append('目标偏短')
    elif ms>cfg['max_ms']: flags.append('目标偏长')
    risk='P1' if '字段断裂' in flags else '待核' if '对齐待查' in flags else 'P2' if flags else 'OK'
    return dict(ms=ms,gaps=gaps,flags=sorted(set(flags)),risk=risk,events=events,duration=round(len(x)*1000/rate))

