"""G-038 source integrity, evidence replay, independent cohort recomputation."""
from __future__ import annotations
import argparse,hashlib,json,itertools
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from g038_terminal import (ROOT,KERNEL_SHA,terminal_truth,terminal_rule_controls,
     replay_control,full_search,relay_placement_screen,five_agent_sample,exhaustive_helper)

TAGS=('ggg','ggd','gdg','gdd','dgg','dgd','ddg','ddd')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def aggregate_exhaustive(panels):
    counts={}
    names=('shapes_total','dormant_shapes','packet_internally_active','valid_all_four',
           'invalid_or_nonquiescent','four_unique','second_distinct','all_changed',
           'four_changed_unique','four_mutable_unique','four_mutable_second_distinct',
           'any_third_gate')
    for name in names:counts[name]=sum(p['counts'].get(name,0) for p in panels)
    counts['max_mutable']=max(p['counts'].get('max_mutable',0) for p in panels)
    return counts


def build_release():
    inherited={p.name:sha(p) for p in Path('/mnt/data/genesis_seed_0_37').glob('*.py')}
    (ROOT/'SOURCE_INTEGRITY_0_37.json').write_text(json.dumps({
        'previous_seed':'0.37','count':len(inherited),
        'founding_kernel_sha256':KERNEL_SHA,'python_files':inherited},
        sort_keys=True,indent=2)+'\n')
    panels=[json.loads((ROOT/f'g038_exhaustive_{tag}.json').read_text()) for tag in TAGS]
    aggregate=aggregate_exhaustive(panels)
    assert aggregate['shapes_total']==285568 and aggregate['valid_all_four']==221824
    assert aggregate['max_mutable']==3 and aggregate['four_mutable_unique']==0
    terminal=terminal_truth()
    assert all(terminal[s]['port_class']=='absorbing_principal' for s in ('gammadelta','deltagamma'))
    assert all(v['native_active_pairs']==0 for v in terminal.values())
    controls=terminal_rule_controls()
    assert all(replay_control(item) for item in controls)
    relay=json.loads((ROOT/'g038_relay_screen.json').read_text())
    five=json.loads((ROOT/'g038_five_agent.json').read_text())
    search=json.loads((ROOT/'g038_results.json').read_text())['four_agent_packet_search']
    result={'experiment':'G-038','kernel_sha256':KERNEL_SHA,
      'terminal_four_word_table':terminal,
      'native_rule_control_histories':controls,
      'exhaustive_four_agent':{'panel_files':[f'g038_exhaustive_{tag}.json' for tag in TAGS],
          'summary':aggregate,'helper_symbol_types':['gamma','delta'],
          'port_matchings_each':35696,
          'search_exhaustive_within_scope':True,
          'limitations':'Only the prebuilt G-037 two-relay world and four-agent second packets (input plus three gamma/delta helpers). Packets internally active before contact are excluded.'},
      'random_four_agent':search,
      'random_five_agent':five,
      'relay_placement':relay,
      'foundation':{'original_kernel_unchanged':sha(ROOT/'genesis_kernel.py')==KERNEL_SHA,
          'surviving_fixed_receiver_absorption_proof':True,
          'five_agent_search_nonexhaustive':True,
          'native_post_terminal_change_to_GD_DG_possible':False,
          'autonomous_repair_or_self_reproduction_demonstrated':False,
          'autonomous_third_gate_renewal_demonstrated':False,
          'external_input_and_packet_construction':True},
      'scope':'The exact terminal-port impossibility follows from the founding rewrite semantics, for the same surviving physical receiver and auxiliary port with no external intervention. Search limitations on alternative circuits are NOT impossibility results.'}
    (ROOT/'g038_release_results.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    return result


def _rescan(tag):
    helpers=tuple('gamma' if c=='g' else 'delta' for c in tag)
    return tag,exhaustive_helper(helpers)


def check(full=False,exhaustive=False,workers=4):
    inherited=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    manifest=json.loads((ROOT/'G038_FILE_MANIFEST.json').read_text())
    result=json.loads((ROOT/'g038_release_results.json').read_text())
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    assert len(inherited['python_files'])==inherited['count']==120
    for name,h in inherited['python_files'].items():assert sha(ROOT/name)==h,('inherited changed',name)
    assert len(manifest['files'])==manifest['count']
    for name,h in manifest['files'].items():assert sha(ROOT/name)==h,('checksum',name)
    assert result['terminal_four_word_table']==terminal_truth()
    histories=result['native_rule_control_histories'];assert len(histories)==12
    assert all(replay_control(item) for item in histories)
    panels=[json.loads((ROOT/name).read_text()) for name in result['exhaustive_four_agent']['panel_files']]
    summary=aggregate_exhaustive(panels)
    assert summary==result['exhaustive_four_agent']['summary']
    assert summary['shapes_total']==285568 and summary['four_mutable_unique']==0 and summary['max_mutable']==3
    out={'package_sha256':None,'inherited_python_preserved':len(inherited['python_files']),
         'manifest_files_checked':len(manifest['files']),
         'terminal_native_control_histories_replayed':len(histories),
         'exhaustive_designs_archived':summary['shapes_total'],
         'accepted_four_mutable_unique':summary['four_mutable_unique']}
    if full:
        assert full_search(2500)==result['random_four_agent']
        assert five_agent_sample()==result['random_five_agent']
        assert relay_placement_screen()==result['relay_placement']
        out['smaller_searches_independently_recomputed']=True
    if exhaustive:
        with ProcessPoolExecutor(max_workers=workers) as executor:
            replayed=dict(executor.map(_rescan,TAGS))
        for tag,panel in zip(TAGS,panels):assert replayed[tag]==panel,tag
        out['exhaustive_panels_independently_recomputed']=8
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true')
    p.add_argument('--exhaustive',action='store_true');p.add_argument('--workers',type=int,default=4)
    p.add_argument('--prepare',action='store_true');a=p.parse_args()
    if a.prepare:print(json.dumps({'result':build_release()['experiment']}))
    else:print(json.dumps(check(a.full,a.exhaustive,a.workers),indent=2))
