"""G-050: Closed-net, two-variable, native-born NAND gate.

Two independently assigned initial symbols, agent 2 (A) and agent 6 (B),
are the ONLY changes across the four worlds. Same eight agents, same nine
wires, one initial active pair, same delta receiver and surviving delta register.
After initialization, only the six-rule Universe.rewrite is invoked.
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
import random
from pathlib import Path
from genesis_kernel import Universe, digest
from g016_port import token
from g036_selector import relabel

ROOT = Path(__file__).resolve().parent
KERNEL_SHA = hashlib.sha256((ROOT / 'genesis_kernel.py').read_bytes()).hexdigest()
SYMBOL = {'G':'gamma','D':'delta'}
LABEL = {'gamma':'G','delta':'D'}
BITS = ('GG','GD','DG','DD')
ROLES = {'trigger':1,'input_a':2,'receiver':3,'register':4,'helper_delta':5,
         'input_b':6,'relay_delta':7,'relay_gamma':8}
EDGES = (
    ((1,0),(2,0)),  # sole initially active pair: trigger - input A
    ((3,1),(4,1)),  # original shared register observation
    ((1,2),(6,0)),  # input-B principal through first source auxiliary
    ((2,1),(5,0)),  # initial delta-helper route
    ((3,0),(2,2)),  # constant receiver principal path
    ((6,2),(1,1)),  # crossed auxiliary bridge
    ((5,1),(7,0)),  # delta auxiliary relay to secondary delta principal
    ((6,1),(8,0)),  # second-input auxiliary to gamma relay principal
    ((5,2),(7,2)),  # secondary route for gamma output of GD branch
)
INITIAL_OBSERVATION={'status':'linked','symbol':'delta','peer_port':1}
EXPECTED={'GG':'D','GD':'G','DG':'G','DD':'G'}
NATIVE_REWRITES={'GG':7,'GD':4,'DG':17,'DD':9}


def initialize(bits: str, *, cuts=(), capacity=180, fuel=150):
    if bits not in BITS:raise ValueError('G-050 inputs must be GG, GD, DG or DD')
    cuts=set(cuts)
    if not cuts.issubset(set(range(len(EDGES)))):raise ValueError('Invalid cut index')
    u=Universe(capacity=capacity, fuel=fuel)
    for symbol in ('gamma',SYMBOL[bits[0]],'delta','delta','delta',
                   SYMBOL[bits[1]],'delta','gamma'):
        u.new_agent(symbol)
    for i,(x,y) in enumerate(EDGES):
        if i not in cuts:u.connect(x,y)
    u.validate()
    return u,dict(ROLES)


def observe(u,roles):
    return token(u,(roles['register'],1)) if roles['register'] in u.agents else {'status':'lost'}


def output_symbol(u,roles):
    obs=observe(u,roles)
    if obs.get('status')=='linked' and obs.get('peer_port')==0:
        return LABEL.get(obs.get('symbol'),'?')
    return '?'


def drain(u,roles, *, scheduler='min', seed=0, trace=False, limit=140):
    if scheduler not in ('min','max','random'):raise ValueError('Unknown schedule')
    rng=random.Random(seed)
    initial_state=u.state() if trace else None
    initial_pairs=[tuple(x) for x in u.active_pairs()]
    initial_observation=observe(u,roles)
    original_ids=set(u.agents)
    births={}
    parents={tuple(p):None for p in initial_pairs}
    hits=[]
    history=[]
    for i in range(limit):
        active=[tuple(x) for x in u.active_pairs()]
        if not active:break
        pair=active[0] if scheduler=='min' else active[-1] if scheduler=='max' else rng.choice(active)
        symbols=[u.agents[x] for x in pair]
        ancestor=parents.get(pair)
        if pair not in parents:raise AssertionError('Active pair has no causal parent')
        if roles['receiver'] in pair:
            other=next(x for x in pair if x!=roles['receiver'])
            hits.append({'event':i,'carrier_symbol':u.agents[other],
                         'carrier_bit':LABEL[u.agents[other]],
                         'carrier_id':other,'native_born':other not in original_ids,
                         'birth_event':births.get(other),
                         'activation_parent':ancestor,
                         'receiver_symbol':u.agents[roles['receiver']]})
        before=digest(u.state()) if trace else None
        next_id=u.next_id
        rule=u.rewrite(*pair)
        born_ids=list(range(next_id,u.next_id))
        for new_id in born_ids:births[new_id]=i
        new_pairs=[tuple(p) for p in u.active_pairs() if tuple(p) not in active]
        for p in new_pairs:
            if p in parents:raise AssertionError('An active pair was reactivated illegally')
            parents[p]=i
        if trace:
            history.append({'event':i,'pair':list(pair),'symbols_before':symbols,
                            'activation_parent':ancestor,'rule':rule,
                            'born_ids':born_ids,'new_active_pairs':[list(p) for p in new_pairs],
                            'before_sha256':before,'after_sha256':digest(u.state())})
    else:
        raise RuntimeError('G-050 rewrite limit exceeded')
    peer=u.wires.get((roles['register'],1)) if roles['register'] in u.agents else None
    return {'initial_state':initial_state,
            'initial_active_pairs':[list(p) for p in initial_pairs],
            'initial_observation':initial_observation,
            'initial_agent_count':len(original_ids),
            'initial_fuel':u.fuel+u.tick,'fuel_remaining':u.fuel,
            'native_rewrites':u.tick,'native_births':u.next_id-len(original_ids)-1,
            'receiver_events':hits,'terminal_agent_count':len(u.agents),
            'terminal_active_pairs':[list(p) for p in u.active_pairs()],
            'terminal_observation':observe(u,roles),
            'terminal_bit':output_symbol(u,roles),
            'final_peer':list(peer) if peer else None,
            'final_peer_native_born':peer is not None and peer[0] in births,
            'final_sha256':digest(u.state()),
            'final_state':u.state() if trace else None,
            'events':history if trace else None}


def run(bits: str, *, scheduler='min', seed=0, relabel_seed=None,
        cuts=(), trace=False, fuel=150, capacity=180, strict=True):
    u,roles=initialize(bits,cuts=cuts,fuel=fuel,capacity=capacity)
    if relabel_seed is not None:
        u,roles=relabel(u,roles,relabel_seed)
    result=drain(u,roles,scheduler=scheduler,seed=seed,trace=trace)
    result.update({'input_bits':bits,'receiver_role_agent':roles['receiver'],
                   'register_role_agent':roles['register'],
                   'source_pair':[roles['trigger'],roles['input_a']],
                   'wire_cut_indices':list(cuts),
                   'scheduler':scheduler,
                   'runtime_host_agent_allocations':0,'runtime_host_connects':0})
    if strict:
        assert not cuts
        assert result['initial_agent_count']==8
        assert len(result['initial_active_pairs'])==1
        assert result['initial_observation']==INITIAL_OBSERVATION
        assert result['native_rewrites']==NATIVE_REWRITES[bits]
        assert result['terminal_active_pairs']==[]
        assert result['register_role_agent'] in u.agents
        assert result['terminal_bit']==EXPECTED[bits]
        assert result['terminal_observation']=={'status':'linked','symbol':SYMBOL[EXPECTED[bits]],'peer_port':0}
        assert result['final_peer_native_born']
        assert len(result['receiver_events'])==1
        hit=result['receiver_events'][0]
        assert hit['native_born'] and hit['birth_event'] is not None
        assert hit['carrier_bit']==EXPECTED[bits]
        assert hit['receiver_symbol']=='delta'
    return result


def experiments():
    cases={bits:run(bits,trace=True) for bits in BITS}
    initial=[cases[b]['initial_state'] for b in BITS]
    assert all(x['wires']==initial[0]['wires'] for x in initial)
    assert all(x['capacity']==initial[0]['capacity'] and x['fuel']==initial[0]['fuel'] for x in initial)
    assert all(x['agents'][i]==initial[0]['agents'][i] for x in initial for i in range(8) if i not in (1,5))
    # Full four-row input-combination truth table exhaustively evaluated.
    truth={b:cases[b]['terminal_bit'] for b in BITS}
    assert truth==EXPECTED
    controls={}
    for label,cuts in (('source_disabled',(0,)),('register_disconnected',(1,)),
                       ('input_b_route_disconnected',(2,)),('receiver_disconnected',(4,)),
                       ('cross_bridge_disconnected',(5,)),
                       ('secondary_delta_relay_disconnected',(6,))):
        controls[label]={b:run(b,cuts=cuts,strict=False) for b in BITS}
    assert all(controls['source_disabled'][b]['native_rewrites']==0 for b in BITS)
    assert all(controls['receiver_disconnected'][b]['receiver_events']==[] for b in BITS)
    assert all(controls['receiver_disconnected'][b]['terminal_observation']==INITIAL_OBSERVATION for b in BITS)
    assert all(controls['register_disconnected'][b]['terminal_observation']=={'status':'free'} for b in BITS)
    # A and B are each necessary: comparison with the other input held at G.
    assert truth['GG']!=truth['DG'] and truth['GG']!=truth['GD']
    # Multischeduler/relabeling robustness, not a universal confluence proof.
    robustness={'scheduler_relabel_comparisons':0,'failed':0,'details':{},
                'random_unrelabelled_trials':0}
    for b in BITS:
        for scheduler in ('min','max','random'):
            for relabel_seed in range(32):
                r=run(b,scheduler=scheduler,seed=relabel_seed,
                      relabel_seed=relabel_seed if relabel_seed else None,strict=False)
                robustness['scheduler_relabel_comparisons']+=1
                if (r['terminal_bit']!=EXPECTED[b] or
                    r['native_rewrites']!=NATIVE_REWRITES[b] or
                    len(r['receiver_events'])!=1 or
                    r['receiver_events'][0]['carrier_bit']!=EXPECTED[b] or
                    not r['receiver_events'][0]['native_born'] or
                    not r['final_peer_native_born']):
                    robustness['failed']+=1
                    robustness['details'][f'{b}:{scheduler}:{relabel_seed}']=r
        for random_seed in range(40):
            r=run(b,scheduler='random',seed=50000+random_seed,strict=False)
            robustness['random_unrelabelled_trials']+=1
            assert r['terminal_bit']==EXPECTED[b] and r['native_rewrites']==NATIVE_REWRITES[b]
    assert robustness['failed']==0
    return {'objective':'G-050','kernel_sha256':KERNEL_SHA,
            'initial_agent_count':8,'initial_wire_count':len(EDGES),
            'initial_active_pairs':1,'variable_initial_symbols':[2,6],
            'fixed_receiver_role':3,'fixed_register_role':4,
            'input_bit_encoding':{'G':'gamma','D':'delta'},
            'truth_function':'NAND (gamma=1, delta=0)',
            'native_carrier_truth_table':EXPECTED,
            'register_terminal_truth_table':truth,
            'register_initial_readout_identical':True,
            'all_four_initial_wire_geometries_identical':True,
            'initial_world_is_finite':True,
            'runtime_host_agent_allocations':0,'runtime_host_connects':0,
            'strict_native_only_after_initialization':True,
            'four_case_witnesses':cases,'controls':controls,
            'robustness':robustness,
            'total_archived_native_rewrites':sum(w['native_rewrites'] for w in cases.values()),
            'both_initial_inputs_causally_necessary_in_truth_table':True,
            'compositional_logic_demonstrated':True,
            'xor_demonstrated':False,
            'independent_new_entropy_demonstrated':False,
            'open_ended_native_assembly_demonstrated':False,
            'autonomous_intelligence_demonstrated':False}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--save',action='store_true')
    args=p.parse_args()
    result=experiments()
    if args.save:
        (ROOT/'g050_results.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'truth_table':result['native_carrier_truth_table'],
                      'rewrites':{b:result['four_case_witnesses'][b]['native_rewrites'] for b in BITS},
                      'robustness':{k:v for k,v in result['robustness'].items() if k!='details'},
                      'archived_native_rewrites':result['total_archived_native_rewrites']},indent=2))

if __name__=='__main__':main()
