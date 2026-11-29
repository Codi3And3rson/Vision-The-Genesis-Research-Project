"""G-054 physical-normalization regression tests."""
from __future__ import annotations
import copy,hashlib,json,random,unittest
from pathlib import Path
from genesis_kernel import Universe
from g054_physical import (initialize,run,experiment,KERNEL_SHA,
                            IDENTITY_EDGES,IDENTITY_KINDS,CLEAN_EDGES)
from g054_screen import (SCAFFOLDS,partial_matchings,observation,probe)
from g054_verify_package import replay
ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/'g054_results.json').read_text())
SCREEN=json.loads((ROOT/'g054_screen.json').read_text())

class Construction(unittest.TestCase):
 def test_kernel_hash(self):self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),KERNEL_SHA)
 def test_foundational_types(self):self.assertEqual(set(['gamma','delta','epsilon']),set(__import__('genesis_kernel').ARITY))
 def test_protocol_rejects_bad_mode(self):
  with self.assertRaises(ValueError):initialize('external','G')
 def test_protocol_rejects_bad_bit(self):
  with self.assertRaises(ValueError):initialize('clean','epsilon')
 def test_scheduler_rejects_bad_value(self):
  with self.assertRaises(ValueError):run('clean','G',scheduler='unknown')
 def test_clean_g_initial_pair(self):self.assertEqual(initialize('clean','G')[0].active_pairs(),[(1,2)])
 def test_clean_d_initial_pair(self):self.assertEqual(initialize('clean','D')[0].active_pairs(),[(1,2)])
 def test_identity_g_initial_pair(self):self.assertEqual(initialize('identity','G')[0].active_pairs(),[(1,2)])
 def test_identity_d_initial_pair(self):self.assertEqual(initialize('identity','D')[0].active_pairs(),[(1,2)])
 def test_clean_gamma(self):self.assertTrue(run('clean','G')['physically_clean_output'])
 def test_clean_delta(self):self.assertTrue(run('clean','D')['physically_clean_output'])
 def test_identity_gamma_clean(self):self.assertTrue(run('identity','G')['physically_clean_output'])
 def test_identity_delta_not_clean(self):self.assertFalse(run('identity','D')['physically_clean_output'])
 def test_same_identity_initial_wires(self):self.assertEqual(initialize('identity','G')[0].state()['wires'],initialize('identity','D')[0].state()['wires'])
 def test_identity_input_changes_only_symbol(self):
  a=initialize('identity','G')[0].state()['agents'];b=initialize('identity','D')[0].state()['agents']
  self.assertEqual([i for i in range(7) if a[i]!=b[i]],[1])
 def test_clean_protocols_not_same_wiring(self):self.assertNotEqual(CLEAN_EDGES['G'],CLEAN_EDGES['D'])
 def test_clean_terminal_principal(self):self.assertTrue(all(run('clean',b)['principal_output'] for b in ('G','D')))
 def test_identity_terminal_principal(self):self.assertTrue(all(run('identity',b)['principal_output'] for b in ('G','D')))
 def test_clean_native_born(self):self.assertTrue(all(run('clean',b)['native_born_terminal_peer'] for b in ('G','D')))
 def test_identity_native_born(self):self.assertTrue(all(run('identity',b)['native_born_terminal_peer'] for b in ('G','D')))
 def test_identity_output_types(self):self.assertEqual([run('identity',b)['terminal_peer_symbol'] for b in ('G','D')],['gamma','delta'])
 def test_clean_output_types(self):self.assertEqual([run('clean',b)['terminal_peer_symbol'] for b in ('G','D')],['gamma','delta'])
 def test_identity_delta_locked_peers(self):self.assertEqual(run('identity','D')['terminal_peer_aux'],[[12,0],[22,0]])
 def test_identity_gamma_unwired_aux(self):self.assertEqual(run('identity','G')['terminal_peer_aux'],[None,None])
 def test_clean_delta_unwired_aux(self):self.assertEqual(run('clean','D')['terminal_peer_aux'],[None,None])
 def test_clean_gamma_unwired_aux(self):self.assertEqual(run('clean','G')['terminal_peer_aux'],[None,None])
 def test_clean_native_rewrites(self):self.assertEqual([run('clean',b)['native_rewrites'] for b in ('G','D')],[3,3])
 def test_identity_native_rewrites(self):self.assertEqual([run('identity',b)['native_rewrites'] for b in ('G','D')],[4,7])
 def test_no_host_mutations(self):
  for mode in ('clean','identity'):
   for b in ('G','D'):
    x=run(mode,b)
    self.assertEqual((x['runtime_host_new_agents'],x['runtime_host_connections'],x['runtime_host_disconnects']),(0,0,0))
 def test_quiescent_terminals(self):
  for mode in ('clean','identity'):
   for b in ('G','D'):self.assertEqual(run(mode,b)['terminal_active_pairs'],[])
 def test_clean_dock_same_id(self):self.assertEqual(run('clean','G')['dock'],run('clean','D')['dock'])
 def test_identity_dock_same_id(self):self.assertEqual(run('identity','G')['dock'],run('identity','D')['dock'])
 def test_native_causal_trace_nonempty(self):self.assertTrue(all(DATA[k][b]['events'] for k in ('clean_symbol_specific_witnesses','same_geometry_binary_identity') for b in ('G','D')))
 def test_all_archived_native_rewrites(self):self.assertEqual(DATA['archived_native_rewrites'],42)
 def test_all_event_histories_replay(self):self.assertEqual(sum(replay(DATA[k][b]) for k in ('clean_symbol_specific_witnesses','same_geometry_binary_identity') for b in ('G','D')),17)
 def test_tampered_hash_rejected(self):
  r=copy.deepcopy(DATA['same_geometry_binary_identity']['D']);r['events'][0]['after_sha256']='0'*64
  with self.assertRaises(AssertionError):replay(r)
 def test_tampered_rule_rejected(self):
  r=copy.deepcopy(DATA['clean_symbol_specific_witnesses']['G']);r['events'][0]['rule']='fabricated'
  with self.assertRaises(AssertionError):replay(r)
 def test_dock_edge_lock_locality(self):
  u,roles=initialize('identity','D')
  while u.active_pairs():u.rewrite(*u.active_pairs()[0])
  p=(roles['dock'],1);c=u.wires[p][0]
  locked=[((c,i),u.wires[(c,i)]) for i in (1,2)]
  self.assertTrue(all(peer[1]==0 for _,peer in locked))
  # Introduce an independent active pair as a hostile (host-made) thought
  # experiment; only the added independent pair is rewritten.
  a=u.new_agent('gamma');b=u.new_agent('delta');u.connect((a,0),(b,0))
  u.rewrite(a,b)
  self.assertEqual(u.wires[p],(c,0))
  self.assertTrue(all(u.wires[x]==peer for x,peer in locked))
 def test_no_independent_delivery(self):
  u,roles=initialize('clean','G');receiver=u.new_agent('delta');original=u.state()
  while u.active_pairs():u.rewrite(*u.active_pairs()[0])
  self.assertIn(receiver,u.agents)
  self.assertNotIn((receiver,0),u.wires)
  self.assertTrue(original['agents'])
 def test_max_scheduler(self):
  for mode in ('clean','identity'):
   for b in ('G','D'):
    x=run(mode,b,scheduler='max')
    self.assertEqual(x['physically_clean_output'],run(mode,b)['physically_clean_output'])
 def test_random_scheduler(self):
  for mode in ('clean','identity'):
   for b in ('G','D'):
    self.assertEqual(run(mode,b,scheduler='random',seed=123)['terminal_peer_symbol'],run(mode,b)['terminal_peer_symbol'])
 def test_relabeling(self):
  for mode in ('clean','identity'):
   for b in ('G','D'):
    self.assertEqual(run(mode,b,relabel_seed=701)['physically_clean_output'],run(mode,b)['physically_clean_output'])
 def test_robustness_archived(self):self.assertEqual(DATA['robustness']['checks'],384)
 def test_robustness_no_failure(self):self.assertEqual(DATA['robustness']['failed'],0)
 def test_screen_designs(self):self.assertEqual(SCREEN['designs'],7424)
 def test_screen_correct_carriers(self):self.assertEqual(SCREEN['both_outputs_correct_native_principal'],616)
 def test_screen_some_clean(self):self.assertEqual(SCREEN['gamma_clean'],36)
 def test_screen_zero_clean_delta(self):self.assertEqual(SCREEN['delta_clean'],0)
 def test_screen_zero_both_clean(self):self.assertEqual(SCREEN['both_outputs_clean'],0)
 def test_matchings_count(self):self.assertEqual(len(list(partial_matchings(tuple(range(7))))),232)
 def test_scaffold_count(self):self.assertEqual(len(SCAFFOLDS),2)
 def test_partial_match_no_port_repeat(self):
  for p in partial_matchings(tuple(range(5))):
   flat=[x for edge in p for x in edge]
   self.assertEqual(len(flat),len(set(flat)))
 def test_correct_identity_probe(self):
  a=probe('A',('D','G','D','D'),(), 'G');b=probe('A',('D','G','D','D'),(), 'D')
  self.assertTrue(a['clean']);self.assertFalse(b['clean']);self.assertTrue(a['born'] and b['born'])
 def test_identical_graph_logical_payload(self):
  a=DATA['same_geometry_binary_identity']['G']['initial_state'];b=DATA['same_geometry_binary_identity']['D']['initial_state']
  self.assertEqual(a['wires'],b['wires'])
 def test_no_false_universal_claim(self):self.assertFalse(DATA['full_modular_NAND_normalization_demonstrated'])
 def test_control_count(self):
  self.assertEqual(sum(len(b) for f in DATA['counterfactual_initial_wire_deletions'].values() for b in f.values()),12)
 def test_control_trigger_disabled(self):
  for family in ('clean','identity'):
   for bit in ('G','D'):
    self.assertEqual(DATA['counterfactual_initial_wire_deletions'][family][bit]['0']['native_rewrites'],0)
 def test_control_cleaner_required(self):
  for bit in ('G','D'):
   for i in ('1','2'):
    self.assertFalse(DATA['counterfactual_initial_wire_deletions']['clean'][bit][i]['physically_clean_output'])
 def test_dock_cut_removes_readout(self):
  for bit in ('G','D'):
   self.assertIsNone(DATA['counterfactual_initial_wire_deletions']['clean'][bit]['3']['terminal_peer'])
 def test_identity_dock_cut_removes_readout(self):
  for bit in ('G','D'):
   self.assertIsNone(DATA['counterfactual_initial_wire_deletions']['identity'][bit]['1']['terminal_peer'])
 def test_control_replay(self):
  self.assertEqual(sum(replay(c) for f in DATA['counterfactual_initial_wire_deletions'].values() for b in f.values() for c in b.values()),25)
 def test_total_witness_worlds(self):self.assertEqual(len(DATA['same_geometry_binary_identity'])+len(DATA['clean_symbol_specific_witnesses']),4)

if __name__=='__main__':unittest.main()
