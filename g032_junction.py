"""G-032: time-localized native junction ablations and bounded structural graft search.

The six original interaction-combinator rules remain untouched. All contact,
packet preparation, and severed-wire counterfactuals are labeled HOST actions.
A post-decoding latch dependency is not equated with decoded-output control.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path

from genesis_kernel import Universe, digest
from g016_port import token
from g019_invariants import port_class
from g028_handoff import retained
from g029_release import DOCK, update_positions, positions_state, available_dock
from g030_coupling import sever
from g031_convergence import make_design

ROOT=Path(__file__).resolve().parent
SYMBOLS=('gamma','delta')
DESIGNS={
    'two_port':(4,((2,2),(3,2)),('gamma','delta'),2),
    'other_release':(5,((2,1),(6,1)),('delta','gamma'),2),
}


def instantiate(key, *, relabel_seed=None):
    i,taps,caps,observed=DESIGNS[key]
    return (*make_design(retained()[i],taps,caps,relabel_seed=relabel_seed),observed)


def execute(key, symbol, intervention='none', *, relabel_seed=None,
            scheduler='min',schedule_seed=0, trace=False, initial_override=None):
    """Apply host ablation only at the first native step after output changes
    at which the original cap_b is in an active pair and gate remains locked.

    Intervention='receiver' severs observed port; 'junction' severs the cap_b
    active-principal wire. Output changes can occur BEFORE or AFTER release,
    so 'window_exists' is recorded rather than assumed.
    """
    if key not in DESIGNS or symbol not in SYMBOLS:
        raise ValueError('Unknown design or input')
    if intervention not in ('none','junction','receiver','cap_a'):
        raise ValueError('Unknown intervention')
    if scheduler not in ('min','max','random'):
        raise ValueError('Unknown scheduler')
    u,loc,roles,observed=instantiate(key,relabel_seed=relabel_seed)
    if initial_override is not None:
        u=Universe.from_state(initial_override)
        assert set(u.agents)==set(loc)
        assert roles['receiver'] in u.agents
    r=roles['receiver'];p=roles['payload'];n=roles['next_gate']
    cap_a=roles['cap_a'];cap_b=roles['cap_b']
    before=token(u,(r,observed))
    first=u.state();first_loc=positions_state(loc)
    if u.active_pairs() or (n,0) not in u.wires or available_dock(u,loc)!=[roles['head']]:
        raise ValueError('Invalid dormant initial design')
    # Host supplies the payload and places the carrier at the fixed dock.
    u.agents[p]=symbol
    prepared=u.state()
    loc[roles['carrier']]=DOCK
    u.connect((roles['carrier'],0),(roles['head'],0))
    attached=u.state();attached_loc=positions_state(loc)
    assert token(u,(r,observed))==before
    assert (n,0) in u.wires
    rng=random.Random(schedule_seed)
    events=[];native=0;changed_step=None;release_step=None
    window_exists=False;intervention_effective=False;cut_peer=None
    for _ in range(100):
        current=token(u,(r,observed))
        if changed_step is None and current!=before:
            changed_step=native
        cap_pair_peer=u.wires.get((cap_b,0))
        cap_ready=(cap_b in u.agents and cap_pair_peer is not None and cap_pair_peer[1]==0
                   and cap_pair_peer[0] in u.agents)
        still_locked=n in u.agents and (n,0) in u.wires
        if not window_exists and changed_step is not None and still_locked and cap_ready:
            window_exists=True
            if intervention!='none':
                target={'junction':(cap_b,0),'receiver':(r,observed),'cap_a':(cap_a,0)}[intervention]
                cut_peer=sever(u,target)
                intervention_effective=cut_peer is not None
                if trace:
                    events.append({'kind':'host_ablation','target':list(target),
                      'peer':list(cut_peer) if cut_peer is not None else None,
                      'effective':intervention_effective,'hash':digest(u.state()),
                      'locations_hash':digest(positions_state(loc))})
        pairs=u.active_pairs()
        if not pairs: break
        pair=pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max' else rng.choice(pairs)
        pre=set(u.agents)
        rule=u.rewrite(*pair);native+=1
        update_positions(loc,u,pre,pair)
        if trace:
            events.append({'kind':'native_rewrite','pair':list(pair),'rule':rule,
                           'hash':digest(u.state()),'locations_hash':digest(positions_state(loc))})
        if release_step is None and n in u.agents and (n,0) not in u.wires:
            release_step=native
    else: raise RuntimeError('Native rewrite horizon exceeded')
    if changed_step is None and token(u,(r,observed))!=before:
        changed_step=native
    released=n in u.agents and (n,0) not in u.wires
    after=token(u,(r,observed))
    result={
       'design':key,'symbol':symbol,'intervention':intervention,
       'before':before,'after':after,'observed_port':observed,
       'readout_changed':after!=before,
       'receiver_survives':r in u.agents,
       'readout_mutable':r in u.agents and port_class(u,r,observed)=='mutable_auxiliary',
       'other_port_mutable':r in u.agents and port_class(u,r,3-observed)=='mutable_auxiliary',
       'released':released,'successor_survives':n in u.agents,
       'window_exists':window_exists,'intervention_effective':intervention_effective,
       'first_change_step':changed_step,'release_step':release_step,
       'native_rewrites':native,'quiescent':not u.active_pairs(),
       'initial_hash':digest(first),'prepared_hash':digest(prepared),
       'attached_hash':digest(attached),'final_hash':digest(u.state()),
       'roles':roles,
    }
    if trace:
        result.update({'initial_state':first,'initial_locations':first_loc,
            'prepared_state':prepared,'attached_state':attached,
            'attached_locations':attached_loc,'final_state':u.state(),
            'final_locations':positions_state(loc),'events':events})
    return result


def replay(x):
    """Replay recorded native transforms and explicitly tagged host interventions."""
    u=Universe.from_state(x['initial_state']);roles=x['roles']
    loc={int(n):tuple(v) for n,v in x['initial_locations']}
    r=roles['receiver'];obs=x['observed_port'];p=roles['payload']
    assert digest(u.state())==x['initial_hash']
    u.agents[p]=x['symbol']
    assert u.state()==x['prepared_state']
    loc[roles['carrier']]=DOCK
    u.connect((roles['carrier'],0),(roles['head'],0))
    assert u.state()==x['attached_state']
    assert positions_state(loc)==x['attached_locations']
    count=0; cuts=0
    for event in x['events']:
        if event['kind']=='native_rewrite':
            pair=tuple(event['pair'])
            previous=set(u.agents)
            assert u.rewrite(*pair)==event['rule']
            update_positions(loc,u,previous,pair)
            count+=1
        elif event['kind']=='host_ablation':
            peer=sever(u,tuple(event['target']))
            assert (list(peer) if peer else None)==event['peer']
            assert (peer is not None)==event['effective']
            cuts+=1
        else:raise AssertionError('Unknown event type')
        assert digest(u.state())==event['hash']
        assert digest(positions_state(loc))==event['locations_hash']
    assert u.state()==x['final_state']
    assert positions_state(loc)==x['final_locations']
    assert digest(u.state())==x['final_hash']
    assert token(u,(r,obs))==x['after']
    return count,cuts


def critical_junction():
    records={}
    for key in DESIGNS:
        records[key]={}
        for sym in SYMBOLS:
            records[key][sym]={v:execute(key,sym,v,trace=True)
                  for v in ('none','junction','receiver','cap_a')}
    selected=records['two_port']
    for sym in SYMBOLS:
        a=selected[sym]
        assert a['none']['released'] and a['none']['window_exists']
        assert a['junction']['intervention_effective'] and not a['junction']['released']
        assert a['receiver']['intervention_effective'] and a['receiver']['released']
    return records


def robustness(relabels=48,random_seeds=8):
    stats=Counter();samples=[]
    # Relabeling changes the arbitrary min-node scheduler; measure actual causal
    # window rather than silently choosing a more favorable ordering.
    for i in range(relabels):
        for sym in SYMBOLS:
            base=execute('two_port',sym,relabel_seed=i)
            stats['relabel_arms']+=1
            if base['window_exists']:
                stats['relabel_window_arms']+=1
                cut=execute('two_port',sym,'junction',relabel_seed=i)
                out=execute('two_port',sym,'receiver',relabel_seed=i)
                if not cut['released'] and out['released']:
                    stats['relabel_causal_pass']+=1
            elif len(samples)<5:
                samples.append({'relabel_seed':i,'symbol':sym,'reason':'no postdecoded prerelease window'})
    for sched,sd in [('min',0),('max',0)]+[('random',i) for i in range(random_seeds)]:
        for sym in SYMBOLS:
            x=execute('two_port',sym,scheduler=sched,schedule_seed=sd)
            stats['schedule_arms']+=1
            if x['window_exists']:
                stats['schedule_window_arms']+=1
                y=execute('two_port',sym,'junction',scheduler=sched,schedule_seed=sd)
                z=execute('two_port',sym,'receiver',scheduler=sched,schedule_seed=sd)
                if not y['released'] and z['released']:
                    stats['schedule_causal_pass']+=1
            elif len(samples)<8:
                samples.append({'scheduler':sched,'seed':sd,'symbol':sym,'reason':'no postdecoded prerelease window'})
    return {'counts':dict(stats),'no_window_examples':samples}


def swap_graph(u, e1,e2,orientation):
    """Pre-contact two-wire endpoint exchange (NOT a native rewrite)."""
    a,b=e1;c,d=e2
    if len({a,b,c,d})!=4:return None
    x,y=((a,c),(b,d)) if orientation==0 else ((a,d),(b,c))
    v=Universe.from_state(u.state())
    sever(v,a);sever(v,c)
    try:v.connect(*x);v.connect(*y);v.validate()
    except (ValueError,AssertionError):return None
    return v


def local_rewiring_survey(seed=32032,attempts=2400):
    """Bounded pre-contact wire swaps near readout/caps.

    Count all attempts separately from valid dormant designs. No graph is edited
    after receiving an input except in separately labeled causal controls.
    """
    rng=random.Random(seed)
    count=Counter();near_examples=[];qualified=[]
    for j in range(attempts):
        key=rng.choice(tuple(DESIGNS));u,loc,roles,obs=instantiate(key)
        all_edges=sorted((a,b) for a,b in u.wires.items() if a<b)
        focus={roles['receiver'],roles['cap_a'],roles['cap_b']}
        focus |= {other[0] for end,other in u.wires.items() if end[0] in focus}
        near=[edge for edge in all_edges if any(port[0] in focus for port in edge)]
        count['attempts']+=1
        if len(near)<2:continue
        e1,e2=rng.sample(near,2)
        try:v=swap_graph(u,e1,e2,rng.randrange(2))
        except AssertionError:continue
        if v is None or v.active_pairs() or available_dock(v,loc)!=[roles['head']] or (roles['next_gate'],0) not in v.wires:
            continue
        count['valid_dormant_variants']+=1
        try:
            x=execute(key,'gamma',initial_override=v.state())
            y=execute(key,'delta',initial_override=v.state())
        except (RuntimeError,AssertionError,ValueError):
            count['invalid_dynamics']+=1;continue
        count['completed_binary_arms']+=1
        distinct=x['after']!=y['after'] and x['receiver_survives'] and y['receiver_survives']
        if distinct:count['distinguishing_outputs']+=1
        if distinct and x['readout_changed'] and y['readout_changed']:
            count['both_inputs_change_observed_output']+=1
        if distinct and x['readout_mutable'] and y['readout_mutable']:
            count['distinct_and_mutable_same_port']+=1
        if not (x['released'] and y['released']):continue
        count['common_release']+=1
        if distinct and x['readout_mutable'] and y['readout_mutable']:
            count['common_release_distinct_mutable']+=1
        if distinct and x['window_exists'] and y['window_exists']:
            count['postdecoded_windows_with_output_distinction']+=1
            xj=execute(key,'gamma','junction',initial_override=v.state())
            yj=execute(key,'delta','junction',initial_override=v.state())
            xr=execute(key,'gamma','receiver',initial_override=v.state())
            yr=execute(key,'delta','receiver',initial_override=v.state())
            if not xj['released'] and not yj['released']:
                count['junction_necessary_both']+=1
            if not xr['released'] and not yr['released'] and xr['intervention_effective'] and yr['intervention_effective']:
                count['output_cut_blocks_release_both']+=1
                if len(qualified)<5:
                    qualified.append({'attempt':j,'design':key,'initial_hash':digest(v.state()),
                       'gamma':x,'delta':y,'gamma_output_cut':xr,'delta_output_cut':yr})
            if len(near_examples)<5:
                near_examples.append({'attempt':j,'design':key,'initial_hash':digest(v.state()),
                    'different_outputs':distinct,'junction_necessary':not xj['released'] and not yj['released'],
                    'output_cut_effective':xr['intervention_effective'] and yr['intervention_effective'],
                    'output_cut_blocks_release':not xr['released'] and not yr['released']})
    return {'seed':seed,'attempts':attempts,'counts':dict(count),'positive_output_necessity':qualified,
            'examples':near_examples,'search_scope':'One pre-contact swap of two local wires near receiver or original cap agents; original symbols, agents and six rules unchanged. Not a completeness proof.'}


def build_report(attempts=2400,seed=32032):
    witnesses=critical_junction()
    robust=robustness()
    screen=local_rewiring_survey(seed,attempts)
    holdout=local_rewiring_survey(seed+1,attempts)
    traces=[arm for d in witnesses.values() for branch in d.values() for arm in branch.values()]
    total=sum(t['native_rewrites'] for t in traces)
    cuts=sum(sum(e['kind']=='host_ablation' for e in t['events']) for t in traces)
    return {
        'experiment':'G-032','primary_objective_met':False,
        'narrow_post_decoding_junction_demonstrated':True,
        'source_seed':'genesis_seed_0_31',
        'founding_kernel_sha256':hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),
        'witnesses':witnesses,'robustness':robust,'local_rewiring_search':screen,
        'local_rewiring_holdout':holdout,
        'archived_native_rewrites':total,'archived_host_ablations':cuts,
        'interpretation':[
          'Both binary arms contain a time-localized cap_b active pair after the first observed output change; cutting it prevents successor release in the declared min-ID schedule.',
          'Severing the observed receiver wire at the same causal window does not prevent release in the selected witness.',
          'Therefore a post-decoding release junction is necessary, but decoded-output-dependent release was NOT demonstrated.',
          'An experimental host performs packet contact and ablations; they are not native rewrite rules.',
          'A missing post-decoding ablation window under another schedule cannot be counted as causal success.',
          'The local one-edge-swap search is finite and incomplete.'
        ]}


def verify(path):
    saved=json.loads(Path(path).read_text())
    fresh=build_report(saved['local_rewiring_search']['attempts'],saved['local_rewiring_search']['seed'])
    assert saved==fresh, 'Numerical recomputation differs from archived report'
    traces=[arm for d in saved['witnesses'].values() for branch in d.values() for arm in branch.values()]
    counters=[replay(x) for x in traces]
    assert sum(x for x,y in counters)==saved['archived_native_rewrites']
    assert sum(y for x,y in counters)==saved['archived_host_ablations']
    return {'report_matches':True,'histories_replayed':len(counters),
            'native_rewrites_replayed':sum(x for x,y in counters),
            'host_ablations_replayed':sum(y for x,y in counters),
            'local_swap_attempts':saved['local_rewiring_search']['attempts']+saved['local_rewiring_holdout']['attempts']}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('command',choices=['run','verify'])
    ap.add_argument('--report',default='g032_results.json')
    ap.add_argument('--attempts',type=int,default=2400)
    ap.add_argument('--seed',type=int,default=32032)
    args=ap.parse_args()
    if args.command=='run':
        result=build_report(args.attempts,args.seed)
        Path(args.report).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
        print(json.dumps({'robustness':result['robustness']['counts'],
            'survey':result['local_rewiring_search']['counts'],
            'holdout':result['local_rewiring_holdout']['counts'],
            'native_rewrites':result['archived_native_rewrites']}))
    else: print(json.dumps(verify(args.report)))

if __name__=='__main__':main()
