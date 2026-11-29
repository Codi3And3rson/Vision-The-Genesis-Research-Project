import unittest,itertools,collections
from g154_demo import load,replay,cascade_replay
from g154_fold import lift
from g143_guard import clone,components
from g064_recurrence import canon

class G154(unittest.TestCase):
    def test_reflection_traces(self):
        d=load('g154_fold.json');rows=d['erasure']+d['stages'];self.assertEqual(len(rows),579)
        for r in rows:
            u,peak,h=replay(r['root'],r['trace'],r['final']);self.assertFalse(u.agents);self.assertEqual(peak,r['peak']);self.assertEqual(h,r['hist']);self.assertEqual(len(r['trace']),2*r['counts'].get('binary',0)+r['counts'].get('cap_erasure',0))
    def test_fresh_arbitrary_reflections(self):
        rows=load('g154_fixtures.json')['rows'];self.assertEqual(len(rows),1024)
        for r in rows:
            a=lift(r['quotient_root'],r['quotient_trace']);self.assertEqual(a['final'],r['final']);self.assertEqual([list(q) for q in a['trace']],r['trace']);self.assertEqual(a['counts'],r['counts'])
    def test_mirror_controls(self):
        rows=load('g154_mirror.json')['rows'];self.assertEqual(len(rows),324);self.assertEqual(sum(r['flip'] and r['reference']['status']=='empty' for r in rows),162)
        for r in rows:
            for s in (r['reference'],r['alternate']):
                if s is None:continue
                u,p,h=replay(r['root'],s['trace'],s['final']);self.assertEqual(p,s['peak']);self.assertEqual(h,s['hist']);self.assertEqual(not u.agents,s['status']=='empty')
    def test_cascades(self):
        rows=load('g154_cascade.json')['rows'];self.assertEqual(len(rows),26)
        for r in rows:
            for t in r['trials']:cascade_replay(r,t)
    def test_matched_roots(self):
        z=load('g154_cascade.json');groups=collections.defaultdict(list)
        for r in z['rows']:
            if r['kind']!='recurrent_parent':groups[r['kind'],len(r['stages'])].append(r)
        checks=0
        for rs in groups.values():
            self.assertEqual(len(rs),3)
            for a,b in itertools.combinations(rs,2):
                x,y=clone(a['root']),clone(b['root']);ports={(v,0) for q in a['stages'][0]['taps'] for v in q};self.assertEqual(x.agents,y.agents);self.assertEqual({p:q for p,q in x.wires.items() if p not in ports},{p:q for p,q in y.wires.items() if p not in ports});checks+=1
        self.assertEqual(checks,z['matched_checks'])
    def test_binary_renewal(self):
        for r in load('g154_renewal.json')['renewal']:
            u,p,_=replay(r['root'],r['trace'],r['final']);self.assertEqual(canon(u),canon(clone(r['root'])));self.assertEqual(p,516);self.assertEqual(len(u.agents),4)
    def test_pump_no_fission(self):
        for r in load('g154_renewal.json')['pumps']:
            u=clone(r['root']);self.assertEqual(len(components(u)),1)
            for q in r['trace']:u.rewrite(*q);self.assertEqual(len(components(u)),1)
            self.assertEqual(u.state(),r['final']);self.assertEqual(len(u.agents),len(r['root']['agents'])+12*r['gain'])
if __name__=='__main__':unittest.main()
