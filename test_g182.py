import unittest
from g182_research import *
from g182_demo import demo
class TestG182(unittest.TestCase):
    def test_newborn(self):
        for n in (2,4,6):
            a=random_graph(n,random.Random(n));r=run_trial(a,1,'min',123,True)
            self.assertEqual(r['steps'],24*n-1);self.assertEqual(r['newborn_outputs'],n);self.assertFalse({a for a,_ in r['initial']['agents']}&{a for a,_ in r['final']['agents']})
    def test_uniform_counterfactual(self):
        u=random_graph(6,random.Random(52));st=u.state()
        for typ in ('gamma','delta'):
            v=Universe.from_state(dict(st,agents=[[a,typ] for a,_ in st['agents']]))
            r=run_trial(v,1,'random',8,True);self.assertEqual(set(s for _,s in r['final']['agents']),{typ})
            # After removing the quote, the context is identical, with no species-specific host inputs.
            q,_=quote(v);ctx={a for a,_ in r['initial']['agents'] if a>len(q.agents)};w=component(Universe.from_state(r['initial']),ctx)
            sig=w.state()['agents'],w.state()['wires']
            if typ=='gamma':ref=sig
            else:self.assertEqual(sig,ref)
    def test_double(self):
        a=random_graph(4,random.Random(55))
        for policy in ('min','max','random'):
            r=run_trial(a,2,policy,9);self.assertEqual(r['steps'],123*4//2-3);self.assertEqual(r['newborn_outputs'],8)
    def test_hereditary_relabeling(self):
        u=random_graph(8,random.Random(57));st=u.state();ids={a:100+7*i for i,a in enumerate(reversed(sorted(u.agents)))}
        v=Universe.from_state(dict(st,agents=[[ids[a],s] for a,s in st['agents']],wires=[[[ids[a],p],[ids[b],q]] for (a,p),(b,q) in st['wires']],next_id=max(ids.values())+1))
        a,x=quote(u);b,y=quote(v);self.assertEqual(rooted(a,x)[0],rooted(b,y)[0])
    def test_results(self):
        d=read('g182_results.json');s=d['stats'];self.assertEqual(s['trials'],168);self.assertEqual(s['outputs'],252);self.assertEqual(s['continuation_steps'],6912);self.assertEqual(s['steps'],sum(s[k] for k in ('birth_steps','copy_steps','route_steps','erase_steps')))
    def test_replay(self):
        d=demo()['replay'];self.assertEqual(d['certificates'],16);self.assertEqual(d['outputs'],24);self.assertEqual(d['continuation_steps'],2304);self.assertEqual(d['schedule_certificates'],18)
if __name__=='__main__':unittest.main()
