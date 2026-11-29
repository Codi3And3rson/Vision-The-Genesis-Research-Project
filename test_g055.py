"""G-055 scoped native relay acceptance and rigorous non-acceptance."""
import unittest
from genesis_kernel import Universe,digest
from g055_relay import initialize,edges_for,run,experiment
from g055_screen import screen

class TestNativeRelay(unittest.TestCase):
 def test_initial_topologies_differ(self):
  self.assertNotEqual(edges_for('G'),edges_for('D'))
 def test_same_dock_name(self):
  for b in 'GD':self.assertEqual(run(b)['dock'],[7,1])
 def test_finite_preallocated_agents(self):
  for b in 'GD':
   u,_=initialize(b)
   self.assertEqual(len(u.agents),9)
   self.assertEqual(len(u.active_pairs()),2)
 def test_no_host_modifications(self):
  for b in 'GD':self.assertEqual(run(b)['runtime_host_graph_mutations'],0)
 def test_late_dock_after_clean(self):
  for b in 'GD':
   d=run(b,trace=True)
   self.assertTrue(d['clean']);self.assertTrue(d['correct'])
   self.assertEqual(d['first_clean_relay_step'],2)
   self.assertEqual(d['first_docked_step'],3)
   self.assertEqual(d['events'][-1]['rule'],'gamma-gamma')
 def test_early_relay_outcome_same_but_order_differs(self):
  for b in 'GD':
   d=run(b,schedule='early')
   self.assertTrue(d['clean']);self.assertIsNone(d['first_clean_relay_step'])
   self.assertEqual(d['first_docked_step'],1)
 def test_terminal_free_aux(self):
  for b in 'GD':self.assertEqual(run(b)['aux'],[None,None])
 def test_native_birth(self):
  for b in 'GD':self.assertTrue(run(b)['native_born'])
 def test_both_symbols(self):
  for b,sym in [('G','gamma'),('D','delta')]:self.assertEqual(run(b)['symbol'],sym)
 def test_four_rewrites(self):
  for b in 'GD':self.assertEqual(run(b)['native_rewrites'],4)
 def test_no_terminal_active_pairs(self):
  for b in 'GD':self.assertEqual(run(b)['terminal_active_pairs'],[])
 def test_baseline_trace_replay(self):
  for b in 'GD':
   data=run(b,trace=True)
   u=Universe.from_state(data['initial_state'])
   for ev in data['events']:
    self.assertEqual(digest(u.state()),ev['before_sha256'])
    n=u.next_id
    self.assertEqual(u.rewrite(*ev['pair']),ev['rule'])
    self.assertEqual(list(range(n,u.next_id)),ev['born_ids'])
    self.assertEqual(digest(u.state()),ev['after_sha256'])
   self.assertEqual(u.state(),data['terminal_state'])
 def test_early_trace(self):
  for b in 'GD':self.assertEqual(len(run(b,schedule='early',trace=True)['events']),4)
 def test_source_cut_stops_rewrite(self):
  for b in 'GD':
   d=run(b,cut=0)
   self.assertFalse(d['clean'])
 def test_relay_pair_cut_stops_docking(self):
  for b in 'GD':self.assertFalse(run(b,cut=3)['clean'])
 def test_dock_wire_cut_stops_docking(self):
  for b in 'GD':self.assertIsNone(run(b,cut=5)['terminal_peer'])
 def test_cleaner_cut_prevents_clean_output(self):
  for b in 'GD':
   for i in (1,2):self.assertFalse(run(b,cut=i)['clean'])
 def test_relabel_survives(self):
  for b in 'GD':
   for i in range(8):self.assertTrue(run(b,relabel_seed=i)['clean'])
 def test_schedules(self):
  for b in 'GD':
   for sched in ('min','max','random','late','early'):
    self.assertTrue(run(b,schedule=sched,seed=8)['clean'])
 def test_robustness(self):
  r=experiment()['robustness'];self.assertEqual(r['checks'],288);self.assertEqual(r['failed'],0)
 def test_controls_complete(self):
  d=experiment();self.assertEqual(d['archived_worlds'],16);self.assertEqual(d['archived_rewrites'],52)
 def test_not_joint_binary_normalizer(self):
  self.assertFalse(experiment()['one_fixed_topology_for_both_bits'])
 def test_not_autonomous_ordering(self):
  self.assertFalse(experiment()['automated_native_ordering'])
 def test_screen_counts(self):
  d=screen();self.assertEqual(d['designs'],1536)
  self.assertEqual(d['both_correct_native_born'],256)
  self.assertEqual(d['both_clean'],0)
 def test_screen_scope(self):
  d=screen();self.assertEqual(d['gamma_clean_given_correct'],48)
  self.assertEqual(d['delta_clean_given_correct'],8)
 def test_invalid_input(self):
  with self.assertRaises(ValueError):initialize('X')
 def test_invalid_schedule(self):
  with self.assertRaises(ValueError):run('G',schedule='auto')
 def test_invalid_cut(self):
  with self.assertRaises(ValueError):initialize('G',cut=99)
 def test_kernel_stable(self):
  from g055_relay import KERNEL_SHA
  self.assertEqual(KERNEL_SHA,'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')

if __name__=='__main__':unittest.main()
