"""G-044 independent integrity audit and native-rule replay; Python stdlib only."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

from genesis_kernel import Universe,digest
from g040_cascade import external_packet,PACKET_SHAPE,PACKET_HELPERS
from g044_lineage import ROOT,KERNEL_SHA,inlet_candidates,resolve,study


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def replay_native(u,events):
    count=0
    for e in events:
        pair=tuple(e['pair'])
        assert pair in u.active_pairs(),('Claimed pair not active',pair)
        assert u.rewrite(*pair)==e['rule'],('Native rule mismatch',pair)
        assert digest(u.state())==e['after_hash'],('Native state hash mismatch',pair)
        count+=1
    return count


def replay_witness(w):
    u=Universe.from_state(w['initial_state'])
    roles=w['roles']
    count=0;born=set()
    for n,step in enumerate(w['stages'],1):
        assert u.state()==step['before_state']
        if n==1:
            assert step['gate_id']==roles['initial_gate']
            assert step['port_word'] is None
        else:
            path=tuple(tuple(p) for p in step['port_word'])
            options=inlet_candidates(u,roles['root'])
            assert options and step['port_word']==options[0][0]
            assert resolve(u,roles['root'],path)==step['gate_id']
            assert step['gate_id'] in born
            assert (step['gate_id'],0) not in u.wires
        assert external_packet(u,step['gate_id'],step['symbol'])==step['packet_ids']
        assert u.state()==step['contacted_state']
        cutoff=u.next_id
        c=replay_native(u,step['native_events'])
        assert c==step['native_rewrites']
        assert step['native_births']==list(range(cutoff,u.next_id))
        born.update(step['native_births'])
        assert u.state()==step['native_final_state']
        assert not u.active_pairs()
        assert step['gate_id'] not in u.agents
        count+=c
    assert u.state()==w['final_state']
    assert count==w['native_rewrites']
    return count


def replay_controls(control):
    from g044_lineage import inlet_candidates
    root=control['root_id'];path=control['logical_path_before'];total=0
    sham=control['sham']
    u=Universe.from_state(sham['initial_state'])
    ids=[u.new_agent(sym) for sym in ('gamma',)+PACKET_HELPERS]
    assert ids==sham['packet_ids']
    ports=[(ids[0],1),(ids[0],2),(ids[1],0),(ids[1],1),(ids[1],2),
           (ids[2],0),(ids[2],1),(ids[2],2)]
    for i,j in PACKET_SHAPE:u.connect(ports[i],ports[j])
    assert u.state()==sham['contacted_state']
    assert replay_native(u,sham['native_events'])==0
    assert u.state()==sham['final_state']
    assert inlet_candidates(u,root)[0][0]==path
    dec=control['disconnected_decoy']
    u=Universe.from_state(dec['initial_state'])
    assert u.new_agent('delta')==dec['decoy_id']
    assert external_packet(u,dec['decoy_id'],'gamma')==dec['packet_ids']
    assert u.state()==dec['contacted_state']
    c=replay_native(u,dec['native_events'])
    assert c==dec['native_rewrites'] and c>0
    assert u.state()==dec['final_state']
    assert inlet_candidates(u,root)[0][0]==path
    total+=c
    return total


def verify(*,full=False):
    manifest=json.loads((ROOT/'G044_FILE_MANIFEST.json').read_text())
    assert manifest['experiment']=='G-044'
    assert manifest['excluded']=='G044_FILE_MANIFEST.json'
    assert manifest['count']==len(manifest['files'])
    for rel,h in manifest['files'].items():assert sha(ROOT/rel)==h,('G044 integrity',rel)
    earlier=json.loads((ROOT/'G043_FILE_MANIFEST.json').read_text())
    for rel,h in earlier['files'].items():assert sha(ROOT/rel)==h,('Inherited G043 modified',rel)
    founding=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    for rel,h in founding['python_files'].items():assert sha(ROOT/rel)==h,('Founding modified',rel)
    assert len(founding['python_files'])==120
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    archive=json.loads((ROOT/'g044_lineage_results.json').read_text())
    assert archive['kernel_sha256']==KERNEL_SHA
    assert archive['experiment']=='G-044'
    count=sum(replay_witness(archive[x]) for x in ('witness','relabel_witness','schedule_witness'))
    count+=replay_controls(archive['sham_and_decoy_controls'])
    assert archive['binary_survey']['8']['complete']==110
    assert archive['binary_survey']['8']['attempted']==256
    assert archive['binary_survey']['8']['distinct_fixed_root_readouts']==2
    assert archive['relabel_survey']['checks']['matched']==496
    assert archive['schedule_survey']['checks']['matched']==186
    assert archive['unary_100_summary']['accepted']==100
    assert archive['unary_100_path_metrics']['distinct_handoff_paths']==99
    assert archive['fixed_physical_dock_reused_for_two_messages'] is False
    assert archive['host_graph_traversal_required'] is True
    if full:
        assert archive==study(),'Independent complete G044 recomputation mismatch'
    return {'experiment':'G-044','integrity_sha256_files':manifest['count'],
            'inherited_G043_files_unchanged':len(earlier['files']),
            'founding_python_modules_unchanged':len(founding['python_files']),
            'independent_native_rewrites_replayed':count,
            'relabeling_checks':496,'scheduling_checks':186,
            'binary_depth_8_accepted':110,'binary_depth_8_attempted':256,
            'hundred_gamma_messages_accepted':100,
            'fixed_physical_dock_achieved':False,
            'host_topology_traversal_still_required':True,
            'full_recomputation':full}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true')
    a=p.parse_args();print(json.dumps(verify(full=a.full),sort_keys=True,indent=2))
