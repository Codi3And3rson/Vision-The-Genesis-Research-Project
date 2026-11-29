"""G-033: two-path signal factoring with checkpointed causal cut maps.

Native physics: inherited genesis_kernel.Universe.rewrite, UNMODIFIED.
Host actions: source packet preparation, principal contact and causal ablations.
A cut on a shared latch is evidence of structural necessity; it is NOT
by itself proof that the binary output information controls that latch.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

from genesis_kernel import Universe, digest
from g016_port import token
from g019_invariants import port_class
from g029_release import DOCK, positions_state, update_positions
from g030_coupling import sever
from g032_junction import instantiate, swap_graph, SYMBOLS

ROOT=Path(__file__).resolve().parent


def checkpoint(symbol, *, initial_override=None, relabel_seed=None, scheduler="min", schedule_seed=0):
    """Reach the earliest receiver-port-2 change, with no host changes afterward."""
    u,loc,roles,obs=instantiate('two_port')
    if initial_override is not None:
        u=Universe.from_state(initial_override)
    if relabel_seed is not None:
        names=sorted(u.agents);perm=names[:]
        random.Random(relabel_seed).shuffle(perm)
        mapping=dict(zip(names,perm))
        v=Universe(capacity=u.capacity,fuel=u.fuel,next_id=u.next_id,tick=u.tick)
        v.agents={mapping[n]:typ for n,typ in u.agents.items()}
        for a,b in u.wires.items():
            if a<b:v.connect((mapping[a[0]],a[1]),(mapping[b[0]],b[1]))
        u=v
        roles={k:(mapping[n] if n is not None else None) for k,n in roles.items()}
        loc={mapping[n]:p for n,p in loc.items()}
    r,p=roles['receiver'],roles['payload']
    if u.active_pairs() or (roles['next_gate'],0) not in u.wires:
        return None
    first=u.state()
    rng=random.Random(schedule_seed)
    u.agents[p]=symbol
    u.connect((roles['carrier'],0),(roles['head'],0))
    loc[roles['carrier']]=DOCK
    attached=u.state();before=token(u,(r,obs));events=[]
    for step in range(70):
        if token(u,(r,obs))!=before:
            return {'symbol':symbol,'before':before,'state':u.state(),
                    'initial_state':first,'attached_state':attached,
                    'step':step,'roles':roles,'observed_port':obs,
                    'pre_events':events,'location_state':positions_state(loc),
                    'initial_hash':digest(first),'checkpoint_hash':digest(u.state())}
        pairs=u.active_pairs()
        if not pairs:return None
        pair=pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max' else rng.choice(pairs)
        old=set(u.agents)
        try:rule=u.rewrite(*pair)
        except (ValueError,RuntimeError,AssertionError):return None
        update_positions(loc,u,old,pair)
        events.append({'pair':list(pair),'rule':rule,'hash':digest(u.state())})
    return None


def resume(cp, *, cut=None, trace=False, scheduler='min', schedule_seed=0):
    """Host severs a checkpoint wire, then only native rewrites operate."""
    u=Universe.from_state(cp['state']);roles=cp['roles'];r=roles['receiver'];obs=cp['observed_port'];n=roles['next_gate']
    peer=sever(u,tuple(cut)) if cut is not None else None
    events=[]
    if cut is not None and trace:
        events.append({'kind':'host_ablation','port':list(cut),
                       'peer':list(peer) if peer else None,'hash':digest(u.state())})
    rules=[];rng=random.Random(schedule_seed)
    for _ in range(80):
        pairs=u.active_pairs()
        if not pairs:break
        pair=pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max' else rng.choice(pairs)
        try: rule=u.rewrite(*pair)
        except (ValueError,RuntimeError,AssertionError):return None
        rules.append(rule)
        if trace:events.append({'kind':'native_rewrite','pair':list(pair),
                                'rule':rule,'hash':digest(u.state())})
    else:return None
    result={'released':n in u.agents and (n,0) not in u.wires,
            'receiver_survives':r in u.agents,
            'output':token(u,(r,obs)),
            'mutable':r in u.agents and port_class(u,r,obs)=='mutable_auxiliary',
            'native_rewrites':len(rules),'final_hash':digest(u.state()),
            'cut_effective':peer is not None}
    if trace:result.update({'events':events,'final_state':u.state()})
    return result


def role_signature(roles,port):
    rev={v:k for k,v in roles.items() if v is not None}
    return f"{rev.get(port[0], 'node:'+str(port[0]))}:{port[1]}"


def cut_map(symbol):
    cp=checkpoint(symbol)
    assert cp is not None
    control=resume(cp,trace=True)
    assert control and control['released']
    u=Universe.from_state(cp['state'])
    edgelist=sorted((a,b) for a,b in u.wires.items() if a<b)
    records=[]
    for a,b in edgelist:
        outcome=resume(cp,cut=a)
        if outcome is None:continue
        records.append({'edge':[list(a),list(b)],'port':list(a),
                        'signature':[role_signature(cp['roles'],x) for x in (a,b)],
                        'release_blocked':not outcome['released'],
                        'released':outcome['released'],
                        'output_after':outcome['output'],
                        'receiver_survives':outcome['receiver_survives'],
                        'final_hash':outcome['final_hash']})
    return {'checkpoint':cp,'control':control,'edges':records,
            'critical_count':sum(x['release_blocked'] for x in records),
            'edge_count':len(records)}


def shared_necessity(a,b):
    def named(x):
        out=set()
        for rec in x['edges']:
            if rec['release_blocked']:
                for sig in rec['signature']:
                    if not sig.startswith('node:'):out.add(sig)
        return out
    return sorted(named(a)&named(b))


def dual_swap_survey(seed=33033,attempts=1600):
    """Two pre-contact wire endpoint swaps, both centered on output/latch region.

    Unlike G-032's one-swap survey, both swaps are applied before contact.
    This is a finite, biased search and is never advertised as exhaustive.
    """
    rng=random.Random(seed);counts=Counter();samples=[];mutable_cases=[]
    base,loc,roles,_=instantiate('two_port')
    originals=base.state()
    def nearby_edges(u):
        focus={roles['receiver'],roles['cap_a'],roles['cap_b']}
        for p,q in u.wires.items():
            if p[0] in focus:focus.add(q[0])
        return sorted((p,q) for p,q in u.wires.items()
                      if p<q and (p[0] in focus or q[0] in focus))
    for idx in range(attempts):
        counts['attempts']+=1
        u=Universe.from_state(originals)
        valid=True
        for _ in range(2):
            edges=nearby_edges(u)
            if len(edges)<2:valid=False;break
            x,y=rng.sample(edges,2)
            try:v=swap_graph(u,x,y,rng.randrange(2))
            except (AssertionError, ValueError):v=None
            if v is None:valid=False;break
            u=v
        if not valid:continue
        if u.active_pairs() or (roles['next_gate'],0) not in u.wires or (roles['head'],0) in u.wires:
            continue
        counts['valid_dormant']+=1
        cp_g=checkpoint('gamma',initial_override=u.state())
        cp_d=checkpoint('delta',initial_override=u.state())
        if cp_g is None or cp_d is None:continue
        counts['both_post_output_checkpoints']+=1
        g=resume(cp_g);d=resume(cp_d)
        if not (g and d):continue
        counts['both_valid_continuations']+=1
        if g['output']==d['output'] or not (g['receiver_survives'] and d['receiver_survives']):continue
        counts['distinct_final_outputs']+=1
        if not (g['released'] and d['released']):continue
        counts['common_release']+=1
        # True output-path necessity must be observed in both branches.
        out_g=resume(cp_g,cut=(roles['receiver'],2))
        out_d=resume(cp_d,cut=(roles['receiver'],2))
        if out_g and out_d and not out_g['released'] and not out_d['released']:
            counts['output_cut_blocks_both']+=1
            if len(samples)<3:
                samples.append({'attempt':idx,'initial_hash':digest(u.state()),
                                'gamma_checkpoint':cp_g['checkpoint_hash'],
                                'delta_checkpoint':cp_d['checkpoint_hash']})
        if g['mutable'] and d['mutable']:
            counts['common_release_distinct_mutable']+=1
            if len(mutable_cases)<8:
                mutable_cases.append({'attempt':idx,'initial_state':u.state(),
                  'gamma':{'output':g['output'],'released':g['released'],'mutable':g['mutable'],
                           'output_cut_released':out_g['released'] if out_g else None},
                  'delta':{'output':d['output'],'released':d['released'],'mutable':d['mutable'],
                           'output_cut_released':out_d['released'] if out_d else None}})
    return {'seed':seed,'attempts':attempts,'counts':dict(counts),
            'output_necessary_examples':samples,'mutable_common_release_examples':mutable_cases,
            'scope':'Exactly two host-prepared wire swaps near G-031 two-port witness; no changes to agent symbols or founding rewrite rules.'}


def selected_robustness(sample,relabels=64,random_schedules=8):
    totals=Counter();examples=[];state=sample['initial_state']
    tests=[('relabel',{'relabel_seed':i}) for i in range(relabels)]
    tests += [('scheduler',{'scheduler':sch,'schedule_seed':sd})
              for sch,sd in [('min',0),('max',0)]+[('random',i) for i in range(random_schedules)]]
    for label,kwargs in tests:
        pair=[]
        for sym in SYMBOLS:
            cp=checkpoint(sym,initial_override=state,**kwargs)
            arm=resume(cp,scheduler=kwargs.get('scheduler','min'),
                       schedule_seed=kwargs.get('schedule_seed',0)) if cp else None
            totals['arms']+=1
            if arm and arm['released'] and arm['receiver_survives'] and arm['mutable']:
                totals['arm_functional']+=1
            pair.append(arm)
        if all(pair) and all(a['released'] and a['receiver_survives'] and a['mutable'] for a in pair) and pair[0]['output']!=pair[1]['output']:
            totals['paired_distinct_mutable_release']+=1
        elif len(examples)<8:
            examples.append({'kind':label,'arguments':kwargs,'gamma':pair[0],'delta':pair[1]})
    return {'counts':dict(totals),'failed_examples':examples,'relabel_samples':relabels,
            'scheduler_samples':random_schedules+2}


def build_report(attempts=1600,seed=33033):
    ga=cut_map('gamma');de=cut_map('delta')
    search=dual_swap_survey(seed,attempts)
    holdout=dual_swap_survey(seed+1,attempts)
    common=shared_necessity(ga,de)
    all_samples=search['mutable_common_release_examples']+holdout['mutable_common_release_examples']
    unique={digest(item['initial_state']):item for item in all_samples}
    selected=next(iter(unique.values())) if unique else None
    robust=selected_robustness(selected) if selected else None
    receiver='receiver:2' 
    return {
        'experiment':'G-033','objective_met':False,
        'description':'Intervention-based causal cut maps and bounded two-swap dual-path factoring search',
        'founding_kernel_sha256':hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),
        'cut_maps':{'gamma':ga,'delta':de},
        'common_necessary_role_endpoints':common,
        'distinct_mutable_common_release_attempt_hits':len(all_samples),
        'distinct_mutable_common_release_unique_graphs':len(unique),
        'selected_mutable_witness_sha256':digest(selected['initial_state']) if selected else None,
        'selected_mutable_witness_robustness':robust,
        'receiver_output_necessary_for_common_release':receiver in common,
        'double_swap_search':search,'double_swap_holdout':holdout,
        'limitations':[
            'A cut that blocks release establishes local structural necessity, not transfer of the decoded bit.',
            'The two decoded branches must each depend on the actual observed output pathway for the stronger claim.',
            'These counterfactual cuts and all packet attachments are host actions, not native rules.',
            'The bounded two-swap search does not establish a general impossibility result.',
            'No complete four-word two-message decoder is claimed.'
        ]
    }


def replay_one(branch):
    cp=branch['checkpoint'];u=Universe.from_state(cp['initial_state'])
    u.agents[cp['roles']['payload']]=cp['symbol']
    u.connect((cp['roles']['carrier'],0),(cp['roles']['head'],0))
    assert u.state()==cp['attached_state']
    for e in cp['pre_events']:
        assert u.rewrite(*e['pair'])==e['rule']
        assert digest(u.state())==e['hash']
    assert u.state()==cp['state'] and digest(u.state())==cp['checkpoint_hash']
    for e in branch['control']['events']:
        if e['kind']=='native_rewrite':
            assert u.rewrite(*e['pair'])==e['rule']
        else:raise AssertionError('Unknown control event')
        assert digest(u.state())==e['hash']
    assert u.state()==branch['control']['final_state']
    # independently replay all single-edge host cuts, compare final digest
    for e in branch['edges']:
        v=Universe.from_state(cp['state']);p=tuple(e['port'])
        assert sever(v,p) is not None
        for _ in range(80):
            pairs=v.active_pairs()
            if not pairs:break
            v.rewrite(*pairs[0])
        else:raise AssertionError('Unexpected long cut continuation')
        assert digest(v.state())==e['final_hash']
        assert ((cp['roles']['next_gate'],0) not in v.wires)==e['released']
    return len(cp['pre_events'])+len(branch['control']['events']),len(branch['edges'])


def verify(path):
    saved=json.loads(Path(path).read_text())
    computed=build_report(saved['double_swap_search']['attempts'],saved['double_swap_search']['seed'])
    assert computed==saved, 'Recomputed results do not match archive'
    replay=[replay_one(saved['cut_maps'][s]) for s in SYMBOLS]
    for cohort in ('double_swap_search','double_swap_holdout'):
        for example in saved[cohort]['mutable_common_release_examples']:
            for sym in SYMBOLS:
                cp=checkpoint(sym,initial_override=example['initial_state'])
                assert cp is not None
                outcome=resume(cp)
                assert outcome['released'] and outcome['mutable']
                assert outcome['output']==example[sym]['output']
                ablated=resume(cp,cut=(cp['roles']['receiver'],2))
                assert ablated is not None
                assert ablated['released']==example[sym]['output_cut_released']
    return {'report_matches':True,'branches_replayed':len(replay),
            'native_control_events_replayed':sum(x for x,y in replay),
            'host_cuts_replayed':sum(y for x,y in replay),
            'attempts_recomputed':sum(saved[k]['attempts'] for k in ('double_swap_search','double_swap_holdout'))}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=('run','verify'))
    ap.add_argument('--report',default='g033_results.json')
    ap.add_argument('--attempts',type=int,default=1600)
    ap.add_argument('--seed',type=int,default=33033)
    args=ap.parse_args()
    if args.action=='run':
        report=build_report(args.attempts,args.seed)
        Path(args.report).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
        print(json.dumps({'gamma_critical':report['cut_maps']['gamma']['critical_count'],
              'delta_critical':report['cut_maps']['delta']['critical_count'],
              'shared_endpoints':report['common_necessary_role_endpoints'],
              'survey':report['double_swap_search']['counts'],
              'holdout':report['double_swap_holdout']['counts']}))
    else:print(json.dumps(verify(args.report)))

if __name__=='__main__':main()
