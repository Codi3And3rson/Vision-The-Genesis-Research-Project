import unittest
from g174_demo import *

class G174(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.summary=demo()
    def test_core_minimality(self):
        s=self.summary['cores'];self.assertEqual(s['cores'],73);self.assertGreater(s['minimal'],0);self.assertGreater(s['initial_units'],s['units'])
    def test_independent_native_deficit(self):
        for x in load('g173_audit.json')['examples']:
            R=clone(x['root']);P=clone(x['target']);C=Constraints(R,P,x['K']);h=C.h;d=demands(x);seen={0};todo=[0];native=[]
            while todo:
                m=todo.pop();native.append(signatures(h.replay(R,m)[0]));counts=h.counts(m)
                for i,e in enumerate(h.events):
                    if m>>i&1 or counts[e['rule']]>=C.q[e['rule']] or e['closure']&~m!=1<<i:continue
                    n=m|1<<i
                    if n not in seen:seen.add(n);todo.append(n)
            c=minimal(Compatibility(C),d);self.assertTrue(c['minimal']);core=demands(c['core']);self.assertFalse(any(all(s[k]>=v for k,v in core.items()) for s in native))
            for k,v in core.items():
                t=dict(core);t[k]-=1;self.assertTrue(any(all(s[j]>=n for j,n in t.items()) for s in native))
            z=deficit(Compatibility(C),d);self.assertEqual(z['status'],'exact');self.assertEqual(z['deficit'],min(sum(max(0,v-s[k]) for k,v in d.items()) for s in native))
    def test_deficit_cap(self):
        x=load('g173_audit.json')['examples'][0];C=Constraints(clone(x['root']),clone(x['target']),x['K']);z=deficit(Compatibility(C),demands(x),0);self.assertEqual(z['status'],'capped');self.assertEqual(z['lower'],0)
    def test_daughters(self):self.assertEqual(self.summary['daughters']['daughters'],6)
    def test_guided_parents(self):self.assertGreater(self.summary['design']['candidates'],0)
    def test_relief(self):self.assertEqual(self.summary['relief']['cores'],12)
