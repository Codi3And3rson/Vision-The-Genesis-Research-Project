"""G-031: native decoder-branch convergence research.

All designs are fully prewired before the first packet arrives. The founding
six rules are imported, never amended. Counts are bounded-search results, not
mathematical impossibility proofs.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path

from genesis_kernel import ARITY, Universe, digest
from g016_port import token
from g019_invariants import port_class
from g028_handoff import retained
from g029_release import DOCK, available_dock, drain, positions_state
from g030_coupling import build as original_build, helper_design, sever

ROOT=Path(__file__).resolve().parent
CAP_TYPES=list(itertools.product(('gamma','delta'),repeat=2))
INPUTS=('gamma','delta')


def make_design(candidate,taps,cap_types,*,relabel_seed=None):
    if len(cap_types)!=2 or any(s not in ('gamma','delta') for s in cap_types):
        raise ValueError('G-031 cap types must be two gamma/delta agents')
    u,pos,roles=original_build(candidate,taps,relabel_seed=relabel_seed)
    u.agents[roles['cap_a']],u.agents[roles['cap_b']]=cap_types
    u.validate()
    assert not u.active_pairs() and (roles['next_gate'],0) in u.wires
    return u,pos,roles


def run_design(candidate,taps,cap_types,symbol,*,observed=1,contact=True,cut=None,
               post_cut=False,trace=False,relabel_seed=None,scheduler='min',schedule_seed=0):
    """A causal probe, with a declared external intervention if cut/post_cut.

    post_cut severs the receiver's observed edge AFTER the earliest native
    rewrite changing its token. It is an ablation, not a native repair step.
    """
    if symbol not in INPUTS or observed not in (1,2):raise ValueError('Invalid arm')
    if cut not in (None,'delivery','receiver','cap_a','cap_b'):raise ValueError('Invalid cut')
    if post_cut and cut is not None:raise ValueError('Choose at most one cut mode')
    u,pos,roles=make_design(candidate,taps,cap_types,relabel_seed=relabel_seed)
    r=roles['receiver'];n=roles['next_gate'];p=roles['payload']
    if cut:
        port={'delivery':(roles['carrier'],1),'receiver':(r,observed),
              'cap_a':(roles['cap_a'],0),'cap_b':(roles['cap_b'],0)}[cut]
        assert sever(u,port) is not None
    initial=u.state();initial_loc=positions_state(pos)
    before=token(u,(r,observed))
    u.agents[p]=symbol
    prepared=u.state()
    if contact:
        assert available_dock(u,pos)==[roles['head']]
        pos[roles['carrier']]=DOCK
        u.connect((roles['carrier'],0),(roles['head'],0))
    attached=u.state();attached_loc=positions_state(pos)
    events=[];rules=[];first_change=None;post_cut_effective=False
    if contact:
        rng=random.Random(schedule_seed)
        for k in range(80):
            pairs=u.active_pairs()
            if not pairs:break
            pair=pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max' else rng.choice(pairs)
            old=set(u.agents);rule=u.rewrite(*pair);rules.append(rule)
            # Native location semantics from the inherited contact experiment.
            from g029_release import update_positions
            update_positions(pos,u,old,pair)
            after_step=token(u,(r,observed))
            first_change_now=first_change is None and after_step!=before
            if first_change_now:
                first_change=len(rules)
            if trace:
                events.append({'type':'native_rewrite','pair':list(pair),'rule':rule,
                               'world_hash':digest(u.state()),
                               'locations_hash':digest(positions_state(pos)),
                               'receiver':token(u,(r,observed))})
            if first_change_now and post_cut:
                target=(r,observed)
                peer=u.wires.get(target)
                post_cut_effective=sever(u,target) is not None
                if trace:
                    events.append({'type':'host_ablation','port':list(target),
                                   'previous_peer':list(peer) if peer else None,
                                   'effective':post_cut_effective,
                                   'world_hash':digest(u.state()),
                                   'locations_hash':digest(positions_state(pos)),
                                   'receiver':token(u,(r,observed))})
        else:raise RuntimeError('G-031 maximum rewrite horizon reached')
    after=token(u,(r,observed))
    out={'input':symbol,'observed_port':observed,'caps':list(cap_types),'taps':[list(x) for x in taps],
         'contact':contact,'cut':cut,'post_cut':post_cut,
         'first_change_step':first_change,'post_cut_effective':post_cut_effective,
         'before':before,'after':after,'changed':before!=after,
         'receiver_survives':r in u.agents,
         'receiver_mutable':r in u.agents and port_class(u,r,observed)=='mutable_auxiliary',
         'released':n in u.agents and (n,0) not in u.wires,
         'same_successor_survives':n in u.agents,
         'unique_successor_dock':available_dock(u,pos)==[n],
         'native_rewrites':len(rules),'rules':rules,'quiescent':not u.active_pairs(),
         'initial_hash':digest(initial),'prepared_hash':digest(prepared),
         'attached_hash':digest(attached),'final_hash':digest(u.state()),'roles':roles}
    if trace:out.update({'initial_state':initial,'initial_locations':initial_loc,
                         'prepared_state':prepared,'attached_state':attached,
                         'attached_locations':attached_loc,'final_state':u.state(),
                         'final_locations':positions_state(pos),'events':events})
    return out


def qualified_binary(g,d):
    return (g['after']!=d['after'] and all(x['changed'] and x['receiver_survives']
            and x['receiver_mutable'] for x in (g,d)))


def expanded_survey():
    counts=Counter();both=[];selective=[]
    for i,c in enumerate(retained()):
        u=Universe.from_state(c['initial_state'])
        aux=[(n,j) for n,s in u.agents.items() for j in range(1,ARITY[s]+1)]
        for observe in (1,2):
            usable=[p for p in aux if p!=(c['roles']['receiver'],observe)]
            for taps in itertools.combinations(usable,2):
                for types in CAP_TYPES:
                    counts['tested_design_readouts']+=1
                    g=run_design(c,taps,types,'gamma',observed=observe)
                    d=run_design(c,taps,types,'delta',observed=observe)
                    if qualified_binary(g,d):counts['distinct_mutable_readouts']+=1
                    if g['released'] and d['released']:
                        counts['both_release_readouts']+=1
                        record={'decoder':i,'observed_port':observe,'taps':[list(t) for t in taps],
                                'cap_symbols':list(types),'gamma_output':g['after'],'delta_output':d['after'],
                                'gamma_changed':g['changed'],'delta_changed':d['changed'],
                                'both_mutable':g['receiver_mutable'] and d['receiver_mutable'],
                                'output_distinct':g['after']!=d['after'],
                                'both_unique_dock':g['unique_successor_dock'] and d['unique_successor_dock'],
                                'gamma_rewrites':g['native_rewrites'],'delta_rewrites':d['native_rewrites']}
                        both.append(record)
                        if qualified_binary(g,d) and record['both_unique_dock']:
                            counts['both_release_and_binary_decode']+=1
                    if qualified_binary(g,d) and g['released']!=d['released']:
                        counts['selective_binary']+=1
                        if len(selective)<12:
                            selective.append({'decoder':i,'observed_port':observe,
                                'taps':[list(t) for t in taps],'caps':list(types),
                                'gamma_released':g['released'],'delta_released':d['released']})
    return {'counts':dict(counts),'both_release_cases':both,'selected_branch_selective':selective,
            'scope':'Six G-027 reference decoders, two receiver-port readouts, every pair of original auxiliary tap positions except readout, all four gamma/delta cap symbol choices.'}


def helper_survey(seed=31031,attempts=25000):
    rng=random.Random(seed);cs=retained();counts=Counter();examples=[]
    for i in range(attempts):
        c=cs[rng.randrange(len(cs))]
        item=helper_design(rng,c,rng.randrange(0,5))
        counts['attempts']+=1
        if item is None:continue
        u,roles=item
        r,g,p,a,b,n=roles
        syms=rng.choice(CAP_TYPES)
        u.agents[a],u.agents[b]=syms
        initial=u.state()
        outcomes=[]
        for sym in INPUTS:
            v=Universe.from_state(initial)
            before=token(v,(r,1));v.agents[p]=sym;v.connect((p,0),(g,0))
            try:
                for _ in range(55):
                    pair=v.active_pairs()
                    if not pair:break
                    v.rewrite(*pair[0])
                else:raise RuntimeError('Horizon exceeded')
            except (RuntimeError,ValueError,AssertionError):break
            after=token(v,(r,1))
            outcomes.append({'after':after,'changed':after!=before,
                   'survives':r in v.agents,
                   'mutable':r in v.agents and port_class(v,r,1)=='mutable_auxiliary',
                   'released':n in v.agents and (n,0) not in v.wires})
        if len(outcomes)!=2:continue
        counts['valid_binary_arms']+=1
        x,y=outcomes
        if x['released'] or y['released']:counts['some_release']+=1
        if x['released'] and y['released']:
            counts['both_release']+=1
            if len(examples)<4:
                examples.append({'attempt_index':i,'cap_symbols':list(syms),
                   'gamma':x,'delta':y,'initial_hash':digest(initial)})
        if x['after']!=y['after'] and all(z['changed'] and z['survives'] and z['mutable'] for z in outcomes):
            counts['binary_mutable']+=1
            if x['released'] and y['released']:
                counts['full_convergence']+=1
    return {'seed':seed,'attempts':attempts,'counts':dict(counts),'both_release_samples':examples,
            'scope':'Pre-contact random 0–4-helper family with varied latch-cap symbols and deterministic generator; not an exhaustive search.'}


def post_decode_ablation():
    c=retained()[2];taps=((6,1),(11,1));caps=('gamma','gamma')
    arms={}
    for sym in INPUTS:
        arms[sym]={label:run_design(c,taps,caps,sym,**options,trace=True)
             for label,options in {
               'treatment':{},'no_contact':{'contact':False},
               'receiver_pre_cut':{'cut':'receiver'},
               'receiver_post_change_cut':{'post_cut':True},
               'delivery_cut':{'cut':'delivery'},
               'latch_a_cut':{'cut':'cap_a'},
               'latch_b_cut':{'cut':'cap_b'}}.items()}
    return {'decoder':2,'taps':[list(t) for t in taps],
            'caps':list(caps),'arms':arms,
            'interpretation':'Receiver readout changes before latch firing in gamma, but severing receiver-output edge after that change does not block successor release.'}


def replay_arm(x):
    from g029_release import update_positions
    u=Universe.from_state(x['initial_state']);roles=x['roles']
    locations={int(n):tuple(v) for n,v in x['initial_locations']}
    assert digest(u.state())==x['initial_hash']
    r=roles['receiver'];p=roles['payload'];obs=x['observed_port']
    assert token(u,(r,obs))==x['before']
    u.agents[p]=x['input'];assert digest(u.state())==x['prepared_hash']
    if x['contact']:
        locations[roles['carrier']]=DOCK
        u.connect((roles['carrier'],0),(roles['head'],0))
    assert digest(u.state())==x['attached_hash']
    assert digest(positions_state(locations))==digest(x['attached_locations'])
    count=0
    for event in x['events']:
        if event['type']=='native_rewrite':
            old=set(u.agents)
            assert u.rewrite(*event['pair'])==event['rule']
            update_positions(locations,u,old,event['pair'])
            count+=1
        elif event['type']=='host_ablation':
            peer=sever(u,tuple(event['port']))
            assert (list(peer) if peer else None)==event['previous_peer']
            assert (peer is not None)==event['effective']
        else:
            raise AssertionError('Unknown archived event class')
        assert digest(u.state())==event['world_hash']
        assert digest(positions_state(locations))==event['locations_hash']
        assert token(u,(r,obs))==event['receiver']
    assert u.state()==x['final_state']
    assert positions_state(locations)==x['final_locations']
    assert digest(u.state())==x['final_hash']
    return count


def convergence_robustness(relabels=64,random_seeds=8):
    """Independent ID and rewrite-scheduling checks for both common-release designs."""
    candidates=[(4,((2,2),(3,2)),('gamma','delta')),
                (5,((2,1),(6,1)),('delta','gamma'))]
    checks=Counter();examples=[]
    for i,taps,caps in candidates:
        c=retained()[i]
        originals={s:run_design(c,taps,caps,s,observed=1) for s in INPUTS}
        assert originals['gamma']['released'] and originals['delta']['released']
        for seed in range(relabels):
            for s in INPUTS:
                x=run_design(c,taps,caps,s,observed=1,relabel_seed=seed)
                checks['id_comparisons']+=1
                if x['released']==originals[s]['released'] and x['after']==originals[s]['after']:
                    checks['id_passed']+=1
        choices=[('min',0),('max',0)]+[('random',s) for s in range(random_seeds)]
        for kind,seed in choices:
            for s in INPUTS:
                x=run_design(c,taps,caps,s,observed=1,scheduler=kind,schedule_seed=seed)
                checks['scheduler_comparisons']+=1
                if x['released'] and x['after']==originals[s]['after']:
                    checks['scheduler_passed']+=1
        examples.append({'decoder':i,'taps':[list(x) for x in taps],
                         'cap_symbols':list(caps),
                         'common_receiver_output':originals['gamma']['after']})
    return {'counts':dict(checks),'examples':examples}


def two_port_common_release_probe():
    """Partial positive: common release and binary-distinguishable composite output.

    Neither single observed auxiliary port is both distinct AND mutable, and
    cutting the discriminating port does not stop release. A two-port truth
    table is therefore NOT a decoded-output-dependent handoff.
    """
    c=retained()[4];taps=((2,2),(3,2));caps=('gamma','delta')
    arms={}
    for sym in INPUTS:
        arms[sym]={}
        for label,kw in {
            'treatment':{},'post_decoding_port2_cut':{'post_cut':True},
            'pre_decoding_port2_cut':{'cut':'receiver'},
            'delivery_cut':{'cut':'delivery'},
            'cap_a_cut':{'cut':'cap_a'},'cap_b_cut':{'cut':'cap_b'}}.items():
            arms[sym][label]=run_design(c,taps,caps,sym,observed=2,trace=True,**kw)
        arms[sym]['port1_readout']=run_design(c,taps,caps,sym,observed=1)
    no_contact=run_design(c,taps,caps,'gamma',observed=2,contact=False,trace=True)
    g,d=(arms[s]['treatment'] for s in INPUTS)
    assert g['after']!=d['after'] and g['released'] and d['released']
    assert all(not a['receiver_mutable'] for a in (g,d))
    assert all(arms[s]['port1_readout']['receiver_mutable'] for s in INPUTS)
    assert arms['gamma']['port1_readout']['after']==arms['delta']['port1_readout']['after']
    assert all(arms[s]['post_decoding_port2_cut']['released'] for s in INPUTS)
    return {'decoder':4,'taps':[list(t) for t in taps],'caps':list(caps),
            'arms':arms,'no_contact':no_contact,
            'distinct_two_port_truth_table':True,
            'causal_postdecode_release':False,
            'interpretation':'Port 1 stays mutable but is not informative. Port 2 distinguishes inputs through free versus locked connection but is not mutable. Both release the same successor, and cutting port 2 does not prevent that release.'}


def build_report(exploratory_attempts=25000,holdout_attempts=12000):
    sweep=expanded_survey()
    explore=helper_survey(31031,exploratory_attempts)
    holdout=helper_survey(31991,holdout_attempts)
    ablation=post_decode_ablation()
    composite=two_port_common_release_probe()
    archived=[x for branch in ablation['arms'].values() for x in branch.values()]
    archived += [x for branch in composite['arms'].values() for name,x in branch.items() if name!='port1_readout']
    archived.append(composite['no_contact'])
    histories=sum(x['native_rewrites'] for x in archived)
    external_cuts=sum(e['type']=='host_ablation' for x in archived for e in x['events'])
    return {'experiment':'G-031','objective':'Distinct binary decoding and common post-decoding successor gate release under original six rewrite rules.',
        'primary_objective_met':False,'expanded_survey':sweep,'helper_exploration':explore,
        'helper_holdout':holdout,'causal_witness':ablation,
        'two_port_common_release':composite,
        'convergence_robustness':convergence_robustness(),
        'archived_host_ablations':external_cuts,'archived_native_rewrites':histories,'founding_kernel_sha256':hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),
        'limits':['A freed successor without different final receiver symbols is not native binary decoding.',
                  'An output change preceding release is not evidence that the output caused release.',
                  'The helper survey does not cover all possible graph designs.',
                  'Host contact and causal ablations are explicitly external procedures, not new founding laws.']}


def verify_report(path):
    saved=json.loads(Path(path).read_text());fresh=build_report(saved['helper_exploration']['attempts'],saved['helper_holdout']['attempts'])
    assert saved==fresh, 'G-031 report differs from independently recomputed results'
    archived=[a for branch in saved['causal_witness']['arms'].values() for a in branch.values()]
    archived += [a for branch in saved['two_port_common_release']['arms'].values() for name,a in branch.items() if name!='port1_readout']
    archived.append(saved['two_port_common_release']['no_contact'])
    count=sum(replay_arm(a) for a in archived)
    assert count==saved['archived_native_rewrites']
    return {'report_matches':True,'native_rewrites_replayed':count,
            'expanded_design_readouts':saved['expanded_survey']['counts']['tested_design_readouts'],
            'helper_attempts':saved['helper_exploration']['attempts']+saved['helper_holdout']['attempts']}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['run','verify'])
    parser.add_argument('--report',default='g031_results.json')
    args=parser.parse_args()
    if args.action=='run':
        result=build_report();Path(args.report).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({'expanded':result['expanded_survey']['counts'],'explore':result['helper_exploration']['counts'],'holdout':result['helper_holdout']['counts'],'archived_native_rewrites':result['archived_native_rewrites']}))
    else:print(json.dumps(verify_report(args.report)))
