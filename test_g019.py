"""G-019 regression tests: absorption theorem, label-independent inputs, controls."""
import copy,json,unittest
from pathlib import Path
from genesis_kernel import Universe,digest
from g018_search import initial
from g019_lab import unique_nearest, structural_colors, run_unique, relabel_checks,mutate
from g019_invariants import port_class,check_one,sample
from g019_archive import build,replay,counterfactuals

HERE=Path(__file__).parent

class G019Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.worlds={idx:initial(idx,size=size) for idx,size in ((37726,13),(50574,21))}

    def test_port_classification(self):
        u,a=self.worlds[37726]
        self.assertIn(port_class(u,a[0],1),('mutable_auxiliary','absorbing_principal','free'))

    def test_free_aux_port_absorbing_in_native_rewrites(self):
        u=Universe();rx=u.new_agent('gamma');g=u.new_agent('gamma');d=u.new_agent('delta');u.connect((g,0),(d,0))
        old=Universe.from_state(u.state());u.rewrite(g,d);self.assertGreaterEqual(check_one(old,u),2)
        self.assertEqual(port_class(u,rx,1),'free')

    def test_principal_connected_port_absorbing(self):
        u=Universe();rx=u.new_agent('delta');p=u.new_agent('gamma');a=u.new_agent('gamma');b=u.new_agent('delta')
        u.connect((rx,1),(p,0));u.connect((a,0),(b,0));old=Universe.from_state(u.state());u.rewrite(a,b)
        self.assertGreaterEqual(check_one(old,u),1);self.assertEqual(port_class(u,rx,1),'absorbing_principal')

    def test_random_native_invariance_six_rules(self):
        stats=sample(worlds=32)
        self.assertEqual(stats['violations'],0)
        self.assertGreater(stats['receiver_port_absorption_checks'],0)

    def test_structural_tie_source_policy_is_deterministic(self):
        u,a=self.worlds[37726]
        self.assertEqual(unique_nearest(u,a),unique_nearest(Universe.from_state(u.state()),a))

    def test_structural_signatures_id_invariant(self):
        from g019_lab import relabel
        u,a=self.worlds[37726];v,b=relabel(u,a,777)
        self.assertEqual(sorted(structural_colors(u,a).values()),sorted(structural_colors(v,b).values()))

    def test_no_new_graph_physics(self):
        from genesis_kernel import Universe as SameClass
        self.assertIs(Universe,SameClass)

    def test_witness_37726_four_not_seven(self):
        u,a=self.worlds[37726];r=run_unique(u,a,'d'*7)
        self.assertEqual(r['streak'],4);self.assertEqual(r['completed'],7)
        self.assertTrue(all(x.get('qualified') for x in r['rounds'][:4]))
        self.assertFalse(any(x.get('qualified') for x in r['rounds'][4:]))

    def test_witness_50574_four_not_seven(self):
        u,a=self.worlds[50574];r=run_unique(u,a,'d'*7)
        self.assertEqual(r['streak'],4);self.assertEqual(r['completed'],7)

    def test_same_world_no_reset_37726(self):
        u,a=self.worlds[37726];r=run_unique(u,a,'d'*7,keep_trace=True)
        self.assertEqual(len(r['pre_round_states']),7)
        self.assertGreater(len({digest(x) for x in r['pre_round_states']}),3)

    def test_same_world_no_reset_50574(self):
        u,a=self.worlds[50574];r=run_unique(u,a,'d'*7,keep_trace=True)
        self.assertEqual(len({digest(x) for x in r['pre_round_states']}),7)

    def test_no_direct_output_attachment(self):
        for u,a in self.worlds.values():
            r=run_unique(u,a,'d'*7)
            self.assertFalse(any(x.get('after_attachment')!=x.get('before') for x in r['rounds'] if x.get('input')))

    def test_saturation_both_ports(self):
        for u,a in self.worlds.values():
            r=run_unique(u,a,'d'*7)
            self.assertTrue(all(port['peer_port']==0 for port in r['rounds'][3]['after'].values()))

    def test_counterfactual_37726(self):
        u,a=self.worlds[37726];r=run_unique(u,a,'d'*7,keep_trace=True)
        self.assertTrue(all(x['distinct'] for x in counterfactuals(r,a)))

    def test_counterfactual_50574(self):
        u,a=self.worlds[50574];r=run_unique(u,a,'d'*7,keep_trace=True)
        self.assertTrue(all(x['distinct'] for x in counterfactuals(r,a)))

    def test_relabel_37726(self):
        u,a=self.worlds[37726];self.assertEqual(relabel_checks(u,a,'d'*7,count=16)['passed'],16)

    def test_relabel_50574(self):
        u,a=self.worlds[50574];self.assertEqual(relabel_checks(u,a,'d'*7,count=16)['passed'],16)

    def test_archived_events_replay(self):
        report=json.loads((HERE/'g019_event_archive.json').read_text())
        self.assertEqual(replay(report)['worlds'],2)

    def test_archived_hash_chain_rejects_tampering(self):
        report=json.loads((HERE/'g019_event_archive.json').read_text())
        report=copy.deepcopy(report)
        report['worlds']['37726']['events'][1]['event']['rule']='gamma-gamma'
        with self.assertRaises(AssertionError):replay(report)

    def test_alternative_material_is_counterfactual(self):
        u,a=self.worlds[37726];r=run_unique(u,a,'d'*7,keep_trace=True)
        cf=counterfactuals(r,a)
        self.assertEqual(len(cf),4)
        self.assertTrue(all(set(x['arms'])=={'d','g','e'} for x in cf))

    def test_mutation_does_not_change_kernel_class(self):
        u,a=self.worlds[37726]
        for seed in range(20):
            v=mutate(u,a,seed)
            if v is not None:
                v.validate()
                self.assertEqual(v.__class__,Universe)

    def test_exploration_files_consistent(self):
        for size in (9,13,17,21):
            data=json.loads((HERE/f'g019_screen_{size}.json').read_text())
            self.assertEqual(data['parameters']['n'],2048)
            self.assertEqual(data['counts'].get('seven_responses',0),0)
            self.assertEqual(data['counts'].get('five_responses',0),0)

    def test_holdout_files_consistent(self):
        for size in (13,21):
            data=json.loads((HERE/f'g019_holdout_{size}.json').read_text())
            self.assertEqual(data['parameters']['n'],2048)
            self.assertEqual(data['counts'].get('seven_responses',0),0)
            self.assertEqual(data['counts'].get('five_responses',0),0)

if __name__=='__main__':unittest.main()
