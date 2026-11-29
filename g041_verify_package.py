"""G-041 independent release checks and exact native-event replay.

Checks SHA-256 manifest, all G-040 inherited hashes and 120 legacy Python
sources; reconstructs host contact boundaries and calls the unchanged kernel
for every recorded native rewrite. --full independently recomputes all bounded
surveys, the 256 eight-message histories, 100-message run and 28 schedules.
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from genesis_kernel import Universe, digest
from g040_cascade import external_packet
from g041_gate_bank import (ROOT,KERNEL_SHA,run,bank,enumeration,sham_control,
                            scheduler_probe,g040_costs)
from g041_research import screen as motif_screen
from g041_renewal import screen as birth_screen

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def replay_archived_trace(trace):
    """Rebuild independent host packets, then replay original kernel rules."""
    u=Universe.from_state(trace['initial_state'])
    roles=trace['roles'];born=set();replayed=0
    for step in trace['stages']:
        stage=step['stage'];gate=step['gate_id']
        expected_gate=(roles['initial_gate'] if stage==1
                       else (bank(u,roles['root'],born)[0] if bank(u,roles['root'],born) else None))
        assert gate==expected_gate,('Host gate routing was changed',stage)
        assert (gate,0) not in u.wires
        ids=external_packet(u,gate,step['symbol'])
        assert ids==step['packet_ids'],('Packet geometry/IDs changed',stage)
        assert u.state()==step['contacted_state'],('Host contact state tampered',stage)
        cut=u.next_id
        for ev in step['native_events']:
            pair=tuple(ev['pair'])
            assert pair in u.active_pairs(),('Nonactive rewrite in log',stage,pair)
            rule=u.rewrite(*pair)
            assert rule==ev['rule'],('Native rule mismatch',stage,pair)
            assert digest(u.state())==ev['after_hash'],('Native event state mismatch',stage,pair)
            replayed+=1
        assert u.state()==step['native_final_state'],('Replayed state mismatch',stage)
        assert digest(u.state())==step['native_final_hash']
        born.update(range(cut,u.next_id))
        pool=bank(u,roles['root'],born)
        assert pool==step['pool_ids_after'] and len(pool)==step['pool_after']
        assert (pool[0] if pool else None)==step['next_gate_id']
        assert not u.active_pairs()
    assert u.state()==trace['final_state']
    assert digest(u.state())==trace['final_hash']
    return replayed

def verify(*,full=False):
    manifest=json.loads((ROOT/'G041_FILE_MANIFEST.json').read_text())
    assert manifest['excluding']=='G041_FILE_MANIFEST.json'
    assert manifest['count']==len(manifest['files'])
    for rel,expect in manifest['files'].items():
        assert sha(ROOT/rel)==expect,('G041 manifest mismatch',rel)
    inherited=json.loads((ROOT/'G040_FILE_MANIFEST.json').read_text())
    assert inherited['count']==395
    for rel,expect in inherited['files'].items():
        assert sha(ROOT/rel)==expect,('G040 inherited file changed',rel)
    source=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    assert source['count']==len(source['python_files'])==120
    for rel,expect in source['python_files'].items():
        assert sha(ROOT/rel)==expect,('G037 inherited Python source changed',rel)
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    data=json.loads((ROOT/'g041_bank_results.json').read_text())
    assert data['kernel_sha256']==KERNEL_SHA
    event_count=replay_archived_trace(data['forty_gamma_trace'])
    assert event_count==121
    long=run(itertools.repeat('gamma',100))
    assert data['long_gamma_summary']=={k:v for k,v in long.items() if k!='stages'}
    assert long['stages'][-1]==data['long_gamma_last_stage']
    assert long['accepted_prefix_length']==100 and long['pool_after_final']==101
    assert data['g040_prebuilt_costs']==g040_costs()
    assert data['sham_control']==sham_control()
    assert data['scheduler_probe']['conditions']==28
    assert data['scheduler_probe']['all_completed']
    assert data['all_words']['depths']['8']['completed']==110
    motif=json.loads((ROOT/'g041_screen.json').read_text())
    assert motif['counts']['enumerated']==21272
    assert motif['counts']['0_of_2_NATIVE_pointer_after_contact']==19416
    born=json.loads((ROOT/'g041_native_born_screen.json').read_text())
    assert born['counts']['enumerated']==3108
    assert born['max_complete_depth']==1
    if full:
        assert data['all_words']==enumeration(8)
        assert data['scheduler_probe']==scheduler_probe()
        assert motif==json.loads(json.dumps(motif_screen(2)))
        assert born==json.loads(json.dumps(birth_screen(2,3)))
        assert data['forty_gamma_trace']==run(itertools.repeat('gamma',40),trace=True)
    return {'experiment':'G-041','result':'conditional_native_gate_bank_not_fixed_dock',
            'release_files_hashed':manifest['count'],
            'G040_inherited_files_verified':len(inherited['files']),
            'legacy_Python_modules_verified':len(source['python_files']),
            'native_rewrites_replayed':event_count,
            'verified_sequential_gamma_inputs':long['accepted_prefix_length'],
            'terminal_agents_after_hundred_inputs':long['terminal_agents'],
            'eight_bit_words_completed':data['all_words']['depths']['8']['completed'],
            'eight_bit_words_attempted':256,'complete_bounded_surveys_recomputed':full,
            'unchanged_six_rule_kernel':True,
            'host_selected_gate_and_host_generated_packets':True,
            'autonomous_self_renewing_fixed_dock_demonstrated':False}

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--full',action='store_true')
    args=a.parse_args();print(json.dumps(verify(full=args.full),indent=2))
