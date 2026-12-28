import json,wave,re,sys
from pathlib import Path
import numpy as np
from benchmark.bank import cases
from tts.voice import speak,rate
from judge.acoustic import judge
from ground_truth.inject import inject
def save(name,data):
    Path(name).write_text(data,encoding='utf8')
def dump(x):
    return json.dumps(x,ensure_ascii=False)
def run():
    Path('demo/audio').mkdir(exist_ok=True)
    rows=list(cases())
    assert len(set(r['A'] for r in rows))==300
    save('benchmark/silver.jsonl',''.join(dump(r)+'\n' for r in rows))
    trials=[]
    for r in rows:
        for k in 'AB':
            x,e=speak(r[k])
            assert len(x)>rate//2 and e
            r['j'+k]=judge(r,k,x,e)
            if k=='A' and r['split']=='test': trials.extend(inject(x,r['id']))
            if '--all' in sys.argv or r['id'].endswith('-00'):
                with wave.open('demo/audio/'+r['id']+k+'.wav','wb') as w:
                    w.setparams((1,2,rate,0,'NONE','NONE'))
                    w.writeframes(x.tobytes())
                r['play']=True
    save('ground_truth/trials.jsonl',''.join(dump(t)+'\n' for t in trials))
    save('demo/results.js','const rows='+dump(rows)+';')
    save('reports/review.jsonl',''.join(dump([r['id'],k,r['j'+k]])+'\n' for r in rows for k in 'AB' if r['j'+k]['flags']))
    report(rows,trials)
def report(rows,trials):
    out=['# PauseBench-VI · 标点干预实验','', '同一 eSpeak NG vi 音色，A 为缺少目标逗号或槽内误加逗号的压力输入，B 恢复模板标点。通过指没有触发规则。每格为通过条数。','', '|场景|开发 A|开发 B|留出 A|留出 B|留出总数|','|---|---:|---:|---:|---:|---:|']
    for group in list(dict.fromkeys(r['group'] for r in rows))+['合计']:
        subset=[r for r in rows if group in (r['group'],'合计')]
        counts=[sum(r['split']==s and not r['j'+k]['flags'] for r in subset) for s in ['dev','test'] for k in 'AB']
        out.append('|'+group+'|'+'|'.join(map(str,counts))+'|'+str(sum(r['split']=='test' for r in subset))+'|')
    test=[r for r in rows if r['split']=='test']
    for k in 'AB':
        from collections import Counter
        out+=['',k+' 留出集告警（可重叠） '+str(Counter(f for r in test for f in r['j'+k]['flags']))]
    out+=['','## 注入定位验证','','每档 100 次。仅评价指定位置，起止误差均不超过 40 ms 计命中。MAE 只统计命中项。','', '|注入 ms|命中|MAE ms|','|---|---:|---:|']
    for ms in [100,300,500,1000]:
        errors=[t['error'] for t in trials if t['ms']==ms and t['hit']]
        out.append(f'|{ms}|{len(errors)}|{round(float(np.mean(errors)),2) if errors else "—"}|')
    tp=sum(t['hit'] for t in trials if t['ms'])
    found=sum(t['pred'] for t in trials if t['ms'])
    fp=sum(t['pred'] for t in trials if not t['ms'])
    out+=['',f'正例定位 {tp}/400，同位置原音对照命中 {fp}/400。双端定位召回率 {tp/400:.1%}。另按起点 ±40 ms 判别是否注入，Precision {found/max(1,found+fp):.2%}，Recall {found/400:.2%}，F1 {2*found/(400+found+fp):.2%}。','', '## 回归案例 · A → B']
    for r in test[::10]:
        out+=['',r['id']+' '+r['B']+'  '+ ' → '.join(str(r['j'+k]['ms'])+' ms '+str(r['j'+k]['flags']) for k in 'AB')]
    save('reports/ab.md','\n'.join(out))
    print('\n'.join(out[:30]))
if __name__=='__main__': run()


