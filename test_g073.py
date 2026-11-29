import unittest,json
from pathlib import Path
from collections import Counter
from genesis_kernel import Universe,digest
from g073_collectors import candidates,walk,ready,finish,active_receiver_probe
from g066_exchange import induced
from g064_recurrence import verify_mapping
from g072_economy import audit
D=json.loads((Path(__file__).parent/'g073_results.json').read_text())
class TestG073(unittest.TestCase):
    def test_small_full_audit(self):
        c=Counter();n=0
        for ks,u,a in candidates(2):
            n+=1;c.update(walk(u.state(),a,2)['counts'])
        self.assertEqual(n,56);self.assertEqual(c,Counter(terminal_reject=sum(x.get('terminal_reject',0) for x in D['summaries'] if x['packet']==2)))
    def test_witnesses(self):
        self.assertEqual(len(D['witnesses']),288);good=0;c=Counter()
        for w in D['witnesses']:
            a=walk(w['initial'],w['anchors'],w['packet']);self.assertEqual(a['counts'],w['counts']);c.update(a['counts'])
            if a['counts'].get('strict_passive',0)==sum(a['counts'].values()):good+=1
        self.assertEqual(good,16);self.assertEqual(c,Counter(strict_passive=448,terminal_only=6464))
    def test_best_and_native_replay(self):
        b=D['best'];self.assertEqual(b['counts'],{'strict_passive':2});u=Universe.from_state(b['initial']);old=induced(u,{1,2});original=set(u.agents)
        for t in b['examples']['strict_passive']['trace']:
            self.assertEqual(digest(u.state()),t['before']);self.assertIn(tuple(t['pair']),u.active_pairs());before=set(u.agents);start=u.next_id;self.assertEqual(u.rewrite(*t['pair']),t['rule']);self.assertEqual(sorted(before-set(u.agents)),t['consumed']);self.assertEqual(list(range(start,u.next_id)),t['born']);self.assertEqual(digest(u.state()),t['after'])
        self.assertEqual(u.tick,5);self.assertTrue(finish(u,original,b['anchors'],3));a,c,r=[ready(u,m) for m in b['anchors']];self.assertTrue(verify_mapping(old,induced(u,{a,c}),{1:a,2:c}));self.assertNotIn(r,original);self.assertEqual(u.state(),b['examples']['strict_passive']['terminal'])
    def test_controls(self):
        b=D['best'];c=Counter()
        for x in D['cuts']:
            a=walk(b['initial'],b['anchors'],3,cut=x['cut']);self.assertEqual(a['counts'],x['counts']);c.update(a['counts'])
        self.assertEqual(c,Counter(terminal_reject=15));a=active_receiver_probe(b);self.assertEqual(a,D['active_receiver']);self.assertEqual(a['counts'],{'premature':2});self.assertFalse(a['examples']['premature']['carrier_loop'])
    def test_inherited_full_service(self):
        for x in D['inherited_baseline']:
            a=audit(x['n']);self.assertEqual(a['counts'],{'strict':160**x['n']});self.assertEqual(a['states'],x['states'])
if __name__=='__main__':unittest.main()
