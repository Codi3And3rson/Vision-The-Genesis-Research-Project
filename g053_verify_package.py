"""G-053 independent verifier: native replay vs labelled host counterfactual.

Recreates each initial world from the archived state, replays EVERY native
kernel rewrite and checks intermediate graph hashes, native-born ancestry,
output port state, and the two *external* auxiliary disconnects in controls.
Full mode recomputes the entire bounded receiver search and perturbations.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
from genesis_kernel import Universe,digest
from g016_port import token
from g050_nand import BITS,EXPECTED
from g053_normalizer import (VARIANTS,EXPECTED_TOKEN,KERNEL_SHA,experiment)
from g053_receiver_screen import screen
ROOT=Path(__file__).resolve().parent

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def replay(record):
    s=record['initial_state']
    u=Universe.from_state(s)
    assert u.state()==s
    original=set(u.agents)
    birth_at={};parents={tuple(p):None for p in u.active_pairs()}
    assert record['initial_active_pairs']==[list(p) for p in u.active_pairs()]
    observed=[];cut_edges=[]
    for ev in record['events']:
        pairs=[tuple(p) for p in u.active_pairs()]
        pair=tuple(ev['pair'])
        assert pair in pairs
        assert ev['symbols']==[u.agents[x] for x in pair]
        assert parents[pair]==ev['activation_parent']
        if 3 in pair:
            assert not observed
            carrier=next(x for x in pair if x!=3)
            aux=[u.wires.get((carrier,k)) for k in (1,2)]
            observed.append({'event':ev['event'],'carrier':carrier,
                             'symbol':u.agents[carrier],
                             'native_born':carrier in birth_at,
                             'birth_event':birth_at.get(carrier),
                             'aux_peers':[list(p) if p else None for p in aux],
                             'activation_parent':parents[pair]})
            if record['counterfactual_host_severance']:
                for k in (1,2):
                    p=(carrier,k);q=u.wires.pop(p,None)
                    if q is not None:
                        assert u.wires.pop(q)==p
                        cut_edges.append([list(p),list(q)])
                u.validate()
        assert digest(u.state())==ev['before_sha256']
        oldid=u.next_id
        assert u.rewrite(*pair)==ev['rule']
        newborn=list(range(oldid,u.next_id))
        assert newborn==ev['born_ids']
        for j in newborn:birth_at[j]=ev['event']
        new=[tuple(p) for p in u.active_pairs() if tuple(p) not in pairs]
        assert ev['new_active_pairs']==[list(p) for p in new]
        for p in new:
            assert p not in parents
            parents[p]=ev['event']
        assert digest(u.state())==ev['after_sha256']
    assert observed==record['receiver_events']
    assert cut_edges==record['host_auxiliary_disconnections']
    assert record['runtime_host_disconnections']==len(cut_edges)
    assert record['runtime_host_connections']==record['runtime_host_agent_allocations']==0
    assert record['native_rewrites']==u.tick==len(record['events'])
    assert record['native_births']==len(birth_at)
    assert record['terminal_observation']==token(u,(4,1))
    assert record['terminal_state']==u.state()
    assert record['terminal_sha256']==digest(u.state())
    assert record['register_survives']==(4 in u.agents)
    assert record['terminal_active_pairs']==[list(p) for p in u.active_pairs()]
    peer=u.wires.get((4,1))
    assert record['terminal_peer']==(list(peer) if peer else None)
    assert record['terminal_peer_native_born']==bool(peer and peer[0] in birth_at)
    assert record['terminal_peer_aux_both_free']==bool(peer and all((peer[0],k) not in u.wires for k in (1,2)))
    return len(record['events'])

def verify(full=False):
    m=json.loads((ROOT/'G053_FILE_MANIFEST.json').read_text())
    assert m['release']=='G-053' and m['count']==len(m['files'])
    names=sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob('*')
                 if p.is_file() and '__pycache__' not in p.parts and
                 p.name!='G053_FILE_MANIFEST.json')
    assert names==sorted(m['files']),(len(names),len(m['files']),set(names)^set(m['files']))
    for n,val in m['files'].items():assert sha(ROOT/n)==val,('G053 mismatch',n)
    prior=json.loads((ROOT/'G052_FILE_MANIFEST.json').read_text())
    assert len(prior['files'])==575
    for n,v in prior['files'].items():assert sha(ROOT/n)==v,('Inherited G052 changed',n)
    integral=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    assert len(integral['python_files'])==120
    for n,v in integral['python_files'].items():assert sha(ROOT/n)==v
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    data=json.loads((ROOT/'g053_results.json').read_text())
    assert data['objective']=='G-053' and data['kernel_sha256']==KERNEL_SHA
    assert data['context_world_pairs']==80
    assert len(data['context_exact_observation_mismatches'])==4
    assert data['robustness']['trials']==384 and data['robustness']['observation_failures']==0
    assert not data['native_physical_carrier_detachment_demonstrated']
    assert not data['general_context_independence_demonstrated']
    total=0
    for v in VARIANTS:
        for b in BITS:
            native=data['native_witnesses'][v][b]['native']
            cut=data['native_witnesses'][v][b]['sever']
            assert native['initial_state']==cut['initial_state']
            assert native['terminal_observation']==cut['terminal_observation']==EXPECTED_TOKEN[b]
            assert native['terminal_bit']==cut['terminal_bit']==EXPECTED[b]
            total+=replay(native)+replay(cut)
    assert total==data['archived_native_rewrites']==147
    with (ROOT/'g053_truth_table.csv').open(newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==8
    for row in rows:
        r=data['native_witnesses'][row['receiver_variant']][row['word']]
        assert row['symbol']==r['native']['terminal_observation']['symbol']
        assert int(row['native_rewrites'])==r['native']['native_rewrites']
        assert int(row['counterfactual_rewrites'])==r['sever']['native_rewrites']
    with (ROOT/'g053_context_table.csv').open(newline='') as f:contexts=list(csv.DictReader(f))
    assert len(contexts)==80
    for row in contexts:
        r=data['initial_context_experiments'][row['receiver_variant']][row['context']][row['word']]
        assert row['exact_match']==str(r['same_exact_observation'])
        assert row['canonical_native']==str(r['native_matches_canonical'])
    bounded=json.loads((ROOT/'g053_receiver_screen.json').read_text())
    assert bounded['candidate_designs']==2112
    assert bounded['surviving_linked_NAND_witnesses']==364
    assert bounded['both_terminal_peers_native_born']==0
    assert bounded['both_terminal_peer_principals']==0
    if full:
        assert experiment()==data,'Fresh full G053 experiment differs from archive'
        assert screen()==bounded,'Fresh bounded screen differs from archive'
    return {'release':'G-053','checksummed_files':len(m['files']),
            'inherited_G052_files_unchanged':len(prior['files'])+1,
            'founding_python_modules_unchanged':120,
            'native_rewrites_replayed':total,
            'receiver_variants':len(VARIANTS),
            'context_world_pairs':80,
            'bounded_candidate_designs':2112,
            'full_recomputation':full,
            'full_physical_normalization_proven':False}
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--full',action='store_true')
    args=parser.parse_args()
    print(json.dumps(verify(full=args.full),sort_keys=True,indent=2))
