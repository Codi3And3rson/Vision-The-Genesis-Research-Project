"""G-044: rooted, relabeling-invariant logical-inlet experiment.

All packet manufacture, address traversal and contacts are HOST actions.
Only six original Universe.rewrite rules compute. A moving inlet is named by
its rooted port-word, not a numeric agent identifier. This is NOT a native
router or a reusable physical dock.
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
import random
from collections import deque, Counter
from pathlib import Path
from genesis_kernel import Universe, digest
from g041_gate_bank import seed, native_drain, bank
from g040_cascade import external_packet
from g036_selector import relabel
from g016_port import token

ROOT=Path(__file__).resolve().parent
KERNEL_SHA=hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest()
SYMS=('gamma','delta')

def rooted_paths(u,root):
    """Shortest lexical *port words* rooted at a designated surviving agent.

    Each hop records (exit port, entry port) and thereby uniquely specifies the
    neighboring port without consulting numeric IDs for ordering. The port word
    has a unique decoding independent of agent renaming; BFS resolves cycles.
    """
    if root not in u.agents:raise ValueError('Missing root')
    queue=deque([root]);paths={root:()}
    while queue:
        n=queue.popleft()
        for i in range(3 if u.agents[n]!='epsilon' else 1):
            q=u.wires.get((n,i))
            if q is None:continue
            peer,p=q
            if peer not in paths:
                paths[peer]=paths[n]+((i,p),)
                queue.append(peer)
    return paths

def resolve(u,root,port_word):
    if root not in u.agents:raise ValueError('Missing root')
    n=root
    for i,j in port_word:
        other=u.wires.get((n,i))
        if other is None or other[1]!=j:raise ValueError('Port path invalid in this state')
        n=other[0]
    return n

def inlet_candidates(u,root):
    if u.agents.get(root)!='delta':raise ValueError('Root identity lost')
    paths=rooted_paths(u,root)
    choices=sorted(((len(path),path,n) for n,path in paths.items()
                   if n!=root and u.agents[n]=='delta' and (n,0) not in u.wires),
                   key=lambda x:(x[0],x[1]))
    for _,path,n in choices:assert resolve(u,root,path)==n
    return [(list(map(list,path)),n) for _,path,n in choices]

def run(word,*,scheduler='min',scheduler_seed=0,relabel_seed=None,trace=False,
        capacity=4096,fuel=4096):
    if isinstance(word,str):
        if any(c not in 'GD' for c in word):raise ValueError('String word uses G/D')
        word=tuple({'G':'gamma','D':'delta'}[c] for c in word)
    else:word=tuple(word)
    if not word or any(s not in SYMS for s in word):raise ValueError('Invalid binary word')
    u,r=seed(capacity=capacity,fuel=fuel)
    if relabel_seed is not None:u,r=relabel(u,r,relabel_seed)
    initial=u.state() if trace else None
    first_gate=r['initial_gate']
    next_gate=first_gate
    stages=[]
    native_born=set()
    for stage,symbol in enumerate(word,1):
        if not u.active_pairs():
            options=inlet_candidates(u,r['root']) if stage>1 else []
        else:raise AssertionError('Pre-contact native activity')
        if stage>1:
            if not options:break
            port_word,next_gate=options[0]
        else:port_word=None
        if trace:before=u.state()
        before_root=token(u,(r['root'],1))
        before_ids=set(u.agents)
        ids=external_packet(u,next_gate,symbol)
        cutoff=u.next_id
        if trace:contacted=u.state()
        # Contact itself cannot directly rewrite the root output.
        assert token(u,(r['root'],1))==before_root
        rewrites,events=native_drain(u,scheduler=scheduler,
            seed_value=scheduler_seed+stage*100003,trace=trace,horizon=200)
        assert rewrites>0 and not u.active_pairs() and r['root'] in u.agents
        native_born.update(range(cutoff,u.next_id))
        available=[n for _,n in inlet_candidates(u,r['root'])]
        ground=bank(u,r['root'],native_born)
        if stage>1:
            assert next_gate in before_ids
            assert next_gate in ground_before, ('Gate not in native-born bank',stage)
        if set(available)!=set(ground):raise AssertionError(('Unaccounted free root-connected delta',available,ground))
        if next_gate in u.agents:raise AssertionError('Old physical inlet unexpectedly survived consumption')
        st={'stage':stage,'symbol':symbol,'gate_id':next_gate,
            'port_word':port_word,'host_resolves_path':stage>1,
            'packet_ids':ids,'native_rewrites':rewrites,
            'native_births':list(range(cutoff,u.next_id)),
            'candidate_paths_after':[pw for pw,_ in inlet_candidates(u,r['root'])],
            'available_after':len(available),
            'root_before':before_root,'root_after':token(u,(r['root'],1)),
            'native_final_hash':digest(u.state())}
        if trace:st.update({'before_state':before,'contacted_state':contacted,'native_events':events,'native_final_state':u.state()})
        stages.append(st)
        ground_before=ground
    return {'word':''.join('G' if a=='gamma' else 'D' for a in word),
            'accepted':len(stages),'complete':len(stages)==len(word),
            'native_rewrites':sum(s['native_rewrites'] for s in stages),
            'gate_available_after':bool(inlet_candidates(u,r['root'])),
            'host_topological_traversal_and_contact':True,
            'native_gate_manufacture':True,
            'autonomous_fixed_dock':False,
            'terminal_agents':len(u.agents),
            'root_observation':token(u,(r['root'],1)),
            'roles':r,'stages':stages,
            **({'initial_state':initial,'final_state':u.state()} if trace else {})}

if __name__=='__main__':
    for word in ('G','D','GG','GD','DG','DD','GGDGGDDG','G'*100):
        try:
            d=run(word)
            print(word[:20],len(word),d['accepted'],d['native_rewrites'],d['gate_available_after'],d['terminal_agents'])
        except Exception as e:
            print(word,repr(e));raise

def binary_survey(depth=8):
    """Complete binary word enumeration up to depth within this specific seed.
    Not an exhaustive search over arbitrary circuits.
    """
    rows={}
    for n in range(1,depth+1):
        count=Counter();lengths=[];root_readouts=set()
        for w in itertools.product('GD',repeat=n):
            out=run(''.join(w))
            count['attempted']+=1
            count['complete']+=out['complete']
            count['stalled']+=not out['complete']
            if out['complete']:
                count['available_next']+=out['gate_available_after']
                root_readouts.add(json.dumps(out['root_observation'],sort_keys=True))
            lengths.extend(len(s['port_word']) for s in out['stages'] if s['port_word'])
        rows[str(n)]={**dict(count),'max_path_hops':max(lengths,default=0),
                      'distinct_fixed_root_readouts':len(root_readouts)}
    return rows


def relabel_survey(depth=5,seeds=8):
    c=Counter();examples=[]
    for n in range(1,depth+1):
        for word in itertools.product('GD',repeat=n):
            word=''.join(word)
            reference=run(word)
            reference_paths=[s['port_word'] for s in reference['stages']]
            for k in range(seeds):
                item=run(word,relabel_seed=k)
                c['checks']+=1
                if item['complete']!=reference['complete'] or [s['port_word'] for s in item['stages']]!=reference_paths:
                    examples.append({'word':word,'relabel_seed':k})
                else:c['matched']+=1
    return {'words':sum(2**n for n in range(1,depth+1)), 'seeds':seeds,
            'checks':dict(c),'mismatches':examples[:8], 'all_match':not examples}


def schedule_survey(depth=5):
    c=Counter();mismatches=[]
    for n in range(1,depth+1):
        for bits in itertools.product('GD',repeat=n):
            w=''.join(bits)
            control=run(w)
            for scheduler,seed_value in (('max',0),('random',7),('random',19)):
                out=run(w,scheduler=scheduler,scheduler_seed=seed_value)
                c['checks']+=1
                if out['complete']==control['complete'] and [x['port_word'] for x in out['stages']]==[x['port_word'] for x in control['stages']]:
                    c['matched']+=1
                else:mismatches.append((w,scheduler,seed_value))
    return {'checks':dict(c),'mismatches':mismatches,'all_match':not mismatches}


def independent_activity_controls(prefix='GG', next_symbol='gamma', trace=True):
    """Sham packet / disconnected decoy show that native activity is not routing.
    Use a known prefix reconstructed from the previous recorded native state;
    do not contact a new gate in these controls.
    """
    if not prefix or any(x not in 'GD' for x in prefix):raise ValueError(prefix)
    parent=run(prefix,trace=True)
    assert parent['complete'] and parent['gate_available_after']
    control=Universe.from_state(parent['final_state'])
    options=inlet_candidates(control,parent['roles']['root'])
    before_word=options[0][0]
    from g040_cascade import PACKET_HELPERS, PACKET_SHAPE
    def make_dormant(u):
        ids=[u.new_agent(x) for x in (next_symbol,)+PACKET_HELPERS]
        ports=[(ids[0],1),(ids[0],2),(ids[1],0),(ids[1],1),(ids[1],2),
               (ids[2],0),(ids[2],1),(ids[2],2)]
        for x,y in PACKET_SHAPE:u.connect(ports[x],ports[y])
        assert not u.active_pairs()
        return ids
    u=Universe.from_state(control.state())
    initial_sham=u.state();ids=make_dormant(u)
    contacted_sham=u.state();count,events=native_drain(u,trace=trace)
    sham={'initial_state':initial_sham,'packet_ids':ids,'contacted_state':contacted_sham,
          'native_events':events,'native_rewrites':count,'final_state':u.state(),
          'same_logical_inlet':inlet_candidates(u,parent['roles']['root'])[0][0]==before_word}
    assert count==0 and sham['same_logical_inlet']
    v=Universe.from_state(control.state())
    initial_decoy=v.state();decoy=v.new_agent('delta')
    ids=external_packet(v,decoy,next_symbol)
    contacted_decoy=v.state();count,events=native_drain(v,trace=trace)
    decoy_case={'initial_state':initial_decoy,'decoy_id':decoy,'packet_ids':ids,
                'contacted_state':contacted_decoy,'native_events':events,'native_rewrites':count,
                'final_state':v.state(),
                'same_logical_inlet':inlet_candidates(v,parent['roles']['root'])[0][0]==before_word}
    assert count>0 and decoy_case['same_logical_inlet']
    return {'prefix':prefix,'root_id':parent['roles']['root'],'logical_path_before':before_word,
            'sham':sham,'disconnected_decoy':decoy_case,
            'interpretation':'Host prepared packets; disconnected native activity does not count as delivery.'}


def study(*,full=True):
    witness=run('GGDGGDDG',trace=True)
    relabel_witness=run('GGDGGDDG',relabel_seed=9,trace=True)
    schedule_witness=run('GGDGGDDG',scheduler='random',scheduler_seed=19,trace=True)
    assert witness['complete'] and relabel_witness['complete'] and schedule_witness['complete']
    assert [s['port_word'] for s in witness['stages']]==[s['port_word'] for s in relabel_witness['stages']]==[s['port_word'] for s in schedule_witness['stages']]
    unary=run('G'*100)
    assert unary['complete']
    return {'experiment':'G-044','kernel_sha256':KERNEL_SHA,
            'result':'rooted native-born gate lineages are relabel-invariant logical addresses, not self-routed physical contacts',
            'witness':witness,'relabel_witness':relabel_witness,
            'schedule_witness':schedule_witness,
            'sham_and_decoy_controls':independent_activity_controls(),
            'unary_100_summary':{k:v for k,v in unary.items() if k!='stages'},
            'unary_100_path_metrics':{
                'distinct_handoff_paths':len(set(json.dumps(s['port_word']) for s in unary['stages'][1:])),
                'minimum_noninitial_hops':min(len(s['port_word']) for s in unary['stages'][1:]),
                'maximum_hops':max(len(s['port_word']) for s in unary['stages'][1:]),
                'final_available_gates':unary['stages'][-1]['available_after'],
                'first_5_handoff_paths':[s['port_word'] for s in unary['stages'][1:6]]},
            'binary_survey':binary_survey(8 if full else 4),
            'relabel_survey':relabel_survey(5 if full else 3,seeds=8 if full else 3),
            'schedule_survey':schedule_survey(5 if full else 3),
            'fixed_physical_dock_reused_for_two_messages':False,
            'host_graph_traversal_required':True,
            'host_packet_and_contact_required':True,
            'receiver_retains_all_message_history':False,
            'not_exhaustive_over_all_eligible_circuits':True}
