"""G-034: local information-path mediation experiment (original six rules untouched).

Native events are ONLY genesis_kernel.Universe.rewrite. All initial graph swaps,
packet symbol assignment, packet contact, and counterfactual severance are
host-side operations. A cut that affects renewal is not by itself evidence of
semantic information transfer.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe, digest
from g032_junction import instantiate, swap_graph
from g033_factoring import checkpoint, resume
from g030_coupling import sever
from g016_port import token
from g034_leaf_lemma import survey as leaf_survey,replay_one as replay_leaf,principal_port_negative_control

ROOT=Path(__file__).resolve().parent
SYMBOLS=('gamma','delta')


def original_states():
    j=json.loads((ROOT/'g033_results.json').read_text())
    return {'two_port_reference':instantiate('two_port')[0].state(),
        'g033_mutable_witness':j['double_swap_holdout']['mutable_common_release_examples'][0]['initial_state']}


def edges(u):
    return sorted((p,q) for p,q in u.wires.items() if p<q)


def region_edges(u,roles):
    focus={roles['receiver'],roles['cap_a'],roles['cap_b'],roles['next_gate']}
    for _ in range(1):
        focus|={peer[0] for port,peer in u.wires.items() if port[0] in focus}
    return [e for e in edges(u) if any(p[0] in focus for p in e)]


def design(seed,method,attempt):
    # All mutations are before input arrival; the same dormant initial graph
    # is used for both symbols. Targeted swaps deliberately emphasize the
    # existing receiver-output edge and the latch region.
    rng=random.Random(seed)
    roots=original_states();base_key=next(iter(roots)) if rng.randrange(2)==0 else 'g033_mutable_witness'
    base=Universe.from_state(roots[base_key]);roles=instantiate('two_port')[2]
    cur=base
    nswaps={'one_output':1,'two_output':2,'three_output':3,'two_local':2,'one_local':1,'one_latch':1}[method]
    log=[]
    for index in range(nswaps):
        es=region_edges(cur,roles)
        out=next((e for e in edges(cur) if (roles['receiver'],2) in e),None)
        if not es:return None
        if method in ('one_output','two_output','three_output') and index==0 and out is not None:
            first=out
            choices=[e for e in es if e!=first]
        else:
            if len(es)<2:return None
            first=rng.choice([e for e in es if any(p[0] in (roles['cap_a'],roles['cap_b']) for p in e)]) if method=='one_latch' else rng.choice(es)
            choices=[e for e in es if e!=first]
        if not choices:return None
        second=rng.choice(choices)
        orientation=rng.randrange(2)
        v=swap_graph(cur,first,second,orientation)
        if v is None:return None
        log.append({'edges':[[list(p) for p in first],[list(p) for p in second]],
                    'orientation':orientation})
        cur=v
    if cur.active_pairs() or (roles['next_gate'],0) not in cur.wires or (roles['head'],0) in cur.wires:
        return None
    return {'state':cur.state(),'parent':base_key,'swaps':log,'method':method,'seed':seed,'attempt':attempt}


def assess(state,details=False):
    branches={}
    for symbol in SYMBOLS:
        cp=checkpoint(symbol,initial_override=state)
        if cp is None:return {'valid':False,'reason':'no_checkpoint'}
        continuation=resume(cp)
        if continuation is None:return {'valid':False,'reason':'no_continuation'}
        if not (continuation['receiver_survives'] and continuation['mutable']):
            return {'valid':False,'reason':'not_mutable'}
        branches[symbol]={'cp':cp,'outcome':continuation}
    a,b=(branches[s] for s in SYMBOLS)
    if a['outcome']['output']==b['outcome']['output']:
        return {'valid':False,'reason':'indistinct_output'}
    if not all(x['outcome']['released'] for x in (a,b)):
        return {'valid':False,'reason':'not_both_release',
                'one_release':any(x['outcome']['released'] for x in (a,b))}
    cut_results={}
    for symbol in SYMBOLS:
        cp=branches[symbol]['cp'];roles=cp['roles']
        cut=resume(cp,cut=(roles['receiver'],2))
        cut_results[symbol]={'cut_effective':cut['cut_effective'] if cut else False,
                            'released_after_cut':cut['released'] if cut else None,
                            'baseline_output':branches[symbol]['outcome']['output']}
    mediated=all(x['cut_effective'] and not x['released_after_cut'] for x in cut_results.values())
    return {'valid':True,'distinct_mutable_release':True,'mediated':mediated,
            'cuts':cut_results,
            **({'branches':branches} if details else {})}


def survey(seed=34034,attempts=1600,save=4):
    rng=random.Random(seed);counts=Counter();hits=[];mediated=[];unique=set();samples=[];by_method=Counter()
    methods=('one_output','two_output','three_output','two_local','one_local','one_latch')
    for i in range(attempts):
        counts['attempts']+=1
        method=methods[i%len(methods)]
        candidate=design(rng.randrange(1<<60),method,i)
        if candidate is None:continue
        counts['dormant_valid_designs']+=1
        result=assess(candidate['state'])
        if not result['valid']:
            counts['rejected_'+result['reason']]+=1
            if result.get('one_release'):counts['distinct_mutable_single_release']+=1
            continue
        counts['distinct_mutable_common_release']+=1
        unique.add(digest(candidate['state']))
        by_method[candidate['method']]+=1
        if len(hits)<save:
            hits.append({'design':candidate,'assessment':result})
        if result['mediated']:
            counts['output_cut_blocks_both']+=1
            if len(mediated)<save:mediated.append({'design':candidate,'assessment':result})
        else:
            counts['both_output_cuts_release']+=int(all(v['released_after_cut'] for v in result['cuts'].values()))
            counts['one_output_cut_blocks']+=int(sum(v['released_after_cut'] is False for v in result['cuts'].values())==1)
    counts['unique_distinct_mutable_common_release_graphs']=len(unique)
    return {'seed':seed,'attempts':attempts,'counts':dict(counts),
            'qualifying_by_method':dict(by_method),
            'common_release_examples':hits,'mediated_examples':mediated,
            'scope':'Biased pre-contact wire swaps; four deterministic methods; two inherited starting graphs; checkpoint at receiver port 2; original laws unchanged.'}


def exhaustive_one_swap():
    """All unordered pairs of distinct initial wires, both reconnections.

    The finite one-swap neighborhood is exhaustive; the space of all Genesis
    circuits is not. Keeps the same dormant input-dock and successor lock.
    """
    result={}
    for name,state in original_states().items():
        u=Universe.from_state(state);es=edges(u);roles=instantiate('two_port')[2]
        counts=Counter();examples=[];needed=[];unique=set()
        for i in range(len(es)):
            for j in range(i+1,len(es)):
                for orientation in (0,1):
                    counts['attempts']+=1
                    v=swap_graph(u,es[i],es[j],orientation)
                    if v is None or v.active_pairs() or (roles['head'],0) in v.wires or (roles['next_gate'],0) not in v.wires:
                        continue
                    counts['valid_dormant']+=1
                    x=assess(v.state())
                    if x['valid']:
                        counts['distinguishable_mutable_both_release']+=1
                        unique.add(digest(v.state()))
                        if len(examples)<3:
                            examples.append({'edges':[i,j],'orientation':orientation,'state':v.state(),'result':x})
                        if x['mediated']:
                            counts['output_cut_blocks_both']+=1
                            if len(needed)<3:needed.append({'edges':[i,j],'orientation':orientation,'state':v.state(),'result':x})
        counts['unique_qualifying_graphs']=len(unique)
        result[name]={'initial_wire_count':len(es),'counts':dict(counts),'examples':examples,'mediated_examples':needed}
    return result



def window_audit(state,symbol,*,scheduler='min',schedule_seed=0):
    """Intervene at ALL post-readout/pre-release steps of the native trace.

    Not limited to the first output change, so a late-acting information wire
    cannot be missed solely because the first checkpoint was too early.
    """
    u,loc,roles,obs=instantiate('two_port')
    u=Universe.from_state(state)
    r=roles['receiver'];n=roles['next_gate'];p=roles['payload']
    before=token(u,(r,obs));initial=u.state()
    assert not u.active_pairs() and (n,0) in u.wires
    u.agents[p]=symbol
    u.connect((roles['carrier'],0),(roles['head'],0))
    pre_events=[];checks=[];rng=random.Random(schedule_seed)
    for step in range(80):
        now=token(u,(r,obs))
        if now!=before and n in u.agents and (n,0) in u.wires:
            cp={'state':u.state(),'roles':roles,'observed_port':obs}
            normal=resume(cp,scheduler=scheduler,schedule_seed=schedule_seed)
            cut=resume(cp,cut=(r,obs),scheduler=scheduler,schedule_seed=schedule_seed)
            checks.append({'step':step,'receiver_output':now,
                'observed_cut_effective':cut['cut_effective'] if cut else False,
                'normal_release':normal['released'] if normal else None,
                'output_cut_release':cut['released'] if cut else None,
                'native_rewrites_remaining':normal['native_rewrites'] if normal else None,
                'checkpoint_hash':digest(u.state())})
        pairs=u.active_pairs()
        if not pairs:break
        pair=pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max' else rng.choice(pairs)
        rule=u.rewrite(*pair)
        pre_events.append({'step':step,'pair':list(pair),'rule':rule,'hash':digest(u.state())})
    else:raise RuntimeError('G-034 audit native horizon exhausted')
    return {'input':symbol,'initial_hash':digest(initial),'first_output':before,
            'final_output':token(u,(r,obs)),'final_release':n in u.agents and (n,0) not in u.wires,
            'checks':checks,'check_count':len(checks),'native_rewrites':len(pre_events),
            'all_observed_cuts_retain_release':all(x['output_cut_release'] is True for x in checks)}


def time_local_cases(search,holdout):
    states=original_states().copy()
    for label,cohort in (('search',search),('holdout',holdout)):
        for i,sample in enumerate(cohort['common_release_examples'][:4]):
            states[f'{label}_candidate_{i}']=sample['design']['state']
    out={}
    for name,state in states.items():
        out[name]={sym:window_audit(state,sym) for sym in SYMBOLS}
    return out


def candidate_robustness(state,relabels=64,scheduler_seeds=8):
    totals=Counter();failures=[]
    scenarios=[('relabel',{'relabel_seed':i}) for i in range(relabels)]
    scenarios += [('scheduler',{'scheduler':sch,'schedule_seed':sd})
                  for sch,sd in [('min',0),('max',0)]+[('random',i) for i in range(scheduler_seeds)]]
    for label,params in scenarios:
        arms=[]
        for symbol in SYMBOLS:
            cp=checkpoint(symbol,initial_override=state,**params)
            continuation={'scheduler':params.get('scheduler','min'),'schedule_seed':params.get('schedule_seed',0)}
            normal=resume(cp,**continuation) if cp else None
            cut=resume(cp,cut=(cp['roles']['receiver'],2),**continuation) if cp else None
            arms.append((normal,cut))
            totals['arms']+=1
        valid=all(a and b and a['released'] and a['receiver_survives']
                  and a['mutable'] and b['cut_effective'] and b['released'] for a,b in arms)
        valid=valid and arms[0][0]['output']!=arms[1][0]['output']
        if valid:totals['paired_distinct_mutable_release_and_output_cut_nonmediation']+=1
        elif len(failures)<8:
            failures.append({'kind':label,'parameters':params,'arms':arms})
    return {'counts':dict(totals),'scenarios':len(scenarios),'failed_examples':failures}


def baseline_audit():
    records={}
    for name,state in original_states().items():
        arms={}
        for symbol in SYMBOLS:
            cp=checkpoint(symbol,initial_override=state)
            if cp is None:raise AssertionError('Missing baseline checkpoint')
            ctrl=resume(cp,trace=True);r=cp['roles']['receiver']
            cut=resume(cp,cut=(r,2),trace=True)
            arms[symbol]={'checkpoint':cp,'unintervened':ctrl,'observed_cut':cut}
        records[name]=arms
    return records


def generate(attempts=1600,seed=34034):
    return {'experiment':'G-034','objective':'Decoder-output-dependent common successor release',
            'objective_met':False,'founding_kernel_sha256':hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),
            'baseline':baseline_audit(),'exhaustive_one_swap':exhaustive_one_swap(),
            'search':(search:=survey(seed,attempts)),'holdout':(holdout:=survey(seed+1,attempts)),
            'time_local_interventions':time_local_cases(search,holdout),
            'auxiliary_leaf_invariance':leaf_survey(seed=340340,attempts=8000,horizon=18,archive=8),
            'principal_port_negative_control':principal_port_negative_control(),
            'selected_robustness':candidate_robustness(original_states()['g033_mutable_witness']),
            'scoped_lemma':'For a surviving, non-rewriting receiver with an observed auxiliary port, severing the observed wire preserves all non-observer wiring and the active-pair sequence, and cannot prevent a distinct principal from becoming free.',
            'limitations':['Initial graph modifications and input contacts are host actions.',
                           'A necessary output wire does not alone prove symbol-dependent causal mediation.',
                           'Biased finite searches do not prove universal impossibility.',
                           'No all-four-words two-message decoder or autonomous behavior is claimed.']}


def replay_baseline(arm):
    cp=arm['checkpoint'];roles=cp['roles']
    u=Universe.from_state(cp['initial_state']);u.agents[roles['payload']]=cp['symbol']
    u.connect((roles['carrier'],0),(roles['head'],0))
    assert u.state()==cp['attached_state']
    for ev in cp['pre_events']:
        assert u.rewrite(*ev['pair'])==ev['rule']
        assert digest(u.state())==ev['hash']
    assert u.state()==cp['state']
    rewrites=len(cp['pre_events']);cuts=0
    for label in ('unintervened','observed_cut'):
        obj=arm[label];w=Universe.from_state(cp['state'])
        for event in obj['events']:
            if event['kind']=='host_ablation':
                peer=sever(w,tuple(event['port']))
                assert (list(peer) if peer else None)==event['peer']
                cuts+=1
            else:
                assert w.rewrite(*event['pair'])==event['rule']
                rewrites+=1
            assert digest(w.state())==event['hash']
        assert digest(w.state())==obj['final_hash']
        assert w.state()==obj['final_state']
    return rewrites,cuts


def verify(path):
    saved=json.loads(Path(path).read_text())
    computed=generate(saved['search']['attempts'],saved['search']['seed'])
    assert saved==computed,'Archived evidence differs from independent numerical recomputation'
    tally=[replay_baseline(arm) for value in saved['baseline'].values() for arm in value.values()]
    leaf=saved['auxiliary_leaf_invariance']
    leaf_rewrites=[replay_leaf(history) for history in leaf['histories']]
    assert saved['principal_port_negative_control']==principal_port_negative_control()
    for section in ('search','holdout'):
        for case in saved[section]['common_release_examples']+saved[section]['mediated_examples']:
            outcome=assess(case['design']['state'])
            assert outcome==case['assessment']
    return {'full_recompute':True,'baseline_branches':len(tally),
            'native_rewrites_replayed':sum(v[0] for v in tally),
            'host_output_cuts_replayed':sum(v[1] for v in tally),
            'search_attempts_recomputed':saved['search']['attempts']+saved['holdout']['attempts'],
            'random_leaf_trials_recomputed':leaf['attempts'],'leaf_histories_replayed':len(leaf_rewrites),
            'leaf_native_rewrites_replayed':sum(leaf_rewrites)}


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=('run','verify'))
    p.add_argument('--attempts',type=int,default=1600);p.add_argument('--seed',type=int,default=34034)
    p.add_argument('--report',default=str(ROOT/'g034_results.json'))
    args=p.parse_args()
    if args.action=='run':
        report=generate(args.attempts,args.seed)
        path=Path(args.report);path.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
        print(json.dumps({s:report[s]['counts'] for s in ('search','holdout')},sort_keys=True))
    else:print(json.dumps(verify(args.report)))

if __name__=='__main__':main()
