"""G-019 independent integrity and numerical recomputation of all declared cohorts."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from g019_screen import screen
from g019_targeted import search as target_search
from g019_mutation_explore import search as prior_mutation_search
from g019_invariants import sample
from g019_archive import replay

ROOT=Path(__file__).resolve().parent
SCREENS=[('g019_screen_9.json',36000,2048,9),('g019_screen_13.json',36000,2048,13),
         ('g019_screen_17.json',36000,2048,17),('g019_screen_21.json',36000,2048,21),
         ('g019_holdout_13.json',50000,2048,13),('g019_holdout_21.json',50000,2048,21)]

def file_hash(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(131072),b''):h.update(block)
    return h.hexdigest()

def create_manifests(baseline=None):
    if baseline is not None:
        prev=Path(baseline)
        pyfiles=sorted(p.name for p in prev.glob('*.py'))
        digests={p:file_hash(prev/p) for p in pyfiles}
        for p,h in digests.items():assert file_hash(ROOT/p)==h
        (ROOT/'g019_inherited_py.json').write_text(json.dumps({'prior_release':'G-018','sha256':digests},indent=2,sort_keys=True)+'\n')
    files={p.name:file_hash(p) for p in ROOT.iterdir() if p.is_file() and p.name!='g019_file_manifest.json' and p.suffix!='.zip' and not p.name.startswith('.')} 
    (ROOT/'g019_file_manifest.json').write_text(json.dumps({'algorithm':'SHA-256','files':files},indent=2,sort_keys=True)+'\n')
    return len(files)

def verify_source():
    refs=json.loads((ROOT/'g019_inherited_py.json').read_text())['sha256']
    assert all(file_hash(ROOT/name)==value for name,value in refs.items())
    assert refs['genesis_kernel.py']=='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'
    return len(refs)

def verify_files():
    refs=json.loads((ROOT/'g019_file_manifest.json').read_text())['files']
    assert all(file_hash(ROOT/name)==v for name,v in refs.items())
    return len(refs)

def verify(*,full=False,include_mutations=False):
    summary={'inherited_python_verified':verify_source(),'files_verified':verify_files(),
             'event_archive':replay(json.loads((ROOT/'g019_event_archive.json').read_text()))}
    invariant=json.loads((ROOT/'g019_invariant_results.json').read_text())
    assert invariant==sample(worlds=1024)
    summary['invariant_rewrites']=invariant['native_rewrites'];summary['absorbing_port_checks']=invariant['receiver_port_absorption_checks']
    totals={'generated':0,'eligible':0,'four_responses':0,'five_responses':0,'seven_responses':0}
    for name,start,n,size in SCREENS:
        expected=json.loads((ROOT/name).read_text())
        if full:
            actual=screen(start=start,n=n,size=size,rounds=7)
            assert expected==actual, name
        c=expected['counts'];totals['generated']+=n;totals['eligible']+=c['eligible']
        for label in ('four_responses','five_responses','seven_responses'):
            totals[label]+=c.get(label,0)
        assert n==expected['parameters']['n']
        assert all(x['streak']<5 for x in expected['rows'])
    assert totals['generated']==12288 and totals['four_responses']==2 and totals['five_responses']==0
    summary['screens']=totals
    if include_mutations:
        assert json.loads((ROOT/'g019_targeted.json').read_text())==target_search(iterations=12000)
        assert json.loads((ROOT/'g019_mutations.json').read_text())==prior_mutation_search(iterations=4500)
        summary['mutations_recomputed']=True
    else:
        for filename in ('g019_targeted.json','g019_mutations.json'):
            assert json.loads((ROOT/filename).read_text())
    summary['screens_recomputed']=full
    return summary

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=['manifest','verify']);ap.add_argument('--baseline',default=None)
    ap.add_argument('--full',action='store_true');ap.add_argument('--include-mutations',action='store_true');args=ap.parse_args()
    if args.action=='manifest':print({'file_checksums':create_manifests(args.baseline)})
    else:print(json.dumps(verify(full=args.full,include_mutations=args.include_mutations),sort_keys=True,indent=2))
