"""G-053: receiver-observable normalization, not a detached carrier.

A nine-agent modification of the G050 NAND sender. Its receiving gamma and
one additional gamma normalizer implement an exact register observation that
survives a counterfactual *host* severance of BOTH incoming auxiliary wires.

The baseline executes ONLY Universe.rewrite after initialization. The
counterfactual severance is explicitly non-native and cannot be cited as a
native disconnection event. The gamma register marker is original; the delta
register peer is native born. Physical carrier normalization is NOT claimed.
"""
from __future__ import annotations
import hashlib, json, random
from pathlib import Path
from genesis_kernel import Universe,digest
from g016_port import token
from g036_selector import relabel
from g050_nand import SYMBOL, EDGES, BITS, EXPECTED

ROOT=Path(__file__).resolve().parent
KERNEL_SHA=hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest()
EXPECTED_TOKEN={'GG':{'status':'linked','symbol':'delta','peer_port':0},
                'GD':{'status':'linked','symbol':'gamma','peer_port':2},
                'DG':{'status':'linked','symbol':'gamma','peer_port':2},
                'DD':{'status':'linked','symbol':'gamma','peer_port':2}}
START_TOKEN={'status':'linked','symbol':'gamma','peer_port':2}
ROLES={'trigger':1,'input_a':2,'receiver':3,'register':4,'input_b':6,'normalizer':9}
VARIANTS=('A','B')
CONTEXTS={'clean':None}
for _p in ((7,1),(8,1),(8,2)):
    for _s in ('epsilon','gamma','delta'):
        CONTEXTS[f'{_s}@{_p[0]}.{_p[1]}']=(_p,_s)


def initialize(word,variant='A',context='clean',source_cut=None,*,capacity=256,fuel=180):
    if word not in BITS or variant not in VARIANTS or context not in CONTEXTS:
        raise ValueError('Invalid word, receiver variant or sender context')
    u=Universe(capacity=capacity,fuel=fuel)
    for sym in ('gamma',SYMBOL[word[0]],'gamma','delta','delta',
                SYMBOL[word[1]],'delta','gamma','gamma'):
        u.new_agent(sym)
    for i,e in enumerate(EDGES):
        if i==1 or i==source_cut:continue
        u.connect(*e)
    u.connect((3,2),(9,0))
    u.connect((4,1),(9,2))
    if variant=='B':u.connect((3,1),(9,1))
    extra=CONTEXTS[context]
    if extra is not None:
        port,sym=extra
        j=u.new_agent(sym)
        assert j==10
        u.connect(port,(j,0))
    u.validate()
    return u,dict(ROLES)


def run(word,*,variant='A',context='clean',sever=False,
        scheduler='min',seed=0,relabel_seed=None,source_cut=None,trace=False):
    u,roles=initialize(word,variant,context,source_cut)
    if relabel_seed is not None:u,roles=relabel(u,roles,relabel_seed)
    if scheduler not in ('min','max','random'):raise ValueError('Unknown scheduler')
    rng=random.Random(seed)
    init=u.state() if trace else None
    initial_token=token(u,(roles['register'],1))
    original=set(u.agents)
    initial_pairs=[tuple(p) for p in u.active_pairs()]
    births={};parent={p:None for p in initial_pairs}
    history=[];intervention=[];receipts=[]
    for i in range(150):
        pairs=[tuple(p) for p in u.active_pairs()]
        if not pairs:break
        pair=pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max' else rng.choice(pairs)
        prior=[u.agents[j] for j in pair]
        ancestor=parent.get(pair)
        if pair not in parent:raise AssertionError('Unexpected active pair')
        if roles['receiver'] in pair:
            carrier=next(x for x in pair if x!=roles['receiver'])
            aux=[u.wires.get((carrier,k)) for k in (1,2)]
            rec={'event':i,'carrier':carrier,'symbol':u.agents[carrier],
                 'native_born':carrier in births,'birth_event':births.get(carrier),
                 'aux_peers': [list(p) if p else None for p in aux],
                 'activation_parent':ancestor}
            receipts.append(rec)
            if sever:
                for k in (1,2):
                    p=(carrier,k)
                    q=u.wires.pop(p,None)
                    if q is not None:
                        assert u.wires.pop(q)==p
                        intervention.append([list(p),list(q)])
                u.validate()
        before=digest(u.state()) if trace else None
        old_id=u.next_id
        rule=u.rewrite(*pair)
        born=list(range(old_id,u.next_id))
        for j in born:births[j]=i
        new=[tuple(p) for p in u.active_pairs() if tuple(p) not in pairs]
        for p in new:
            if p in parent:raise AssertionError('Reactivated pair')
            parent[p]=i
        if trace:
            history.append({'event':i,'pair':list(pair),'symbols':prior,
                            'activation_parent':ancestor,'rule':rule,
                            'born_ids':born,'new_active_pairs':[list(p) for p in new],
                            'before_sha256':before,'after_sha256':digest(u.state())})
    else:raise RuntimeError('Native rewrite horizon exceeded')
    ob=token(u,(roles['register'],1))
    peer=u.wires.get((roles['register'],1)) if roles['register'] in u.agents else None
    result={'word':word,'variant':variant,'context':context,
            'sender_cut_before_initialization':source_cut,
            'counterfactual_host_severance':sever,
            'scheduler':scheduler,'relabel_seed':relabel_seed,
            'initial_state':init,'initial_active_pairs':[list(p) for p in initial_pairs],
            'initial_observation':initial_token,
            'receiver_events':receipts,'host_auxiliary_disconnections':intervention,
            'runtime_host_connections':0,'runtime_host_agent_allocations':0,
            'runtime_host_disconnections':len(intervention),
            'terminal_observation':ob,
            'terminal_bit':{'gamma':'G','delta':'D'}.get(ob.get('symbol'),'?' ),
            'register_survives':roles['register'] in u.agents,
            'terminal_peer':list(peer) if peer else None,
            'terminal_peer_native_born':bool(peer and peer[0] in births),
            'terminal_peer_aux_both_free': bool(peer and all((peer[0],i) not in u.wires for i in (1,2))),
            'native_rewrites':u.tick,'native_births':len(births),
            'terminal_active_pairs':[list(p) for p in u.active_pairs()],
            'terminal_sha256':digest(u.state()),
            'terminal_state':u.state() if trace else None,
            'events':history if trace else None}
    if source_cut is None:
        assert initial_token==START_TOKEN
        assert len(initial_pairs)==1
        assert result['register_survives']
        assert not result['terminal_active_pairs']
        assert len(receipts)==1 and receipts[0]['native_born']
        assert receipts[0]['symbol']==SYMBOL[EXPECTED[word]]
        if sever:assert len(intervention)==2
        else:assert not intervention
    return result


def experiment():
    witnesses={v:{word:{k:run(word,variant=v,sever=(k=='sever'),trace=True)
                       for k in ('native','sever')} for word in BITS} for v in VARIANTS}
    for v in VARIANTS:
        for word in BITS:
            pair=witnesses[v][word]
            assert pair['native']['initial_state']==pair['sever']['initial_state']
            assert pair['native']['terminal_observation']==pair['sever']['terminal_observation']==EXPECTED_TOKEN[word]
            assert pair['native']['terminal_bit']==EXPECTED[word]
            assert pair['native']['runtime_host_disconnections']==0
            assert pair['sever']['runtime_host_disconnections']==2
            assert pair['native']['terminal_peer_native_born']==(word=='GG')
    # Independent receiver subnets A and B share the same core but B has one
    # additional feedback wire; they do not establish modular NAND closure.
    robust={'trials':0,'observation_failures':0,'details':[]}
    for v in VARIANTS:
        for word in BITS:
            for schedule in ('min','max','random'):
                for rs in range(16):
                    x=run(word,variant=v,scheduler=schedule,
                          seed=100+rs,relabel_seed=rs)
                    robust['trials']+=1
                    if x['terminal_observation']!=EXPECTED_TOKEN[word]:
                        robust['observation_failures']+=1
                        robust['details'].append([v,word,schedule,rs,x['terminal_observation']])
    assert robust['observation_failures']==0
    contexts={}; context_mismatches=[]; context_wrong_native=[]
    for v in VARIANTS:
        contexts[v]={}
        for c in CONTEXTS:
            contexts[v][c]={}
            for word in BITS:
                a=run(word,variant=v,context=c)
                b=run(word,variant=v,context=c,sever=True)
                item={'native':a['terminal_observation'],
                      'counterfactual':b['terminal_observation'],
                      'same_exact_observation':a['terminal_observation']==b['terminal_observation'],
                      'native_matches_canonical':a['terminal_observation']==EXPECTED_TOKEN[word],
                      'counterfactual_matches_canonical':b['terminal_observation']==EXPECTED_TOKEN[word],
                      'native_rewrites':a['native_rewrites'],
                      'severance_rewrites':b['native_rewrites']}
                contexts[v][c][word]=item
                if not item['same_exact_observation']:context_mismatches.append([v,c,word])
                if not item['native_matches_canonical']:context_wrong_native.append([v,c,word])
    assert len(context_mismatches)==4
    assert all(c.startswith(('epsilon@8.1','gamma@8.1')) and word=='GD'
               for v,c,word in context_mismatches)
    assert context_wrong_native==context_mismatches
    # Counterfactual baseline: without the initial active pair, the output
    # remains the same preprogrammed gamma default in all four worlds.
    no_trigger={v:{w:run(w,variant=v,source_cut=0) for w in BITS} for v in VARIANTS}
    assert all(no_trigger[v][w]['native_rewrites']==0 and
               no_trigger[v][w]['terminal_observation']==START_TOKEN
               for v in VARIANTS for w in BITS)
    return {'objective':'G-053','kernel_sha256':KERNEL_SHA,
            'native_witnesses':witnesses,'initial_agent_count':9,
            'receiver_variants':{'A':{'receiver_edges':[[[3,2],[9,0]],[[4,1],[9,2]]],
                                      'initial_wires':10},
                                 'B':{'receiver_edges':[[[3,2],[9,0]],[[4,1],[9,2]],[[3,1],[9,1]]],
                                      'initial_wires':11}},
            'canonical_exact_observations':EXPECTED_TOKEN,
            'initial_observation_identical':True,
            'exact_observation_invariant_under_aux_severance':True,
            'receiver_variant_comparisons':8,
            'robustness':robust,
            'initial_context_experiments':contexts,
            'context_world_pairs':len(VARIANTS)*len(CONTEXTS)*len(BITS),
            'context_exact_observation_mismatches':context_mismatches,
            'context_native_wrong_outputs':context_wrong_native,
            'no_trigger_controls':{v:{w:{'ticks':no_trigger[v][w]['native_rewrites'],
                                         'observation':no_trigger[v][w]['terminal_observation']}
                                      for w in BITS} for v in VARIANTS},
            'archived_native_rewrites':sum(witnesses[v][w][mode]['native_rewrites']
                                            for v in VARIANTS for w in BITS for mode in ('native','sever')),
            'native_only_runtime_in_baseline':True,
            'native_physical_carrier_detachment_demonstrated':False,
            'both_bit_values_native_born_terminal_carriers':False,
            'general_context_independence_demonstrated':False,
            'isolated_NAND_module_composition_demonstrated':False,
            'native_XOR_demonstrated':False}

if __name__=='__main__':
    d=experiment()
    (ROOT/'g053_results.json').write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'native_rewrites_replayed':d['archived_native_rewrites'],
                      'robustness':d['robustness']['trials'],
                      'contexts':d['context_world_pairs'],
                      'context_mismatches':d['context_exact_observation_mismatches']},indent=2))
