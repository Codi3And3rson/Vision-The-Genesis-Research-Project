import unittest
from g194_audit import *

class G194Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=read('g194_evidence.json');cls.a=read('g194_audit.json')
    def test_graft_enumeration(self):
        r,s=grafts();self.assertEqual(s,self.z['graft_stats']);self.assertEqual(len(r),909)
        self.assertEqual([canon(ready(x['initial'])) for x in r],[canon(ready(x['initial'])) for x in self.z['screen']])
    def test_screen_accounting(self):
        self.assertEqual(Counter(x['status'] for x in self.z['screen']),{'cycle':700,'population_cap':176,'normal':33})
        self.assertEqual(sum(len(x['trace']) for x in self.z['screen']),24428)
        self.assertTrue(all(x['new_vs_screen'] for x in self.z['screen']))
    def test_lineages(self):
        for row in self.a['lineages']:
            u=Universe.from_state(self.z['screen'][row['index']]['final']);old=set(u.agents);k=canon(u)
            for p in row['combined_trace']:u.rewrite(*p)
            self.assertEqual(u.state(),row['combined_final']);self.assertFalse(old&set(u.agents));self.assertEqual(canon(u),k)
        self.assertEqual(len(self.a['lineages']),112)
    def test_inverse_controls(self):
        for z in self.z['controls']:
            self.assertEqual(z['status'],'hit');self.assertTrue(any(x['prefix']==0 and x['suffix']==z['budget'] for x in z['hits']))
            self.assertGreater(independent_suffixes(z)['matching_prefix_suffix_pairs'],0)
    def test_matched_suffixes(self):
        for z,a in zip(self.z['searches'],self.a['suffixes']):
            self.assertEqual(independent_suffixes(z),a);self.assertEqual(z['status'],'capped');self.assertFalse(z['hits'])
    def test_inventory_skips(self):
        for x in self.z['searches']+self.z['controls']:
            s=Counter(x['stats']);self.assertEqual(s['possible_descriptions'],s['verified_split_descriptions']+s['inventory_skipped_descriptions'])
        self.assertEqual(sum(x['stats'].get('inventory_skipped_descriptions',0) for x in self.z['searches']),3312)

if __name__=='__main__':unittest.main()
