"""Score external PCM with word start events supplied by the caller."""
import argparse,json,wave
import numpy as np
from judge.acoustic import judge,detect,rate
p=argparse.ArgumentParser()
p.add_argument('wav')
p.add_argument('--metadata',help='JSON containing A, slot, target and events')
args=p.parse_args()
with wave.open(args.wav) as w:
    if w.getnchannels()!=1 or w.getsampwidth()!=2: p.error('mono PCM16 required')
    sr=w.getframerate()
    x=np.frombuffer(w.readframes(w.getnframes()),'<i2')
if not len(x) or not np.any(x): p.error('No signal')
if args.metadata:
    if sr!=rate: p.error('22050 Hz required for alignment')
    with open(args.metadata,encoding='utf-8-sig') as f: r=json.load(f)
    if not 0<r['target']<len(r['A'].split()) or not r['slot'] or r['slot'] not in r['A'].replace(',',''):
        p.error('Invalid target or slot')
    out=judge(r,'A',x,r['events'])
else:
    out=dict(intervals_ms=detect(x,sr),semantic_status='unavailable')
print(json.dumps(out,ensure_ascii=False,indent=2))
