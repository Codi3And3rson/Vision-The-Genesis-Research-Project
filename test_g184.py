import unittest
from g184_audit import *
class TestG184(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z=read('g184_results.json')
    def test_codec_replays(self):
        self.assertEqual(len(self.z['rows']),15)
        self.assertEqual(sum(replay(r) for r in self.z['rows']),4168)
    def test_species_coverage(self):
        self.assertEqual(set(s for r in self.z['rows'] for _,s in r['original']['agents']),set(ARITY))
        self.assertEqual(sum(r['epsilon'] for r in self.z['rows']),30)
    def test_exact_counts(self):
        for r in self.z['rows']:
            n,e=r['n'],r['epsilon'];self.assertEqual(r['construct_steps'],32*n+e-1+(39*n//2-1 if r['copy'] else 0));self.assertEqual(len(r['initial']['agents']),49*n-2+2*r['copy'])
            self.assertEqual(collections.Counter(r['rules']),exact_codec_ledger(n,species(r['original']),r['copy']))
    def test_uniform_context(self):
        # Same deterministic context graph for a fixed record count.
        for n in (2,4,6):
            a,b=Universe(100000,100000),Universe(100000,100000);self.assertEqual(context3(a,n),context3(b,n));self.assertEqual(a.state(),b.state());self.assertEqual(len(a.agents),36*n-1)
    def test_fair(self):self.assertEqual(norm(fair_audit()),read('g184_fair.json'))
    def test_finite_machine_evidence(self):
        for x in self.z['nested']:
            r=x['outer'];self.assertEqual(len(r['stage']['outputs']),len(x['reference']['outputs']));self.assertTrue(r['stage']['all_output_agents_newborn']);check_ledger(r['initial'],r['final'],collections.Counter(r['rules']))
    def test_renewing_evidence(self):
        r=read('g184_renew.json');self.assertEqual(r['bounds'],[4,8]);self.assertEqual(r['cycles'],32);self.assertEqual(len(r['continuation']),128)
if __name__=='__main__':unittest.main()
