import unittest,json
from collections import Counter
from g144_conditional import *
from g144_verify import replay
from g134_demo import mapped,reference,attain
class G144(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=json.load(open('g144_branches.json'));cls.z=json.load(open('g144_conditional.json'));cls.v=json.load(open('g144_verify.json'))
    def test_branch_certificates(self):
        self.assertEqual([x['recurrent_maximum'] for x in self.b['branches']],[128,112,80]);self.assertEqual([x['root_bound'] for x in self.b['branches']],[132,162,170]);self.assertEqual([x['third_status'] for x in self.b['survey']],['growth','bounded','growth','growth'])
    def test_third_certificate(self):
        c=self.b['third']['certificate'];a=self.b['third']['audit'];u=clone(c['initial']);ann=0
        for p in c['prefix']:ann+=u.agents[p[0]]==u.agents[p[1]];u.rewrite(*p)
        self.assertTrue(same(u,clone(c['entry'])));self.assertEqual(ann,a['annihilations']);self.assertEqual(c['maximum']+2*ann,a['root_upper_bound']);self.assertEqual(c['passive'],28)
        w=dict(initial=c['entry'],trace=c['trace'],mapping=c['mapping']);s=dict(witness=w,initial_population=len(u.agents),maximum_population=c['maximum'],attainment_sequence=a['maximum_attainment']);e,_=reference(s,max(k for k,j in s['attainment_sequence'])+1);self.assertEqual(attain(s,e),80)
    def test_local_geometry(self):
        self.assertEqual(local(self.b),self.z['local']);self.assertEqual(len(self.z['local']),45)
    def test_balanced_trial_catalogue(self):
        self.assertEqual(len(self.z['rows']),90);self.assertEqual(self.z['branches'],{'0':30,'1':30,'2':30});self.assertEqual(sum(r['initial_enabled_taps']==0 for r in self.z['rows']),72);self.assertTrue(all(r['initial_components']==1 for r in self.z['rows']))
    def test_bounds(self):
        cs={r['id']:r['maximum'] for r in json.load(open('g136_cores.json'))['rows']}
        for r in self.z['rows']+self.v['holdout']['rows']:
            extra=0 if r['kind'] is None else 6 if r['kind'].startswith('latent') else 2
            self.assertEqual(r['bound'],cs[r['parent']]+self.b['branches'][r['branch']]['root_bound']+12+extra);self.assertLessEqual(r['peak'],r['bound'])
    def test_native_replays(self):
        for r in self.z['rows'][::15]:self.assertEqual(replay(r)['native_replay_checks'],len(r['trace']))
    def test_independent_checks(self):
        self.assertEqual(self.v['independent']['native_replay_checks'],self.z['stats']['strand_checks']);self.assertEqual(self.z['stats']['strand_checks'],90*192)
        for rule in ('gamma-delta','gamma-gamma','delta-delta'):self.assertGreater(self.z['stats']['boundary_touch_'+rule],0)
    def test_holdout(self):
        h=self.v['holdout'];self.assertEqual(sum(r['frontiers'] for r in h['survey']),120);self.assertEqual(len(h['rows']),sum(sum(n for k,n in r['counts'].items() if k!='abstain') for r in h['survey']));self.assertEqual(h['negative_rejections'],sum(r['rejections'] for r in h['survey']));self.assertGreater(h['negative_rejections'],0)
    def test_nonclosed_rejected(self):
        p=Universe();a=[p.new_agent('delta') for _ in range(4)];p.connect((a[0],0),(a[1],0));old=p.state()
        with self.assertRaises(AssertionError):install(p,a,self.b,None)
        self.assertEqual(p.state(),old)
