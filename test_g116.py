import unittest
from g116_policy import *
import g116_policy as pol
import g116_envelope as env
import g116_mutation as mut
import g116_priority as pri
from g064_recurrence import verify_mapping

class G116(unittest.TestCase):
    def test_policy(self):
        self.assertEqual(json_plain(pol.experiment()),read('g116_policy.json'))
    def test_radius(self):
        a=read('g116_policy.json');self.assertEqual(a['radius'],4)
        for r in range(4):
            g=fit(a['rows'],r);self.assertEqual(len({(x['family'],x['phase']) for x in a['rows'] if g[view(clone(x['initial']),tuple(x['pair']),r)]=={True}}),6)
    def test_renaming(self):
        for x in dataset():
            u=clone(x['initial']);ids={a:1000+2*i for i,a in enumerate(reversed(sorted(u.agents)))};v=Universe(capacity=8192,fuel=1000000)
            v.agents={ids[a]:k for a,k in u.agents.items()};v.next_id=max(v.agents)+1
            for p,q in u.wires.items():
                if p<q:v.connect((ids[p[0]],p[1]),(ids[q[0]],q[1]))
            v.validate();self.assertTrue(verify_mapping(u,v,ids))
            for r in range(5):self.assertEqual(view(u,tuple(x['pair']),r),view(v,tuple(ids[a] for a in x['pair']),r))
    def test_envelope(self):
        self.assertEqual(json_plain(env.experiment()),read('g116_envelope.json'))
    def test_envelope_arcs(self):
        for row in read('g116_envelope.json')['rows']:
            a=row['result'];nodes=[clone(s) for s in a['states']];core=set(a['core']);seen=defaultdict(set)
            for i,j,p in a['arcs']:
                w=clone(nodes[i]);w.rewrite(*p);self.assertIsNotNone(correspondence(w,nodes[j]));seen[i].add(tuple(p))
            for i,p,reason in a['exits']:
                w=clone(nodes[i]);w.rewrite(*p);self.assertEqual(reason,'population');self.assertGreater(len(w.agents),16);seen[i].add(tuple(p))
            for i,v in enumerate(nodes):self.assertEqual(seen[i],set(v.active_pairs()))
            for i in core:
                if i:self.assertTrue(any(x==i and j in core and a['dist'][str(j)]==a['dist'][str(i)]-1 for x,j,p in a['arcs']))
    def test_mutations(self):
        self.assertEqual(json_plain(mut.experiment()),read('g116_mutation.json'))
    def test_priority(self):
        self.assertEqual(json_plain(pri.experiment()),read('g116_priority.json'))

def json_plain(a):
    import json
    return json.loads(json.dumps(a))
