import unittest,json,random
from g138_signals import module,delayed
from g138_stages import replay
from g138_check import ideals,local
from g138_demo import run,load,mapping
from genesis_kernel import Universe
class G138(unittest.TestCase):
    def test_selector_geometry(self):
        for row in load('g137_selector.json')['rows']:
            a,b=[module(x) for x in row['branches']];self.assertEqual(a['initial']['wires'],b['initial']['wires']);self.assertNotEqual(a['recurrent_product_ceiling'],b['recurrent_product_ceiling']);self.assertEqual(a['populations'],[32,34,32,30,32,30,28,26]);self.assertEqual(a['components'][-1],2)
    def test_native_born_bit(self):
        for row in load('g138_signals.json')['rows']:
            for r in row['branches']:
                u=Universe.from_state(r['initial']);self.assertFalse(set(r['signal'])&set(u.agents))
                for k,p in enumerate(r['sequence']):
                    n=u.next_id;u.rewrite(*p)
                    if k==3:self.assertTrue(set(r['signal'])<=set(range(n,u.next_id)));self.assertEqual([u.agents[i] for i in r['signal']],[r['symbol']]*2)
                self.assertEqual(u.state(),r['output'])
    def test_selector_ideals(self):
        for row in load('g138_signals.json')['rows']:
            for r in row['branches']:
                z=ideals(r);self.assertEqual(z['linear_extensions'],420);self.assertEqual(z['ideals'],45);self.assertEqual(z['constructor_only_peak'],36)
    def test_local_truth_table(self):
        z=local();self.assertEqual(len(z),16);self.assertEqual(sum(x['valid_selector'] for x in z),2)
    def test_deep_assembly(self):
        rows=load('g138_stages.json')['rows']+load('g138_extend.json')['rows'];self.assertEqual([r['surviving_count'] for r in rows],[2,5,8,10]);self.assertEqual([r['root_upper_bound'] for r in rows],[108,110,112,114]);ref=Universe.from_state(rows[0]['output'])
        for r in rows:
            u,e=replay(r['initial'],r['sequence']);self.assertEqual(e['surviving_count'],r['surviving_count']);self.assertEqual(e['ancestry'],{int(k):v for k,v in r['ancestry'].items()});self.assertEqual(len(mapping(ref,u)),24)
    def test_assembly_ideals(self):
        rows=load('g138_stages.json')['rows']+load('g138_extend.json')['rows'];self.assertEqual([ideals(r)['linear_extensions'] for r in rows],[2,20,420,5040])
    def test_delayed(self):
        r=load('g138_extend.json')['rows'][0];z=delayed(r,random.Random(138005),128,128);self.assertEqual(z['completion'],9);self.assertEqual(z['after'],128)
    def test_stored_counts(self):
        s=load('g138_signals.json');rows=[b for r in s['rows'] for b in r['branches']]+load('g138_stages.json')['rows']+load('g138_extend.json')['rows'];ts=[t for r in rows for t in r['trials']];self.assertEqual(len(ts),87);self.assertEqual(sum(t['after'] for t in ts),22272);self.assertTrue(all(t['peak']<=r['root_upper_bound'] for r in rows for t in r['trials']))
    def test_demo(self):
        r=run();self.assertEqual(r['product_maximum'],104);self.assertEqual(r['surviving_newborns'],[4,6]);self.assertEqual(r['conservative_root_upper_bound'],114)
if __name__=='__main__':unittest.main()
