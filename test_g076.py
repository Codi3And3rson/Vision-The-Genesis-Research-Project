import unittest,json
from pathlib import Path
from collections import Counter
from genesis_kernel import Universe,digest
from g076_boundary import audit,world,patches,expanded_patches,experiment
from g074_gated import audit as parent_audit
from g064_recurrence import native_step
D=json.loads((Path(__file__).parent/'g076_results.json').read_text())
class TestG076(unittest.TestCase):
    def test_baseline(self):
        for row in D['baseline']:
            n=row['n'];a=audit(n);self.assertEqual(a['counts'],{'strict':400**n});self.assertEqual(a['counts'],row['counts']);self.assertEqual(a['states'],33*n+1);self.assertEqual(a['steps'],[23*n]);self.assertEqual(a['peak'],7+16*n)
    def test_literal_and_parent(self):
        self.assertEqual(audit(1,literal=True)['counts'],{'strict':400});self.assertEqual(audit(2)['counts'],parent_audit(2,True)['counts'])
    def test_controls_and_cuts(self):
        for row in D['controls']:
            a=audit(row['n'],control=row['control']);self.assertEqual(a['counts'],row['counts']);self.assertNotIn('strict',a['counts']);self.assertTrue(a['counts'].get('unsafe_prefix'))
        for row in D['cuts']:
            self.assertEqual(audit(1,cut=row['cut'])['counts'],row['counts'])
        self.assertEqual(sum('strict' in row['counts'] for row in D['cuts']),1)
    def test_screen_exact(self):
        for label,generator in [('screen',patches),('expanded',expanded_patches)]:
            rows=D[label];total=Counter();count=0
            for p,row in zip(generator(),rows,strict=True):
                self.assertEqual(json.loads(json.dumps(p)),row['patch']);a=audit(patch=p);self.assertEqual(a['counts'],row['counts']);self.assertEqual(a['states'],row['states']);self.assertEqual(len(a['initial']['agents']),19);self.assertNotIn('strict',a['counts']);self.assertFalse(any('bound' in k for k in a['counts']));total.update(a['counts']);count+=1
            self.assertEqual(count,890 if label=='screen' else 7290)
            self.assertEqual(total,{'unsafe_prefix':4332,'terminal_reject':6975} if label=='screen' else {'unsafe_prefix':39842,'terminal_reject':31682})
    def test_native_replay(self):
        for row in D['baseline']:
            u=Universe.from_state(row['initial']);e=row['examples']['strict'];n=row['n'];births=deaths=0
            for p in e['pairs']:
                self.assertIn(tuple(p),u.active_pairs());t=native_step(u,tuple(p));births+=len(t['born']);deaths+=len(t['consumed'])
            self.assertEqual(u.state(),e['state']);self.assertEqual((births,deaths,len(u.agents)),(32*n,46*n,5+2*n));self.assertEqual(len(e['receipts']),n);self.assertEqual(len(e['bounds']),n)
    def test_no_duplicate_graphs(self):
        keys=set()
        for p in list(patches())+list(expanded_patches()):
            u,_=world(patch=p);k=(tuple(sorted(u.agents.items())),tuple(sorted(u.wires.items())));self.assertNotIn(k,keys);keys.add(k)
        self.assertEqual(len(keys),8180)
if __name__=='__main__':unittest.main()
