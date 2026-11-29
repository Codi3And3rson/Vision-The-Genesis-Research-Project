"""G-045 strong witness: native binary pointer handoff plus per-stage write-once bits.

The SEED preconstructs a finite number of next gates and readout registers.
The HOST constructs an identical three-agent packet for each symbol, reads the
root pointer, and makes exactly one (moving-target) principal contact.
Only Universe.rewrite makes the pointer and register transitions. A persistent
physical dock, autonomous packet routing, unbounded memory and growth are NOT
shown. The six founding interaction-combinator rules are unchanged.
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
from g036_selector import relabel
from g041_gate_bank import native_drain

ROOT=Path(__file__).resolve().parent
KERNEL_SHA=hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest()
SYMS=('gamma','delta')


def build(stages=1, *, capacity=None, fuel=None):
    if not isinstance(stages,int) or stages<1:raise ValueError('At least one stage required')
    u=Universe(capacity=capacity or max(128,12*stages+40),
               fuel=fuel or max(100,5*stages+20))
    root=u.new_agent('delta')
    gates=[u.new_agent('gamma') for _ in range(stages+1)]
    blockers=[u.new_agent('gamma') for _ in range(stages)]
    taps=[u.new_agent('gamma') for _ in range(stages)]
    registers=[u.new_agent('delta') for _ in range(stages)]
    roles={'root':root}
    for name,agents in [('gate',gates),('blocker',blockers),('tap',taps),('register',registers)]:
        roles.update({f'{name}_{i}':n for i,n in enumerate(agents)})
    u.connect((root,1),(gates[0],1))
    for i in range(stages):
        u.connect((gates[i],2),(blockers[i],0))
        u.connect((blockers[i],2),(gates[i+1],1))
        u.connect((blockers[i],1),(taps[i],0))
        u.connect((taps[i],1),(registers[i],1))
    u.validate()
    assert not u.active_pairs()
    assert len(u.agents)==4*stages+2
    return u,roles


def root_target(u,root):
    """Host dereferences one anchored auxiliary edge. This is host routing."""
    p=u.wires.get((root,1))
    if p is None or p[1]!=1 or u.agents.get(p[0])!='gamma' or (p[0],0) in u.wires:
        return None
    return p[0]


def packet(u,bit):
    """Fixed geometry, variable payload, constant gamma carrier/helper."""
    if bit not in SYMS:raise ValueError('Binary input only')
    m=u.new_agent('gamma')
    p=u.new_agent('gamma')
    b=u.new_agent(bit)
    u.connect((m,1),(p,0))
    u.connect((m,2),(p,1))
    u.connect((p,2),(b,0))
    assert not u.active_pairs(),'Packet must be dormant prior to contact'
    return [m,p,b]


def read_bit(u,register):
    """A readout is meaningful only after that stage has been written."""
    observation=token(u,(register,1))
    if observation['status']=='free':return 'G'
    if observation['status']=='linked' and observation['peer_port']==0 and observation['symbol']=='delta':return 'D'
    return '?'


def send(u,roles,stage,bit,*,trace=False,scheduler='min',sched_seed=0):
    """One host contact and exactly three native rewrites; no host rewiring of seed.

    The first two annihilations hand root to the next prebuilt gate. The third
    reaction, gamma-gamma for G or gamma-delta for D, writes the stage register.
    """
    if bit not in SYMS:raise ValueError('Invalid bit')
    root=roles['root'];reg=roles[f'register_{stage}']
    current=root_target(u,root)
    if current is None:raise ValueError('Root lacks a ready gate')
    assert current==roles[f'gate_{stage}']
    assert u.agents[reg]=='delta' and reg in u.agents
    before=token(u,(reg,1))
    assert before=={'status':'linked','symbol':'gamma','peer_port':1}
    root_edge_before=u.wires[(root,1)]
    initial=u.state() if trace else None
    ids=packet(u,bit)
    prepared=u.state() if trace else None
    assert u.wires[(root,1)]==root_edge_before
    assert token(u,(reg,1))==before
    u.connect((ids[0],0),(current,0)) # only seed-side host contact
    contacted=u.state() if trace else None
    assert u.wires[(root,1)]==root_edge_before
    assert token(u,(reg,1))==before
    next_id_before=u.next_id
    count,events=native_drain(u,scheduler=scheduler,seed_value=sched_seed+stage*913,
                              horizon=100,trace=trace)
    next_gate=roles[f'gate_{stage+1}']
    assert count==3 and not u.active_pairs()
    assert u.wires[(root,1)]==(next_gate,1)
    assert (next_gate,0) not in u.wires
    assert current not in u.agents and reg in u.agents and root in u.agents
    expected='G' if bit=='gamma' else 'D'
    assert read_bit(u,reg)==expected
    return {'index':stage,'payload_symbol':bit,'code':expected,
            'host_target_id':current,'packet_ids':ids,'root_before':list(root_edge_before),
            'root_after':list(u.wires[(root,1)]),'next_gate_ready':True,
            'register_id':reg,'register_before':before,'register_after':token(u,(reg,1)),
            'register_changed_by_host_contact':False,
            'register_changed_by_native':True,
            'native_rewrites':count,'native_birth_ids':list(range(next_id_before,u.next_id)),
            'final_state_sha256':digest(u.state()),
            **({'before_state':initial,'prepared_state':prepared,'contacted_state':contacted,
                'native_events':events,'after_state':u.state()} if trace else {})}


def run(word,*,trace=False,relabel_seed=None,scheduler='min',sched_seed=0):
    if isinstance(word,str):
        if not word or any(c not in 'GD' for c in word):raise ValueError('Expected nonempty G/D word')
        word=tuple({'G':'gamma','D':'delta'}[c] for c in word)
    else:
        word=tuple(word)
        if not word or any(s not in SYMS for s in word):raise ValueError('Invalid binary word')
    u,roles=build(len(word))
    if relabel_seed is not None:u,roles=relabel(u,roles,relabel_seed)
    initial=u.state() if trace else None
    steps=[]
    for i,bit in enumerate(word):
        # All prior written registers must remain valid, while future registers
        # are still untouched by host/new packets.
        old=''.join(read_bit(u,roles[f'register_{j}']) for j in range(i))
        step=send(u,roles,i,bit,trace=trace,scheduler=scheduler,sched_seed=sched_seed)
        assert ''.join(read_bit(u,roles[f'register_{j}']) for j in range(i))==old
        steps.append(step)
    code=''.join(read_bit(u,roles[f'register_{j}']) for j in range(len(word)))
    expected=''.join('G' if x=='gamma' else 'D' for x in word)
    assert code==expected
    assert root_target(u,roles['root'])==roles[f'gate_{len(word)}']
    born=sum(len(x['native_birth_ids']) for x in steps)
    assert born==4*word.count('delta')
    return {'input_word':expected,'output_code':code,
            'accepted':len(steps),'all_stages_ready':True,
            'native_rewrites':sum(x['native_rewrites'] for x in steps),
            'native_births':born,'initial_agents':4*len(word)+2,
            'host_packet_agents_added':3*len(word),
            'terminal_agents':len(u.agents),'prebuilt_next_gates':len(word),
            'prebuilt_registers':len(word),
            'root_id':roles['root'],'roles':roles,'stages':steps,
            'next_gate_ready':True,
            'fixed_external_dock':False,'host_dereferences_root_pointer':True,
            'seed_circuit_grows_linearly_with_message_budget':True,
            **({'initial_state':initial,'final_state':u.state()} if trace else {})}


def exhaustive(depth=8):
    codes=set();stats=Counter();first_examples=[]
    for bits in itertools.product('GD',repeat=depth):
        word=''.join(bits)
        result=run(word)
        assert result['accepted']==depth and result['output_code']==word
        if len(first_examples)<5:first_examples.append({'word':word,'readout':result['output_code'],
            'native_rewrites':result['native_rewrites'],'native_births':result['native_births']})
        codes.add(result['output_code']);stats['attempted']+=1
        stats['total_native_rewrites']+=result['native_rewrites']
        stats['total_native_births']+=result['native_births']
        stats['completed']+=1
    return {'depth':depth,'histories':2**depth,'distinct_codes':len(codes),
            'stats':dict(stats),'first_examples':first_examples,
            'claim':'all binary histories decoded at a prebuilt vector of stage registers'}


def invariance(depth=8,seeds=8):
    words=('G'*depth,'D'*depth,('GD'*(depth//2+1))[:depth],('DGGD'*(depth//4+1))[:depth])
    c=Counter()
    for w in words:
        base=run(w)
        for seed in range(seeds):
            r=run(w,relabel_seed=seed)
            assert r['output_code']==base['output_code']==w
            assert r['native_rewrites']==base['native_rewrites']
            c['relabel_checks']+=1
        for scheduler,n in (('max',0),('random',11),('random',89)):
            r=run(w,scheduler=scheduler,sched_seed=n)
            assert r['output_code']==w and r['native_rewrites']==base['native_rewrites']
            c['scheduling_checks']+=1
    return dict(c)


def controls(*,trace=True):
    u,roles=build(1);root=roles['root'];reg=roles['register_0']
    initial=u.state();before=token(u,(reg,1));anchored=u.wires[(root,1)]
    sham=Universe.from_state(initial)
    ids=packet(sham,'gamma')
    assert not sham.active_pairs()
    assert token(sham,(reg,1))==before and sham.wires[(root,1)]==anchored
    control_sham={'before_state':initial,'packet_ids':ids,'after_packet_state':sham.state(),
                  'native_rewrites':0,'root_unchanged':True,'register_unchanged':True}
    decoy=Universe.from_state(initial)
    other=decoy.new_agent('gamma')
    ids=packet(decoy,'gamma')
    decoy.connect((ids[0],0),(other,0))
    contacted=decoy.state()
    count,events=native_drain(decoy,trace=True)
    assert count==1 and token(decoy,(reg,1))==before and decoy.wires[(root,1)]==anchored
    control_decoy={'before_state':initial,'decoy_gate_id':other,'packet_ids':ids,
                   'contacted_state':contacted,'native_rewrites':count,'native_events':events,
                   'final_state':decoy.state(),'root_unchanged':True,'register_unchanged':True}
    return {'no_contact':control_sham,'disconnected_contact':control_decoy,
            'counterfactual_G':run('G',trace=trace),
            'counterfactual_D':run('D',trace=trace)}


def study():
    witness=run('GDGGDDGD',trace=True)
    relabel=run('GDGGDDGD',relabel_seed=17,trace=True)
    schedule=run('GDGGDDGD',scheduler='random',sched_seed=19,trace=True)
    assert all(x['output_code']=='GDGGDDGD' for x in (witness,relabel,schedule))
    long=run('GD'*32)
    assert long['accepted']==64 and long['native_rewrites']==192
    return {'experiment':'G-045 binary relay','kernel_sha256':KERNEL_SHA,
            'witness':witness,'relabel_witness':relabel,'schedule_witness':schedule,
            'long_64_summary':{k:v for k,v in long.items() if k not in ('roles','stages')},
            'all_eight_message_words':exhaustive(8),
            'renaming_and_scheduling':invariance(),
            'controls':controls(),
            'all_successor_gates_and_registers_host_prebuilt':True,
            'each_message_host_produces_packet_and_resolves_current_gate':True,
            'native_pointer_handoff_and_per_stage_bit_storage':True,
            'autonomous_fixed_dock':False,
            'unbounded_communication':False}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--save',action='store_true')
    opts=p.parse_args()
    out=study()
    if opts.save:(ROOT/'g045_binary_results.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'eight_message_codes':out['all_eight_message_words']['distinct_codes'],
                      'sixty_four_rewrites':out['long_64_summary']['native_rewrites'],
                      'relabel_checks':out['renaming_and_scheduling']['relabel_checks']},indent=2))
