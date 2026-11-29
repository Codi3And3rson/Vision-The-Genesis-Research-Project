import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from genesis_explorer import random_net
from genesis_kernel import Universe, UniverseArchive, digest
from genesis_functional import (PROBES, available_ports, choose_candidate,
                                distance, loss_screen, manifest_hash, profile,
                                read_port, response_map, run_probe, verify)

class FunctionalTests(unittest.TestCase):
    def setUp(self):
        self.world = random_net(121, n_agents=8, capacity=128, fuel=300,
                                open_probability=.45)
        self.inp = (4,0)
        self.out = (5,1)

    def test_interface_is_separate_and_connected_by_nontrivial_path(self):
        self.assertIn(self.inp,available_ports(self.world))
        self.assertIn(self.out,available_ports(self.world))
        self.assertGreaterEqual(distance(self.world,self.inp[0],self.out[0]),2)

    def test_three_probe_responses_reproducible(self):
        a=response_map(self.world,self.inp,self.out)
        b=response_map(self.world,self.inp,self.out)
        self.assertEqual(a,b)
        self.assertEqual(a['gamma']['output_at_stop'],a['delta']['output_at_stop'])
        self.assertNotEqual(a['gamma']['output_at_stop'],a['epsilon']['output_at_stop'])

    def test_two_schedule_orders_agree_for_selected_witness(self):
        mi=response_map(self.world,self.inp,self.out,scheduler='min')
        ma=response_map(self.world,self.inp,self.out,scheduler='max')
        self.assertEqual(profile(mi),profile(ma))

    def test_input_injection_does_not_modify_parent(self):
        snapshot=self.world.state()
        run_probe(self.world,self.inp,self.out,'epsilon')
        self.assertEqual(self.world.state(),snapshot)

    def test_invalid_inputs_and_output_rejected(self):
        with self.assertRaises(ValueError):
            run_probe(self.world,self.inp,self.inp,'gamma')
        with self.assertRaises(ValueError):
            run_probe(self.world,self.inp,self.out,'unknown')
        with self.assertRaises(ValueError):
            run_probe(self.world,(999,0),self.out,'gamma')

    def test_material_loss_is_not_repair(self):
        r=response_map(self.world,self.inp,self.out)
        screen=loss_screen(self.world,self.inp,self.out,r)
        self.assertEqual(screen['tested'],6)
        self.assertEqual(screen['all_probe_preserved'],5)
        self.assertTrue(any(not t['matched_all_probes'] for t in screen['trials']))

    def test_archive_replays_all_three_probes(self):
        with tempfile.TemporaryDirectory() as tmp:
            with UniverseArchive(Path(tmp)/'w.sqlite') as archive:
                response_map(self.world,self.inp,self.out,archive=archive,prefix='p')
                for sym in PROBES:
                    self.assertTrue(archive.verify('p-'+sym)['verified'])

    def test_manifest_hash_detects_edit(self):
        report={'example':'unmodified'}
        report['manifest_hash']=manifest_hash(report)
        self.assertEqual(report['manifest_hash'],manifest_hash(report))
        report['example']='tampered'
        self.assertNotEqual(report['manifest_hash'],manifest_hash(report))

    def test_search_reproduces_seed_121(self):
        world,identity,result,stats=choose_candidate(trials=200,steps=24)
        self.assertEqual(identity['seed'],121)
        self.assertEqual(identity['input'],[4,0])
        self.assertEqual(identity['output'],[5,1])
        self.assertEqual(stats['discriminating_pairs'],46)

if __name__=='__main__':
    unittest.main()
