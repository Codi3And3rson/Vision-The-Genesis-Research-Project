"""Seed 0.20 independent verifier. No source edits; reruns saved experiments."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from genesis_kernel import digest
from g020_archive import replay
from g020_lab import screen, search_mutations, nonabsorbing_step_audit
from g020_sequences import selected_search

HERE=Path(__file__).resolve().parent
KERNEL_SHA256='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'


def read(name):return json.loads((HERE/name).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def verify(full=False,include_mutations=False,checksums=True):
    assert sha(HERE/'genesis_kernel.py')==KERNEL_SHA256, 'founding physics modified'
    inherited=read('g020_inherited_py.json')
    assert len(inherited)==62
    for name,expected in inherited.items():assert sha(HERE/name)==expected,('inherited code changed',name)
    archive_stats=replay(read('g020_archive.json'))
    audit=nonabsorbing_step_audit(worlds=1024,seed=710020)
    assert audit==read('g020_port_audit.json')
    assert audit['violations']==[]
    seq=selected_search()
    assert seq==read('g020_sequences.json')
    out={'inherited_python_files':len(inherited),'archive':archive_stats,'native_audit':audit['counts'],
         'sequence_searches':len(seq['rows']),'complete_screen_recomputed':False,'mutations_recomputed':False}
    if full:
        cohorts=((75000,1024,17,'g020_exploration_17.json'),(77000,1024,21,'g020_exploration_21.json'),
                 (79000,1024,25,'g020_exploration_25.json'),(85000,1024,13,'g020_holdout_13.json'),
                 (87000,1024,21,'g020_holdout_21.json'))
        total=0; maxstreak=0
        for start,n,size,path in cohorts:
            actual=screen(start=start,n=n,size=size)
            assert actual==read(path),('cohort mismatch',path)
            total+=n
            maxstreak=max(maxstreak,max((int(k.split('_')[1]) for k,v in actual['counts'].items() if k.startswith('streak_') and v),default=0))
        out['complete_screen_recomputed']=True
        out['screen_worlds']=total
        out['maximum_streak_screened']=maxstreak
    if include_mutations:
        attempts=0;tested=0
        for index,size,seed in ((37726,13,20261122),(50574,21,20261123)):
            actual=search_mutations(index=index,size=size,attempts=7000,seed=seed)
            assert actual==read(f'g020_mutation_{index}.json'),('mutation mismatch',index)
            attempts+=actual['parameters']['attempts'];tested+=actual['evaluated']
        out['mutations_recomputed']=True
        out['mutation_attempts']=attempts
        out['mutation_valid']=tested
    if checksums:
        manifest=read('g020_manifest.json')
        for file,expected in manifest.items():assert sha(HERE/file)==expected,('checksum mismatch',file)
        out['package_checksums']=len(manifest)
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=('verify',))
    p.add_argument('--full',action='store_true');p.add_argument('--include-mutations',action='store_true')
    p.add_argument('--skip-checksums',action='store_true');a=p.parse_args()
    print(json.dumps(verify(full=a.full,include_mutations=a.include_mutations,checksums=not a.skip_checksums),indent=2,sort_keys=True))
