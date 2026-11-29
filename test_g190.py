import unittest
from g190_research import *
from g190_audit import replay,audit_factor
class G190(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=read('g190_evidence.json');cls.a=read('g190_audit.json')
    def test_trunks_and_extinction(self):
        self.assertEqual(replay(self.z),self.a['replay']);self.assertEqual(len(self.z['trunks']),24);self.assertTrue(all(r['status']=='step_cap' for r in self.z['trunks']))
    def test_factor(self):
        self.assertEqual(audit_factor(),self.a['factor']);self.assertEqual(len(self.a['factor']),24)
    def test_controls(self):
        self.assertEqual(phase_controls(),self.z['controls']);self.assertTrue(all(r['branch_lengths']==[3,3] for r in self.z['controls']))
    def test_search_accounting(self):
        rs=self.z['searches'];self.assertEqual(len(rs),42);self.assertEqual(collections.Counter(r['status'] for r in rs),{'restricted_negative':28,'capped':14});self.assertTrue(all(r['hit'] is None for r in rs))
    def test_search_replay(self):
        cache={canon(ready(ref)):(ref,t) for ref,t in self.z['extinction_certificates']}
        for r in self.z['searches'][::7]:
            z=search(ready(r['initial']),ready(self.z['daughters'][r['daughter']]),cache,r['depth'],r['cap'],r['repair']);self.assertEqual(z['status'],r['status']);self.assertEqual(z['hit'],r['hit'])
    def test_inherited(self):
        a=read('G189_FILE_MANIFEST.json')['files'];import hashlib
        self.assertEqual(len(a),2677);self.assertEqual(hashlib.sha256(__import__('pathlib').Path('genesis_kernel.py').read_bytes()).hexdigest(),a['genesis_kernel.py'])
if __name__=='__main__':unittest.main()
