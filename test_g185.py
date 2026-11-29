import unittest
from g185_demo import *
class TestG185(unittest.TestCase):
    def test_small(self):
        s=read('g185_small.json')['rows'];self.assertEqual(sum(x['copies'] for x in s),56)
        for x in s[:3]:self.assertEqual(replay_fanout(x),len(x['trace']))
    def test_fresh(self):
        row=fanout(random3(4,random.Random(185999)),2,185998);self.assertEqual(replay_fanout(row),len(row['trace']))
    def test_emit(self):
        z=read('g185_closure.json');self.assertEqual(sum(replay_emit(x) for x in z['emitters']),1024)
    def test_screen(self):
        z=read('g185_screen.json');raw,roots=small_roots();self.assertEqual((raw,len(roots)),(396,198))
        for i in (0,14,193,197,261):self.assertEqual(closure_screen(Universe.from_state(z['rows'][i]['initial'])),z['rows'][i])
    def test_bfs(self):
        z=read('g185_closure.json');s=read('g185_screen.json');D=Universe.from_state(z['target'])
        for i in (0,14,193,197):
            x=exhaustive(Universe.from_state(s['rows'][i]['initial']),D);self.assertEqual(x,z['exhaustive'][i])
    def test_no_persistent_fragments(self):
        z=read('g185_fragments.json');self.assertEqual(len(z),8)
        for r in z:
            for x in r['other']:
                u=Universe.from_state(x['initial'])
                for p in x['trace']:u.rewrite(*p)
                self.assertFalse(u.agents)
if __name__=='__main__':unittest.main()
