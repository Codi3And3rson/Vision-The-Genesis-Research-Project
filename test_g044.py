"""G-044 targeted unit regressions; no modified kernel rules."""
from __future__ import annotations
import json
import unittest
from itertools import product
from genesis_kernel import Universe
from g040_cascade import external_packet
from g041_gate_bank import seed,bank,native_drain
from g036_selector import relabel
from g044_lineage import (ROOT,run,rooted_paths,resolve,inlet_candidates,
                          binary_survey,relabel_survey,schedule_survey,
                          independent_activity_controls,study)


class G044Base(unittest.TestCase):
    def test_initial_root_exists(self):
        u,r=seed();self.assertEqual(u.agents[r['root']],'delta')
    def test_initial_dock_not_topological(self):
        u,r=seed();self.assertEqual(inlet_candidates(u,r['root']),[])
    def test_initial_root_path_empty(self):
        u,r=seed();self.assertEqual(rooted_paths(u,r['root'])[r['root']],())
    def test_resolve_empty_root(self):
        u,r=seed();self.assertEqual(resolve(u,r['root'],()),r['root'])
    def test_bad_root(self):
        u,r=seed()
        with self.assertRaises(ValueError):rooted_paths(u,999)
    def test_bad_path(self):
        u,r=seed()
        with self.assertRaises(ValueError):resolve(u,r['root'],((0,0),))
    def test_non_delta_root(self):
        u,r=seed()
        with self.assertRaises(ValueError):inlet_candidates(u,r['initial_gate'])
    def test_relabel_role(self):
        u,r=seed();v,s=relabel(u,r,4)
        self.assertEqual(inlet_candidates(v,s['root']),[])
    def test_gamma_creates_two_native_gates(self):
        u,r=seed();external_packet(u,r['initial_gate'],'gamma');start=u.next_id
        n,_=native_drain(u);cand=inlet_candidates(u,r['root'])
        self.assertEqual(n,4);self.assertEqual(len(cand),2)
        self.assertTrue(all(i>=start for _,i in cand))
    def test_delta_creates_one_native_gate(self):
        u,r=seed();external_packet(u,r['initial_gate'],'delta');start=u.next_id
        n,_=native_drain(u);cand=inlet_candidates(u,r['root'])
        self.assertEqual(n,5);self.assertEqual(len(cand),1)
        self.assertGreaterEqual(cand[0][1],start)
    def test_candidates_are_recoverable_by_port_word(self):
        u,r=seed();external_packet(u,r['initial_gate'],'gamma');native_drain(u)
        for path,n in inlet_candidates(u,r['root']):
            self.assertEqual(resolve(u,r['root'],path),n)
    def test_relabel_paths_after_first_gamma(self):
        u,r=seed();external_packet(u,r['initial_gate'],'gamma');native_drain(u)
        original=[p for p,_ in inlet_candidates(u,r['root'])]
        for x in range(10):
            v,rr=relabel(u,{'root':r['root']},x)
            self.assertEqual([p for p,_ in inlet_candidates(v,rr['root'])],original)
    def test_relabel_paths_after_first_delta(self):
        u,r=seed();external_packet(u,r['initial_gate'],'delta');native_drain(u)
        original=[p for p,_ in inlet_candidates(u,r['root'])]
        for x in range(10):
            v,rr=relabel(u,{'root':r['root']},x)
            self.assertEqual([p for p,_ in inlet_candidates(v,rr['root'])],original)


class G044Runs(unittest.TestCase):
    def test_gamma_single(self):self.assertTrue(run('G')['complete'])
    def test_delta_single(self):self.assertTrue(run('D')['complete'])
    def test_gamma_gamma(self):self.assertTrue(run('GG')['complete'])
    def test_gamma_delta(self):self.assertTrue(run('GD')['complete'])
    def test_delta_gamma(self):self.assertTrue(run('DG')['complete'])
    def test_delta_delta_exhausts(self):self.assertFalse(run('DDD')['complete'])
    def test_extended_sequence(self):self.assertTrue(run('GGDGGDDG')['complete'])
    def test_native_rewrites_on_each_stage(self):
        o=run('GGDGGDDG')
        self.assertTrue(all(s['native_rewrites']>0 for s in o['stages']))
    def test_old_gate_consumed(self):
        o=run('GGDGGDDG',trace=True)
        for s in o['stages']:self.assertNotIn(s['gate_id'],dict(o['final_state']['agents']))
    def test_root_still_exists(self):self.assertTrue(run('GGDGGDDG')['root_observation'])
    def test_only_two_root_readouts(self):
        tokens=set()
        for bits in product('GD',repeat=5):
            o=run(''.join(bits))
            if o['complete']:tokens.add(json.dumps(o['root_observation'],sort_keys=True))
        self.assertEqual(len(tokens),2)
    def test_path_changes_across_stages(self):
        o=run('GGDGGDDG')
        paths=[str(s['port_word']) for s in o['stages'][1:]]
        self.assertEqual(len(paths),len(set(paths)))
    def test_selected_gates_are_native_born(self):
        o=run('GGDGGDDG');born=set()
        for i,stage in enumerate(o['stages']):
            if i:self.assertIn(stage['gate_id'],born)
            born.update(stage['native_births'])
    def test_label_invariance_whole_history(self):
        ref=run('GGDGGDDG');a=[s['port_word'] for s in ref['stages']]
        for k in range(10):
            got=run('GGDGGDDG',relabel_seed=k)
            self.assertEqual([s['port_word'] for s in got['stages']],a)
    def test_schedule_invariance_whole_history(self):
        ref=run('GGDGGDDG');a=[s['port_word'] for s in ref['stages']]
        for sched,k in (('max',0),('random',7),('random',19)):
            got=run('GGDGGDDG',scheduler=sched,scheduler_seed=k)
            self.assertEqual([s['port_word'] for s in got['stages']],a)
    def test_one_hundred_gamma(self):
        o=run('G'*100)
        self.assertEqual((o['accepted'],o['native_rewrites'],o['terminal_agents']), (100,301,499))
    def test_invalid_word(self):
        for bad in ('','GX','D!'):
            with self.subTest(bad=bad),self.assertRaises(ValueError):run(bad)
    def test_not_claimed_native_router(self):
        o=run('GGDGGDDG')
        self.assertTrue(o['host_topological_traversal_and_contact'])
        self.assertFalse(o['autonomous_fixed_dock'])


class G044Controls(unittest.TestCase):
    def test_binary_survey(self):
        v=binary_survey(8)
        self.assertEqual(v['8']['attempted'],256)
        self.assertEqual(v['8']['complete'],110)
    def test_only_two_terminal_readouts(self):
        self.assertEqual(binary_survey(8)['8']['distinct_fixed_root_readouts'],2)
    def test_relabel_survey(self):
        o=relabel_survey(5,8)
        self.assertTrue(o['all_match']);self.assertEqual(o['checks']['matched'],496)
    def test_scheduler_survey(self):
        o=schedule_survey(5)
        self.assertTrue(o['all_match']);self.assertEqual(o['checks']['matched'],186)
    def test_sham_no_native_rewrites(self):
        o=independent_activity_controls()
        self.assertEqual(o['sham']['native_rewrites'],0)
    def test_decoy_rewrites_without_message_delivery(self):
        o=independent_activity_controls()
        self.assertGreater(o['disconnected_decoy']['native_rewrites'],0)
        self.assertTrue(o['disconnected_decoy']['same_logical_inlet'])
    def test_path_before_after_sham_identical(self):
        o=independent_activity_controls()
        self.assertTrue(o['sham']['same_logical_inlet'])
    def test_study_self_consistent(self):
        o=study(full=False)
        self.assertFalse(o['fixed_physical_dock_reused_for_two_messages'])
        self.assertTrue(o['host_graph_traversal_required'])
    def test_witness_has_eight_events(self):
        o=run('GGDGGDDG',trace=True)
        self.assertEqual(len(o['stages']),8)
        self.assertEqual(sum(len(s['native_events']) for s in o['stages']),o['native_rewrites'])
    def test_manifests_inherited(self):
        self.assertTrue((ROOT/'G043_FILE_MANIFEST.json').exists())
    def test_rooted_path_not_numeric_id(self):
        o=run('GGDGGDDG');z=run('GGDGGDDG',relabel_seed=9)
        self.assertEqual([s['port_word'] for s in o['stages']], [s['port_word'] for s in z['stages']])
        self.assertNotEqual(o['roles']['root'],z['roles']['root'])

if __name__=='__main__':unittest.main()
