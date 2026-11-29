"""G-038 terminal port impossibility, bounded pre-lock alternatives, replay."""
import hashlib,json,unittest
from pathlib import Path
from genesis_kernel import Universe
from g016_port import token
from g019_invariants import port_class
from g038_terminal import (ROOT,KERNEL_SHA,LOCKED,RULE_PAIRS,terminal_truth,
 terminal_rule_controls,replay_control,full_search,packet_trial,properties,
 relay_placement_screen,generic_packet_trial)
from g038_verify_package import TAGS,aggregate_exhaustive
from g037_coupling import first
from g036_selector import available

class G038Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.term=terminal_truth()
  cls.control=terminal_rule_controls()
  cls.release=json.loads((ROOT/'g038_release_results.json').read_text())
 def test_original_rules_unchanged(self):
  self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),KERNEL_SHA)
 def test_four_terminal_outputs_distinct(self):
  self.assertEqual(len({json.dumps(r['port2'],sort_keys=True) for r in self.term.values()}),4)
 def test_gd_locked(self):self.assertEqual(self.term['gammadelta']['port_class'],'absorbing_principal')
 def test_dg_locked(self):self.assertEqual(self.term['deltagamma']['port_class'],'absorbing_principal')
 def test_gg_mutable(self):self.assertEqual(self.term['gammagamma']['port_class'],'mutable_auxiliary')
 def test_dd_mutable(self):self.assertEqual(self.term['deltadelta']['port_class'],'mutable_auxiliary')
 def test_receivers_survive_all(self):self.assertTrue(all(x['receiver_survives'] for x in self.term.values()))
 def test_quiescent_all(self):self.assertTrue(all(x['native_active_pairs']==0 for x in self.term.values()))
 def test_no_original_dock_after_second(self):self.assertTrue(all(not x['third_dock'] for x in self.term.values()))
 def test_other_receiver_port_is_constant(self):
  self.assertEqual(len({json.dumps(x['readout_port1'],sort_keys=True) for x in self.term.values()}),1)
 def test_six_rule_controls_per_locked_word(self):
  self.assertEqual(len(self.control),12)
  for word in LOCKED:self.assertEqual({x['native_rule'] for x in self.control if x['word']==word},
                                     {'gamma-gamma','delta-delta','gamma-delta','gamma-epsilon','delta-epsilon','epsilon-epsilon'})
 def test_all_rule_controls_replay(self):self.assertTrue(all(replay_control(x) for x in self.control))
 def test_controls_are_host_injected(self):
  self.assertTrue(all('host_added_active_pair' in x for x in self.control))
 def test_control_locked_output_stays_identical(self):
  for x in self.control:self.assertEqual(token(Universe.from_state(x['after_state']),(x['receiver'],2)),x['locked_readout'])
 def test_archived_release_matches_terminal(self):
  self.assertEqual(self.release['terminal_four_word_table'],self.term)
 def test_archived_native_controls_match(self):
  self.assertEqual(self.release['native_rule_control_histories'],self.control)
 def test_exhaustive_panel_files(self):
  for tag in TAGS:self.assertTrue((ROOT/f'g038_exhaustive_{tag}.json').is_file())
 def test_exhaustive_count(self):self.assertEqual(self.release['exhaustive_four_agent']['summary']['shapes_total'],285568)
 def test_exhaustive_dormant_count(self):self.assertEqual(self.release['exhaustive_four_agent']['summary']['dormant_shapes'],222688)
 def test_exhaustive_all_four_valid_count(self):self.assertEqual(self.release['exhaustive_four_agent']['summary']['valid_all_four'],221824)
 def test_exhaustive_max_three_mutable(self):self.assertEqual(self.release['exhaustive_four_agent']['summary']['max_mutable'],3)
 def test_exhaustive_no_all_mutable_unique(self):
  self.assertEqual(self.release['exhaustive_four_agent']['summary']['four_mutable_unique'],0)
 def test_no_all_mutable_per_helper(self):
  for tag in TAGS:
   v=json.loads((ROOT/f'g038_exhaustive_{tag}.json').read_text())
   self.assertEqual(v['counts'].get('four_mutable_unique',0),0)
   self.assertLessEqual(v['counts'].get('max_mutable',0),3)
 def test_relay_168(self):self.assertEqual(self.release['relay_placement']['counts']['tested'],168)
 def test_relay_no_full_success(self):self.assertEqual(self.release['relay_placement']['counts'].get('four_mutable_unique',0),0)
 def test_five_agent_20000(self):
  self.assertEqual(sum(p['counts']['attempts'] for p in self.release['random_five_agent']['panels']),20000)
 def test_five_agent_no_full_success(self):
  self.assertTrue(all(p['counts'].get('all_mutable_four_unique',0)==0 for p in self.release['random_five_agent']['panels']))
 def test_exhaustive_summary_resums_exact(self):
  pp=[json.loads((ROOT/f'g038_exhaustive_{tag}.json').read_text()) for tag in TAGS]
  self.assertEqual(aggregate_exhaustive(pp),self.release['exhaustive_four_agent']['summary'])
 def test_short_source_claim(self):
  self.assertTrue(self.release['foundation']['original_kernel_unchanged'])
  self.assertFalse(self.release['foundation']['autonomous_third_gate_renewal_demonstrated'])
 def test_original_first_input_externally_set(self):
  f=first('gamma');self.assertTrue(f['host_first_payload_assignment']);self.assertTrue(f['host_first_contact'])
 def test_no_host_contact_of_receiver_in_alternative(self):
  f={x:first(x,trace=True) for x in ('gamma','delta')}
  r=f['gamma']['roles'];states={x:y['final_state'] for x,y in f.items()}
  result=packet_trial(states,r,('gamma','gamma','gamma'),((1,5),(3,6),(4,7)))
  self.assertIsNotNone(result)
 def test_tested_helpers_are_only_gamma_delta(self):
  self.assertEqual(self.release['exhaustive_four_agent']['helper_symbol_types'],['gamma','delta'])

if __name__=='__main__':unittest.main()
