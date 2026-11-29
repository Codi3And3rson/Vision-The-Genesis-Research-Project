"""Independent G-017 recomputation, causal controls and archive/source checks."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from genesis_kernel import canonical
from g017_channel import panel,run_protocol,check_absorbing_lemma
from g017_archive import verify as verify_archive
from g017_screen import screen,causal_witness,label_checks

ROOT=Path(__file__).resolve().parent

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def verify(fast=False):
    manifest=json.loads((ROOT/'g017_manifest.json').read_text())
    inherited=manifest['inherited_python_sources']
    if len(inherited)!=44:raise AssertionError('Unexpected inherited source count')
    if inherited['genesis_kernel.py']!='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2':
        raise AssertionError('Wrong original kernel provenance')
    for name,hash_ in inherited.items():
        if sha(ROOT/name)!=hash_:raise AssertionError('Changed inherited source: '+name)
    checks=(ROOT/'SHA256SUMS.txt').read_text().splitlines()
    if not checks:raise AssertionError('No checksums')
    for line in checks:
        expected,name=line.split('  ',1)
        if sha(ROOT/name)!=expected:raise AssertionError('File integrity failed: '+name)
    # Core positive and negative controls recomputed even in fast mode.
    if panel(16)!=json.loads((ROOT/'g017_panel.json').read_text()):
        raise AssertionError('Input-site panel mismatch')
    if run_protocol(pulses=32,capacity=512,trace=True)!=json.loads((ROOT/'g017_32_pulses.json').read_text()):
        raise AssertionError('Long 32-pulse state mismatch')
    if check_absorbing_lemma()!=json.loads((ROOT/'g017_lemma.json').read_text()):
        raise AssertionError('Port-lock cases mismatch')
    cohort_rows=[]
    for name,start in (('g017_exploration.json',0),('g017_holdout.json',2048)):
        saved=json.loads((ROOT/name).read_text())
        fresh=screen(start,8 if fast else 512)
        if fast:
            if saved['rows'][:8]!=fresh['rows']:
                raise AssertionError('Spot-check failed: '+name)
        elif saved!=fresh:
            raise AssertionError('Independent screen mismatch: '+name)
        if manifest['screens'][name]!=saved['counts']:
            raise AssertionError('Manifest screen counts mismatch')
        cohort_rows.append(saved['counts'])
    total={k:sum(x[k] for x in cohort_rows) for k in cohort_rows[0]}
    if (total['trials']!=1024 or total['eligible']!=695 or
        total['two_changes']!=3 or total['three_changes']!=0):
        raise AssertionError('Wrong G-017 search counts')
    witnesses=json.loads((ROOT/'g017_candidate_witnesses.json').read_text())
    for seed in (63,384,2391):
        if witnesses[str(seed)]!=causal_witness(seed):
            raise AssertionError('Witness causal control mismatch')
    positive=[]
    for seed in (63,2391):
        record=witnesses[str(seed)]
        differentials=[r['delta_distinct_from_alternatives'] for r in record['rounds']]
        if differentials!=[True,True,False]:raise AssertionError('Differential two-round response failed')
        if not record['all_delta']['summary']['receiver_survives']:
            raise AssertionError('Receiver was lost')
        positive.append(seed)
    if witnesses['384']['all_delta']['summary']['receiver_survives']:
        raise AssertionError('Excluded candidate should lose anchor')
    labels={seed:label_checks(seed,32)['passed'] for seed in (63,384,2391)}
    if any(value!=32 for value in labels.values()):raise AssertionError('ID sensitivity at witness')
    archive=verify_archive(ROOT/'g017_worlds.sqlite',ROOT/'g017_witness.json')
    if archive!={'verified':True,'worlds':6,'events':334,
                'native_rewrites':210,'external_inputs':59}:
        raise AssertionError('Archive differs')
    return {'verified':True,'full_screen_recomputed':not fast,
            'total_random_worlds':total['trials'], 'eligible':total['eligible'],
            'two_changes':total['two_changes'], 'three_changes':total['three_changes'],
            'surviving_two_response_witnesses':positive,
            'label_checks':sum(labels.values()),
            'controlled_delta_pulses':32,'source_sites_after_32':33,
            'original_python_sources_unchanged':len(inherited),
            'checksums_verified':len(checks),'archive':archive}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('verify',))
    ap.add_argument('--fast',action='store_true');args=ap.parse_args()
    print(canonical(verify(args.fast)))
