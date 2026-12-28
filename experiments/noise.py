"""Locked-parameter stress test: add noise AFTER editing both members."""
from experiments.train import sources,samples,evaluate,metrics,np,Path,json
def run():
    opts=[dict(relative=.018,min_ms=75),json.loads(Path('judge/fitted.json').read_text())]
    levels=[60,45,35]
    counts=np.zeros((len(levels),2,4),int)
    rng=np.random.default_rng(2026)
    for s,id,x,sr in sources():
        if s!='external': continue
        rms=np.sqrt(np.mean(x*x))
        for gt,y in samples(s,id,x,sr):
            z=rng.normal(size=len(y))
            for i,snr in enumerate(levels):
                noisy=y+z*rms*10**(-snr/20)
                for j,p in enumerate(opts):
                    counts[i,j]+=evaluate(gt,noisy,p)
    log=[dict(snr=snr,params=p,**metrics(counts[i,j])) for i,snr in enumerate(levels) for j,p in enumerate(opts)]
    print(log)
    Path('reports/noise.json').write_text(json.dumps(log,indent=2))
if __name__=='__main__':run()
