"""Independent G-054 hash audit, event replay, and optional complete rerun."""
from __future__ import annotations
import argparse,hashlib,json,csv
from pathlib import Path
from genesis_kernel import Universe,digest
from g054_physical import experiment,KERNEL_SHA
from g054_screen import screen
ROOT=Path(__file__).resolve().parent

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def replay(record):
 state=record['initial_state']; assert state is not None
 u=Universe.from_state(state)
 assert u.state()==state
 initial=set(u.agents)
 assert record['initial_active_pairs']==[list(p) for p in u.active_pairs()]
 events=record['events']; assert len(events)==record['native_rewrites']
 births={};parents={tuple(p):None for p in u.active_pairs()}
 for k,event in enumerate(events):
  assert event['event']==k
  active=[tuple(p) for p in u.active_pairs()]
  pair=tuple(event['pair'])
  assert pair in active
  assert event['symbols_before']==[u.agents[n] for n in pair]
  assert event['activation_parent']==parents[pair]
  assert event['before_sha256']==digest(u.state())
  next_id=u.next_id
  assert event['rule']==u.rewrite(*pair)
  newly_born=list(range(next_id,u.next_id))
  assert newly_born==event['born_ids']
  for n in newly_born:births[n]=k
  newly_active=[tuple(p) for p in u.active_pairs() if tuple(p) not in active]
  assert event['new_active_pairs']==[list(p) for p in newly_active]
  for p in newly_active:
   assert p not in parents
   parents[p]=k
  assert event['after_sha256']==digest(u.state())
 dock=tuple(record['dock']);peer=u.wires.get(dock)
 assert [list(p) for p in u.active_pairs()]==record['terminal_active_pairs']==[]
 assert record['dock_survives']==(dock[0] in u.agents)
 assert record['terminal_peer']==(list(peer) if peer else None)
 assert record['native_born_terminal_peer']==bool(peer and peer[0] in births)
 assert record['terminal_peer_birth_event']==(births.get(peer[0]) if peer else None)
 ps=u.agents.get(peer[0]) if peer else None
 assert ps==record['terminal_peer_symbol']
 aux=[list(u.wires[(peer[0],i)]) if (peer[0],i) in u.wires else None for i in (1,2)] if ps in ('gamma','delta') else None
 assert aux==record['terminal_peer_aux']
 assert record['physically_clean_output']==bool(peer and peer[1]==0 and aux==[None,None] and peer[0] in births)
 assert record['principal_output']==bool(peer and peer[1]==0)
 assert record['symbol_correct']==(ps=={'G':'gamma','D':'delta'}[record['bit']])
 assert record['native_births']==len(births)
 assert record['native_rewrites']==u.tick
 assert record['terminal_sha256']==digest(u.state())
 assert record['terminal_state']==u.state()
 assert record['runtime_host_new_agents']==record['runtime_host_connections']==record['runtime_host_disconnects']==0
 return len(events)

def verify(*,full=False):
 manifest=json.loads((ROOT/'G054_FILE_MANIFEST.json').read_text())
 assert manifest['release']=='G-054'
 assert len(manifest['files'])==manifest['count']
 names=sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='G054_FILE_MANIFEST.json')
 assert names==sorted(manifest['files']),('package contents',len(names),len(manifest['files']),set(names)^set(manifest['files']))
 for n,h in manifest['files'].items():assert sha(ROOT/n)==h,('G054 file hash',n)
 prior=json.loads((ROOT/'G053_FILE_MANIFEST.json').read_text())
 assert len(prior['files'])==597
 for n,h in prior['files'].items():assert sha(ROOT/n)==h,('G053 inheritance changed',n)
 integrity=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
 assert len(integrity['python_files'])==120
 for n,h in integrity['python_files'].items():assert sha(ROOT/n)==h,('foundational source changed',n)
 assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
 data=json.loads((ROOT/'g054_results.json').read_text())
 assert data['objective']=='G-054' and data['kernel_sha256']==KERNEL_SHA
 assert data['robustness']['checks']==384 and data['robustness']['failed']==0
 total=0
 for key in ('clean_symbol_specific_witnesses','same_geometry_binary_identity'):
  for bit in ('G','D'):
   item=data[key][bit]
   assert item['bit']==bit
   total+=replay(item)
 for family in ('clean','identity'):
  for bit in ('G','D'):
   for control in data['counterfactual_initial_wire_deletions'][family][bit].values():
    total+=replay(control)
 assert total==data['archived_native_rewrites']==42
 a=data['same_geometry_binary_identity']
 assert a['G']['initial_state']['wires']==a['D']['initial_state']['wires']
 assert all(a[b]['symbol_correct'] and a[b]['native_born_terminal_peer'] and a[b]['principal_output'] for b in ('G','D'))
 assert a['G']['physically_clean_output'] and not a['D']['physically_clean_output']
 assert all(data['clean_symbol_specific_witnesses'][b]['physically_clean_output'] for b in ('G','D'))
 bounded=json.loads((ROOT/'g054_screen.json').read_text())
 assert bounded['designs']==7424 and bounded['both_outputs_correct_native_principal']==616
 assert bounded['gamma_clean']==36 and bounded['delta_clean']==0 and bounded['both_outputs_clean']==0
 with (ROOT/'g054_truth_table.csv').open(newline='') as f:rows=list(csv.DictReader(f))
 assert len(rows)==4
 for r in rows:
  item=data['clean_symbol_specific_witnesses' if r['mode']=='clean' else 'same_geometry_binary_identity'][r['bit']]
  assert r['output']==item['terminal_peer_symbol']
  assert int(r['native_rewrites'])==item['native_rewrites']
  assert r['clean']==str(item['physically_clean_output'])
 if full:
  assert experiment()==data,'G054 experiment recomputation mismatch'
  assert screen()==bounded,'G054 bounded screen recomputation mismatch'
 return {'release':'G-054','verified_files':len(manifest['files']),
         'inherited_G053_files_unchanged':len(prior['files'])+1,
         'founding_python_modules_unchanged':120,
         'archived_native_rewrites_replayed':total,'worlds_replayed':16,
         'screen_designs':7424,'clean_gamma_and_delta_in_same_wiring':False,
         'full_recomputation':full}

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--full',action='store_true')
 args=p.parse_args()
 print(json.dumps(verify(full=args.full),indent=2,sort_keys=True))
