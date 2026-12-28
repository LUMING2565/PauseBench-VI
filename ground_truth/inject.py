from judge.acoustic import detect
from tts.voice import rate
import numpy as np
def inject(x,id):
    # Insert at fixed time fractions, independently of the detector.
    for j,ms in enumerate([0,100,300,500,1000]):
        p=round(len(x)*[.43,.25,.4,.55,.7][j])
        if not ms: continue
        yield dict(id=id,ms=0,at=round(p*1000/rate),pred=any(abs(a-p*1000/rate)<=40 for a,b in detect(x)),hit=None,error=None)
        y=np.insert(x,p,np.zeros(round(rate*ms/1000),dtype=x.dtype))
        t=p*1000/rate
        hits=[(a,b) for a,b in detect(y) if abs(a-t)<=40 and abs(b-t-ms)<=40]
        yield dict(pred=any(abs(a-t)<=40 for a,b in detect(y)),id=id,ms=ms,at=round(t),hit=bool(hits),error=abs(hits[0][1]-hits[0][0]-ms) if hits else None)
