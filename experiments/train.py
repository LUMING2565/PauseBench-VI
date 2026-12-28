"""Fit an acoustic detector by grid search. No human quality labels."""
import json, hashlib, wave
from pathlib import Path
import numpy as np
from judge.acoustic import detect
from benchmark.bank import cases

def sources():
    groups={}
    splits=[]
    for r in cases():
        family=r['id'][:5]
        if r['split']=='test': split='test'
        else: split=groups.setdefault(family,'validation' if len(groups)%4==3 else 'train')
        splits.append(dict(id=r['id'],family=family,split=split))
    Path('benchmark/splits.json').write_text(json.dumps(splits,indent=1))
    for item in splits:
        with wave.open('demo/audio/'+item['id']+'A.wav') as w:
            yield item['split'],item['id'],np.frombuffer(w.readframes(w.getnframes()),'<i2'),w.getframerate()
    seen=set()
    for r in json.loads(Path('corpora/manifest.json').read_text()):
        if r['text_hash'] in seen: continue
        seen.add(r['text_hash'])
        data=Path(".cache/%s.wav"%r['index']).read_bytes()
        assert hashlib.sha256(data).hexdigest()==r['sha256']
        assert data[20:28]==bytes.fromhex('03000100803e0000') and data[50:54]==b'data'
        yield 'external','FL-'+str(r['index']),np.frombuffer(data[58:],'<f4')*32768,16000

def samples(split,id,x,sr):
    offset=int(hashlib.sha256(id.encode()).hexdigest()[:4],16)
    for i,ms in enumerate([100,300,500,1000]):
        pos=round(len(x)*[.23,.39,.56,.71][(offset+i)%4])
        n=round(ms*sr/1000)
        for positive in [False,True]:
            y=np.insert(x,pos,np.zeros(n,dtype=x.dtype)) if positive else x
            yield dict(id=id,split=split,sr=sr,start=pos,inserted=n if positive else 0),y

def evaluate(gt,x,params):
    t=gt['start']*1000/gt['sr']
    d=gt['inserted']*1000/gt['sr']
    gaps=detect(x,gt['sr'],params)
    matches=[(a,b) for a,b in gaps if abs(a-t)<=40]
    return [int(bool(d and matches)),int(bool(not d and matches)),int(bool(d and not matches)),
            int(bool(d and any(abs(b-t-d)<=40 for a,b in matches)))]
def metrics(counts):
    tp,fp,fn,both=map(int,counts)
    return dict(tp=tp,fp=fp,fn=fn,f1=round(2*tp/max(1,2*tp+fp+fn),5),recall_both=round(both/max(1,tp+fn),5))
def run():
    base=dict(relative=.018,min_ms=75)
    grid=[dict(relative=r,min_ms=m) for r in [.002,.006,.012,.018,.03] for m in [50,75,90]]
    data=list(sources())
    log=[]
    lines=[]
    for split in ['train','validation','test','external']:
        options=grid if split=='train' else [base]+short if split=='validation' else [base,best]
        counts=np.zeros((len(options),4),dtype=int)
        for s,id,x,sr in data:
            if split!=s: continue
            for gt,y in samples(s,id,x,sr):
                lines.append(json.dumps(gt))
                for j,param in enumerate(options):
                    counts[j]+=evaluate(gt,y,param)
        scores=[dict(split=split,params=p,**metrics(c)) for p,c in zip(options,counts)]
        log.extend(scores)
        ranked=sorted(scores,key=lambda a:(a['f1']+a['recall_both'],a['f1']),reverse=True)
        if split=='train': short=[r['params'] for r in ranked[:3]]
        if split=='validation':
            best=ranked[0]['params']
            Path('judge/fitted.json').write_text(json.dumps(best))
        print(split,ranked[0] if split in ['train','validation'] else scores)
    Path('ground_truth/events.jsonl').write_text('\n'.join(lines)+'\n')
    Path('reports/fit.json').write_text(json.dumps(log,indent=2))
    table=['# 静音检测器校准','', '每段四次独立插入，另配四次同位置未修改对照。按样本时钟匹配，不使用文本弱标签。','',
           '|分组|相对门限|最短 ms|TP|FP|FN|起点 F1|双端召回|','|---|---:|---:|---:|---:|---:|---:|---:|']
    for a in log:
        p=a['params']
        table.append('|{split}|%s|%s|{tp}|{fp}|{fn}|{f1}|{recall_both}|'.format(**a)%(p['relative'],p['min_ms']))
    Path('reports/calibration.md').write_text('\n'.join(table),encoding='utf8')
if __name__=='__main__': run()
