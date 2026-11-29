import json,unittest
from pathlib import Path
from g135_identity import clone
from g136_cores import components
from g140_integrate import local
from g140_demo import check_support,run
from g140_hull import cross,dot,normal
from g140_fingerprint import template,weights
from g123_routing import fixed_transducer
from g119_period import phase_graph


def load(n):return json.loads(Path(n).read_text())
class G140(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fp=load('g140_fingerprint.json');cls.h=load('g140_hull.json');cls.re=load('g140_reorder.json');cls.tw=load('g140_integrate.json');cls.ch=load('g140_chain.json');cls.cores={r['id']:r for r in load('g136_cores.json')['rows']}
    def test_fingerprints(self):
        self.assertEqual(self.fp['distinct_fingerprints'],5);self.assertEqual(sum(len(r['rotations']) for r in self.fp['rows']),144)
        for r in self.fp['rows']:
            self.assertEqual(len(r['directions']),32);self.assertTrue(all(s['support']==r['support'] for s in r['rotations']))
        v={r['parent']:r['support'][r['directions'].index([-1,-2])] for r in self.fp['rows']};self.assertEqual((v['72'],v['371']),(-19,-20))
    def test_hull_proof(self):
        for r in self.h['rows']:
            c=self.cores[r['parent']]['core'];s,tr,k,*_=template(c);g=phase_graph(fixed_transducer(s[0],tr,{int(a):b for a,b in c['mapping'].items()}));E=list(g.edges(data='lag'));Q={tuple(q['direction']):q for q in r['queries']};H=r['vertices'];F=r['facets'];self.assertEqual(len(F),len(H))
            for i,p in enumerate(H):
                self.assertGreater(cross(H[i-1],p,H[(i+1)%len(H)]),0);self.assertIn(p,[q['point'] for q in r['queries']]);f=F[i];self.assertEqual(tuple(f['direction']),normal(p,H[(i+1)%len(H)]));self.assertTrue(all(dot(f['direction'],x)<=f['maximum'] for x in H));self.assertEqual(Q[tuple(f['direction'])]['maximum'],f['maximum'])
            for q in r['queries']:
                a=check_support(dict(q,parent=r['parent'],witness=c,weights=weights(k,q['direction']),edges=E));self.assertEqual([a['gamma'],a['delta']],q['point'])
    def test_reordered(self):
        self.assertEqual(len(self.re['rows']),40)
        for r in self.re['rows']:
            f=next(x for x in self.fp['rows'] if x['parent']==r['parent']);self.assertTrue(all(q['maximum']==f['support'][f['directions'].index(q['direction'])] for q in r['attainments']))
    def test_local_pairing(self):self.assertEqual(len(local()),4)
    def test_long_truth_table(self):
        self.assertEqual(len(self.ch['local']),24)
        for r in self.ch['local']:
            self.assertEqual(r['output'],'gamma' if r['symbols'].count('gamma')%2 else 'delta');self.assertEqual(r['ideals'],5**len(r['symbols']))
    def test_native_replays(self):
        rs=self.tw['rows']+self.ch['rows']
        for r in rs:
            u=clone(r['initial']);self.assertEqual(len(components(u)),1)
            for p in r['sequence']:u.rewrite(*p)
            self.assertEqual(u.state(),r['output']);self.assertEqual(len(components(u)),3);self.assertEqual(len(r['daughter_newborns']),2);self.assertTrue(r['parent_boundary_verified']);self.assertEqual(r['output_symbol'],'gamma' if r['symbols'].count('gamma')%2 else 'delta');self.assertEqual(r['resource_signature'],rs[0]['resource_signature'])
    def test_both_outcomes(self):
        for c in self.cores:
            self.assertEqual({r['output_symbol'] for r in self.tw['rows'] if r['parent']==c},{'gamma','delta'})
    def test_bounds_and_block(self):
        rs=self.tw['rows']+self.ch['rows'];self.assertEqual(len(self.ch['blocks']),len(rs))
        for r,b in zip(rs,self.ch['blocks']):
            self.assertEqual(r['root_upper_bound'],r['output_bound']+2*sum(x!='gamma-delta' for x in r['rules']));self.assertTrue(all(t['peak']<=r['root_upper_bound'] for t in r['trials']));self.assertEqual(len(b['tests']),len(r['relays']));self.assertTrue(all(t['blocked'] and t['peak']<=r['root_upper_bound'] for t in b['tests']))
    def test_demo(self):self.assertEqual(len(run()['fingerprints']),2)
if __name__=='__main__':unittest.main()
