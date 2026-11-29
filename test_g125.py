import unittest, hashlib,json
from pathlib import Path
from g125_shared import *
from g125_gateway import experiment as gateway_experiment
from g125_models import experiment as models_experiment
from g125_extended import larger

def plain(x):return json.loads(json.dumps(x))
class G125(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_local(self):self.assertEqual(plain(local()),read('g125_local.json'))
    def test_finite(self):self.assertEqual(plain(finite()),read('g125_finite.json'))
    def test_gateway(self):self.assertEqual(plain(gateway_experiment()),read('g125_gateway.json'))
    def test_coverage(self):
        rs=[r for f in ('g125_search.json','g125_remaining.json') for r in read(f)['rows']];self.assertEqual(len(rs),3888);self.assertEqual(len({(r['index'],tuple(map(tuple,r['spec']['delays']))) for r in rs}),3888)
        self.assertEqual(Counter(r['saturated'] for r in rs),{'unsat':3872,'sat':16});self.assertTrue(all(r['shared']=='unsat' for r in rs if r['saturated']=='sat'));self.assertTrue(all(r['saturated']=='unsat' for r in rs if r['group']=='base'))
    def test_independent_query_sample(self):
        rs=[r for f in ('g125_search.json','g125_remaining.json') for r in read(f)['rows']]
        for r in [r for r in rs if r['saturated']=='sat']+rs[::173]:
            q=query_minimal({k:r[k] for k in ('group','index','spec')});self.assertEqual(q['saturated'],r['saturated']);self.assertEqual(q.get('shared'),r.get('shared'))
    def test_larger(self):
        rs=read('g125_larger.json')['rows'];self.assertEqual(len(rs),46)
        for r in rs:self.assertEqual(larger({k:r[k] for k in ('group','index','spec')})['saturated'],'unsat')
    def test_models(self):self.assertEqual(plain(models_experiment()),read('g125_models.json'))
    def test_finite_controls(self):
        ex=read('g125_finite.json')['examples'];self.assertEqual(set(ex),{'shared','coupled','both'})
        for k,r in ex.items():
            u=clone(r['initial']);raw=Raw(u);g=nx.DiGraph();g.add_nodes_from(range(len(r['trace'])))
            for i,p in enumerate(r['trace']):
                raw.step(tuple(p));self.assertFalse(passive(raw.u)[0]);self.assertFalse(mixed_cycle(raw.u));self.assertEqual(sorted(raw.parents[-1]),r['parents'][i]);g.add_edges_from((a,i) for a in raw.parents[-1])
            j=r['target'];self.assertEqual(r['kinds'][j],'M');neg={i for i in g.predecessors(j) if r['kinds'][i]=='A'};self.assertTrue(neg)
            if k in ('shared','both'):self.assertGreaterEqual(len(neg),2)
            if k in ('coupled','both'):self.assertTrue(nx.has_path(g.subgraph([i for i,x in enumerate(r['kinds']) if x=='M']),j,r['end']))
        self.assertEqual(ex['shared']['stats']['directed_ann_outputs'],1);self.assertEqual(ex['shared']['stats']['directed_ann_output_to_mixed'],1)
if __name__=='__main__':unittest.main()
