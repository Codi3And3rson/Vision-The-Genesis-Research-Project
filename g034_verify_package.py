"""G-034 release-integrity, inherited-source, and independent replay verifier.

With --full, repeat entire G-034 numerical search and randomized leaf study.
Run from a clean ZIP extraction using only the Python standard library.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from g034_mediation import verify as verify_experiment,replay_baseline
from g034_leaf_lemma import replay_one as replay_leaf

ROOT=Path(__file__).resolve().parent
FOUNDATION_SHA256='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def check(*,full=False):
    file_data=json.loads((ROOT/'G034_FILE_MANIFEST.json').read_text())
    inherited=json.loads((ROOT/'SOURCE_INTEGRITY_0_33.json').read_text())
    assert sha(ROOT/'genesis_kernel.py')==FOUNDATION_SHA256
    for name,expected in inherited['python_files'].items():
        assert (ROOT/name).is_file() and sha(ROOT/name)==expected,f'Inherited source edited: {name}'
    assert len(inherited['python_files'])==107,'Unexpected inherited-source count'
    for name,expected in file_data['files'].items():
        assert (ROOT/name).is_file() and sha(ROOT/name)==expected,f'Package checksum mismatch: {name}'
    saved=json.loads((ROOT/'g034_results.json').read_text())
    leaf=[replay_leaf(x) for x in saved['auxiliary_leaf_invariance']['histories']]
    arms=[replay_baseline(x) for branches in saved['baseline'].values() for x in branches.values()]
    out={'file_checksums_passed':len(file_data['files']),
         'inherited_python_unchanged':len(inherited['python_files']),
         'founding_kernel_sha256':FOUNDATION_SHA256,
         'baseline_branches_replayed':len(arms),
         'baseline_native_rewrites_replayed':sum(x[0] for x in arms),
         'baseline_host_cuts_replayed':sum(x[1] for x in arms),
         'random_leaf_histories_replayed':len(leaf),
         'random_leaf_native_rewrites_replayed':sum(leaf)}
    if full:out['full_recomputation']=verify_experiment(ROOT/'g034_results.json')
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true')
    args=p.parse_args();print(json.dumps(check(full=args.full),indent=2,sort_keys=True))

if __name__=='__main__':main()
