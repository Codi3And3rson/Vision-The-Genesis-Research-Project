"""Genesis G-017: reproducible native-law input-site renewal and receiver-lock tests."""
from __future__ import annotations
import hashlib,json,random,shutil,sqlite3,tempfile,unittest
from pathlib import Path
from genesis_kernel import Universe,digest,ARITY
from g016_port import relay_run,relay_base,token
from g017_channel import (run_protocol,sham_protocol,panel,check_absorbing_lemma,
                          is_terminal_locked, gamma_inputs,select_source,RECEIVER)
from g017_archive import create,verify,invoke
from g017_screen import candidate,trial,screen,causal_witness,label_checks

class GenesisG017Tests(unittest.TestCase):
    def test_kernel_sha256_unchanged(self):
        self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),
            '67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')

    def test_symbols_and_arity_unchanged(self):
        self.assertEqual(ARITY,{'gamma':2,'delta':2,'epsilon':0})

    def test_original_relay_is_one_use(self):
        r=relay_run('delta',force_extra_input=True)
        self.assertFalse(r['source_survives'])
        self.assertFalse(r['second_input_accepted'])

    def test_original_unmodified_relay_starts_quiescent(self):
        u=relay_base()
        self.assertEqual(u.active_pairs(),[])
        self.assertEqual(len(gamma_inputs(u)),1)
        self.assertEqual(select_source(u),(1,4))

    def test_native_rewrites_per_delta_pulse(self):
        r=run_protocol(pulses=16)
        self.assertEqual(r['summary']['completed_pulses'],16)
        self.assertEqual([v['native_rewrites'] for v in r['rounds']],[4]*16)
        self.assertEqual(r['summary']['total_native_rewrites'],64)
        self.assertTrue(all(set(v['native_rules'])=={'gamma-delta'} for v in r['rounds']))

    def test_delta_pulses_generate_connected_new_input_sites(self):
        r=run_protocol(pulses=16)
        self.assertEqual([(v['free_gamma_before'],v['free_gamma_after']) for v in r['rounds']],
                         [(i,i+1) for i in range(1,17)])
        self.assertEqual(r['summary']['free_gamma_final'],17)

    def test_lawful_reaction_not_infinite_and_grows_material(self):
        r=run_protocol(pulses=32)
        self.assertEqual(r['summary']['completed_pulses'],32)
        self.assertEqual(r['summary']['final_agent_count'],293)
        self.assertEqual(r['summary']['total_native_rewrites'],128)
        self.assertEqual(r['summary']['free_gamma_final'],33)
        self.assertTrue(all(v['stop']=='quiescent' for v in r['rounds']))

    def test_receiver_token_changes_once_and_then_locks(self):
        r=run_protocol(pulses=32)
        self.assertEqual([n['round'] for n in r['rounds'] if n['receiver_changed']],[1])
        self.assertTrue(all(n['terminal_locked'] for n in r['rounds']))
        self.assertTrue(all(n['receiver_survives'] for n in r['rounds']))
        self.assertEqual(r['summary']['final_receiver'],{'status':'linked','symbol':'delta','peer_port':0})

    def test_input_is_external_and_each_round_source_consumed(self):
        r=run_protocol(pulses=16,trace=True)
        self.assertEqual(sum(e['kind']=='external_input' for e in r['events']),16)
        self.assertEqual(sum(e['kind']=='native_rewrite' for e in r['events']),64)
        self.assertEqual(sum(e['kind']=='end_round' for e in r['events']),16)
        self.assertTrue(all(n['source_consumed'] for n in r['rounds']))
        self.assertTrue(all(n['supplied_node_consumed'] for n in r['rounds']))

    def test_two_schedulers_same_in_one_active_pair_case(self):
        a=run_protocol(pulses=16)
        b=run_protocol(pulses=16,scheduler='max')
        self.assertEqual(a['summary']['final_state_hash'],b['summary']['final_state_hash'])
        self.assertEqual(a['rounds'],b['rounds'])

    def test_random_scheduler_does_not_change_the_single_pair_trajectory(self):
        a=run_protocol(pulses=16)['summary']
        for seed in range(8):
            b=run_protocol(pulses=16,scheduler='random',schedule_seed=seed)['summary']
            self.assertEqual(a['final_state_hash'],b['final_state_hash'])

    def test_relabeling_initial_relay(self):
        baseline=run_protocol(pulses=16)['summary']
        fields=('completed_pulses','total_native_rewrites','receiver_changes','free_gamma_final',
                'final_agent_count','terminal_locked','final_receiver')
        for seed in range(64):
            u=relay_base(4);ids=sorted(u.agents);permutation=ids[:]
            random.Random(seed).shuffle(permutation)
            mapping=dict(zip(ids,permutation))
            v=Universe(capacity=512,fuel=1000,next_id=6)
            v.agents={mapping[n]:s for n,s in u.agents.items()}
            for a,b in u.wires.items():
                if a<b:v.connect((mapping[a[0]],a[1]),(mapping[b[0]],b[1]))
            v.validate()
            r=run_protocol(initial=v.state(),receiver=(mapping[5],1),pulses=16)['summary']
            self.assertEqual([r[k] for k in fields],[baseline[k] for k in fields])

    def test_epsilon_is_not_regenerative(self):
        r=run_protocol(pulses=8,material='epsilon')
        self.assertEqual(r['summary']['completed_pulses'],1)
        self.assertEqual(r['summary']['free_gamma_final'],0)
        self.assertEqual(r['summary']['final_receiver'],{'status':'linked','symbol':'epsilon','peer_port':0})

    def test_gamma_is_not_regenerative(self):
        r=run_protocol(pulses=8,material='gamma')
        self.assertEqual(r['summary']['completed_pulses'],4)
        self.assertEqual(r['summary']['free_gamma_final'],0)
        self.assertEqual(r['summary']['total_native_rewrites'],4)

    def test_no_input_no_rewrite(self):
        r=sham_protocol(epochs=32)
        self.assertEqual(r['native_rewrites'],0)
        self.assertEqual(r['input_sites_final'],1)
        self.assertEqual(r['initial_hash'],r['final_hash'])

    def test_terminal_lock_after_native_interactions(self):
        x=check_absorbing_lemma()
        self.assertEqual(x['passed'],18)
        self.assertTrue(all(r['unchanged'] for r in x['cases']))

    def test_token_lock_without_output_intervention(self):
        r=run_protocol(pulses=16,trace=True)
        u=Universe.from_state(r['final_state'])
        self.assertTrue(is_terminal_locked(u))
        self.assertEqual(token(u,RECEIVER),{'status':'linked','symbol':'delta','peer_port':0})
        with self.assertRaises(ValueError):
            # A full output port cannot be overwritten by the contact harness.
            n=u.new_agent('epsilon')
            u.connect((5,1),(n,0))

    def test_panel_report_recomputed(self):
        saved=json.loads(Path('g017_panel.json').read_text())
        r=panel(16)
        self.assertEqual(r,saved)

    def test_long_report_recomputed(self):
        saved=json.loads(Path('g017_32_pulses.json').read_text())
        self.assertEqual(run_protocol(pulses=32,capacity=512,trace=True),saved)

    def test_search_1024_recomputed_counts(self):
        a=json.loads(Path('g017_exploration.json').read_text())
        b=json.loads(Path('g017_holdout.json').read_text())
        self.assertEqual(a['counts'],{'trials':512,'eligible':349,'ever_changed':176,
             'two_changes':2,'three_changes':0,'fully_three_pulses':308,'terminal_locked_final':128})
        self.assertEqual(b['counts'],{'trials':512,'eligible':346,'ever_changed':167,
             'two_changes':1,'three_changes':0,'fully_three_pulses':312,'terminal_locked_final':126})
        self.assertEqual(screen(0,8)['rows'],a['rows'][:8])
        self.assertEqual(screen(2048,8)['rows'],b['rows'][:8])

    def test_random_positive_candidates(self):
        for index in (63,2391):
            r=trial(index)
            self.assertEqual(r['receiver_changes'],2)
            self.assertTrue(r['receiver_survives'])
            self.assertEqual(r['changes'],[True,True,False])
            self.assertTrue(r['terminal_locked_final'])
            self.assertEqual(r['completed'],3)

    def test_false_positive_candidate_loses_receiver(self):
        r=trial(384)
        self.assertEqual(r['receiver_changes'],2)
        self.assertFalse(r['receiver_survives'])
        self.assertEqual(r['completed'],2)

    def test_counterfactual_input_proves_two_differential_signals(self):
        witnesses=json.loads(Path('g017_candidate_witnesses.json').read_text())
        for index in (63,2391):
            r=witnesses[str(index)]
            self.assertEqual(r,causal_witness(index))
            self.assertEqual([x['delta_distinct_from_alternatives'] for x in r['rounds']],
                             [True,True,False])
            for x in r['rounds'][:2]:
                self.assertTrue(x['arms']['delta']['changed'])
                self.assertNotEqual(x['arms']['delta']['after'],x['no_input_after'])

    def test_random_witnesses_label_checks(self):
        for index in (63,384,2391):
            x=label_checks(index,32)
            self.assertEqual(x['passed'],32)

    def test_native_event_journal_verifies(self):
        v=verify()
        self.assertEqual(v,{'verified':True,'worlds':6,'events':334,
                           'native_rewrites':210,'external_inputs':59})

    def test_tamper_detection(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'journal.sqlite'
            shutil.copyfile('g017_worlds.sqlite',path)
            with sqlite3.connect(path) as db:
                db.execute("UPDATE events SET event_hash='fake' WHERE name='candidate_63' AND seq=2")
            with self.assertRaises(AssertionError):verify(path,'g017_witness.json')

    def test_archived_candidates_start_quiescent(self):
        for index in (63,2391):
            u,p=candidate(index)
            self.assertEqual(u.active_pairs(),[])
            r=invoke({'pulses':3,'material':'delta','capacity':128,'fuel':200,'candidate_index':index})
            self.assertEqual(r['summary']['receiver_changes'],2)

    def test_native_laws_preserved_all_inherited_python(self):
        manifest=json.loads(Path('g017_manifest.json').read_text())
        for name,sha in manifest['inherited_python_sources'].items():
            self.assertEqual(hashlib.sha256(Path(name).read_bytes()).hexdigest(),sha)

if __name__=='__main__':unittest.main()
