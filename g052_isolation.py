"""G-052: one-edge topology versus genuinely symbol-only gate handoff.

Baseline uses only Genesis's original six native rewrites. The expressly
labelled auxiliary-severance counterfactual performs TWO host disconnects
immediately before the first receiver interaction and is NOT a native run.
"""
from __future__ import annotations
import argparse, hashlib, json, random
from pathlib import Path
from genesis_kernel import digest
from g016_port import token
from g051_composition import (initialize, COUPLED_EDGES, WORDS, EXPECTED_CASCADE,
                              INITIAL_OUTPUT, run as inherited_run)
from g052_decoder_search import experiment as receiver_search
from g052_sender_screen import experiment as sender_search

ROOT=Path(__file__).resolve().parent
KERNEL_SHA=hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest()
SOURCE=(1,2,5,6,7,8)
RECEIVER=(3,4,9,10,11,12)
BRIDGE=((3,0),(2,2))

def boundary_certificate():
    cross=[];internal_source=[];internal_receiver=[]
    for edge in COUPLED_EDGES:
        (a,_),(b,_)=edge
        if a in SOURCE and b in SOURCE:internal_source.append(edge)
        elif a in RECEIVER and b in RECEIVER:internal_receiver.append(edge)
        else:cross.append(edge)
    assert len(internal_source)==7 and len(internal_receiver)==5
    # Actual G051 downstream has four internal wires beyond the cross (five
    # if C/register connections are counted; check rather than assume).
    assert len(internal_source)+len(internal_receiver)+len(cross)==len(COUPLED_EDGES)
    assert cross==[BRIDGE]
    return {'source_agents':list(SOURCE),'recipient_agents':list(RECEIVER),
            'source_internal_wires':len(internal_source),
            'recipient_internal_wires':len(internal_receiver),
            'original_crossing_edges':[[list(x),list(y)] for x,y in cross],
            'initial_total_agents':12,'initial_total_wires':len(COUPLED_EDGES),
            'source_internal_edges':[[list(x),list(y)] for x,y in internal_source],
            'receiver_internal_edges':[[list(x),list(y)] for x,y in internal_receiver]}

def execute(word,*,intervene=False,scheduler='min',seed=0,trace=True):
    u,roles=initialize(word)
    rng=random.Random(seed)
    original=set(u.agents)
    events=[];receiver_event=None;severed=[]
    initial_state=u.state()
    first_pairs=[list(p) for p in u.active_pairs()]
    assert len(first_pairs)==1 and all(p in SOURCE for p in first_pairs[0])
    initial_observation=token(u,(roles['output_register'],1))
    assert initial_observation==INITIAL_OUTPUT
    birth_at={};parents={tuple(p):None for p in u.active_pairs()}
    for i in range(180):
        active=[tuple(p) for p in u.active_pairs()]
        if not active:break
        pair=(active[0] if scheduler=='min' else active[-1] if scheduler=='max' else rng.choice(active))
        syms=[u.agents[j] for j in pair]
        activation_parent=parents[pair]
        if roles['receiver'] in pair:
            if receiver_event is not None:raise AssertionError('Repeated receiver activation')
            carrier=next(p for p in pair if p!=roles['receiver'])
            assert carrier not in original
            aux=[u.wires.get((carrier,k)) for k in (1,2)]
            receiver_event={'event':i,'carrier_agent':carrier,'carrier_symbol':u.agents[carrier],
                            'native_born':carrier in birth_at,'birth_event':birth_at.get(carrier),
                            'auxiliary_peers_before': [list(p) if p else None for p in aux],
                            'auxiliary_occupied_count':sum(p is not None for p in aux),
                            'parent_rewrite':activation_parent}
            if intervene:
                for k in (1,2):
                    p=(carrier,k)
                    peer=u.wires.pop(p,None)
                    if peer is not None:
                        assert u.wires.pop(peer)==p
                        severed.append([list(p),list(peer)])
                u.validate()
        before=digest(u.state())
        old_id=u.next_id
        rule=u.rewrite(*pair)
        born=list(range(old_id,u.next_id))
        for j in born:birth_at[j]=i
        new_pairs=[tuple(p) for p in u.active_pairs() if tuple(p) not in active]
        for p in new_pairs:
            if p in parents:raise AssertionError('Active pair resurrected')
            parents[p]=i
        if trace:
            events.append({'event':i,'pair':list(pair),'symbols':syms,
                           'activation_parent':activation_parent,'rule':rule,
                           'born_ids':born,'new_active_pairs':[list(x) for x in new_pairs],
                           'before_sha256':before,'after_sha256':digest(u.state())})
    else:raise RuntimeError('Rewrite cap reached')
    obs=token(u,(roles['output_register'],1))
    bit={'gamma':'G','delta':'D'}.get(obs.get('symbol'),'?')
    result={'word':word,'intervention':intervene,'scheduler':scheduler,
            'initial_state':initial_state if trace else None,
            'initial_active_pairs':first_pairs,'initial_observation':initial_observation,
            'receiver_event':receiver_event,'intervention_host_disconnect_count':len(severed),
            'intervention_disconnected_edges':severed,'terminal_bit':bit,
            'terminal_observation':obs,'native_rewrites':u.tick,
            'native_births':len(birth_at),'terminal_agents':len(u.agents),
            'terminal_active_pairs':[list(p) for p in u.active_pairs()],
            'terminal_state':u.state() if trace else None,
            'terminal_sha256':digest(u.state()),'events':events if trace else None,
            'runtime_host_agent_creation':0,'runtime_host_connections':0,
            'runtime_host_disconnections':len(severed)}
    assert receiver_event and receiver_event['native_born']
    assert not result['terminal_active_pairs']
    if not intervene:
        assert bit==EXPECTED_CASCADE[word]
        assert len(severed)==0
        inherited=inherited_run(word)
        if scheduler=='min':assert inherited['terminal_sha256']==result['terminal_sha256']
    else:assert len(severed)==2
    return result

def experiment():
    certificate=boundary_certificate()
    baseline={w:execute(w) for w in WORDS}
    cut={w:execute(w,intervene=True) for w in WORDS}
    differences=[w for w in WORDS if baseline[w]['terminal_bit']!=cut[w]['terminal_bit']]
    assert differences==['GGG','GGD']
    assert all(baseline[w]['receiver_event']['auxiliary_occupied_count']==2 for w in WORDS)
    scheduled={'trials':0,'failures':0}
    for w in WORDS:
        for scheduler in ('min','max','random'):
            for seed in range(8):
                r=execute(w,scheduler=scheduler,seed=seed,trace=False)
                scheduled['trials']+=1
                if r['terminal_bit']!=EXPECTED_CASCADE[w]:scheduled['failures']+=1
    assert scheduled['failures']==0
    # independent restricted searches — results are not promoted to theorems.
    send=sender_search()
    recv=receiver_search()
    assert send['screen_count']==128 and send['full_truth_count']==2 and send['fully_free_aux_carrier_count']==0
    assert recv['examined']==8064 and recv['nand_hit_count']==0
    return {'objective':'G-052','kernel_sha256':KERNEL_SHA,
            'structural_partition':certificate,'baseline_witnesses':baseline,
            'auxiliary_severance_counterfactuals':cut,
            'output_changes_under_aux_severance':differences,
            'baseline_runtime_host_operations':0,
            'counterfactual_host_disconnections_each':2,
            'first_carrier_both_auxiliaries_occupied_all_eight':True,
            'scheduler_tests':scheduled,'sender_cut_screen':{
                'screen_count':send['screen_count'],'full_truth_count':send['full_truth_count'],
                'fully_free_aux_carrier_count':send['fully_free_aux_carrier_count'],
                'fully_working_cuts':[x['cuts'] for x in send['good_variants']]},
            'receiver_decoder_screen':{
                'examined':recv['examined'],'nand_hit_count':recv['nand_hit_count'],
                'truth_histogram':recv['truth_histogram']},
            'baseline_rewrites_replayed':sum(baseline[w]['native_rewrites'] for w in WORDS),
            'control_rewrites_replayed':sum(cut[w]['native_rewrites'] for w in WORDS),
            'fully_symbol_only_NAND_composition_verified':False,
            'native_XOR_verified':False}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');opts=p.parse_args()
    data=experiment()
    if opts.write:
        (ROOT/'g052_results.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'baseline_rewrites':data['baseline_rewrites_replayed'],
                      'control_rewrites':data['control_rewrites_replayed'],
                      'differences':data['output_changes_under_aux_severance'],
                      'scheduler_tests':data['scheduler_tests'],
                      'sender':data['sender_cut_screen'],
                      'receiver':data['receiver_decoder_screen']},indent=2))
