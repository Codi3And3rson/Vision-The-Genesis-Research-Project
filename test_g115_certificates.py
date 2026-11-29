import unittest,json
from pathlib import Path
from g115_seed import experiment as seeds
from g115_certify import experiment as certify

def plain(x):return json.loads(json.dumps(x))
class Certificates(unittest.TestCase):
    def test_seed_search(self):self.assertEqual(plain(seeds()),json.loads(Path('g115_seed.json').read_text()))
    def test_certificates(self):self.assertEqual(plain(certify()),json.loads(Path('g115_certificates.json').read_text()))
if __name__=='__main__':unittest.main()
