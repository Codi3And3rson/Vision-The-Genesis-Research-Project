"""G-020 regression tests for causality, port classes, and hash-linked native replay."""
import copy, json, unittest
from pathlib import Path
from genesis_kernel import Universe, ARITY
from g018_search import initial
from g019_lab import run_unique, relabel_checks
from g019_invariants import port_class
from g020_lab import receive, screen, nonabsorbing_step_audit
from g020_sequences import bounded_sequences
from g020_archive import build, replay

HERE=Path(__file__).parent


def two_peer_annihilation(sym='gamma'):
    u=Universe();r=u.new_agent('delta');a=u.new_agent(sym);b=u.new_agent(sym);t=u.new_agent('delta')
    u.connect((a,0),(b,0));u.connect((r,1),(a,1))
    u.connect((b,2 if sym=='gamma' else 1),(t,2))
    return u,r,a,b

class G020Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidates={idx:initial(idx,size=size) for idx,size in [(37726,13),(50574,21),(75574,17)]}

    def test_gamma_annihilation_preserves_mutability(self):
        u,r,a,b=two_peer_annihilation('gamma')
        self.assertEqual(port_class(u,r,1),'mutable_auxiliary')
        before=u.wires[(r,1)];self.assertEqual(u.rewrite(a,b),'gamma-gamma')
        self.assertEqual(port_class(u,r,1),'mutable_auxiliary')
        self.assertNotEqual(before,u.wires[(r,1)])

    def test_delta_annihilation_preserves_mutability(self):
        u,r,a,b=two_peer_annihilation('delta')
        self.assertEqual(u.rewrite(a,b),'delta-delta')
        self.assertEqual(port_class(u,r,1),'mutable_auxiliary')

    def test_commutation_absorbs_receiver_port(self):
        u=Universe();r=u.new_agent('gamma');g=u.new_agent('gamma');d=u.new_agent('delta')
        u.connect((g,0),(d,0));u.connect((r,1),(g,1))
        self.assertEqual(u.rewrite(g,d),'gamma-delta')
        self.assertEqual(port_class(u,r,1),'absorbing_principal')

    def test_free_port_cannot_be_reopened_by_unrelated_rewrites(self):
        u=Universe();r=u.new_agent('gamma');g=u.new_agent('gamma');d=u.new_agent('delta')
        u.connect((g,0),(d,0));u.rewrite(g,d)
        self.assertEqual(port_class(u,r,1),'free')

    def test_receiver_survives_four_messages(self):
        for index in (37726,50574):
            u,a=self.candidates[index];r=receive(u,a[0])
            self.assertEqual(r['streak'],4)
            self.assertEqual(len(r['rounds']),8)
            self.assertEqual(r['rounds'][3]['mutable_ports'],0)
            self.assertTrue(all(x['qualified'] for x in r['rounds'][:4]))

    def test_g020_vs_prior_g019_response(self):
        u,a=self.candidates[37726]
        old=run_unique(u,a,'d'*8);new=receive(u,a[0])
        self.assertEqual(old['streak'],new['streak'])
        self.assertEqual([x.get('after') for x in old['rounds']],[x.get('after') for x in new['rounds']])

    def test_new_witness_three_responses(self):
        u,a=self.candidates[75574];r=receive(u,a[0])
        self.assertEqual(r['streak'],3)
        self.assertGreater(r['total_nonabsorbing_changes'],0)

    def test_no_attachment_changes_receiver(self):
        for u,a in self.candidates.values():
            r=receive(u,a[0]);self.assertTrue(all(x['before']==x['after_attachment'] for x in r['rounds'] if 'before' in x))

    def test_counterfactuals_prove_delta_distinct(self):
        from genesis_kernel import Universe
        u,a=self.candidates[37726];r=receive(u,a[0],keep_trace=True)
        for s in r['pre_round_states'][:4]:
            prev=Universe.from_state(s)
            arms={c:receive(prev,a[0],c)['rounds'][0] for c in 'dge'}
            self.assertNotEqual(arms['d']['after'],arms['g']['after'])
            self.assertNotEqual(arms['d']['after'],arms['e']['after'])
            self.assertFalse(prev.active_pairs())

    def test_relabel_invariance(self):
        u,a=self.candidates[37726]
        self.assertEqual(relabel_checks(u,a,'d'*8,count=8)['passed'],8)

    def test_native_rule_audit(self):
        d=nonabsorbing_step_audit(worlds=20,seed=710020)
        self.assertEqual(d['violations'],[])
        self.assertGreater(d['counts']['nonabsorbing_port_changes'],0)
        for k in d['counts']:
            if k.startswith('nonabsorbing_changes_'):
                self.assertIn(k,('nonabsorbing_changes_gamma-gamma','nonabsorbing_changes_delta-delta'))

    def test_stored_full_audit(self):
        d=json.loads((HERE/'g020_port_audit.json').read_text())
        self.assertEqual(d['violations'],[])
        self.assertEqual(d['counts']['nonabsorbing_port_changes'],4307)

    def test_mixed_sequence_prefix_search(self):
        u,a=self.candidates[37726]
        r=bounded_sequences(u,a[0])
        self.assertEqual(r['max_streak'],4)
        self.assertEqual(r['successes'],[])
        self.assertIn('dddd',r['best_sequences'])

    def test_exploration_files(self):
        for name in ['g020_exploration_17.json','g020_exploration_21.json','g020_exploration_25.json','g020_holdout_13.json','g020_holdout_21.json']:
            d=json.loads((HERE/name).read_text())
            self.assertEqual(d['parameters']['n'],1024)
            self.assertEqual(d['counts'].get('streak_7',0),0)
            self.assertEqual(d['counts'].get('streak_5',0),0)

    def test_mutation_files(self):
        for idx in (37726,50574):
            d=json.loads((HERE/f'g020_mutation_{idx}.json').read_text())
            self.assertEqual(d['parameters']['attempts'],7000)
            self.assertEqual(d['best_streak'],4)
            self.assertGreater(d['evaluated'],6000)

    def test_witness_archive_replay(self):
        d=json.loads((HERE/'g020_archive.json').read_text())
        self.assertEqual(replay(d)['worlds'],3)

    def test_archive_detects_tampering(self):
        d=json.loads((HERE/'g020_archive.json').read_text())
        d=copy.deepcopy(d)
        d['worlds']['37726']['events'][1]['event']['rule']='gamma-gamma'
        with self.assertRaises(AssertionError):replay(d)

    def test_new_harness_not_original_physics(self):
        from genesis_kernel import Universe as Original
        self.assertIs(Original,Universe)

if __name__=='__main__':unittest.main()
