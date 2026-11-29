"""Acceptance tests for causally armed symbol-specific native relays."""
import unittest
from genesis_kernel import Universe, digest
from g056_selftimed import (create,run,experiment,enumerate_schedules,EDGE_BANK,INITIAL_KINDS,KERNEL_SHA,_successful)
from g056_screen import screen,mutated

class TestG056(unittest.TestCase):
 def test_00_founding_hash(self):
  self.assertEqual(KERNEL_SHA,'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
 def test_01_distinct_wirings(self):self.assertNotEqual(EDGE_BANK['G'],EDGE_BANK['D'])
 def test_02_identical_kind_inventory(self):self.assertEqual(len(INITIAL_KINDS),9)
 def test_03_single_initial_active_pair(self):
  for b in 'GD':
   for recv in (False,True):self.assertEqual(create(b,receiver=recv)[0].active_pairs(),[(1,2)])
 def test_04_initial_relay_dormant(self):
  for b in 'GD':
   u,_,_=create(b);self.assertNotIn((8,9),u.active_pairs())
 def test_05_no_host_mutations(self):
  for b in 'GD':
   for recv in (False,True):self.assertEqual(run(b,receiver=recv)['runtime_host_mutations'],0)
 def test_06_native_born_clean_output(self):
  for b in 'GD':
   w=run(b);self.assertTrue(_successful(w));self.assertEqual(w['terminal_carrier']['aux'],[None,None])
 def test_07_gamma_output(self):self.assertEqual(run('G')['terminal_carrier']['symbol'],'gamma')
 def test_08_delta_output(self):self.assertEqual(run('D')['terminal_carrier']['symbol'],'delta')
 def test_09_same_dock(self):
  for b in 'GD':self.assertEqual(run(b)['roles']['dock'],7)
 def test_10_exact_five_native_rewrites(self):
  for b in 'GD':self.assertEqual(run(b)['native_rewrites'],5)
 def test_11_three_prerequisites_before_relay(self):
  for b in 'GD':self.assertEqual(run(b)['relay_rewrite_event'],4)
 def test_12_relay_arms_last(self):
  for b in 'GD':self.assertEqual(run(b)['relay_armed_after_event'],3)
 def test_13_cleanup_before_dock(self):
  for b in 'GD':
   w=run(b);self.assertLess(w['first_prepared_clean_after_event'],w['docking_event'])
 def test_14_receiver_uses_same_geometry(self):
  for b in 'GD':
   u,roles,edges=create(b,receiver=True)
   self.assertEqual(len(u.agents),11);self.assertIn(((7,1),(10,1)),edges)
   self.assertIn(((7,2),(11,1)),edges)
 def test_15_receiver_has_single_cross_boundary_link(self):
  for b in 'GD':
   _,_,edges=create(b,receiver=True)
   cross=[(a,c) for a,c in edges if (a[0] in (7,10,11))!=(c[0] in (7,10,11))]
   self.assertEqual(len(cross),1);self.assertEqual(cross[0],((9,2),(7,0)))
 def test_16_receiver_delivery_after_cleanup(self):
  for b in 'GD':
   w=run(b,receiver=True);self.assertTrue(_successful(w))
   self.assertEqual(w['receiver_rewrite_event'],5)
 def test_17_receiver_native_rewrite_count(self):
  for b in 'GD':self.assertEqual(run(b,receiver=True)['native_rewrites'],6)
 def test_18_receiver_gamma_readout(self):
  self.assertEqual(run('G',receiver=True)['marker_readouts'],[None,None])
 def test_19_receiver_delta_readout(self):
  r=run('D',receiver=True)['marker_readouts'];self.assertTrue(all(x and x[1]==0 for x in r))
 def test_20_receiver_delta_rule(self):self.assertEqual(run('D',receiver=True)['receiver_rule'],'gamma-delta')
 def test_21_receiver_gamma_rule(self):self.assertEqual(run('G',receiver=True)['receiver_rule'],'gamma-gamma')
 def test_22_all_interleavings_dock(self):
  for b in 'GD':
   r=enumerate_schedules(b);self.assertEqual(r['completed_schedules'],6)
 def test_23_all_interleavings_receiver(self):
  for b in 'GD':
   r=enumerate_schedules(b,receiver=True);self.assertEqual(r['completed_schedules'],6)
 def test_24_all_interleavings_same_terminal_state(self):
  for b in 'GD':
   for recv in (False,True):self.assertTrue(enumerate_schedules(b,receiver=recv)['all_terminal_hashes_identical'])
 def test_25_one_source_wire_cut_stops_all(self):
  for b in 'GD':
   for recv in (False,True):self.assertEqual(run(b,receiver=recv,cut=0)['native_rewrites'],0)
 def test_26_single_relay_to_dock_wire_cut_prevents_delivery(self):
  for b in 'GD':
   for recv in (False,True):self.assertIsNone(run(b,receiver=recv,cut=8)['docked_carrier'])
 def test_27_output_wire_cut_prevents_delivery(self):
  for b in 'GD':self.assertFalse(_successful(run(b,cut=3)))
 def test_28_terminal_quiescence(self):
  for b in 'GD':
   for recv in (False,True):self.assertEqual(run(b,receiver=recv)['terminal_active_pairs'],[])
 def test_29_relabeling_robust(self):
  for b in 'GD':
   for recv in (False,True):
    for s in range(8):self.assertTrue(_successful(run(b,receiver=recv,relabel_seed=20+s)))
 def test_30_other_schedulers(self):
  for b in 'GD':
   for recv in (False,True):
    for schedule in ('min','max','random'):
     self.assertTrue(_successful(run(b,receiver=recv,schedule=schedule,seed=21)))
 def test_31_replay_native_birth_and_hashes(self):
  for b in 'GD':
   for recv in (False,True):
    w=run(b,receiver=recv,trace=True)
    u=Universe.from_state(w['initial_state'])
    for ev in w['events']:
     self.assertEqual(digest(u.state()),ev['before_sha256'])
     n=u.next_id;self.assertEqual(u.rewrite(*ev['pair']),ev['rule'])
     self.assertEqual(list(range(n,u.next_id)),ev['born_ids'])
     self.assertEqual(digest(u.state()),ev['after_sha256'])
    self.assertEqual(u.state(),w['terminal_state'])
 def test_32_all_cut_controls(self):
  d=experiment();self.assertEqual(d['archive_worlds'],28)
 def test_33_robustness(self):
  r=experiment()['robustness'];self.assertEqual(r['checks'],576);self.assertEqual(r['failed'],0)
 def test_34_archived_rewrites(self):self.assertEqual(experiment()['archived_rewrites'],104)
 def test_35_binary_topology_not_shared(self):self.assertFalse(experiment()['one_fixed_topology_both_symbols'])
 def test_36_screen_enumeration_shape(self):
  for b in 'GD':self.assertEqual(sum(1 for _ in mutated(EDGE_BANK[b])),57)
 def test_37_bounded_screen(self):
  d=screen();self.assertEqual(d['designs'],3648)
  self.assertEqual(d['valid_both'],1717)
  self.assertEqual(d['native_matching_outputs_both'],28)
  self.assertEqual(d['clean_both'],0)
 def test_38_invalid_symbol(self):
  with self.assertRaises(ValueError):create('X')
 def test_39_invalid_cut(self):
  with self.assertRaises(ValueError):run('G',cut=99)
 def test_40_invalid_schedule(self):
  with self.assertRaises(ValueError):run('G',schedule='parallel')

if __name__=='__main__':unittest.main()
