import unittest,json,wave
import numpy as np
from judge.acoustic import detect
from benchmark.bank import cases
from pathlib import Path
class Check(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(detect(np.r_[np.zeros(200),np.ones(500)*500,np.zeros(200)],1000),[])
    def test_gap(self):
        a=np.ones(200)*1000
        self.assertEqual(detect(np.r_[a,np.zeros(300),a],1000),[(200,500)])
        self.assertEqual(detect(np.r_[a,np.zeros(40),a],1000),[])
    def test_pairs(self):
        rows=json.loads(Path('demo/results.js').read_text(encoding='utf8')[11:-1])
        self.assertEqual(len(rows),300)
        self.assertEqual(sum(r['split']=='test' for r in rows),100)
        for r,c in zip(rows,cases()):
            self.assertEqual(r['A'].replace(',',''),r['B'].replace(',',''))
            for k in 'AB':
                self.assertEqual(r[k],c[k])
                if r.get('play'):
                    with wave.open('demo/audio/'+r['id']+k+'.wav') as w:
                        self.assertEqual(round(1000*w.getnframes()/w.getframerate()),r['j'+k]['duration'])
    def test_controls(self):
        trials=[json.loads(x) for x in Path('ground_truth/trials.jsonl').read_text().splitlines()]
        self.assertEqual(len(trials),800)
        for a,b in zip(trials[::2],trials[1::2]):
            self.assertEqual((a['id'],a['at'],a['ms']),(b['id'],b['at'],0))

