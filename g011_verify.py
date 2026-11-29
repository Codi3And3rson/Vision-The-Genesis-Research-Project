"""Independent reproducer/verifier of all G-011 reported numerical results.

Usage: python g011_verify.py verify
Does not modify results or prior Genesis snapshots.
"""
from __future__ import annotations
import argparse,json,hashlib
from pathlib import Path
from genesis_kernel import canonical,digest
from g011_causal import screen as causal_screen, label_checks, verify_archive
from g011_damage import screen as damage_screen
from g011_reuse import screen as coarse_screen

ROOT=Path(__file__).resolve().parent
FILES={'coarse':'reuse_screen.json','exploration':'causal_near_screen.json',
       'holdout':'causal_near_holdout.json','damage':'damage_screen.json'}
PREVIOUS={
 'genesis_kernel.py':'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2',
 'genesis_invariant.py':'8fc5809aa6c167173ba3894eb03e88be15cd07ad07e72b06fc81c53b1b72c160',
}

def checked_json(name):
    doc=json.loads((ROOT/name).read_text(encoding='utf-8'))
    if doc['checksum'] != digest({k:v for k,v in doc.items() if k!='checksum'}):
        raise AssertionError(f'Tampered report: {name}')
    return doc

def verify(recompute=True):
    for name,sha in PREVIOUS.items():
        got=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
        if got!=sha:raise AssertionError(f'Original physics changed: {name}')
    reports={name:checked_json(path) for name,path in FILES.items()}
    witnesses=json.loads((ROOT/'reuse_witness.json').read_text())
    archival=verify_archive(ROOT/'reuse_world.sqlite',witnesses)
    labels=label_checks(count=64)
    if labels['passed']!=64:raise AssertionError('ID relabeling broke witness')
    if recompute:
        expected={'coarse':coarse_screen(n_seeds=128),
                  'exploration':causal_screen(start=0,seeds=256),
                  'holdout':causal_screen(start=256,seeds=256),
                  'damage':damage_screen()}
        for name,z in expected.items():
            if reports[name]!={**z,'checksum':digest(z)}:
                raise AssertionError(f'Recomputation differed: {name}')
    a,b=reports['exploration']['counts'],reports['holdout']['counts']
    d=reports['damage']['counts']
    return {'verified':True,'recomputed':recompute,'tests_in_search':a['trials']+b['trials'],
            'at_least_one_round':a['at_least_one_causal_round']+b['at_least_one_causal_round'],
            'at_least_two_rounds':a['repeat_2']+b['repeat_2'],
            'consecutive_two':a['consecutive_2']+b['consecutive_2'],
            'three_rounds':a['repeat_3']+b['repeat_3'],
            'damage_trials':d['injured_functional_trials'],
            'damage_qualified_recoveries':d['qualified_recoveries'],
            'archive':archival,'label_checks':labels['passed']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['verify']);p.add_argument('--fast',action='store_true');a=p.parse_args()
    print('G011_VERIFY',canonical(verify(recompute=not a.fast)))
