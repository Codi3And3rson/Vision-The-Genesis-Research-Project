import unittest,hashlib,json
from pathlib import Path
import g118_cycle as cycle
import g118_fair as fair
import g118_macro as macro
from g118_cycle import *

def plain(x):return json.loads(json.dumps(x))
class G118(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_survey(self):self.assertEqual(plain(cycle.survey()),read('g118_survey.json'))
    def test_closures(self):self.assertEqual(plain(cycle.closures()),read('g118_closures.json'))
    def test_fair(self):self.assertEqual(plain(fair.experiment()),read('g118_fair.json'))
    def test_macros(self):self.assertEqual(plain(macro.experiment()),read('g118_experiment.json'))
    def test_replay(self):self.assertEqual(plain(macro.replay()),read('g118_replay.json'))
    def test_splice_examples(self):
        for name,r in read('g118_survey.json')['examples'].items():
            if 'prediction' not in r:continue
            u=clone(r['initial']);self.assertFalse(mixed_cycle(u));pred,v=verify_ann(u,tuple(r['pair']));self.assertEqual(plain(pred),r['prediction']);self.assertTrue(mixed_cycle(v));cycle_check(v,pred['cycle'])
    def test_window_arcs(self):
        for r in read('g118_closures.json')['rows']:
            w=r['window'];nodes=[clone(s) for s in w['nodes']];keys={canon(v):i for i,v in enumerate(nodes)};self.assertEqual(len(keys),len(nodes));seen={};c=Counter()
            for a,b,p,released in w['arcs']:
                v=clone(nodes[a]);old=set(v.active_pairs());rule=v.rewrite(*p);self.assertEqual(canon(v),canon(nodes[b]));self.assertFalse(passive(v)[0]);self.assertFalse(mixed_cycle(v));self.assertEqual(released,rule!='gamma-delta' and bool(set(v.active_pairs())-(old-{tuple(p)})));seen[a,tuple(p)]=b
            for i in range(w['stats']['expanded']):
                for p in nodes[i].active_pairs():
                    v=clone(nodes[i]);v.rewrite(*p);c['options']+=1
                    if mixed_cycle(v):c['growth_exit']+=1
                    elif passive(v)[0]:c['shed_exit']+=1
                    elif len(v.agents)>len(r['initial']['agents'])+6:c['population_exit']+=1
                    else:self.assertEqual(seen[i,p],keys[canon(v)]);c['retained']+=1
            for k,n in c.items():self.assertEqual(n,w['stats'][k])
            for e in w['exits']:
                v=clone(r['initial'])
                for p in e['path']:v.rewrite(*p)
                self.assertTrue(mixed_cycle(v));self.assertEqual(canon(v),canon(clone(e['terminal'])))
    def test_unrestricted_arcs(self):
        for r in read('g118_closures.json')['rows']:
            q=r['quotient']
            if not q or q['status']!='bounded_terminal':continue
            nodes=[clone(s) for s in q['quotient']];seen={i:set() for i in range(len(nodes))}
            for a,b,w,p in q['arcs']:
                v=clone(nodes[a]);v.rewrite(*p);z,f,_=core_forest(v);self.assertEqual(w,len(f));self.assertEqual(canon(z),canon(nodes[b]));seen[a].add(tuple(p))
            for i,v in enumerate(nodes):self.assertEqual(seen[i],set(v.active_pairs()))
            self.assertEqual(q['peak'],r['full']['peak'])
    def test_newborn_gate(self):
        e=read('g118_replay.json')['example'];v=clone(e['initial']);born=set()
        for p in e['trace']:
            old=set(v.agents);pairs=set(v.active_pairs())
            if p==e['gate']:self.assertTrue(set(p)<=born)
            v.rewrite(*p);born.update(set(v.agents)-old);self.assertFalse(passive(v)[0]);self.assertFalse(mixed_cycle(v))
        self.assertEqual(set(map(tuple,e['released'])),set(v.active_pairs())-(pairs-{tuple(e['gate'])}));self.assertEqual(v.state(),e['state'])
