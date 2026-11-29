"""G-015 live native-event transduction regression and negative-result tests."""
from __future__ import annotations
import json,unittest,sqlite3,tempfile,shutil
from pathlib import Path
from genesis_bridge import BridgeWorld,seed_141,OUTPUT
from genesis_kernel import ARITY,digest
from g015_live import pulse,one_round,evaluate,label_checks,near_output,screen
from g015_archive import verify
from g011_reuse import output_observation

class GenesisG015Tests(unittest.TestCase):
    def setUp(self):
        self.world=BridgeWorld.setup(seed_141(),1,1)
        self.state=self.world.state()

    def test_original_symbols_unchanged(self):
        self.assertEqual(ARITY,{'gamma':2,'delta':2,'epsilon':0})

    def test_read_only_observer_never_changes_world(self):
        s=self.world.u.state()
        for _ in range(4):output_observation(self.world.u,OUTPUT,2)
        self.assertEqual(s,self.world.u.state())

    def test_radius_exact_two_hops(self):
        u=self.world.u
        # The anchor itself always qualifies; disconnected nodes never do.
        self.assertTrue(near_output(u,(OUTPUT[0],),OUTPUT,2))
        orphan=u.new_agent('epsilon')
        self.assertFalse(near_output(u,(orphan,),OUTPUT,2))

    def test_supply_without_contact_cannot_emit_derived_event(self):
        out=pulse(self.state,'gamma',contact=False)
        self.assertEqual(out['derived_events'],0)
        self.assertTrue(out['sensor_final']['present'])

    def test_sham_can_emit_endogenous_output_event(self):
        sham=pulse(self.state,'gamma',supply=False)
        self.assertGreater(sham['rewrites'],0)
        self.assertGreater(len(sham['output_events']),0)
        self.assertEqual(sham['derived_events'],0)

    def test_output_event_is_native_rewrite_not_encounter(self):
        res=pulse(self.state,'gamma',trace=True)
        self.assertGreater(res['derived_events'],0)
        for record in res['output_events']:
            self.assertEqual(res['trace'][record['event']-1]['action'],'rewrite')
            self.assertNotEqual(record['sensor_before'],record['sensor_after'])

    def test_live_world_reuses_state_without_reset(self):
        cur=self.state
        traces=[]
        for material in ('gamma','delta','gamma','delta'):
            out=pulse(cur,material)
            self.assertNotEqual(cur,out['state'])
            traces.append((out['state']['epoch'],out['state_hash']))
            cur=out['state']
        self.assertEqual([x[0] for x in traces],[5,10,15,20])
        self.assertEqual(len({x[1] for x in traces}),4)

    def test_differential_two_rounds_but_no_third(self):
        r=evaluate(1,1)
        self.assertEqual(r['passing'],[True,True,False,False])
        self.assertTrue(r['two_consecutive'])
        self.assertFalse(r['three_consecutive'])
        self.assertFalse(r['all_four'])

    def test_causal_control_comparison_does_not_depend_on_derived_tautology(self):
        r=one_round(self.state)
        self.assertEqual(r['responses']['gamma']['events'],2)
        self.assertEqual(r['responses']['no_material']['events'],1)
        self.assertEqual(r['responses']['no_material']['derived_events'],0)
        self.assertTrue(r['causal'])
        self.assertTrue(r['differential'])

    def test_output_preserved_both_alternative_inputs(self):
        r=one_round(self.state)
        self.assertTrue(r['responses']['gamma']['anchor_survives'])
        self.assertTrue(r['responses']['delta']['anchor_survives'])

    def test_alternate_inputs_have_distinct_output_signatures(self):
        r=one_round(self.state)
        self.assertNotEqual(r['responses']['gamma']['signature'],r['responses']['delta']['signature'])

    def test_label_invariance(self):
        self.assertEqual(label_checks(1,1,count=16)['passed'],16)

    def test_holdout_label_invariance(self):
        self.assertEqual(label_checks(1,625,count=16)['passed'],16)

    def test_confirmatory_label_invariance(self):
        self.assertEqual(label_checks(1,1076,count=16)['passed'],16)

    def test_confirmatory_cohort_stored_counts(self):
        result=json.loads(Path('g015_confirmatory.json').read_text())
        self.assertEqual(result['counts']['trials'],512)
        self.assertEqual(result['counts']['two_consecutive'],3)
        self.assertEqual(result['counts']['three_consecutive'],0)

    def test_archived_worlds_replay_and_match_live_report(self):
        v=verify('g015_world.sqlite','g015_witness.json')
        self.assertEqual(v['worlds'],4)
        self.assertEqual(v['causal_rounds'],[True,True,False,False])
        self.assertEqual(v['archived_events'],53)

    def test_archive_detects_tampered_chain(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/'copy.sqlite';shutil.copyfile('g015_world.sqlite',db)
            with sqlite3.connect(db) as con:
                con.execute("UPDATE events SET chain='0' WHERE name='live' AND seq=1")
            with self.assertRaises(AssertionError):verify(db,'g015_witness.json')

    def test_report_counts_are_genuine_not_inferred(self):
        a=json.loads(Path('g015_exploration.json').read_text())
        b=json.loads(Path('g015_holdout.json').read_text())
        self.assertEqual(a['counts']['trials'],512)
        self.assertEqual(b['counts']['trials'],512)
        self.assertEqual(a['counts']['two_consecutive'],3)
        self.assertEqual(b['counts']['two_consecutive'],1)
        self.assertEqual(a['counts']['three_consecutive'],0)
        self.assertEqual(b['counts']['three_consecutive'],0)

    def test_short_scan_independent_recomputation(self):
        result=screen(0,3,damages=(1,))
        self.assertEqual(result['counts']['trials'],3)
        saved=json.loads(Path('g015_exploration.json').read_text())
        self.assertEqual(result['rows'],[r for r in saved['rows'] if r['damage']==1 and r['seed']<3])

    def test_counterfactual_branch_does_not_modify_live_prestate(self):
        immutable=json.dumps(self.state,sort_keys=True)
        one_round(self.state)
        self.assertEqual(immutable,json.dumps(self.state,sort_keys=True))

if __name__=='__main__':unittest.main()
