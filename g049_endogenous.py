"""G-049: A closed, six-agent endogenous binary inversion transducer.

The initial source agent at (input_bit, principal) is either gamma or delta.
Everything else, including ALL wires and the receiver, is identical.
The initial net contains one active pair. After initialization, the runner
invokes ONLY the original Universe.rewrite transition, never new_agent/connect.

This creates a computed native-born second carrier NOT(initial bit) and records
it in a surviving, predeclared receiver register. No independent entropy,
ongoing autonomous choice, fresh resource acquisition or life is claimed.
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
BIT_SYMBOL = {'G':'gamma','D':'delta'}
INVERSE = {'G':'D','D':'G'}
EDGES = (
    ((1,0),(2,0)),  # sole initial active principal pair
    ((3,1),(4,1)),  # initially identical persistent receiver observation
    ((1,2),(6,0)),  # gamma-side route toward gamma helper
    ((2,1),(5,0)),  # variable-agent side route toward delta helper
    ((3,0),(2,2)),  # fixed receiver inlet; NEVER retargeted
    ((6,2),(1,1)),  # crossed native auxiliary path
)
ROLES = {'source_gamma':1,'source_bit':2,'receiver':3,'register':4,
         'helper_delta':5,'helper_gamma':6}
INITIAL_READOUT = {'status':'linked','symbol':'gamma','peer_port':1}


def initial(bit='G', *, helpers=('delta','gamma'), cut=None, fuel=100, capacity=80):
    """Construct a complete finite seed. No future contacts are permitted."""
    if bit not in BIT_SYMBOL:raise ValueError('Only G/D inputs are supported')
    if len(helpers)!=2 or any(h not in ('gamma','delta') for h in helpers):
        raise ValueError('Helper symbols must be gamma/delta')
    u=Universe(capacity=capacity,fuel=fuel)
    for symbol in ('gamma',BIT_SYMBOL[bit],'gamma','delta',*helpers):
        u.new_agent(symbol)
    for i,(p,q) in enumerate(EDGES):
        if cut is not None and i==cut:continue
        u.connect(p,q)
    u.validate()
    return u,dict(ROLES)


def readout(u,roles):
    return token(u,(roles['register'],1))


def output_bit(u,roles):
    t=readout(u,roles)
    if t.get('status')=='linked' and t.get('peer_port')==0:
        return {'gamma':'G','delta':'D'}.get(t.get('symbol'),'?')
    return '?'


def execute(u,roles, *, scheduler='min', seed=0, trace=False, limit=80):
    """Only original Universe.rewrite mutates world; record causal activation graph."""
    if scheduler not in ('min','max','random'):raise ValueError('Invalid scheduler')
    rng=random.Random(seed)
    original_agents=set(u.agents)
    initially_active=u.active_pairs()
    initial_state=u.state() if trace else None
    initial_readout=readout(u,roles) if roles['register'] in u.agents else {'status':'lost'}
    activation_parent={tuple(p):None for p in initially_active}
    births={}
    receiver_hits=[]
    events=[]
    for step in range(limit):
        pairs=u.active_pairs()
        if not pairs:break
        pair=(pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max'
              else rng.choice(pairs))
        pair=tuple(pair)
        ancestor=activation_parent.get(pair)
        old_next=u.next_id
        old_symbols=[u.agents[x] for x in pair]
        if roles['receiver'] in pair:
            other=next(x for x in pair if x!=roles['receiver'])
            receiver_hits.append({'event':step,'symbol':u.agents[other],
                                  'native_born':other not in original_agents,
                                  'carrier_id':other,'birth_event':births.get(other),
                                  'activation_parent':ancestor})
        before_sha=digest(u.state()) if trace else None
        rule=u.rewrite(*pair)
        new_ids=list(range(old_next,u.next_id))
        births.update({j:step for j in new_ids})
        new_pairs=[tuple(p) for p in u.active_pairs() if tuple(p) not in pairs]
        for p in new_pairs:
            if p in activation_parent:
                # Once a pair was consumed its IDs cannot reappear. Other
                # unchanged concurrent pairs are excluded by the difference.
                raise AssertionError('Unexpected reused active pair')
            activation_parent[p]=step
        if trace:
            events.append({'event':step,'pair':list(pair),'symbols_before':old_symbols,
                           'activation_parent':ancestor,'rule':rule,
                           'born_ids':new_ids,
                           'new_active_pairs':[list(p) for p in new_pairs],
                           'before_sha256':before_sha,'after_sha256':digest(u.state())})
    else:
        raise RuntimeError('Closed-net rewrite limit reached')
    return {'initial_state':initial_state,'initial_active_pairs':[list(p) for p in initially_active],
            'initial_observation':initial_readout,
            'initial_agent_count':len(original_agents),
            'initial_fuel':u.fuel+u.tick,
            'fuel_remaining':u.fuel,
            'native_rewrites':u.tick,
            'native_births':u.next_id-len(original_agents)-1,
            'terminal_agent_count':len(u.agents),
            'terminal_active_pairs':[list(p) for p in u.active_pairs()],
            'receiver_events':receiver_hits,
            'terminal_observation':readout(u,roles),
            'terminal_bit':output_bit(u,roles),
            'final_sha256':digest(u.state()),
            'final_state':u.state() if trace else None,
            'events':events if trace else None}


def run(bit='G', *, scheduler='min', seed=0, relabel_seed=None, trace=False):
    u,roles=initial(bit)
    if relabel_seed is not None:
        u,roles=relabel(u,roles,relabel_seed)
    result=execute(u,roles,scheduler=scheduler,seed=seed,trace=trace)
    assert result['initial_agent_count']==6
    assert len(result['initial_active_pairs'])==1
    assert result['initial_observation']==INITIAL_READOUT
    assert result['terminal_active_pairs']==[]
    assert len(result['receiver_events'])==1
    hit=result['receiver_events'][0]
    assert hit['native_born'] and hit['birth_event'] is not None
    assert hit['symbol']==BIT_SYMBOL[INVERSE[bit]]
    assert result['terminal_bit']==INVERSE[bit]
    assert result['native_rewrites']==(3 if bit=='G' else 7)
    result.update({'first_input':bit,'computed_second_message':INVERSE[bit],
                   'same_initial_wires_for_both_inputs':True,
                   'no_host_contacts_or_packet_allocation_after_initialization':True,
                   'input_role_agent':roles['source_bit'],'receiver_role_agent':roles['receiver'],
                   'register_role_agent':roles['register'],
                   'source_pair':[roles['source_gamma'],roles['source_bit']]})
    return result


def helper_panel():
    outcomes=[]
    for x,y in itertools.product(('gamma','delta'),repeat=2):
        line={'helper_delta_position':x,'helper_gamma_position':y,'trial':[]}
        for bit in ('G','D'):
            u,roles=initial(bit,helpers=(x,y))
            r=execute(u,roles)
            line['trial'].append({'first_input':bit,'receiver_carriers':[
                {'symbol':h['symbol'],'native_born':h['native_born']} for h in r['receiver_events']],
                'output_bit':r['terminal_bit'],'native_rewrites':r['native_rewrites'],
                'quiescent':not r['terminal_active_pairs']})
        line['full_inversion']=all(
            len(t['receiver_carriers'])==1 and t['receiver_carriers'][0]=={
                'symbol':BIT_SYMBOL[INVERSE[t['first_input']]],'native_born':True}
            and t['output_bit']==INVERSE[t['first_input']] and t['quiescent']
            for t in line['trial'])
        outcomes.append(line)
    return outcomes


def intervention(cut,bit):
    u,roles=initial(bit,cut=cut)
    r=execute(u,roles)
    return {'removed_initial_edge_index':cut,'removed_edge':[list(p) for p in EDGES[cut]],
            'first_input':bit,'initial_active_pairs':len(r['initial_active_pairs']),
            'receiver_carrier_symbols':[h['symbol'] for h in r['receiver_events']],
            'native_rewrites':r['native_rewrites'],
            'initial_readout':r['initial_observation'],
            'terminal_readout':r['terminal_observation'],
            'computed_second_message':r['terminal_bit']}


def no_source(bit):return intervention(0,bit)
def receiver_cut(bit):return intervention(4,bit)
def source_bridge_cut(bit):return intervention(5,bit)


def robustness(relabels=16):
    summary={'relabel_trials':0,'schedule_trials':0,'total_comparisons':0}
    for bit in 'GD':
        base=run(bit)
        for rep in range(relabels):
            for schedule,seed in [('min',0),('max',0),('random',1000+rep)]:
                r=run(bit,scheduler=schedule,seed=seed,relabel_seed=rep)
                assert r['terminal_bit']==base['terminal_bit']
                assert r['native_rewrites']==base['native_rewrites']
                assert r['receiver_events'][0]['symbol']==base['receiver_events'][0]['symbol']
                summary['total_comparisons']+=1
                summary['relabel_trials']+=1
                if schedule!='min':summary['schedule_trials']+=1
    return summary


def experiment():
    witnesses={b:run(b,trace=True) for b in 'GD'}
    panel=helper_panel()
    controls={k:{b:fn(b) for b in 'GD'} for k,fn in [
        ('source_disabled',no_source),('receiver_cut',receiver_cut),
        ('bridge_cut',source_bridge_cut)]}
    assert sum(row['full_inversion'] for row in panel)==1
    assert controls['source_disabled']['G']['native_rewrites']==0
    assert controls['receiver_cut']['G']['computed_second_message']=='?'
    assert controls['receiver_cut']['D']['computed_second_message']=='?'
    return {'release':'G-049','kernel_sha256':KERNEL_SHA,'strict_native_only':True,
            'constant_initial_edge_geometry':[[list(a),list(b)] for a,b in EDGES],
            'initial_agent_count':6,'sole_input_variation':'symbol of original agent 2',
            'initial_observation_identical':True,
            'terminal_map':{'G':'D','D':'G'},'witnesses':witnesses,
            'helper_alphabet_panel':panel,'helper_full_inversion_count':1,
            'controls':controls,'robustness':robustness(),
            'total_archived_native_rewrites':sum(w['native_rewrites'] for w in witnesses.values()),
            'runtime_host_packet_allocation':0,'runtime_host_connect_or_retarget':0,
            'second_message_causally_computed':True,
            'independent_new_entropy_demonstrated':False,
            'self_sustaining_communication_demonstrated':False}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--save',action='store_true')
    args=parser.parse_args()
    result=experiment()
    if args.save:
        (ROOT/'g049_results.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('witnesses','controls','helper_alphabet_panel')},indent=2))
