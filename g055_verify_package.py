"""G-055 independent SHA256 inheritance, native replay and experiment recomputation."""
import argparse,hashlib,json,csv
from pathlib import Path
from genesis_kernel import Universe,digest
from g055_relay import experiment,KERNEL_SHA
from g055_screen import screen
ROOT=Path(__file__).resolve().parent

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def replay(w):
 u=Universe.from_state(w['initial_state'])
 assert u.state()==w['initial_state']
 assert [list(p) for p in u.active_pairs()]==w['initial_active_pairs']
 births=set()
 for i,e in enumerate(w['events']):
  assert i==e['step']
  assert tuple(e['pair']) in u.active_pairs()
  assert digest(u.state())==e['before_sha256']
  n=u.next_id
  assert u.rewrite(*e['pair'])==e['rule']
  born=list(range(n,u.next_id));births.update(born)
  assert born==e['born_ids']
  assert digest(u.state())==e['after_sha256']
  dock=u.wires.get(tuple(w['dock']))
  assert e['dock_peer']==(list(dock) if dock else None)
 assert u.state()==w['terminal_state']
 peer=u.wires.get(tuple(w['dock']))
 assert w['terminal_peer']==(list(peer) if peer else None)
 assert w['native_born']==bool(peer and peer[0] in births)
 symbol=u.agents.get(peer[0]) if peer else None
 assert symbol==w['symbol']
 aux=[list(u.wires[(peer[0],i)]) if (peer[0],i) in u.wires else None for i in (1,2)] if symbol in ('gamma','delta') else None
 assert w['aux']==aux
 assert w['clean']==bool(peer and peer[1]==0 and peer[0] in births and aux==[None,None])
 assert w['native_rewrites']==u.tick==len(w['events'])
 assert w['terminal_sha256']==digest(u.state())
 assert w['runtime_host_graph_mutations']==0
 return len(w['events'])

def verify(full=False):
 manifest=json.loads((ROOT/'G055_FILE_MANIFEST.json').read_text())
 assert manifest['release']=='G-055'
 actual=sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='G055_FILE_MANIFEST.json')
 assert actual==sorted(manifest['files']),(len(actual),len(manifest['files']),set(actual)^set(manifest['files']))
 assert len(actual)==manifest['count']
 for path,h in manifest['files'].items():assert sha(ROOT/path)==h,('G055 hash',path)
 prior=json.loads((ROOT/'G054_FILE_MANIFEST.json').read_text())
 assert len(prior['files'])==617
 for path,h in prior['files'].items():assert sha(ROOT/path)==h,('inherited G054 changed',path)
 founding=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
 assert len(founding['python_files'])==120
 for path,h in founding['python_files'].items():assert sha(ROOT/path)==h,('founding changed',path)
 assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
 data=json.loads((ROOT/'g055_results.json').read_text())
 assert data['objective']=='G-055' and data['kernel_sha256']==KERNEL_SHA
 assert data['robustness']['checks']==288 and data['robustness']['failed']==0
 worlds=[*data['baseline_late'].values(),*data['relay_first'].values(),*(x for c in data['cut_controls'].values() for x in c.values())]
 total=sum(replay(w) for w in worlds)
 assert total==data['archived_rewrites']==52
 assert len(worlds)==data['archived_worlds']==16
 for bit in 'GD':
  w=data['baseline_late'][bit]
  assert w['clean'] and w['first_clean_relay_step']==2 and w['first_docked_step']==3
  assert data['relay_first'][bit]['clean'] and data['relay_first'][bit]['first_clean_relay_step'] is None
 bounded=json.loads((ROOT/'g055_screen.json').read_text())
 assert bounded['designs']==1536 and bounded['both_correct_native_born']==256 and bounded['both_clean']==0
 with (ROOT/'g055_truth_table.csv').open(newline='') as f: rows=list(csv.DictReader(f))
 assert len(rows)==4
 for row in rows:
  w=data['baseline_late' if row['schedule']=='late' else 'relay_first'][row['bit']]
  assert row['terminal_symbol']==w['symbol'] and int(row['rewrites'])==w['native_rewrites']
 if full:
  assert experiment()==data,'native experiment differs'
  assert screen()==bounded,'bounded screen differs'
 return {'release':'G-055','file_hashes_checked':len(actual),'inherited_G054_files_unchanged':len(prior['files'])+1,
   'founding_python_modules_unchanged':120,'archived_worlds_replayed':len(worlds),'native_rewrites_replayed':total,
   'screen_designs':bounded['designs'],'strict_two_symbol_normalizer_found':False,'full_recomputation':full}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');a=p.parse_args()
 print(json.dumps(verify(full=a.full),indent=2,sort_keys=True))
