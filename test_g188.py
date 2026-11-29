import unittest
from g188_research import *
class G188(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=read('g188_rank.json');cls.s=read('g188_screen.json');cls.b=read('g188_branches.json')
    def test_phase_rotation(self):
        self.assertEqual(period14(),self.r['phase14'])
    def test_capacity_certificates(self):
        for x in self.r['rows']:
            self.assertEqual(x['rank'],x['receivers']+1)
            self.assertEqual(x['superperiod'],x['parent_period']+x['receivers']*x['daughter_period'])
            self.assertTrue(mapping(Universe.from_state(x['initial']),Universe.from_state(x['final'])))
            self.assertFalse(set(dict(x['initial']['agents']))&set(dict(x['final']['agents'])))
    def test_enumeration(self):
        raw,roots=roots6();self.assertEqual((raw,len(roots)),(self.s['raw'],self.s['exhaustive_roots']));self.assertEqual([u.state() for u in roots],[x['initial'] for x in self.s['rows'][:len(roots)]])
    def test_short_search_controls(self):
        D=Universe.from_state(read('g064_results.json')['witnesses'][0]['initial'])
        for x in self.s['selected'][::8]:
            z=exhaustive(Universe.from_state(self.s['rows'][x['index']]['initial']),D,depth=8,cap=1200);self.assertEqual(z,x['result'])
    def test_screen_controls(self):
        for i in [0,60,441,459,3195,len(self.s['rows'])-1]:self.assertEqual(scan(Universe.from_state(self.s['rows'][i]['initial'])),self.s['rows'][i])
    def test_branches(self):
        self.assertEqual(len(self.b['candidates']),36);self.assertFalse(any(x['bounded'] for x in self.b['candidates']));self.assertEqual(len(self.b['branches']),37)
if __name__=='__main__':unittest.main()
