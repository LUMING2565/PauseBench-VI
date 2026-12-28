"""Prepare randomized pairs or compare two completed CSVs."""
import csv,random,shutil,sys,json
from pathlib import Path
from collections import Counter
def prepare(folder,seed):
    root=Path(folder)
    root.mkdir()
    rng=random.Random(seed)
    rows=[json.loads(x) for x in Path('benchmark/silver.jsonl').read_text(encoding='utf8').splitlines()]
    ids=[r['id'] for r in rows if r['split']=='test']
    rng.shuffle(ids)
    with (root/'ratings.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['pair','choice','note'])
        key={}
        for i,id in enumerate(ids):
            order=rng.choice(['AB','BA'])
            pair=f'{i+1:03}'
            key[pair]=[id,order]
            for j,k in enumerate(order):
                shutil.copyfile('demo/audio/'+id+k+'.wav',root/(pair+'_'+str(j+1)+'.wav'))
            w.writerow([pair,'',''])
    Path(folder+'.key.json').write_text(json.dumps(key))
def read(folder):
    key=json.loads(Path(folder+'.key.json').read_text())
    votes={}
    with (Path(folder)/'ratings.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            id,order=key[r['pair'].zfill(3)]
            v=r['choice'].strip()
            if v in ('1','2','T'): votes[id]=order[int(v)-1] if v!='T' else v
            elif v not in ('','U'): raise ValueError(v)
    return votes
def compare(a,b):
    common=a.keys()&b.keys()
    n=len(common)
    if not n: raise ValueError('No common ratings')
    x,y=[Counter(v[i] for i in common) for v in [a,b]]
    diff=sorted(i for i in common if a[i]!=b[i])
    po=1-len(diff)/n
    pe=sum(x[k]*y[k] for k in x)/(n*n)
    print(n,x,y,'agreement',po,'kappa',(po-pe)/(1-pe) if pe<1 else None,'arbitrate',diff)
if __name__=='__main__':
    mode,a,b=sys.argv[1:]
    if mode=='prepare': prepare(a,int(b))
    elif mode=='compare': compare(read(a),read(b))
    else: raise ValueError(mode)
