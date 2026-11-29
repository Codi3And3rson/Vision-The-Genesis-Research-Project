"""G-055 finite native late-binding output relay. Not a joint binary normalizer.

Two symbol-specific initial topologies each construct a clean carrier, and an
independent same-kind annihilation splices its principal onto the SAME observer
port. All graph construction is before time zero; only native rewrites follow.
"""
from __future__ import annotations
import hashlib,json,random
from pathlib import Path
from genesis_kernel import Universe,digest
from g054_physical import CLEAN_EDGES, KINDS
from g036_selector import relabel
ROOT=Path(__file__).resolve().parent
KERNEL_SHA=hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest()

def edges_for(bit):
 if bit not in KINDS:raise ValueError(bit)
 old=list(CLEAN_EDGES[bit]); index=next(i for i,(x,y) in enumerate(old) if (7,1) in (x,y))
 a,b=old.pop(index); origin=a if b==(7,1) else b
 return tuple(old)+(((8,0),(9,0)),(origin,(8,1)),((9,2),(7,1)))

def initialize(bit,cut=None):
 u=Universe(capacity=128,fuel=100)
 for k in ('gamma','delta','delta','delta','gamma','gamma','gamma','gamma','gamma'):u.new_agent(k)
 edges=edges_for(bit)
 if cut is not None:
  if not 0<=cut<len(edges):raise ValueError(cut)
  edges=tuple(edge for i,edge in enumerate(edges) if i!=cut)
 for a,b in edges:u.connect(a,b)
 u.validate()
 return u,{'dock':7,'relay_left':8,'relay_right':9}

def run(bit,*,schedule='late',seed=0,relabel_seed=None,cut=None,trace=False):
 u,roles=initialize(bit,cut)
 if relabel_seed is not None:u,roles=relabel(u,roles,relabel_seed)
 if schedule not in ('late','early','min','max','random'):raise ValueError(schedule)
 dock=(roles['dock'],1);relays={roles['relay_left'],roles['relay_right']};rng=random.Random(seed)
 initial=u.state() if trace else None
 originals=set(u.agents);births={};history=[];first_clean_step=None;dock_step=None
 for step in range(40):
  pairs=u.active_pairs()
  if not pairs:break
  if schedule=='min':pair=pairs[0]
  elif schedule=='max':pair=pairs[-1]
  elif schedule=='random':pair=rng.choice(pairs)
  elif schedule=='early':pair=next((x for x in pairs if set(x)==relays),pairs[0])
  else:pair=next((x for x in pairs if set(x)!=relays),pairs[0])
  before=digest(u.state()) if trace else None
  next_id=u.next_id
  rule=u.rewrite(*pair)
  born=list(range(next_id,u.next_id))
  for n in born:births[n]=step
  # If a native output is attached to the relay with both auxiliaries free,
  # cleanup has occurred before the final relay is consumed.
  relay_port=(roles['relay_left'],1)
  candidate=u.wires.get(relay_port)
  if (candidate and candidate[1]==0 and candidate[0] in births and
      u.agents.get(candidate[0])==KINDS[bit] and
      all((candidate[0],p) not in u.wires for p in (1,2)) and first_clean_step is None):
   first_clean_step=step
  peer=u.wires.get(dock)
  if peer and peer[1]==0 and peer[0] in births and dock_step is None:dock_step=step
  if trace:
   history.append({'step':step,'pair':list(pair),'rule':rule,'born_ids':born,
    'before_sha256':before,'after_sha256':digest(u.state()),
    'dock_peer':list(peer) if peer else None,'relay_peer':list(candidate) if candidate else None})
 else:raise RuntimeError('Rewrite horizon exceeded')
 peer=u.wires.get(dock)
 symbol=u.agents.get(peer[0]) if peer else None
 aux=([list(u.wires[(peer[0],j)]) if (peer[0],j) in u.wires else None for j in (1,2)]
      if symbol in ('gamma','delta') else None)
 out={'bit':bit,'schedule':schedule,'seed':seed,'cut':cut,
      'initial_state':initial,'initial_active_pairs':[[*pair] for pair in Universe.from_state(initial).active_pairs()] if trace else None,
      'terminal_state':u.state() if trace else None,'events':history if trace else None,
      'dock':list(dock),'terminal_peer':list(peer) if peer else None,'symbol':symbol,
      'native_born':bool(peer and peer[0] in births),'aux':aux,
      'clean':bool(peer and peer[1]==0 and peer[0] in births and aux==[None,None]),
      'correct':symbol==KINDS[bit],
      'first_clean_relay_step':first_clean_step,'first_docked_step':dock_step,
      'native_rewrites':u.tick,'terminal_sha256':digest(u.state()),
      'terminal_active_pairs':[[*p] for p in u.active_pairs()],
      'runtime_host_graph_mutations':0}
 return out

def experiment():
 baseline={b:run(b,trace=True) for b in 'GD'}
 early={b:run(b,schedule='early',trace=True) for b in 'GD'}
 for b in 'GD':
  a=baseline[b];assert a['clean'] and a['correct'] and a['native_rewrites']==4
  assert a['first_clean_relay_step']==2 and a['first_docked_step']==3
  assert early[b]['clean'] and early[b]['first_clean_relay_step'] is None
  assert early[b]['first_docked_step']==1
 controls={b:{str(i):run(b,cut=i,trace=True) for i in range(len(edges_for(b)))} for b in 'GD'}
 for b in 'GD':
  assert not controls[b]['0']['clean']
  assert not controls[b]['3']['clean'] # 8--9 relay active pair absent
  assert not controls[b]['5']['clean'] # output dock wire absent
 robustness={'checks':0,'failed':0,'samples':{}}
 for b in 'GD':
  for schedule in ('min','max','random'):
   for s in range(48):
    o=run(b,schedule=schedule,seed=s,relabel_seed=100+s)
    robustness['checks']+=1
    if not (o['correct'] and o['clean'] and o['native_rewrites']==4 and not o['terminal_active_pairs']):
     robustness['failed']+=1
     robustness['samples'][f'{b}-{schedule}-{s}']=o
 assert robustness['failed']==0
 archive=[*baseline.values(),*early.values(),*(v for d in controls.values() for v in d.values())]
 return {'objective':'G-055','kernel_sha256':KERNEL_SHA,'baseline_late':baseline,
   'relay_first':early,'cut_controls':controls,'robustness':robustness,
   'archived_rewrites':sum(x['native_rewrites'] for x in archive),
   'archived_worlds':len(archive),
   'one_fixed_topology_for_both_bits':False,'automated_native_ordering':False,
   'native_clean_before_dock_possible':True,'no_runtime_host_mutations':True}
if __name__=='__main__':
 d=experiment();(ROOT/'g055_results.json').write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'worlds':d['archived_worlds'],'rewrites':d['archived_rewrites'],'robustness':d['robustness']},indent=2))
