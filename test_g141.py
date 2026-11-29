import unittest,json,itertools
from g141_demo import replay
from g141_bus import local as buslocal,perm,collapse
from g141_match import local as matchlocal,match_of
from g141_motifs import birthmotifs
from g135_identity import clone
from g140_fingerprint import template
from g136_cores import components
from g134_demo import mapped

class G141(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=json.load(open('g141_bus.json'));cls.m=json.load(open('g141_match.json'));cls.f=json.load(open('g141_motifs.json'));cls.c={r['id']:r for r in json.load(open('g136_cores.json'))['rows']}
    def test_s3(self):
        self.assertEqual(len({tuple(perm(w,((0,1),(1,2),(0,1)))) for w in itertools.product(('delta','gamma'),repeat=3)}),6)
        self.assertNotEqual(perm(('gamma','gamma'),((0,1),(1,2))),perm(('gamma','gamma'),((1,2),(0,1))))
        self.assertEqual(collapse(perm(('delta','gamma'),((0,1),(1,2)))),'delta');self.assertEqual(collapse(perm(('gamma','delta'),((0,1),(1,2)))),'gamma')
    def test_local_bus(self):self.assertEqual(json.loads(json.dumps(buslocal())),self.b['local'])
    def test_local_match(self):self.assertEqual(json.loads(json.dumps(matchlocal())),self.m['local'])
    def test_replay_all(self):
        for r in self.b['rows']+self.m['realized']:
            replay(r,32);self.assertEqual(len(components(clone(r['output']))),3)
    def test_matched_signature_independent(self):
        refs={(r['parent'],r['trial']):r['witness'] for r in json.load(open('g140_reorder.json'))['rows']};stars=[];matchings=[]
        for r in self.m['realized']:
            w=refs[r['parent'],r['source_trial']];states,tr,kinds,*_=template(w);u=states[r['start_phase']];aa=r['tap_order'];self.assertTrue(all(u.agents[a]=='delta' for a in aa));self.assertTrue(all(tr[k] not in u.active_pairs() for k in r['tap_phases']));self.assertEqual([kinds[k] for k in r['tap_phases']],['delta','delta']);flat=[u.wires[a,i] for a in aa for i in range(3)];self.assertTrue(all(x not in aa for x,i in flat));stars.append(([ (u.agents[x],i) for x,i in flat],[[a[0]==b[0] for b in flat] for a in flat]));matchings.append(match_of(tuple(aa),[tr[k] for k in r['tap_phases']]))
        self.assertEqual(stars[0],stars[1]);self.assertNotEqual(matchings[0],matchings[1]);self.assertEqual(self.m['realized'][0]['resource_signature'],self.m['realized'][1]['resource_signature']);self.assertEqual(self.m['realized'][0]['assignment'],self.m['realized'][1]['assignment']);self.assertNotEqual(self.m['realized'][0]['daughter_ceiling'],self.m['realized'][1]['daughter_ceiling'])
    def test_motif_base(self):
        for r in self.f['birth']:self.assertEqual(birthmotifs(self.c[r['parent']]['core']),r['motifs'])
        self.assertEqual(len({json.dumps(r['motifs'],sort_keys=True) for r in self.f['birth']}),4)
    def test_daughter_same_parity(self):
        a,b=json.load(open('g141_seed.json'))['nonparity'];self.assertEqual(a['parent'],b['parent']);self.assertEqual(a['symbols'].count('gamma'),b['symbols'].count('gamma'));self.assertNotEqual(a['daughter_ceiling'],b['daughter_ceiling'])
    def test_blocked(self):
        self.assertEqual(sum(len(r['blocks']) for r in self.m['realized']),16);self.assertTrue(all(x['blocked'] and x['steps']==256 for r in self.m['realized'] for x in r['blocks']))
