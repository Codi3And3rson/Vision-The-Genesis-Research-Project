"""Independent archive integrity, founding-file preservation, and native event replay."""
from __future__ import annotations
import argparse,hashlib,json,csv
from pathlib import Path
from genesis_kernel import Universe,digest
from g056_selftimed import experiment,KERNEL_SHA
from g056_screen import screen
ROOT=Path(__file__).resolve().parent

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def replay(w):
 assert w['runtime_host_mutations']==0
 u=Universe.from_state(w['initial_state'])
 assert [list(p) for p in u.active_pairs()]==w['initial_active_pairs']
 assert u.state()==w['initial_state']
 original=set(u.agents);born=set();roles=w['roles']
 for idx,event in enumerate(w['events']):
  assert event['step']==idx
  assert tuple(event['pair']) in u.active_pairs()
  assert event['before_sha256']==digest(u.state())
  nxt=u.next_id
  assert u.rewrite(*event['pair'])==event['rule']
  children=list(range(nxt,u.next_id));assert children==event['born_ids']
  born.update(children)
  assert event['after_sha256']==digest(u.state())
  assert event['active_after']==[list(pair) for pair in u.active_pairs()]
  def peek(port):
   q=u.wires.get(port)
   if not q or q[1]!=0 or q[0] not in born:return None
   return {'agent':q[0],'symbol':u.agents[q[0]],
     'aux':[[*u.wires[(q[0],p)]] if (q[0],p) in u.wires else None for p in (1,2)]}
  assert event['prepared_carrier']==peek((roles['relay_left'],1))
  assert event['docked_carrier']==peek((roles['dock'],0 if w['mode']=='receiver' else 1))
 assert u.state()==w['terminal_state']
 assert u.tick==w['native_rewrites']==len(w['events'])
 assert digest(u.state())==w['terminal_sha256']
 assert w['terminal_active_pairs']==[list(p) for p in u.active_pairs()]
 if w['mode']=='receiver':
  markers=[[ *u.wires[(roles[k],1)] ] if (roles[k],1) in u.wires else None for k in ('marker_left','marker_right')]
  assert w['marker_readouts']==markers
 return len(w['events'])

def verify(*,full=False):
 manifest=json.loads((ROOT/'G056_FILE_MANIFEST.json').read_text())
 assert manifest['release']=='G-056'
 excluded={'G056_FILE_MANIFEST.json'}
 actual=sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and p.name not in excluded and '__pycache__' not in p.parts)
 assert actual==sorted(manifest['files']),('file inventory mismatch',set(actual)^set(manifest['files']))
 assert len(actual)==manifest['count']
 for path,h in manifest['files'].items():assert sha(ROOT/path)==h,('G056 file hash',path)
 old=json.loads((ROOT/'G055_FILE_MANIFEST.json').read_text())
 assert len(old['files'])==636
 for path,h in old['files'].items():assert sha(ROOT/path)==h,('G055 changed',path)
 founding=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
 assert len(founding['python_files'])==120
 for path,h in founding['python_files'].items():assert sha(ROOT/path)==h,('founding changed',path)
 assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA=='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'
 d=json.loads((ROOT/'g056_results.json').read_text());assert d['objective']=='G-056'
 assert d['robustness']['checks']==576 and d['robustness']['failed']==0
 worlds=[x for a in d['baseline'].values() for x in a.values()]
 worlds += [x for a in d['cut_controls'].values() for b in a.values() for x in b.values()]
 total=sum(replay(w) for w in worlds)
 assert len(worlds)==d['archive_worlds']==28
 assert total==d['archived_rewrites']==104
 for mode,bits in d['baseline'].items():
  for bit,out in bits.items():
   assert out['docked_carrier']['symbol']==('gamma' if bit=='G' else 'delta')
   assert out['docked_carrier']['aux']==[None,None]
   assert out['relay_rewrite_event']==4 and out['docking_event']==4 and out['relay_armed_after_event']==3
 for mode,bits in d['exhaustive_scheduler_coverage'].items():
  for bit,data in bits.items():
   assert data['completed_schedules']==6 and data['all_terminal_hashes_identical']
   assert len(set(x['terminal_sha256'] for x in data['schedules']))==1
   assert set(x['terminal_sha256'] for x in data['schedules'])=={d['baseline'][mode][bit]['terminal_sha256']}
 screen_result=json.loads((ROOT/'g056_screen.json').read_text())
 assert screen_result['designs']==3648 and screen_result['native_matching_outputs_both']==28 and screen_result['clean_both']==0
 with (ROOT/'g056_truth_table.csv').open(newline='') as f: rows=list(csv.DictReader(f))
 assert len(rows)==4
 for row in rows:
  w=d['baseline'][row['mode']][row['bit']]
  assert row['symbol']==w['docked_carrier']['symbol'] and int(row['rewrites'])==w['native_rewrites']
 if full:
  assert experiment()==d,'G056 experiment recomputation mismatch'
  assert screen()==screen_result,'G056 bounded survey mismatch'
 return {'release':'G-056','file_hashes_checked':len(actual),
  'inherited_G055_files_unchanged':len(old['files'])+1,'founding_modules_unchanged':120,
  'archive_worlds_replayed':len(worlds),'native_rewrites_replayed':total,
  'exhaustive_scheduling_terminations':24,'bounded_designs_recomputed':3648 if full else None,
  'shared_binary_topology':False,'full_recomputation':full}
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--full',action='store_true');opt=parser.parse_args()
 print(json.dumps(verify(full=opt.full),indent=2,sort_keys=True))
