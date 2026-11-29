"""Independent G-007 tests; all six original rewrite laws stay unchanged."""
import json
import random
import tempfile
import unittest
from pathlib import Path

from genesis_contact import ContactArchive
from genesis_exchange import (make_assay, run_arm, search, build_report, diffusion_holdout,
                              verify_report, signature, SYMBOLS)
from genesis_explorer import random_net
from genesis_functional import available_ports, distance
from genesis_kernel import Universe, digest
from genesis_resilience import clone

HERE = Path(__file__).parent


def witness():
    u = random_net(141, n_agents=8, capacity=256, fuel=500, open_probability=0.35)
    return u, (2, 0), (8, 2)


class ExchangeTests(unittest.TestCase):
    def test_single_contact_not_direct_output_edit(self):
        u, inp, out = witness()
        t = run_arm(u, inp, out, 'epsilon', True, detailed=True)
        self.assertEqual(t['contact_edge'], [[2, 0], [9, 0]])
        self.assertEqual(t['contacts'], 1)
        self.assertEqual(t['initial_output'], t['after_contact_output'])
        self.assertEqual(distance(u, inp[0], out[0]), 5)

    def test_native_rewrites_carry_input_to_output(self):
        u, inp, out = witness()
        t = run_arm(u, inp, out, 'epsilon', True, detailed=True)
        self.assertEqual(t['steps_executed'], 7)
        self.assertEqual(t['output'], ['lost'])
        self.assertTrue(t['resource_ancestry_reached_output'])
        ev = [e for e in t['rewrite_trace'] if e['pair'][0] == out[0] or e['pair'][1] == out[0]]
        self.assertEqual(len(ev), 1)
        self.assertEqual(ev[0]['step'], 6)
        self.assertEqual(ev[0]['rule'], 'delta-epsilon')
        self.assertIn('resource', ev[0]['resource_ancestry'])
        self.assertTrue(all(e['rule'] in ('gamma-gamma','gamma-delta','gamma-epsilon',
                            'delta-delta','delta-epsilon','epsilon-epsilon')
                            for e in t['rewrite_trace']))

    def test_closed_control_independent_of_resource_symbol(self):
        u, inp, out = witness()
        closed = {s:run_arm(u,inp,out,s,False) for s in SYMBOLS}
        self.assertEqual(len(set(signature(closed))),1)
        self.assertTrue(all(t['contacts']==0 for t in closed.values()))

    def test_resource_variants_distinguish_output(self):
        u,inp,out = witness()
        d={s:run_arm(u,inp,out,s,True) for s in SYMBOLS}
        self.assertEqual(d['gamma']['output'],['present','delta',2,None])
        self.assertEqual(d['delta']['output'],['present','delta',2,None])
        self.assertEqual(d['epsilon']['output'],['lost'])
        self.assertTrue(all(v['contacts']==1 for v in d.values()))

    def test_min_max_scheduling_agrees(self):
        u,inp,out=witness()
        low={s:run_arm(u,inp,out,s,True,scheduler='min') for s in SYMBOLS}
        high={s:run_arm(u,inp,out,s,True,scheduler='max') for s in SYMBOLS}
        self.assertEqual(signature(low),signature(high))

    def test_random_schedule_replicability_and_response(self):
        u,inp,out=witness()
        ref={s:run_arm(u,inp,out,s,True,scheduler='min') for s in SYMBOLS}
        for seed in range(8):
            samples=[]
            for _ in range(2):
                trials={s:run_arm(u,inp,out,s,True,scheduler='random',schedule_seed=seed)
                        for s in SYMBOLS}
                samples.append(signature(trials))
            self.assertEqual(samples[0],samples[1])
            self.assertEqual(samples[0],signature(ref))

    def test_target_is_never_mutated_by_assay(self):
        u,inp,out=witness()
        before=digest(u.state())
        for sym in SYMBOLS:
            run_arm(u,inp,out,sym,True)
        self.assertEqual(before,digest(u.state()))

    def test_bare_world_control_without_resource_has_no_contact(self):
        u,inp,out=witness()
        t=run_arm(u,inp,out,None,True)
        self.assertIsNone(t['contact_edge'])
        self.assertEqual(t['contacts'],0)
        self.assertEqual(t['output'],['present','delta',2,None])

    def test_replay_archive_every_transition(self):
        u,inp,out=witness()
        with tempfile.TemporaryDirectory() as temp:
            with ContactArchive(Path(temp)/'events.sqlite') as archive:
                exp=run_arm(u,inp,out,'epsilon',True,archive=archive,name='witness')
                v=archive.verify('witness')
                self.assertTrue(v['verified'])
                self.assertEqual(v['events'],exp['steps_executed']+2)
                self.assertEqual(v['encounters'],1)
                self.assertEqual(v['contacts'],1)

    def test_invalid_input_does_not_read_undeclared_port(self):
        u,inp,out=witness()
        with self.assertRaises(ValueError):
            run_arm(u,(100,0),out,'epsilon',True)
        with self.assertRaises(ValueError):
            run_arm(u,inp,inp,'epsilon',True)

    def test_search_reproduces_witness(self):
        u,identity,record=search(trials=200)
        self.assertEqual(identity['seed'],141)
        self.assertEqual(identity['distance'],5)
        self.assertGreaterEqual(record['search_summary']['discriminating_schedule_robust'],1)

    def test_unforced_diffusion_outcome(self):
        u,inp,out=witness()
        experiment=diffusion_holdout(u,out,seeds=8,epochs=48,cells=7)
        self.assertEqual(experiment['summary']['placement_seeds'],8)
        self.assertEqual(experiment['summary']['discriminating_seeds'],8)
        self.assertEqual(experiment['summary']['H0_contact_events'],0)
        self.assertTrue(all(row['contacts']==0 and row['output']==['present','delta',2,None]
                            for row in experiment['null_resource_controls']))

    def test_unforced_diffusion_does_not_guarantee_contact(self):
        u,inp,out=witness()
        experiment=diffusion_holdout(u,out,seeds=67,epochs=48,cells=7)
        miss=experiment['rows'][66]
        self.assertFalse(miss['discriminating'])
        self.assertTrue(all(miss['arms']['H1-'+sym]['contacts']==0 for sym in SYMBOLS))

    def test_report_manifest_and_replay_validation(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)
            db=path/'w.sqlite'
            report=build_report(trials=200,archive_path=db)
            report['manifest_hash']=digest(report)
            self.assertTrue(verify_report(report,db)['verified'])
            report['identity']['seed']=999
            with self.assertRaises(AssertionError):
                verify_report(report,db)

    def test_archived_rewrite_tampering_detected(self):
        u,inp,out=witness()
        with tempfile.TemporaryDirectory() as td:
            with ContactArchive(Path(td)/'w.sqlite') as archive:
                run_arm(u,inp,out,'epsilon',True,archive=archive,name='w')
                archive.db.execute("UPDATE events SET state_hash='bad' WHERE name='w' AND seq=2")
                archive.db.commit()
                with self.assertRaises(AssertionError):
                    archive.verify('w')

if __name__=='__main__': unittest.main()
