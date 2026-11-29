"""Independent G-016 reproduction, inherited source and package integrity checks."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from genesis_kernel import canonical,digest
from g016_port import (relay_experiment,relay_label_checks,port_label_checks,verify_report)
from g016_archive import verify as verify_relay

ROOT=Path(__file__).resolve().parent

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def verify(fast=False):
    report=json.loads((ROOT/'g016_manifest.json').read_text())
    sources=report['inherited_python_sources']
    if len(sources)!=39:raise AssertionError('Missing inherited source inventory')
    for name,expected in sources.items():
        if sha(ROOT/name)!=expected:raise AssertionError('Inherited source changed: '+name)
    if sha(ROOT/'genesis_kernel.py')!='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2':
        raise AssertionError('Founding rewrite laws modified')
    checksum_rows=(ROOT/'SHA256SUMS.txt').read_text().splitlines()
    for line in checksum_rows:
        expected,name=line.split('  ',1)
        if sha(ROOT/name)!=expected:raise AssertionError('Package file hash differs: '+name)
    relay=relay_experiment()
    if not relay['valid_one_use_channel']:raise AssertionError('Relay not a causal token channel')
    archive=verify_relay(ROOT/'g016_relay.sqlite',ROOT/'g016_relay_witness.json')
    if archive['worlds']!=8 or archive['journal_entries']!=27:raise AssertionError('Bad relay archive')
    counts=[]
    for name in ('g016_calibration.json','g016_holdout_a.json','g016_holdout_b.json'):
        if fast:record=json.loads((ROOT/name).read_text())['counts']
        else:record=verify_report(ROOT/name)['counts']
        counts.append(record)
    aggregate={k:sum(r[k] for r in counts) for k in counts[0]}
    if (aggregate['trials']!=1536 or aggregate['any_round']!=22 or
        aggregate['two_consecutive']!=0 or aggregate['three_consecutive']!=0):
        raise AssertionError('Screen does not support reported findings')
    relay_labels=relay_label_checks(64)
    port_labels=port_label_checks(3,3,64)
    if relay_labels['passed']!=192 or port_labels['passed']!=64:
        raise AssertionError('Node-numbering changed observables')
    return {'verified':True,'fast':fast,'trials':aggregate['trials'],
            'one_round':aggregate['any_round'],
            'two_consecutive':aggregate['two_consecutive'],
            'three_consecutive':aggregate['three_consecutive'],
            'relay_label_checks':relay_labels['passed'],
            'receiver_label_checks':port_labels['passed'],
            'archive':archive,'inherited_python_sources_unchanged':len(sources),
            'package_files_hashed':len(checksum_rows)}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['verify']);ap.add_argument('--fast',action='store_true');args=ap.parse_args()
    print(canonical(verify(args.fast)))
