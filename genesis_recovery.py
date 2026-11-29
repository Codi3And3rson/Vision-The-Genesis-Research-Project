"""GENESIS G-005: functional loss, native-law recovery search, and connectivity audit.

This is a RESEARCH HARNESS, not an organism or a repair algorithm. The host
constructs trial resource nets and applies ONE deliberate deletion; thereafter
only genesis_kernel.Universe.rewrite changes the graph. The original six laws
are never modified. A matching readout may be redundant routing/delayed action,
NOT demonstrated self-maintenance or neural life.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

from genesis_explorer import random_net
from genesis_functional import PROBES, available_ports, profile, response_map, viable
from genesis_kernel import ARITY, Universe, UniverseArchive, canonical, digest
from genesis_resilience import advance, apply_intervention, clone

CRITICAL_NODE = 3
INP = (4, 0)
OUT = (5, 1)
CHECKPOINTS = (0, 1, 2, 4, 8, 12, 16)


def components(world: Universe) -> list[list[int]]:
    unseen = set(world.agents)
    result = []
    while unseen:
        root = min(unseen)
        seen = {root}
        queue = [root]
        for node in queue:
            for port in range(ARITY[world.agents[node]] + 1):
                other = world.wires.get((node, port))
                if other and other[0] not in seen:
                    seen.add(other[0])
                    queue.append(other[0])
        result.append(sorted(seen))
        unseen.difference_update(seen)
    return result


def connected(world: Universe, a: int, b: int) -> bool:
    return any(a in c and b in c for c in components(world))


def load_source(path: str | Path) -> tuple[Universe, dict]:
    document = json.loads(Path(path).read_text(encoding='utf-8'))
    if document.get('manifest_hash') != digest({k: v for k, v in document.items() if k != 'manifest_hash'}):
        raise AssertionError('Input G-004 manifest checksum mismatch')
    if document['selected'] != {'seed': 121, 'input': [4, 0], 'output': [5, 1]}:
        raise AssertionError('Unexpected source configuration')
    world = Universe.from_state(document['initial_state'])
    if CRITICAL_NODE not in world.agents or not connected(world, INP[0], OUT[0]):
        raise AssertionError('Expected critical connected source')
    return world, document


def connectivity_theorem_check(world: Universe, *, horizon: int, scheduler: str,
                               seed: int = 0) -> dict[str, Any]:
    """Empirical invariant test: native rewrites never merge independent origins.

    Each initial connected component is assigned a unique origin. New nodes
    inherit the component origin of the consumed pair. This check independently
    walks resulting components and rejects mixing of earlier origins.
    """
    u = clone(world)
    origin_components = components(u)
    labels = {n: i for i, comp in enumerate(origin_components) for n in comp}
    rng = random.Random(seed)
    steps = 0
    while steps < horizon and u.active_pairs() and u.fuel:
        before = set(u.agents)
        pairs = u.active_pairs()
        pair = pairs[0] if scheduler == 'min' else (pairs[-1] if scheduler == 'max' else rng.choice(pairs))
        a, b = pair
        if labels[a] != labels[b]:
            raise AssertionError('Active pair straddled independent origins')
        label = labels[a]
        try:
            u.rewrite(a, b)
        except RuntimeError as exc:
            if 'capacity' in str(exc) or 'slots' in str(exc):
                break
            raise
        after = set(u.agents)
        for n in before - after:
            del labels[n]
        for n in after - before:
            labels[n] = label
        for comp in components(u):
            if len({labels[n] for n in comp}) != 1:
                raise AssertionError('Two separate component origins merged')
        steps += 1
    return {'steps_verified': steps, 'initial_components': len(origin_components),
            'final_components': len(components(u)), 'final_agents': len(u.agents), 'scheduler': scheduler,
            'final_state_hash': digest(u.state())}


def grow_reservoir(base: Universe, *, seed: int, two_sided: bool) -> tuple[Universe, dict[str, Any]]:
    """Attach seeded ordinary combinator graph BEFORE deletion.

    Two-sided attachment forms a pre-existing bypass across the articulation
    point. One-sided attachment does not. Neither is a post-loss repair action.
    """
    u = clone(base)
    # More room for independent resource structures, no change to laws.
    u.capacity = 256
    u.fuel = 600
    n = 4 + seed % 3
    # Choose a reservoir with two free ports in the SAME connected component.
    # Otherwise the supposed two-sided bridge might not actually bridge anything.
    res = None
    eligible = []
    attempts = 0
    for attempts in range(1, 51):
        trial = random_net(10000 + seed * 53 + attempts, n_agents=n, capacity=32,
                           fuel=600, open_probability=0.48)
        free = available_ports(trial)
        pairs = [(a,b) for i,a in enumerate(free) for b in free[i+1:]
                 if connected(trial,a[0],b[0])]
        if free and (not two_sided or pairs):
            res = trial
            eligible = pairs
            break
    if res is None:
        raise RuntimeError('No eligible reservoir within the declared generator budget')
    remap = {id_: u.new_agent(symbol) for id_, symbol in sorted(res.agents.items())}
    for a, b in res.wires.items():
        if a < b:
            u.connect((remap[a[0]], a[1]), (remap[b[0]], b[1]))
    rng = random.Random(seed ^ 0x105)
    if two_sided:
        xa, xb = rng.choice(eligible)
        resources = [(remap[xa[0]],xa[1]),(remap[xb[0]],xb[1])]
    else:
        p = rng.choice(available_ports(res))
        resources = [(remap[p[0]],p[1])]
    bridges = [((4, 2), resources[0])]
    if two_sided:
        bridges.append(((6, 0), resources[1]))
    for base_port, res_port in bridges:
        u.connect(base_port, res_port)
    u.validate()
    if two_sided and not connected(apply_intervention(u, {'kind':'remove_node','node':CRITICAL_NODE}), INP[0], OUT[0]):
        raise AssertionError('A selected two-sided resource did not provide a real bypass')
    return u, {'seed':seed, 'nodes_added':n, 'generator_attempts':attempts,
               'links': [[list(x),list(y)] for x,y in bridges],
               'prewired_bypass': two_sided}


def safe_assay(u: Universe, steps: int = 24, scheduler: str = 'min') -> tuple[str, ...] | None:
    if INP not in available_ports(u) or OUT not in available_ports(u):
        return None
    try:
        probes = response_map(u, INP, OUT, steps=steps, scheduler=scheduler)
    except (RuntimeError, ValueError):
        return None
    if any(probes[p]['stop'] in ('fuel_exhausted','capacity_limited') for p in PROBES):
        return None
    return profile(probes)


def is_original_function(signature: tuple[str, ...] | None) -> bool:
    # Reference output mapping is intentionally predeclared from G-004.
    if signature is None:
        return False
    values = [json.loads(s) for s in signature]
    return (values[0][0] == 'present' and values[1][0] == 'present' and values[2][0] == 'lost')


def paired_trial(base: Universe, *, seed: int, two_sided: bool,
                 scheduler: str = 'min', steps: int = 24) -> dict[str, Any]:
    enhanced, descriptor = grow_reservoir(base,seed=seed,two_sided=two_sided)
    intact = clone(enhanced)
    damaged = apply_intervention(enhanced, {'kind':'remove_node','node':CRITICAL_NODE})
    traces = []
    rng_i = random.Random(seed * 11 + 1)
    rng_d = random.Random(seed * 11 + 1)
    for desired in CHECKPOINTS:
        # Independent time position in each branch (native rewrites only).
        for target, rng in ((intact,rng_i),(damaged,rng_d)):
            while target.tick < enhanced.tick + desired and target.active_pairs() and target.fuel:
                try:
                    advance(target,scheduler,rng)
                except RuntimeError as exc:
                    if 'capacity' in str(exc) or 'slots' in str(exc):
                        break
                    raise
        control_sig = safe_assay(intact,steps=steps,scheduler=scheduler)
        damaged_sig = safe_assay(damaged,steps=steps,scheduler=scheduler)
        traces.append({'step':desired,'control':list(control_sig) if control_sig else None,
                       'damaged':list(damaged_sig) if damaged_sig else None,
                       'control_functional':is_original_function(control_sig),
                       'damaged_functional':is_original_function(damaged_sig),
                       'control_output_alive': OUT[0] in intact.agents,
                       'damaged_output_alive': OUT[0] in damaged.agents,
                       'damaged_components':len(components(damaged)),
                       'damaged_input_output_connected': (INP[0] in damaged.agents and
                                                         OUT[0] in damaged.agents and
                                                         connected(damaged,INP[0],OUT[0]))})
    # Evidence needed to discuss recovery: a functioning augmented control,
    # immediate failure after deleting critical node, and >=2 later assays
    # where the damaged branch reacquires the G-004 task while control retains it.
    lost_at_start = traces[0]['control_functional'] and not traces[0]['damaged_functional']
    recovered = [tr['step'] for tr in traces[1:] if tr['control_functional'] and tr['damaged_functional']]
    stable_recovery = any(b > a for a,b in zip(recovered,recovered[1:]))
    return {'resource':descriptor,'scheduler':scheduler,'initial_loss_demonstrated':bool(lost_at_start),
            'later_functional_matches':recovered,'candidate_delayed_compensation':bool(lost_at_start and stable_recovery),
            'trace':traces, 'initial_intact_state_hash':digest(enhanced.state()),
            'initial_damaged_state_hash':digest(apply_intervention(enhanced,{'kind':'remove_node','node':CRITICAL_NODE}).state()),
            'final_damaged_state_hash':digest(damaged.state())}


def no_reservoir_control(base: Universe, steps:int=24) -> dict[str, Any]:
    before = safe_assay(base,steps)
    damaged = apply_intervention(base,{'kind':'remove_node','node':CRITICAL_NODE})
    after = safe_assay(damaged,steps)
    return {'initial_function': is_original_function(before),
            'loss_verified': is_original_function(before) and not is_original_function(after),
            'connected_before':connected(base,INP[0],OUT[0]),
            'connected_after':connected(damaged,INP[0],OUT[0]),
            'components_after':components(damaged),
            'original_profile':list(before) if before else None,
            'damaged_profile':list(after) if after else None}


def produce_report(base: Universe, source:dict, trials:int=48, steps:int=24) -> dict[str, Any]:
    stats=Counter()
    records=[]
    for two_sided in (False,True):
        for seed in range(trials):
            result=paired_trial(base,seed=seed,two_sided=two_sided,steps=steps)
            records.append(result)
            key='bridge' if two_sided else 'one_sided'
            stats[key+'_trials']+=1
            stats[key+'_control_functional_at_start']+=int(result['trace'][0]['control_functional'])
            stats[key+'_loss_at_start']+=int(result['initial_loss_demonstrated'])
            stats[key+'_delayed_compensation_candidates']+=int(result['candidate_delayed_compensation'])
    # Independently audit non-merger invariants across random multi-component nets.
    audit=[]
    for seed in range(32):
        world=random_net(seed+20000,n_agents=6,open_probability=0.35,capacity=256,fuel=400)
        other=random_net(seed+30000,n_agents=4,open_probability=0.45,capacity=64,fuel=400)
        for n,sym in other.agents.items():
            world.agents[n+1000]=sym
        for a,b in other.wires.items():
            world.wires[(a[0]+1000,a[1])]=(b[0]+1000,b[1])
        world.next_id=1005
        world.validate()
        for scheduler in ('min','max','random'):
            audit.append(connectivity_theorem_check(world,horizon=80,scheduler=scheduler,seed=seed))
    result={'experiment':'GENESIS G-005 / Native graph rewriting functional recovery feasibility',
            'physics':'UNCHANGED three interaction-combinator agents, original six local rewrite rules',
            'protocol':'Externally attach a seeded finite resource net BEFORE critical node deletion; all subsequent changes are original local rewrites; assess same original G-004 function on independent probe copies at discrete checkpoints.',
            'source_g004_manifest_hash':source['manifest_hash'],'source_g004_state_hash':digest(base.state()),
            'critical_node':CRITICAL_NODE,'interface':{'input':list(INP),'output':list(OUT)},
            'precommitted_checkpoints':list(CHECKPOINTS),'parameters':{'trials_per_group':trials,'steps_per_probe':steps},
            'no_reservoir_control':no_reservoir_control(base,steps),
            'summary':dict(sorted(stats.items())), 'records':records,
            'component_nonmerger_audit':{'world_scheduler_trials':len(audit),'verified':all(x['steps_verified']>=0 for x in audit),
                                         'total_native_rewrites_checked':sum(x['steps_verified'] for x in audit),
                                         'sample':audit[:4]},
            'limitations':['A finite search cannot prove that no alternative configuration can achieve recovery.',
                           'Pure local graph rewrites cannot create edges between previously disconnected components; this is a topology-level property of the specified rules.',
                           'Prewiring a two-sided resource graph is an externally supplied bypass, not spontaneous encounter, repair, metabolism or life.',
                           'Delayed reappearance of the observed readout does not establish reconstruction of a deleted component or autonomous intent.',
                           'Original G-004 task is a destructive port-presence readout, not a general reusable computational task.',
                           'Initial nets and interventions are research-engineered, not spontaneous organisms.']}
    result['manifest_hash']=digest(result)
    return result



def archive_witnesses(base: Universe, path: str | Path) -> dict[str,Any]:
    if Path(path).exists():
        raise FileExistsError('Archive already exists; refusing overwrite')
    out = {}
    with UniverseArchive(path) as archive:
        for label, parent in [('no-resource',base),
                              ('one-sided',grow_reservoir(base,seed=0,two_sided=False)[0]),
                              ('prebridged',grow_reservoir(base,seed=0,two_sided=True)[0])]:
            injured = apply_intervention(parent,{'kind':'remove_node','node':CRITICAL_NODE})
            world_name = 'damaged-' + label
            archive.initialize(world_name, injured)
            active = archive.load(world_name)
            for _ in range(16):
                if not active.active_pairs() or not active.fuel:
                    break
                try:
                    action=advance(active,'min',random.Random(0))
                except RuntimeError as e:
                    if 'capacity' in str(e) or 'slots' in str(e):
                        break
                    raise
                if action is None:
                    break
                archive.commit_step(world_name,active,action)
            out[world_name] = {'initial_state_hash':digest(injured.state()),
                               'verified_history':archive.verify(world_name)}
    return out


def verify_witnesses(base: Universe, report: dict, path: str | Path) -> None:
    if 'archive_verification' not in report:
        raise AssertionError('Missing archived histories')
    with UniverseArchive(path) as archive:
        for label, parent in [('no-resource',base),
                              ('one-sided',grow_reservoir(base,seed=0,two_sided=False)[0]),
                              ('prebridged',grow_reservoir(base,seed=0,two_sided=True)[0])]:
            name='damaged-'+label
            expected=report['archive_verification'][name]
            injured=apply_intervention(parent,{'kind':'remove_node','node':CRITICAL_NODE})
            initial_hash=digest(injured.state())
            stored=archive.db.execute('SELECT state_hash FROM events WHERE name=? AND seq=0',(name,)).fetchone()
            if stored is None or stored[0] != initial_hash or expected['initial_state_hash'] != initial_hash:
                raise AssertionError('External intervention provenance mismatch')
            if archive.verify(name) != expected['verified_history']:
                raise AssertionError('Archived native rewrite history mismatch')

def verify_report(report: dict, source_path: str | Path, archive_path: str | Path) -> dict[str, Any]:
    mh = report.get('manifest_hash')
    if mh != digest({k:v for k,v in report.items() if k!='manifest_hash'}):
        raise AssertionError('G-005 report was modified')
    base,source=load_source(source_path)
    if digest(base.state())!=report['source_g004_state_hash'] or source['manifest_hash']!=report['source_g004_manifest_hash']:
        raise AssertionError('Source changed')
    trials=report['parameters']['trials_per_group']
    steps=report['parameters']['steps_per_probe']
    expected=produce_report(base,source,trials,steps)
    for key in expected:
        if key == 'manifest_hash':
            continue
        if expected[key] != report.get(key):
            raise AssertionError('Independent replay differs from report in '+key)
    verify_witnesses(base,report,archive_path)
    return {'verified':True,'archived_branches':len(report['archive_verification']),
            'records':len(report['records']),
            'audit_steps':report['component_nonmerger_audit']['total_native_rewrites_checked'],
            'manifest_hash':mh}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['experiment','verify'])
    p.add_argument('--source',default='functional_report.json')
    p.add_argument('--report',default='recovery_report.json')
    p.add_argument('--db',default='recovery_world.sqlite')
    p.add_argument('--trials',type=int,default=48)
    p.add_argument('--steps',type=int,default=24)
    args=p.parse_args()
    if args.command=='experiment':
        if args.trials<1 or args.steps<1:raise ValueError('Positive budgets required')
        if Path(args.report).exists() or Path(args.db).exists():raise FileExistsError('Research artifact already exists; refusing overwrite')
        base,source=load_source(args.source)
        r=produce_report(base,source,args.trials,args.steps)
        r['archive_verification']=archive_witnesses(base,args.db)
        r['manifest_hash']=digest({k:v for k,v in r.items() if k!='manifest_hash'})
        Path(args.report).write_text(json.dumps(r,indent=2,sort_keys=True)+'\n',encoding='utf-8')
        print('SUMMARY',canonical(r['summary']))
        print('NONMERGER_AUDIT',canonical({'world_scheduler_trials':r['component_nonmerger_audit']['world_scheduler_trials'],
                                             'total_native_rewrites_checked':r['component_nonmerger_audit']['total_native_rewrites_checked']}))
        print('ARCHIVE_VERIFY',canonical(r['archive_verification']))
        print('REPORT',args.report)
    else:
        r=json.loads(Path(args.report).read_text(encoding='utf-8'))
        print('VERIFY',canonical(verify_report(r,args.source,args.db)))

if __name__=='__main__':main()
