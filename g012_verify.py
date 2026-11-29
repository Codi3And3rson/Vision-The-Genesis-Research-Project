"""G-012: independent recomputation, ablation and event-history verification."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from genesis_kernel import canonical,digest
from genesis_ecology import (EcologyWorld,EcologyArchive,paired_screen,REFERENCE,
                              INPUT,OUTPUT,run_one)
from genesis_bridge import path
from genesis_resilience import apply_intervention,clone
from genesis_invariant import snapshot_assay

PRESERVED=['genesis_kernel.py','genesis_explorer.py','genesis_contact.py',
           'genesis_invariant.py','genesis_bridge.py','g011_causal.py']

def sha_file(name):return hashlib.sha256(Path(name).read_bytes()).hexdigest()

def source_manifest():return {name:sha_file(name) for name in PRESERVED}

def compact_screen(result):
    return {'parameters':result['parameters'],'summary':result['summary'],
            'rows_sha256':[digest(r) for r in result['rows']],
            'positive':[{ 'damage':r['damage'],'seed':r['seed'],'row_digest':digest(r),
                         'treatment_hash':r['treatment']['hash'],
                         'matched_cycles':[s['cycle'] for s in r['treatment']['snapshots'] if s['assay']==REFERENCE],
                         'mixed_rewrites':r['treatment']['final']['mixed_rewrites']}
                        for r in result['rows'] if r['causal_persistent']]}

def save_checked(path, data):
    data={**data,'checksum':digest(data)}
    Path(path).write_text(json.dumps(data,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    return data

def read_checked(path):
    data=json.loads(Path(path).read_text(encoding='utf-8'))
    proof=data.pop('checksum')
    if proof!=digest(data):raise AssertionError('Report checksum invalid: '+str(path))
    return data

def individual_ablation(damage,seed):
    w=EcologyWorld.initialize(damage,seed,resources=8)
    for _ in range(24):w.advance(4)
    base=w.physical.u
    if w.assay()!=REFERENCE:raise AssertionError('Selected witness no longer functional')
    from_material=[n for n,a in w.ancestry.items() if (a&2) and n not in (INPUT[0],OUTPUT[0])]
    critical=[]
    for node in from_material:
        test=apply_intervention(base,{'kind':'remove_node','node':node})
        if snapshot_assay(test,INPUT,OUTPUT,horizon=16)!=REFERENCE:critical.append(node)
    stripped=clone(base)
    for node in from_material:
        if node in stripped.agents:
            stripped=apply_intervention(stripped,{'kind':'remove_node','node':node})
    route=path(base,INPUT[0],OUTPUT[0])
    return {'damage':damage,'seed':seed,'assay_at_end':w.assay(),
            'undamaged_reference':REFERENCE,'active_pairs_at_end':len(base.active_pairs()),
            'mixed_rewrites':w.mixed_rewrites,'contacts':w.physical.contacts,
            'path':[{ 'symbol':base.agents[n], 'ancestry':w.ancestry[n]} for n in route],
            'path_contains_supplied_material':any(w.ancestry[n]&2 for n in route),
            'supplied_nodes_remaining':len(from_material),
            'essential_supplied_nodes':len(critical),
            'ablated_assay':snapshot_assay(stripped,INPUT,OUTPUT,horizon=16),
            'resource_removal_disables_function':snapshot_assay(stripped,INPUT,OUTPUT,horizon=16)!=REFERENCE,
            'state_hash':digest(w.state())}

def relabel_proof(damage,seed,count=16):
    base=EcologyWorld.initialize(damage,seed,resources=8)
    variations=[]
    for i in range(count):
        x=EcologyWorld.from_state(base.state());r=x.relabel(i)
        # Physical port marks and positions, not node IDs, define equivalence.
        equal=True
        for _ in range(24):
            x.advance(4);r.advance(4)
            if (x.physical.structural_signature()!=r.physical.structural_signature()
                or x.assay()!=r.assay() or x.physical.contacts!=r.physical.contacts
                or x.mixed_rewrites!=r.mixed_rewrites):
                equal=False;break
        variations.append(equal)
    return {'damage':damage,'seed':seed,'tested':count,'passed':sum(variations),
            'failures':[i for i,x in enumerate(variations) if not x]}

def sensitivity():
    """Selected-witness controls, explicitly exploratory and not an unbiased sample."""
    results=[]
    for seed in (11,51):
        concentrations=[]
        for number in (4,8,12,16):
            r=run_one(5,seed,resources=number,cycles=24)
            concentrations.append({'count':number,
                    'matching_observations':[s['cycle'] for s in r['snapshots']
                                            if s['assay']==REFERENCE],
                    'mixed_rewrites':r['final']['mixed_rewrites']})
        x=EcologyWorld.initialize(5,seed,resources=8)
        for node,ancestor in x.ancestry.items():
            if ancestor==2:
                symbol=x.physical.u.agents[node]
                if symbol=='gamma':x.physical.u.agents[node]='delta'
                elif symbol=='delta':x.physical.u.agents[node]='gamma'
        x.validate()
        outcome=[]
        for step in range(24):
            x.advance()
            if step+1 in (6,12,18,24):
                outcome.append({'cycle':step+1,'matches':x.assay()==REFERENCE})
        results.append({'seed':seed,'concentrations':concentrations,
                        'gamma_delta_swap_at_fixed_positions':outcome})
    return {'note':'Post-selection sensitivity, not independent replication',
            'rows':results}


def create():
    for name in ('ecology_exploration.json','ecology_holdout.json',
                 'ecology_validation.json','ecology_world.sqlite','ecology_sources.json','ecology_sensitivity.json'):
        if Path(name).exists():raise FileExistsError(name)
    explore=compact_screen(paired_screen(0,64,cycles=24))
    holdout=compact_screen(paired_screen(64,64,cycles=24))
    save_checked('ecology_exploration.json',explore)
    save_checked('ecology_holdout.json',holdout)
    witnesses=[(v['damage'],v['seed']) for v in explore['positive']]
    ablations=[individual_ablation(d,s) for d,s in witnesses]
    relabels=[relabel_proof(d,s) for d,s in witnesses]
    archive=EcologyArchive('ecology_world.sqlite')
    worlds={}
    try:
        for damage,seed in witnesses:
            for kind,opts in [('ecology',{}),('no_resources',{'resources':0}),
                              ('no_contact',{'contact':False}),('stationary',{'mobility':False})]:
                name=f'{kind}_{damage}_{seed}'
                w=EcologyWorld.initialize(damage,seed,**({'resources':8}|opts))
                archive.initialize(name,w)
                for _ in range(24):archive.commit_step(name,w)
                worlds[name]=archive.verify(name)
    finally:archive.close()
    save_checked('ecology_validation.json',{'witnesses':witnesses,'ablations':ablations,
                                              'relabels':relabels,'archives':worlds,
                                              'original_function':REFERENCE})
    save_checked('ecology_sources.json',source_manifest())
    save_checked('ecology_sensitivity.json',sensitivity())
    print('EXPLORATION',canonical(explore['summary']))
    print('HOLDOUT',canonical(holdout['summary']))
    print('SELECTED',canonical(witnesses))
    print('ABLATIONS',canonical([{'damage':x['damage'],'seed':x['seed'],
         'essential_nodes':x['essential_supplied_nodes'],'function_lost':x['resource_removal_disables_function']}
         for x in ablations]))
    print('RELABELLING',canonical(relabels))
    print('ARCHIVES',len(worlds))


def verify(recompute=True):
    for name in ('ecology_exploration','ecology_holdout','ecology_validation','ecology_sources','ecology_sensitivity'):
        doc=read_checked(name+'.json')
        if name=='ecology_sources':
            if doc!=source_manifest():raise AssertionError('Preserved source files changed')
    x=read_checked('ecology_exploration.json');y=read_checked('ecology_holdout.json')
    v=read_checked('ecology_validation.json')
    if recompute:
        for obj in (x,y):
            params=obj['parameters']
            observed=compact_screen(paired_screen(seed_start=params['seed_start'],
                      seed_count=params['seed_count'],damages=tuple(params['damages']),
                      resources=params['resources'],cycles=params['cycles'],
                      rewrites_per_cycle=params['rewrites_per_cycle']))
            if observed!=obj:raise AssertionError('Screen recomputation mismatch')
        if [individual_ablation(d,s) for d,s in v['witnesses']]!=v['ablations']:
            raise AssertionError('Ablation evidence not reproducible')
        if sensitivity()!=read_checked('ecology_sensitivity.json'):
            raise AssertionError('Sensitivity checks differ from recomputation')
        if [relabel_proof(d,s) for d,s in v['witnesses']]!=v['relabels']:
            raise AssertionError('ID relabeling evidence not reproducible')
    a=EcologyArchive('ecology_world.sqlite')
    try:verified={n:a.verify(n) for n in v['archives']}
    finally:a.close()
    if verified!=v['archives']:raise AssertionError('History verifier mismatch')
    if v['original_function']!=REFERENCE:raise AssertionError('Reference function changed')
    return {'verified':True,'recomputed':recompute,'trials':x['summary']['trials']+y['summary']['trials'],
            'strict_persistent_results':x['summary']['persistent_function_with_controls']+
                 y['summary']['persistent_function_with_controls'],
            'archive_worlds':len(verified)}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['experiment','verify']);
    p.add_argument('--no-recompute',action='store_true');args=p.parse_args()
    if args.command=='experiment':create()
    else:print('VERIFIED',canonical(verify(recompute=not args.no_recompute)))
