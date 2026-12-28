import unittest,json
from pathlib import Path
from ground_truth.build import combine
from judge.acoustic import judge
import numpy as np
class Quality(unittest.TestCase):
    def test_no_self_gold(self):
        self.assertEqual(combine({1:['ok']},{},{}),({},[]))
        self.assertEqual(combine({1:['unsure']},{1:['unsure']},{}),({},[1]))
        self.assertEqual(combine({1:['ok']},{1:['long']},{1:['extra']})[0][1][0],'extra')
    def test_missing_alignment(self):
        r=dict(A='Xin chào bạn',target=2,slot='Xin chào')
        self.assertIn('对齐待查',judge(r,'A',np.ones(22050)*100,[])['flags'])
    def test_family_leakage(self):
        seen={}
        for r in json.loads(Path('benchmark/splits.json').read_text()):
            self.assertEqual(seen.setdefault(r['family'],r['split']),r['split'])
    def test_pairs(self):
        events=[json.loads(x) for x in Path('ground_truth/events.jsonl').read_text().splitlines()]
        self.assertEqual(len(events),353*8)
        for a,b in zip(events[::2],events[1::2]):
            self.assertEqual(a,{**b,'inserted':0})
            self.assertGreater(b['inserted'],0)

