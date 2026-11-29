import unittest,hashlib
from pathlib import Path
from g130_verify_routes import *
from g130_construct import encode_route,route_samples
from g130_timing import solve_lags,reorder

class G130(unittest.TestCase):
    def test_inherited(self):
        for k,v in read('G129_FILE_MANIFEST.json')['files'].items():self.assertEqual(hashlib.sha256(Path(k).read_bytes()).hexdigest(),v,k)
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_controls(self):self.assertEqual(controls()['stats'],read('g130_controls.json')['stats'])
    def test_screen(self):self.assertEqual(screen()['stats'],read('g130_screen.json')['stats'])
    def test_fixed_route_sample(self):
        rs=route_samples();self.assertEqual(len(rs),72)
        for i in (0,24,48):self.assertEqual(encode_route(rs[i])['status'],'unsat')
    def test_relaxed_sat(self):
        z=encode_route(None,timeout=10000,universal=True);self.assertEqual(z['status'],'sat');self.assertEqual(z['audit']['stats']['phase_mismatch'],0)
    def test_universal_scope(self):
        z=read('g130_full_ancestry.json');self.assertTrue(z['full_ancestry']);self.assertEqual(z['status'],'unknown')
    def test_timing(self):
        for r in read('g130_timing.json')['rows']:
            self.assertEqual(r['status'],0);self.assertTrue(audit(r['spec'])['valid'])
    def test_native_and_lags(self):self.assertEqual(experiment()['stats'],read('g130_routes.json')['stats'])
    def test_native_paired_open(self):
        for r in read('g130_timing.json')['rows']:
            if 'witness' not in r:continue
            c=r['witness'];self.assertEqual(period(c)['Q'],2);self.assertEqual(analyse_defects(c)['stats']['entries'],2);self.assertEqual(repeat_fixed(c,4)['periods'],4)
    def test_growth(self):
        for r in read('g130_timing.json')['rows']:
            if 'witness' not in r:continue
            self.assertEqual(r['certificate']['pump']['gain'],6);self.assertEqual(r['certificate']['pump']['population'],r['witness']['population'][0]+192)
if __name__=='__main__':unittest.main()
