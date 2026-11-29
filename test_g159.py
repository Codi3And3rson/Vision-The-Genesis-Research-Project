import unittest
from g159_controls import inherited,fixtures
from g159_demo import demo
from g159_search import load,clone,mapping,components,sub,wires
from g159_ledger_controls import embed
from collections import Counter
class G159(unittest.TestCase):
    def test_inherited(self):
        z=inherited();self.assertEqual(len(z),20);self.assertEqual(sum(r['steps'] for r in z),458)
    def test_local(self):self.assertEqual(fixtures(),load('g159_controls.json')['fixtures'])
    def test_growth(self):
        for f,expected in [('g159_controls.json',8),('g159_ledger_controls.json',10)]:
            rows=load(f)['growth' if expected==8 else 'rows'];self.assertEqual(len(rows),86)
            for r in rows:
                u=clone(r['root']);O=set(r['donor_ids']);counts=Counter(u.rewrite(*p) for p in r['trace']);self.assertEqual(u.state(),r['final']);self.assertEqual(len(components(u)),2);self.assertEqual(len(r['trace']),expected);self.assertIsNone(r['return_mapping']);self.assertEqual(len(sub(u,set(u.agents)-O).agents),r['grown'])
                if expected==10:self.assertEqual(counts,{'gamma-delta':8,'delta-delta':2});self.assertEqual(r['embedding_count'],0)
    def test_search(self):
        z=load('g159_search.json');self.assertEqual(len(z['cases']),2742);self.assertFalse(z['hits']);self.assertEqual(sum(s.get('ledger_endpoints',0) for s in z['stats'].values()),0)
    def test_independent(self):
        z=load('g159_verify.json');self.assertEqual(z['physical']['cases'],2742);self.assertEqual(z['disconnected']['cases'],260);self.assertEqual(z['disconnected']['roots'],237);self.assertEqual(z['physical'].get('endpoints',0)+z['disconnected'].get('endpoints',0),0)
    def test_demo(self):
        z=demo();self.assertEqual(z['remaining_final'],z['donor_bearing_initial']);self.assertFalse(z['returning_parent']);self.assertEqual(z['daughter_recurrent_ceiling'],52)
    def test_exact_ledger(self):
        z=load('g159_ledger_controls.json');self.assertEqual(z['stats']['target_comparisons'],3096);self.assertEqual(z['stats']['one_cut_embeddings'],0);self.assertEqual(z['stats']['closed_roots'],74)
if __name__=='__main__':unittest.main()
