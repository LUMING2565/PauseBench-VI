"""Prepare independent boundary tasks, merge expert labels, evaluate frozen rules."""
import csv,json,sys
from pathlib import Path
from collections import Counter
ROOT=Path('private')
FIELDS=['id','variant','after','context','label','reason']
def tasks():
    for line in Path('benchmark/silver.jsonl').read_text(encoding='utf8').splitlines():
        r=json.loads(line)
        if r['split']!='test': continue
        words=r['A'].replace(',','').split()
        for k in 'AB':
            for i in range(1,len(words)):
                yield [r['id'],k,str(i),' '.join(words[:i]+['|']+words[i:]),'','']
def write(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(FIELDS)
        out.writerows(rows)
def read(path,allowed):
    out={}
    with path.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            key=tuple(r[k] for k in FIELDS[:3])
            if key not in allowed or key in out: raise ValueError(key)
            if not r['label']: continue
            if r['label'] not in ['ok','missing','extra','long','short','unsure'] or not r['reason'].strip():
                raise ValueError(key)
            out[key]=(r['label'],r['reason'])
    return out
def combine(a,b,c):
    gold,queue={},[]
    for k in a.keys()&b.keys():
        x,y=a[k][0],b[k][0]
        if x==y and x!='unsure': gold[k]=(x,'agreement')
        elif k in c and c[k][0]!='unsure': gold[k]=(c[k][0],'adjudication')
        else: queue.append(k)
    return gold,sorted(queue)
def merge():
    rows={tuple(r[:3]):r for r in tasks()}
    a,b,c=[read(ROOT/(n+'.csv'),rows) for n in ['r1','r2','expert']]
    g,q=combine(a,b,c)
    write(ROOT/'disputes.csv',[rows[k] for k in q])
    decisions=json.loads(Path('demo/results.js').read_text(encoding='utf8')[11:-1])
    pred={(r['id'],v):r['j'+v] for r in decisions for v in 'AB'}
    with (ROOT/'gold.jsonl').open('w',encoding='utf8') as f:
        for k in sorted(g):
            print(json.dumps(dict(key=k,decision=g[k],first=a[k],second=b[k],expert=c.get(k)),ensure_ascii=False),file=f)
    common=a.keys()&b.keys()
    print('paired / total',len(common),len(rows),'disputes',len(q),'gold',len(g))
    if common:
        agree=sum(a[k][0]==b[k][0] for k in common)/len(common)
        x,y=[Counter(d[k][0] for k in common) for d in [a,b]]
        expected=sum(x[t]*y[t] for t in x)/len(common)**2
        print('raw agreement',agree,'kappa',(agree-expected)/(1-expected) if expected<1 else None)
    cm=Counter()
    for key,j in pred.items():
        keys=[k for k in rows if k[:2]==key]
        if not keys or not all(k in g for k in keys): continue
        actual=any(g[k][0]!='ok' for k in keys)
        cm[('T' if actual==bool(j['flags']) else 'F')+('P' if j['flags'] else 'N')]+=1
    print('complete clips only',dict(cm))
    den=2*cm['TP']+cm['FP']+cm['FN']
    print('triage F1',2*cm['TP']/den if den else None)
if __name__=='__main__':
    if sys.argv[1]=='prepare':
        ROOT.mkdir(exist_ok=True)
        for n in ['r1','r2','expert']:
            path=ROOT/(n+'.csv')
            if not path.exists(): write(path,tasks() if n!='expert' else [])
    elif sys.argv[1]=='merge': merge()

