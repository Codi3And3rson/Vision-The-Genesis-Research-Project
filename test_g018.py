"""G-018 tests: persistent dual-port receiver, causal controls, replay, tamper checks."""
from __future__ import annotations
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from genesis_kernel import Universe, digest
from g018_search import initial,run,observed,source_port,counterfactual,screen
from g018_replay import WITNESSES,verify as verify_events,build as build_events
from g018_verify import relabel_checks,summary_witnesses


class G018Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.witnesses=json.loads(Path('g018_witnesses.json').read_text())
        cls.archive=json.loads(Path('g018_event_archive.json').read_text())

    def test_source_six_original_laws_unmodified(self):
        m=json.loads(Path('g018_source_manifest.json').read_text())
        self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),m['original_kernel_sha256'])

    def test_all_four_witnesses_process_four_pulses_without_reset(self):
        for size,idx in WITNESSES:
            u,a=initial(idx,size=size)
            res=run(u,a,'dddd',readout='dual',source_policy='nearest')
            self.assertEqual(res['changes'],4)
            self.assertTrue(res['all_rounds_qualified'])
            self.assertTrue(res['receiver_survives'])
            self.assertEqual([x['native_rewrites'] for x in res['rounds']],[2,1,2,1])

    def test_five_and_six_lock_both_ports(self):
        for size,idx in WITNESSES:
            u,a=initial(idx,size=size)
            res=run(u,a,'dddddd',readout='dual',source_policy='nearest')
            self.assertEqual(res['changes'],4)
            self.assertEqual([x['receiver_changed'] for x in res['rounds']],[True]*4+[False]*2)
            self.assertTrue(all(v['peer_port']==0 for v in res['final_token'].values()))

    def test_delta_alternatives_are_distinct_each_round(self):
        for size,idx in WITNESSES:
            u,a=initial(idx,size=size)
            rows=counterfactual(u,a,'dddd',readout='dual',source_policy='nearest')
            self.assertEqual(len(rows),4)
            self.assertTrue(all(x['distinct_from_alternatives'] for x in rows))
            self.assertTrue(all(x['arms']['d']['native_rewrites']>0 for x in rows))

    def test_no_input_control_is_quiescent_and_nonmutating(self):
        for size,idx in WITNESSES:
            u,a=initial(idx,size=size)
            self.assertEqual(u.active_pairs(),[])
            state=digest(u.state());token0=observed(u,a,'dual')
            self.assertEqual(digest(u.state()),state)
            self.assertEqual(observed(u,a,'dual'),token0)

    def test_output_never_modified_by_external_injection(self):
        for size,idx in WITNESSES:
            u,a=initial(idx,size=size)
            rows=run(u,a,'dddddd',readout='dual',source_policy='nearest')['rounds']
            self.assertTrue(all(not x['attachment_changed_output'] for x in rows))
            self.assertTrue(all(x['native_output_changes']>0 for x in rows[:4]))
            self.assertTrue(all(x['native_output_changes']==0 for x in rows[4:]))

    def test_rewrite_event_differentiation(self):
        for size,idx in WITNESSES:
            u,a=initial(idx,size=size)
            r=run(u,a,'dddddd',source_policy='nearest',readout='dual',trace=True)
            self.assertEqual(len([x for x in r['events'] if x['kind']=='external_input']),6)
            self.assertGreater(len([x for x in r['events'] if x['kind']=='native_rewrite']),0)
            self.assertEqual(r['initial_state']['agents'],u.state()['agents'])

    def test_existing_world_not_modified_by_simulation(self):
        u,a=initial(8764,size=13)
        before=u.state()
        run(u,a,'dddddd',source_policy='nearest',readout='dual')
        self.assertEqual(u.state(),before)

    def test_source_selection_connected_gamma_only(self):
        u,a=initial(8764,size=13)
        n,_=source_port(u,a,'nearest')
        self.assertEqual(u.agents[n],'gamma')
        self.assertNotIn((n,0),u.wires)

    def test_relabel_three_robust_witnesses(self):
        for size,idx in ((13,8764),(13,10097),(9,25985)):
            self.assertEqual(relabel_checks(size,idx,64)['passed'],64)

    def test_relabel_fourth_witness_is_fragile(self):
        result=relabel_checks(9,26171,64)
        self.assertEqual(result['passed'],32)
        self.assertEqual(len(result['failures']),32)

    def test_scheduler_comparison(self):
        for size,idx in WITNESSES:
            u,a=initial(idx,size=size)
            for mode in ('min','max','random'):
                r=run(u,a,'dddd',source_policy='nearest',readout='dual',scheduler=mode,rng_seed=2)
                self.assertEqual(r['changes'],4)

    def test_archive_replay(self):
        self.assertEqual(verify_events(self.archive),{'worlds':4,'entries':56,'native_rewrites':32,'external_inputs':24,'rounds':24})

    def test_archive_regeneration_deterministic(self):
        self.assertEqual(build_events(),self.archive)

    def test_archive_tampered_event_hash_detected(self):
        copy_data=copy.deepcopy(self.archive)
        copy_data['worlds']['8764']['entries'][2]['event_hash']='tampered'
        with self.assertRaises(AssertionError):verify_events(copy_data)

    def test_archive_tampered_action_detected(self):
        copy_data=copy.deepcopy(self.archive)
        copy_data['worlds']['8764']['entries'][0]['event']['source']=-1
        with self.assertRaises(AssertionError):verify_events(copy_data)

    def test_archive_tampered_final_state_detected(self):
        copy_data=copy.deepcopy(self.archive)
        copy_data['worlds']['8764']['final_state']['fuel']+=1
        with self.assertRaises(AssertionError):verify_events(copy_data)

    def test_same_receiver_identity_in_all_rounds(self):
        for size,idx in WITNESSES:
            u,a=initial(idx,size=size)
            r=run(u,a,'dddddd',source_policy='nearest',readout='dual',trace=True)
            self.assertIn(a[0],dict(r['final_state']['agents']))

    def test_reports_match_witnesses(self):
        self.assertEqual(summary_witnesses(),self.witnesses)

    def test_holdout_reports_present(self):
        for name in ('primary_9','primary_13','holdout_9','holdout_13'):
            obj=json.loads(Path(f'g018_{name}.json').read_text())
            self.assertEqual(obj['stats']['generated'],2048)
            self.assertEqual(obj['parameters']['sequence'],'dddd')

    def test_raw_single_port_control_has_no_four(self):
        obj=json.loads(Path('g018_control_single_13.json').read_text())
        self.assertEqual(obj['stats']['four_surviving_receiver'],0)

    def test_farthest_control_has_no_four(self):
        obj=json.loads(Path('g018_control_farthest_13.json').read_text())
        self.assertEqual(obj['stats']['four_surviving_receiver'],0)

    def test_invalid_input_symbol(self):
        u,a=initial(8764,size=13)
        with self.assertRaises(ValueError):run(u,a,'dx',readout='dual')

    def test_invalid_readout(self):
        u,a=initial(8764,size=13)
        with self.assertRaises(ValueError):observed(u,a,'invalid')

if __name__=='__main__':unittest.main()
