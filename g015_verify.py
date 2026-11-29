"""Independent regeneration and integrity verification for G-015.

Use --fast to skip regenerating 1,024 four-round paired trials; all other
independent replay, integrity, and label equivariance checks still run.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from genesis_kernel import canonical,digest
from g015_live import verify_report,label_checks
from g015_archive import verify as verify_archive

ORIGINAL_KERNEL_SHA='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'

def file_sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def verify(*, fast=False, manifest='g015_manifest.json'):
    m=json.loads(Path(manifest).read_text())
    for file,sha in m['files'].items():
        if file_sha(file)!=sha:raise AssertionError('Research source/evidence hash mismatch: '+file)
    if file_sha('genesis_kernel.py')!=ORIGINAL_KERNEL_SHA:
        raise AssertionError('Founding physics has changed')
    ledger=Path('SOURCE_INTEGRITY_0_15.txt').read_text().splitlines()
    inherited=0
    for row in ledger:
        if not row or row.startswith('#'):continue
        sha,name,*rest=row.split()
        if file_sha(name)!=sha:raise AssertionError('Inherited source differs: '+name)
        inherited+=1
    if inherited!=34:raise AssertionError('Incomplete inherited source ledger')
    a=json.loads(Path('g015_exploration.json').read_text())
    b=json.loads(Path('g015_holdout.json').read_text())
    c=json.loads(Path('g015_confirmatory.json').read_text())
    assert a['counts']['trials']==512 and b['counts']['trials']==512 and c['counts']['trials']==512
    counts={key:a['counts'][key]+b['counts'][key]+c['counts'][key] for key in a['counts']}
    if counts['two_consecutive']!=7 or counts['three_consecutive']!=0 or counts['all_four']!=0:
        raise AssertionError('Incorrect G-015 aggregate')
    if not fast:
        verify_report('g015_exploration.json')
        verify_report('g015_holdout.json')
        verify_report('g015_confirmatory.json')
    labels={'exploration':label_checks(1,1,count=64),'holdout':label_checks(1,625,count=64),
            'confirmatory':label_checks(1,1076,count=64)}
    if any(item['passed']!=64 for item in labels.values()):
        raise AssertionError('Output events depend on arbitrary node identifiers')
    archive=verify_archive('g015_world.sqlite','g015_witness.json')
    if archive['causal_rounds']!=[True,True,False,False]:
        raise AssertionError('Live witness no longer matches claims')
    return {'verified':True,'fast':fast,'trials':counts['trials'],
            'two_consecutive':counts['two_consecutive'],
            'three_consecutive':counts['three_consecutive'],
            'any_live_causal':counts['any_live_causal'],
            'label_checks':sum(item['passed'] for item in labels.values()),
            'inherited_python_sources_unchanged':inherited,
            'archive':archive}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['verify']);p.add_argument('--fast',action='store_true');a=p.parse_args()
    print(canonical(verify(fast=a.fast)))
