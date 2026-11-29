import unittest,collections
from g155_demo import load,birth,replay,convergence,sub
from g143_guard import clone,components
from g064_recurrence import verify_mapping
from g095_cycle_growth import directed_cycle
from g155_ledger import minimum_events

class G155(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=load('g155_birth.json')['rows'];cls.r=load('g155_reconverge.json')['rows'];cls.s=load('g155_search.json');cls.f=load('g155_follow.json')
    def test_all_born_fission(self):
        self.assertEqual(len(self.b),15);total=0;cross=0
        for r in self.b:
            a=birth(r);total+=a['births'];cross+=a['cross_births'];self.assertEqual(a['remaining_original_agents'],0);self.assertEqual(sum(a['daughter_sizes']),2*a['births'])
        self.assertEqual((total,cross),(204,194))
    def test_interleavings(self):
        for r in self.b:
            for t in r['trials']:
                u,peak,_=replay(r['root'],t['trace'],t['final'],r['bound']);self.assertEqual(peak,t['peak']);self.assertEqual(len(components(u)),2);self.assertFalse(set(u.agents)&set(clone(r['root']).agents))
    def test_exact_reconvergence(self):
        self.assertEqual(len(self.r),142);self.assertEqual(sum(len(r['trials']) for r in self.r),370)
        for r in self.r:
            for t in r['trials']:self.assertTrue(convergence(r,t)['exact_return'])
    def test_reference_turnover(self):
        for r in self.r:
            w=r['witness'];root=clone(w['initial']);v=clone(root);template=clone(root);births=[];maps={a:a for a in root.agents};endmap={int(a):b for a,b in w['mapping'].items()}
            for q in w['trace']:
                n=template.next_id;template.rewrite(*q);births.append(list(range(n,template.next_id)))
            for k in range(r['turnover_periods']):
                for q,new in zip(w['trace'],births):
                    n=v.next_id;v.rewrite(*sorted(maps[a] for a in q));maps.update(zip(new,range(n,v.next_id)))
                maps={a:maps[b] for a,b in endmap.items()};self.assertTrue(verify_mapping(root,v,maps));self.assertEqual(len(components(v)),1)
            self.assertFalse(set(v.agents)&set(root.agents))
    def test_search_accounting(self):
        c=collections.Counter()
        for z in self.s['stats'].values():
            self.assertEqual(z['proposed'],z.get('rejected',0)+z.get('duplicate',0)+z['roots']);self.assertEqual(z['trials'],sum(z.get(k,0) for k in ('split_trials','population_limit','inactive_or_empty','step_limit')));c.update(z)
        self.assertEqual(c['roots'],3458);self.assertEqual(c['trials'],6916);self.assertEqual(c['self_embedding'],0)
        for r in self.s['witnesses']:
            u,_,_=replay(r['root'],r['trace'],r['final']);self.assertEqual(set(map(frozenset,components(u))),set(map(frozenset,r['components'])))
    def test_child_followup(self):
        self.assertEqual(len(self.f['rows']),101);self.assertEqual(self.f['stats']['returns'],0)
        for r in self.f['rows']:
            for c in r['children']:
                a=c['classification'];v,_,_=replay(c['initial'],a['trace'],a['state']);replay(c['initial'],c['continuation'],c['final'])
                if a['kind']=='certified_core':self.assertTrue(verify_mapping(v,clone(a['target']),{int(x):y for x,y in a['mapping'].items()}))
                elif a['kind']=='mixed_cycle':self.assertTrue(directed_cycle(v))
                elif a['kind']=='inactive':self.assertFalse(v.active_pairs())
    def test_necessary_ledger(self):
        expected={'parent':9,'72':9,'264':10,'278':13,'371':9}
        for r in load('g136_cores.json')['rows']:
            c=collections.Counter(s for _,s in r['min_state']['agents']);a=minimum_events(c['gamma'],c['delta']);self.assertEqual(a['events'],expected[r['id']]);self.assertEqual(a['mixed']-2*a['gamma_annihilations'],c['gamma']);self.assertEqual(a['mixed']-2*a['delta_annihilations'],c['delta'])
        self.assertIsNone(minimum_events(1,2));self.assertEqual(minimum_events(2,2)['events'],6)
if __name__=='__main__':unittest.main()
