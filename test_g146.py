import unittest,json
from pathlib import Path
from g146_verify import local,replay,transport_replay
from g146_birth import Observer,groups_for
from g145_rendezvous import clone,same
class G146(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=json.loads(Path('g146_birth.json').read_text());cls.b=json.loads(Path('g146_multi.json').read_text());cls.t=json.loads(Path('g146_transport.json').read_text());cls.v=json.loads(Path('g146_verify.json').read_text());cls.rows=cls.a['rows']+cls.b['rows']
    def test_local(self):self.assertEqual(self.v['local'],local())
    def test_coverage(self):
        self.assertEqual(len(self.a['rows']),45);self.assertEqual(len({(r['parent'],r['branch'],r['mode']) for r in self.a['rows']}),45)
        self.assertEqual(len(self.b['rows']),16);self.assertEqual(sum(r['pulse_count'] for r in self.b['rows']),33)
    def test_birth_counts(self):
        for r in self.rows:
            self.assertEqual(r['stats']['sources'],len(r['modules']));self.assertEqual(r['stats']['helpers'],2*len(r['modules']));self.assertEqual(r['stats']['projection_checks'],len(r['trace'])+1)
    def test_bounds(self):
        for r in self.rows:
            self.assertEqual(r['bound'],r['base_bound']+4*len(r['modules']));self.assertLessEqual(r['peak'],r['bound']);self.assertLessEqual(r['completion'],len(r['trace']))
    def test_replay(self):
        for r in self.rows[::11]:self.assertEqual(replay(r),len(r['trace']))
        self.assertEqual(self.v['replay_checks'],sum(len(r['trace']) for r in self.rows))
    def test_transport(self):
        self.assertEqual(len(self.t['rows']),80);self.assertEqual(sum(transport_replay(r) for r in self.t['rows']),320)
    def test_repeated_parent(self):
        self.assertEqual(sum(sum(r['sequential']['parent_steps']) for r in self.b['rows']),136)
        self.assertEqual(sum(len(r['pulses'])==3 for r in self.b['rows']),1)
    def test_early_execution(self):
        self.assertGreater(self.a['counts']['tap_before_modules_complete'],0);self.assertGreater(self.b['counts']['relay_before_modules_complete'],0)
    def test_inventory(self):
        for r in self.rows:
            o=Observer(clone(r['base']),[m['target'] for m in r['modules']]);self.assertEqual(o.u.state(),r['root']);self.assertTrue(same(o.projection(),o.shadow));self.assertEqual(o.check(),2*len(r['modules']))
