"""Independent G-052 release verifier. Replays all 185 native rewrites.

Checks external auxiliary disconnects separately, exactly at the recorded
handoff boundary. Dynamic intervention is never misreported as native-only.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
from genesis_kernel import Universe,digest
from g016_port import token
from g051_composition import WORDS,EXPECTED_CASCADE
from g052_isolation import KERNEL_SHA,experiment
from g052_sender_screen import experiment as sender_search
from g052_decoder_search import experiment as receiver_search
ROOT=Path(__file__).resolve().parent

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def replay(witness):
    s=witness['initial_state']
    u=Universe(capacity=s['capacity'],fuel=s['fuel'])
    for ident,symbol in s['agents']:
        assert u.new_agent(symbol)==ident
    for a,b in s['wires']:u.connect(tuple(a),tuple(b))
    assert u.state()==s
    init=set(u.agents)
    births={};parents={tuple(p):None for p in u.active_pairs()}
    first=None;disconnected=[]
    for ev in witness['events']:
        active=[tuple(p) for p in u.active_pairs()]
        pair=tuple(ev['pair'])
        assert pair in active and ev['symbols']==[u.agents[k] for k in pair]
        assert ev['activation_parent']==parents[pair]
        if 3 in pair:
            assert first is None
            other=pair[0] if pair[1]==3 else pair[1]
            assert other not in init and other in births
            aux=[u.wires.get((other,k)) for k in (1,2)]
            first={'event':ev['event'],'carrier_agent':other,
                   'carrier_symbol':u.agents[other],'native_born':True,
                   'birth_event':births[other],
                   'auxiliary_peers_before':[list(x) if x else None for x in aux],
                   'auxiliary_occupied_count':sum(x is not None for x in aux),
                   'parent_rewrite':parents[pair]}
            if witness['intervention']:
                for k in (1,2):
                    p=(other,k);q=u.wires.pop(p,None)
                    if q is not None:
                        assert u.wires.pop(q)==p
                        disconnected.append([list(p),list(q)])
                u.validate()
        assert digest(u.state())==ev['before_sha256']
        oldid=u.next_id
        assert u.rewrite(*pair)==ev['rule']
        ids=list(range(oldid,u.next_id))
        assert ev['born_ids']==ids
        for new in ids:births[new]=ev['event']
        newpairs=[tuple(p) for p in u.active_pairs() if tuple(p) not in active]
        assert ev['new_active_pairs']==[list(p) for p in newpairs]
        for p in newpairs:
            assert p not in parents
            parents[p]=ev['event']
        assert digest(u.state())==ev['after_sha256']
    assert witness['receiver_event']==first
    assert witness['intervention_disconnected_edges']==disconnected
    assert witness['intervention_host_disconnect_count']==len(disconnected)
    assert witness['runtime_host_agent_creation']==0
    assert witness['runtime_host_connections']==0
    assert witness['runtime_host_disconnections']==len(disconnected)
    assert witness['terminal_active_pairs']==[list(x) for x in u.active_pairs()]==[]
    assert witness['native_rewrites']==u.tick==len(witness['events'])
    assert witness['native_births']==len(births)
    assert witness['terminal_state']==u.state()
    assert witness['terminal_sha256']==digest(u.state())
    ob=token(u,(12,1))
    assert witness['terminal_observation']==ob
    assert witness['terminal_bit']=={'gamma':'G','delta':'D'}[ob['symbol']]
    return len(witness['events'])

def verify(full=False):
    m=json.loads((ROOT/'G052_FILE_MANIFEST.json').read_text())
    assert m['release']=='G-052' and m['count']==len(m['files'])
    files=[p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='G052_FILE_MANIFEST.json']
    assert sorted(str(p.relative_to(ROOT)) for p in files)==sorted(m['files'])
    for name,expected in m['files'].items():assert sha(ROOT/name)==expected,('G052 hash',name)
    prev=json.loads((ROOT/'G051_FILE_MANIFEST.json').read_text())
    assert len(prev['files'])==554
    for name,value in prev['files'].items():assert sha(ROOT/name)==value,('G051 source changed',name)
    found=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    assert len(found['python_files'])==120
    for name,value in found['python_files'].items():assert sha(ROOT/name)==value
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    d=json.loads((ROOT/'g052_results.json').read_text())
    assert d['kernel_sha256']==KERNEL_SHA and d['objective']=='G-052'
    assert len(d['structural_partition']['original_crossing_edges'])==1
    assert d['baseline_runtime_host_operations']==0
    assert d['output_changes_under_aux_severance']==['GGG','GGD']
    assert d['scheduler_tests']=={'trials':192,'failures':0}
    assert d['sender_cut_screen']['fully_free_aux_carrier_count']==0
    assert d['receiver_decoder_screen']['nand_hit_count']==0
    total_base=total_cut=0
    for word in WORDS:
        base=d['baseline_witnesses'][word]
        control=d['auxiliary_severance_counterfactuals'][word]
        assert base['terminal_bit']==EXPECTED_CASCADE[word]
        assert base['initial_state']==control['initial_state']
        total_base+=replay(base);total_cut+=replay(control)
    assert total_base==d['baseline_rewrites_replayed']==104
    assert total_cut==d['control_rewrites_replayed']==81
    with (ROOT/'g052_truth_table.csv').open(newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==8
    for row in rows:
        word=row['word'];assert word in WORDS
        assert row['baseline']==d['baseline_witnesses'][word]['terminal_bit']
        assert row['isolated_aux_control']==d['auxiliary_severance_counterfactuals'][word]['terminal_bit']
    sender=json.loads((ROOT/'g052_sender_screen.json').read_text())
    receiver=json.loads((ROOT/'g052_decoder_screen.json').read_text())
    assert sender['screen_count']==128 and sender['full_truth_count']==2
    assert receiver['examined']==8064 and receiver['nand_hit_count']==0
    if full:
        assert experiment()==d,'Fresh G052 recomputation does not match'
        assert json.loads(json.dumps(sender_search()))==sender
        assert json.loads(json.dumps(receiver_search()))==receiver
    return {'release':'G-052','manifest_hashes_checked':len(m['files']),
            'inherited_G051_files_unchanged':len(prev['files'])+1,
            'founding_Python_modules_unchanged':120,
            'baseline_native_rewrites_replayed':total_base,
            'intervention_native_rewrites_replayed':total_cut,
            'full_recomputation':full,
            'carrier_only_NAND_isolation_established':False}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');a=p.parse_args()
    print(json.dumps(verify(full=a.full),indent=2,sort_keys=True))
