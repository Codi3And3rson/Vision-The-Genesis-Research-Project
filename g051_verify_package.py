"""Independent G-051 audit: manifests, native-only replay, provenance, recomputation."""
from __future__ import annotations
import argparse
import hashlib
import json
import csv
from pathlib import Path
from genesis_kernel import Universe, digest
from g016_port import token
from g050_nand import EXPECTED as FIRST_NAND
from g051_composition import (ROOT,KERNEL_SHA,WORDS,EXPECTED_CASCADE,
                              EXPECTED_DIRECT,INITIAL_OUTPUT,experiment)


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def replay(mode,word,witness):
    assert witness['mode']==mode and witness['input_word']==word
    assert witness['runtime_host_allocations']==0 and witness['runtime_host_connections']==0
    assert witness['pre_initialization_cuts']==[]
    u=Universe.from_state(witness['initial_state'])
    assert u.tick==0 and u.active_pairs()==[(1,2)]
    assert len(u.agents)==(12 if mode=='cascade' else 8)
    assert len(u.state()['wires'])==(13 if mode=='cascade' else 9)
    assert witness['initial_observation']==token(u,(12 if mode=='cascade' else 4,1))
    if mode=='cascade':assert witness['initial_observation']==INITIAL_OUTPUT
    slots={'cascade':(2,6,9),'direct':(2,6,3)}[mode]
    assert tuple(u.agents[x] for x in slots)==tuple({'G':'gamma','D':'delta'}[x] for x in word)
    assert witness['initial_active_pairs']==[[1,2]]
    original=set(u.agents)
    born_at={};parents={(1,2):None}
    hits=[];third=[];hub=[]
    for i,evt in enumerate(witness['events']):
        active=[tuple(p) for p in u.active_pairs()]
        pair=tuple(evt['pair'])
        assert evt['event']==i and pair in active
        assert evt['activation_parent']==parents[pair]
        assert evt['symbols_before']==[u.agents[x] for x in pair]
        assert evt['before_sha256']==digest(u.state())
        if i==0:assert pair==(1,2) and evt['activation_parent'] is None
        else:
            ancestor=evt['activation_parent']
            assert isinstance(ancestor,int) and 0<=ancestor<i
            seen=set()
            while ancestor is not None:
                assert ancestor not in seen
                seen.add(ancestor)
                ancestor=witness['events'][ancestor]['activation_parent']
            assert 0 in seen
        if 3 in pair:
            other=next(x for x in pair if x!=3)
            assert other in born_at
            assert u.agents[other]=={'G':'gamma','D':'delta'}[FIRST_NAND[word[:2]]]
            hits.append({'event':i,'carrier':other,'symbol':u.agents[other],
                         'born':True,'birth_event':born_at[other],
                         'activation_parent':parents[pair]})
        if mode=='cascade' and 9 in pair:
            other=next(x for x in pair if x!=9)
            assert other in born_at
            third.append({'event':i,'partner':other,'symbol':u.agents[other],
                          'born':True,'birth_event':born_at[other],
                          'activation_parent':parents[pair]})
        if mode=='cascade' and 11 in pair:hub.append(i)
        before_id=u.next_id
        rule=u.rewrite(*pair)
        assert evt['rule']==rule
        born=list(range(before_id,u.next_id))
        assert evt['born_ids']==born
        for node in born:born_at[node]=i
        newborn_pairs=[tuple(p) for p in u.active_pairs() if tuple(p) not in active]
        assert evt['new_active_pairs']==[list(p) for p in newborn_pairs]
        for p in newborn_pairs:
            assert p not in parents
            parents[p]=i
        assert evt['after_sha256']==digest(u.state())
    assert u.active_pairs()==[]
    assert witness['terminal_active_pairs']==[]
    assert u.tick==witness['native_rewrites']==len(witness['events'])
    assert len(born_at)==witness['native_births']
    assert witness['terminal_agents']==len(u.agents)
    assert witness['terminal_fuel']==u.fuel
    assert witness['initial_fuel']==u.fuel+u.tick
    assert witness['first_receiver_events']==hits and len(hits)==1
    assert witness['third_input_events']==third
    assert witness['terminal_hub_events']==hub
    if mode=='cascade':
        assert len(third)==1 and third[0]['event']>hits[0]['event']
    else:assert not third
    register=12 if mode=='cascade' else 4
    final=token(u,(register,1))
    assert witness['terminal_observation']==final
    bit={'gamma':'G','delta':'D'}[final['symbol']]
    expect=EXPECTED_CASCADE if mode=='cascade' else EXPECTED_DIRECT
    assert bit==expect[word]==witness['terminal_bit']
    assert register in u.agents and u.agents[register]=='delta'
    peer=u.wires.get((register,1))
    assert witness['terminal_peer']==list(peer)
    native=peer[0] in born_at
    assert witness['terminal_peer_native_born']==native
    if mode=='cascade':
        assert native==(bit=='G')
        if not native:assert final==INITIAL_OUTPUT and peer==(11,1)
    else:assert native
    assert witness['final_state']==u.state()
    assert witness['terminal_sha256']==digest(u.state())
    return len(witness['events'])


def verify(*,full=False):
    manifest=json.loads((ROOT/'G051_FILE_MANIFEST.json').read_text())
    assert manifest['release']=='G-051' and manifest['excluded']=='G051_FILE_MANIFEST.json'
    assert manifest['count']==len(manifest['files'])
    for name,expect in manifest['files'].items():
        assert sha(ROOT/name)==expect,('G051 file checksum mismatch',name)
    inherited=json.loads((ROOT/'G050_FILE_MANIFEST.json').read_text())
    assert inherited['count']==533
    for name,expect in inherited['files'].items():
        assert sha(ROOT/name)==expect,('Inherited G050 file modified',name)
    assert sha(ROOT/'G050_FILE_MANIFEST.json')==manifest['files']['G050_FILE_MANIFEST.json']
    founding=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    assert len(founding['python_files'])==120
    for name,expect in founding['python_files'].items():
        assert sha(ROOT/name)==expect,('Founding source modified',name)
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    report=json.loads((ROOT/'g051_results.json').read_text())
    assert report['objective']=='G-051' and report['kernel_sha256']==KERNEL_SHA
    assert report['primary_expected_truth']==EXPECTED_CASCADE
    assert report['direct_control_truth']==EXPECTED_DIRECT
    assert report['zero_runtime_host_allocations'] and report['zero_runtime_host_connections']
    assert report['all_first_carriers_native_born']
    assert report['all_cascade_third_input_partners_native_born']
    assert report['all_primary_initial_output_observations_equal']
    assert report['primary_zero_output_branches_retain_default']
    assert not report['two_independent_reusable_G050_modules_established']
    assert not report['native_XOR_established']
    total=0
    for mode in ('direct','cascade'):
        cases=report['two_connected_witnesses'][mode]
        states=[cases[word]['initial_state'] for word in WORDS]
        assert all(s['wires']==states[0]['wires'] for s in states)
        assert all(s['capacity']==states[0]['capacity'] and s['fuel']==states[0]['fuel'] for s in states)
        for word in WORDS:total+=replay(mode,word,cases[word])
    assert total==report['archived_native_rewrites']==177
    assert report['robustness']['scheduled_relabelled_trials']==768
    assert report['robustness']['random_trials']==384
    assert report['robustness']['failed']==0
    with (ROOT/'g051_truth_table.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==8
    for row in rows:
        assert row['word'] in WORDS
        assert row['nand_of_nand']==EXPECTED_CASCADE[row['word']]
        assert row['direct_register_bit']==EXPECTED_DIRECT[row['word']]
    with (ROOT/'g051_causal_trace.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==total
    if full:
        computed=experiment()
        assert json.loads(json.dumps(computed))==report,'G051 fresh recomputation differs from archive'
    return {'release':'G-051','hashes_checked':manifest['count'],
            'inherited_G050_files_unchanged':len(inherited['files'])+1,
            'founding_modules_unchanged':120,
            'independent_native_events_replayed':total,
            'connected_cascade_truth':report['primary_expected_truth'],
            'direct_carrier_contact_truth':report['direct_control_truth'],
            'full_recomputation':full}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--full',action='store_true')
    args=parser.parse_args()
    print(json.dumps(verify(full=args.full),indent=2,sort_keys=True))

if __name__=='__main__':main()
