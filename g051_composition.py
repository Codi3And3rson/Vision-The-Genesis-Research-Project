"""G-051: two non-equivalent closed-net composition witnesses.

'cascade': 12-agent, three independently initialized symbols, terminal truth
  NAND(NAND(A,B),C) at an initially constant physical register. First-stage
  carrier is native-born; second input C is consumed by a native-born partner.
  The second stage's zero cases intentionally retain a default output state.
'direct': eight-agent proof that the native-born G-050 output carrier directly
  interacts with an independently initialized third-input receiver. This is NOT
  an isolated NAND-of-NAND gate; its terminal truth table differs.

After construction NO host mutation is performed: only Universe.rewrite.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import random
from pathlib import Path
from genesis_kernel import Universe, digest
from g016_port import token
from g036_selector import relabel
from g050_nand import EDGES, EXPECTED, SYMBOL

ROOT=Path(__file__).resolve().parent
KERNEL_SHA=hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest()
WORDS=tuple(a+b+c for a in 'GD' for b in 'GD' for c in 'GD')
EXPECTED_CASCADE={w:('D' if EXPECTED[w[:2]]=='G' and w[2]=='G' else 'G') for w in WORDS}
EXPECTED_DIRECT=dict(zip(WORDS,'DDDGGGDG'))
INITIAL_OUTPUT={'status':'linked','symbol':'delta','peer_port':1}
ROLE_BASE={'trigger':1,'a':2,'receiver':3,'internal_register':4,
           'helper_delta':5,'b':6,'relay_delta':7,'relay_gamma':8}
COUPLED_EDGES=tuple(e for i,e in enumerate(EDGES) if i!=1)+(
    ((3,1),(9,0)),    # first-stage receiver's auxiliary launches C coupling
    ((3,2),(10,0)),   # fixed gamma helper on other receiving auxiliary
    ((9,1),(4,1)),    # internal register (NOT observed as output)
    ((9,2),(11,0)),   # C auxiliary route to terminal relay delta
    ((11,1),(12,1)),  # independent original output register, constant at time 0
)


def initialize(word,*,mode='cascade',cuts=(),fuel=200,capacity=260):
    if word not in WORDS:raise ValueError('Expected G/D/G three-symbol word')
    if mode not in ('cascade','direct'):raise ValueError('Invalid construction mode')
    edges=COUPLED_EDGES if mode=='cascade' else EDGES
    cut=set(cuts)
    if cut.difference(range(len(edges))):raise ValueError('Invalid pre-initialization cut')
    u=Universe(capacity=capacity,fuel=fuel)
    symbols=['gamma',SYMBOL[word[0]],'delta' if mode=='cascade' else SYMBOL[word[2]],
             'delta','delta',SYMBOL[word[1]],'delta','gamma']
    if mode=='cascade':symbols.extend([SYMBOL[word[2]],'gamma','delta','delta'])
    for s in symbols:u.new_agent(s)
    for i,(a,b) in enumerate(edges):
        if i not in cut:u.connect(a,b)
    u.validate()
    roles=dict(ROLE_BASE)
    if mode=='cascade':roles.update({'c':9,'helper_gamma':10,'terminal_hub':11,'output_register':12})
    else:roles.update({'c':3,'output_register':4})
    return u,roles


def readout(u,roles):
    node=roles['output_register']
    return token(u,(node,1)) if node in u.agents else {'status':'lost'}


def output_bit(obs):
    if obs.get('status')!='linked':return '?'
    return {'gamma':'G','delta':'D'}.get(obs.get('symbol'),'?')


def execute(u,roles,*,mode='cascade',scheduler='min',seed=0,trace=False,max_rewrites=180):
    if scheduler not in ('min','max','random'):raise ValueError('Invalid scheduler')
    randomizer=random.Random(seed)
    initial_state=u.state() if trace else None
    initial_obs=readout(u,roles)
    initially_active=[list(p) for p in u.active_pairs()]
    original=set(u.agents)
    born_at={};activated_by={tuple(p):None for p in u.active_pairs()}
    received=[]; c_events=[]; output_hub_events=[]; events=[]
    peak_agents=len(u.agents)
    for i in range(max_rewrites):
        active=[tuple(p) for p in u.active_pairs()]
        if not active:break
        pair=(active[0] if scheduler=='min' else active[-1] if scheduler=='max'
              else randomizer.choice(active))
        if pair not in activated_by:raise AssertionError('Unattributed active pair')
        parent=activated_by[pair]
        syms=[u.agents[j] for j in pair]
        if roles['receiver'] in pair:
            carrier=next(j for j in pair if j!=roles['receiver'])
            received.append({'event':i,'carrier':carrier,'symbol':u.agents[carrier],
                             'born':carrier in born_at,'birth_event':born_at.get(carrier),
                             'activation_parent':parent})
        if mode=='cascade' and roles['c'] in pair:
            carrier=next(j for j in pair if j!=roles['c'])
            c_events.append({'event':i,'partner':carrier,'symbol':u.agents[carrier],
                             'born':carrier in born_at,'birth_event':born_at.get(carrier),
                             'activation_parent':parent})
        if mode=='cascade' and roles['terminal_hub'] in pair:
            output_hub_events.append(i)
        before=digest(u.state()) if trace else None
        old_id=u.next_id
        rule=u.rewrite(*pair)
        births=list(range(old_id,u.next_id))
        for j in births:born_at[j]=i
        newly_active=[tuple(p) for p in u.active_pairs() if tuple(p) not in active]
        for p in newly_active:
            if p in activated_by:raise AssertionError('Active pair reused')
            activated_by[p]=i
        if trace:
            events.append({'event':i,'pair':list(pair),'symbols_before':syms,
                           'activation_parent':parent,'rule':rule,'born_ids':births,
                           'new_active_pairs':[list(p) for p in newly_active],
                           'before_sha256':before,'after_sha256':digest(u.state())})
        peak_agents=max(peak_agents,len(u.agents))
    else:raise RuntimeError('Native rewrite bound reached')
    output=readout(u,roles)
    endpoint=u.wires.get((roles['output_register'],1)) if roles['output_register'] in u.agents else None
    return {'initial_state':initial_state,'initial_observation':initial_obs,
            'initial_active_pairs':initially_active,'initial_agent_count':len(original),
            'initial_wire_count':len(initial_state['wires']) if trace else None,
            'initial_fuel':u.fuel+u.tick,'native_rewrites':u.tick,
            'native_births':len(born_at),'peak_live_agents':peak_agents,
            'terminal_agents':len(u.agents),'terminal_active_pairs':[list(p) for p in u.active_pairs()],
            'first_receiver_events':received,'third_input_events':c_events,
            'terminal_hub_events':output_hub_events,'terminal_observation':output,
            'terminal_bit':output_bit(output),
            'terminal_peer':list(endpoint) if endpoint else None,
            'terminal_peer_native_born':endpoint is not None and endpoint[0] in born_at,
            'terminal_fuel':u.fuel,'terminal_sha256':digest(u.state()),
            'final_state':u.state() if trace else None,'events':events if trace else None}


def run(word,*,mode='cascade',scheduler='min',seed=0,relabel_seed=None,
        cuts=(),trace=False,strict=True,fuel=200,capacity=260):
    u,roles=initialize(word,mode=mode,cuts=cuts,fuel=fuel,capacity=capacity)
    if relabel_seed is not None:u,roles=relabel(u,roles,relabel_seed)
    result=execute(u,roles,mode=mode,scheduler=scheduler,seed=seed,trace=trace)
    result.update({'input_word':word,'mode':mode,'scheduler':scheduler,'relabel_seed':relabel_seed,
                   'role_agents':roles,'pre_initialization_cuts':list(cuts),
                   'runtime_host_allocations':0,'runtime_host_connections':0})
    if strict:
        assert not cuts
        assert len(result['initial_active_pairs'])==1
        assert result['terminal_active_pairs']==[]
        assert len(result['first_receiver_events'])==1
        assert result['first_receiver_events'][0]['born']
        assert result['first_receiver_events'][0]['symbol']==SYMBOL[EXPECTED[word[:2]]]
        assert result['terminal_peer_native_born'] if mode=='direct' else True
        if mode=='cascade':
            assert result['initial_agent_count']==12
            assert result['initial_observation']==INITIAL_OUTPUT
            assert len(result['third_input_events'])==1
            assert result['third_input_events'][0]['born']
            assert result['terminal_bit']==EXPECTED_CASCADE[word]
            assert (result['terminal_peer_native_born'] == (result['terminal_bit']=='G'))
            assert result['third_input_events'][0]['event']>result['first_receiver_events'][0]['event'] if scheduler=='min' and relabel_seed is None else True
        else:
            assert result['initial_agent_count']==8
            assert result['terminal_bit']==EXPECTED_DIRECT[word]
    return result


def controls():
    # Indices of important structural edges in the twelve-agent construction.
    names={'source_silenced':0,
           'first_carrier_disconnected':next(i for i,e in enumerate(COUPLED_EDGES) if e==((3,0),(2,2))),
           'third_input_disconnected':next(i for i,e in enumerate(COUPLED_EDGES) if e==((3,1),(9,0))),
           'hub_disconnected':next(i for i,e in enumerate(COUPLED_EDGES) if e==((9,2),(11,0))),
           'output_register_disconnected':next(i for i,e in enumerate(COUPLED_EDGES) if e==((11,1),(12,1)))}
    data={name:{word:run(word,cuts=(cut,),strict=False) for word in WORDS}
          for name,cut in names.items()}
    for word in WORDS:
        assert data['source_silenced'][word]['native_rewrites']==0
        assert data['first_carrier_disconnected'][word]['first_receiver_events']==[]
        assert data['first_carrier_disconnected'][word]['third_input_events']==[]
        assert data['third_input_disconnected'][word]['third_input_events']==[]
        assert data['output_register_disconnected'][word]['terminal_observation']=={'status':'free'}
    return {'cut_indices':names,'outcomes':data}


def robustness(relabel_count=16,random_count=24):
    summary={'scheduled_relabelled_trials':0,'random_trials':0,
             'failed':0,'witness_rewrites':{},'errors':[]}
    for mode in ('direct','cascade'):
        for word in WORDS:
            base=run(word,mode=mode)
            summary['witness_rewrites'][f'{mode}:{word}']=base['native_rewrites']
            for seed in range(relabel_count):
                for schedule in ('min','max','random'):
                    r=run(word,mode=mode,scheduler=schedule,seed=seed+1700,
                          relabel_seed=seed,strict=False)
                    summary['scheduled_relabelled_trials']+=1
                    if (r['terminal_bit']!=base['terminal_bit'] or
                        len(r['first_receiver_events'])!=1 or
                        not r['first_receiver_events'][0]['born'] or
                        bool(r['terminal_active_pairs']) or
                        (mode=='cascade' and (r['initial_observation']!=INITIAL_OUTPUT or
                          len(r['third_input_events'])!=1 or
                          not r['third_input_events'][0]['born']))):
                        summary['failed']+=1
                        summary['errors'].append([mode,word,schedule,seed,r['terminal_bit']])
            for seed in range(random_count):
                r=run(word,mode=mode,scheduler='random',seed=seed+60000,strict=False)
                summary['random_trials']+=1
                if (r['terminal_bit']!=base['terminal_bit'] or r['terminal_active_pairs'] or
                    len(r['first_receiver_events'])!=1 or
                    (mode=='cascade' and len(r['third_input_events'])!=1)):
                    summary['failed']+=1;summary['errors'].append([mode,word,'random',seed,r['terminal_bit']])
    assert summary['failed']==0
    return summary


def experiment():
    witnesses={mode:{w:run(w,mode=mode,trace=True) for w in WORDS}
               for mode in ('direct','cascade')}
    for mode in witnesses:
        initial=[witnesses[mode][w]['initial_state'] for w in WORDS]
        assert all(x['wires']==initial[0]['wires'] for x in initial)
        assert all(x['capacity']==initial[0]['capacity'] for x in initial)
        varying={'cascade':{2,6,9},'direct':{2,3,6}}[mode]
        assert all(x['agents'][i]==initial[0]['agents'][i] for x in initial
                   for i in range(len(initial[0]['agents'])) if i not in {j-1 for j in varying})
    control=controls();robust=robustness()
    data={'objective':'G-051','kernel_sha256':KERNEL_SHA,
          'primary_boolean_function':'NAND(NAND(A,B),C)',
          'primary_expected_truth':EXPECTED_CASCADE,
          'direct_control_truth':EXPECTED_DIRECT,
          'two_connected_witnesses':witnesses,
          'pre_initialization_cut_controls':control,
          'robustness':robust,
          'archived_native_rewrites':sum(x['native_rewrites'] for mode in witnesses.values() for x in mode.values()),
          'zero_runtime_host_allocations':True,'zero_runtime_host_connections':True,
          'all_first_carriers_native_born':True,'all_cascade_third_input_partners_native_born':True,
          'all_primary_initial_output_observations_equal':True,
          'primary_zero_output_branches_retain_default':True,
          'direct_witness_is_NAND_of_NAND':False,
          'two_independent_reusable_G050_modules_established':False,
          'native_XOR_established':False,'open_ended_reproduction_established':False}
    return data


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--write',action='store_true');args=parser.parse_args()
    d=experiment()
    if args.write:
        (ROOT/'g051_results.json').write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'release':'G-051',
                      'cascade_truth':{k:d['two_connected_witnesses']['cascade'][k]['terminal_bit'] for k in WORDS},
                      'direct_truth':{k:d['two_connected_witnesses']['direct'][k]['terminal_bit'] for k in WORDS},
                      'archived_native_rewrites':d['archived_native_rewrites'],
                      'robustness':{k:v for k,v in d['robustness'].items() if k not in ('errors','witness_rewrites')}},indent=2))
if __name__=='__main__':main()
