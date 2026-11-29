"""G-054 native physical carrier generation and the limits of context-free encoding.

A *host-prewired* closed initial net is rewritten only via Universe.rewrite.
At terminal, observe an original stable auxiliary dock. A carrier is physically
clean when its principal is connected to the dock and BOTH auxiliaries are free.
"""
from __future__ import annotations
import hashlib,json,random
from pathlib import Path
from genesis_kernel import Universe,digest
from g036_selector import relabel

ROOT=Path(__file__).resolve().parent
KERNEL_SHA=hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest()
KINDS={'G':'gamma','D':'delta'}
# Signal-specific initial wiring. These examples establish native physical
# disconnection, but DO NOT implement a common binary protocol.
CLEAN_EDGES={
 'G':(((1,0),(2,0)),((1,1),(3,0)),((1,2),(4,0)),((2,1),(7,1))),
 'D':(((1,0),(2,0)),((2,1),(5,0)),((2,2),(6,0)),((1,1),(7,1))),
}
# Common bit-dependent wiring, with only the TYPE of agent 2 varied.
IDENTITY_EDGES=(
 ((1,0),(2,0)),((3,1),(1,1)),((2,2),(4,1)),
 ((1,2),(5,0)),((2,1),(4,0)),((5,1),(6,0)),((5,2),(7,0)),
)
IDENTITY_KINDS=('gamma',None,'gamma','delta','gamma','delta','delta')


def initialize(mode, bit, *, edges=None, kinds=None, fuel=150, capacity=256):
 if mode not in ('clean','identity') or bit not in KINDS:raise ValueError('Invalid physical protocol')
 u=Universe(capacity=capacity,fuel=fuel)
 if mode=='clean':
  for symbol in ('gamma','delta','delta','delta','gamma','gamma','gamma'):u.new_agent(symbol)
  links=edges if edges is not None else CLEAN_EDGES[bit]
  roles={'trigger':1,'reactant':2,'dock':7}
 else:
  kind_specs=kinds or IDENTITY_KINDS
  for symbol in kind_specs:u.new_agent(KINDS[bit] if symbol is None else symbol)
  links=edges if edges is not None else IDENTITY_EDGES
  roles={'trigger':1,'reactant':2,'dock':3}
 for x,y in links:u.connect(x,y)
 u.validate()
 return u,roles


def run(mode,bit,*,scheduler='min',seed=0,relabel_seed=None,trace=False,edges=None,kinds=None):
 u,roles=initialize(mode,bit,edges=edges,kinds=kinds)
 if relabel_seed is not None:u,roles=relabel(u,roles,relabel_seed)
 dock=(roles['dock'],1)
 original=set(u.agents)
 initial=u.state() if trace else None
 if scheduler not in ('min','max','random'):raise ValueError('Unknown scheduling policy')
 r=random.Random(seed)
 initial_pairs=[list(p) for p in u.active_pairs()]
 births={}; parents={tuple(x):None for x in u.active_pairs()}
 events=[]
 for k in range(120):
  active=[tuple(x) for x in u.active_pairs()]
  if not active:break
  pair=active[0] if scheduler=='min' else active[-1] if scheduler=='max' else r.choice(active)
  if pair not in parents:raise AssertionError('Lost active-pair ancestry')
  before=digest(u.state()) if trace else None
  orig_next=u.next_id
  kinds_before=[u.agents[x] for x in pair]
  parent=parents[pair]
  rule=u.rewrite(*pair)
  newborn=list(range(orig_next,u.next_id))
  for n in newborn:births[n]=k
  new_pairs=[tuple(x) for x in u.active_pairs() if tuple(x) not in active]
  for p in new_pairs:
   if p in parents:raise AssertionError('Duplicate activation')
   parents[p]=k
  if trace:
   events.append({'event':k,'pair':list(pair),'symbols_before':kinds_before,
                  'activation_parent':parent,'rule':rule,'born_ids':newborn,
                  'new_active_pairs':[list(p) for p in new_pairs],
                  'before_sha256':before,'after_sha256':digest(u.state())})
 else:raise RuntimeError('Native rewrite horizon exceeded')
 peer=u.wires.get(dock)
 ps=u.agents.get(peer[0]) if peer else None
 aux=[list(u.wires[(peer[0],i)]) if (peer[0],i) in u.wires else None for i in (1,2)] if ps in ('gamma','delta') else None
 data={'mode':mode,'bit':bit,'initial_state':initial,'initial_active_pairs':initial_pairs,
       'dock':list(dock),'dock_survives':dock[0] in u.agents,
       'terminal_peer':list(peer) if peer else None,'terminal_peer_symbol':ps,
       'native_born_terminal_peer':bool(peer and peer[0] in births),
       'terminal_peer_birth_event':births.get(peer[0]) if peer else None,
       'terminal_peer_aux':aux,
       'principal_output':bool(peer and peer[1]==0),
       'physically_clean_output':bool(peer and peer[1]==0 and aux==[None,None] and peer[0] in births),
       'symbol_correct':ps==KINDS[bit],
       'terminal_active_pairs':[list(p) for p in u.active_pairs()],
       'initial_agents':len(original),'native_births':len(births),
       'native_rewrites':u.tick,'terminal_state':u.state() if trace else None,
       'terminal_sha256':digest(u.state()),'events':events if trace else None,
       'runtime_host_new_agents':0,'runtime_host_connections':0,'runtime_host_disconnects':0}
 return data


def experiment():
 clean={b:run('clean',b,trace=True) for b in ('G','D')}
 identity={b:run('identity',b,trace=True) for b in ('G','D')}
 assert all(c['physically_clean_output'] for c in clean.values())
 assert all(c['symbol_correct'] and c['principal_output'] and c['native_born_terminal_peer'] for c in identity.values())
 assert identity['G']['physically_clean_output'] and not identity['D']['physically_clean_output']
 assert identity['G']['initial_state']['wires']==identity['D']['initial_state']['wires']
 assert all(c['initial_active_pairs']==[[1,2]] for c in [*clean.values(),*identity.values()])
 controls={'clean':{},'identity':{}}
 for b in ('G','D'):
  controls['clean'][b]={}
  for index in range(len(CLEAN_EDGES[b])):
   subset=tuple(x for i,x in enumerate(CLEAN_EDGES[b]) if i!=index)
   controls['clean'][b][str(index)]=run('clean',b,edges=subset,trace=True)
  assert controls['clean'][b]['0']['native_rewrites']==0
  assert all(not controls['clean'][b][str(i)]['physically_clean_output'] for i in (1,2,3))
  controls['identity'][b]={}
  for index in (0,1):
   subset=tuple(x for i,x in enumerate(IDENTITY_EDGES) if i!=index)
   controls['identity'][b][str(index)]=run('identity',b,edges=subset,trace=True)
  assert controls['identity'][b]['0']['native_rewrites']==0
  assert controls['identity'][b]['1']['terminal_peer'] is None
 robustness={'checks':0,'failed':0,'samples':{}}
 for mode in ('clean','identity'):
  for b in ('G','D'):
   base=(clean if mode=='clean' else identity)[b]
   for sched in ('min','max','random'):
    for s in range(32):
     r=run(mode,b,scheduler=sched,seed=s,relabel_seed=s+11)
     robustness['checks']+=1
     if not (r['symbol_correct'] and r['principal_output'] and r['native_born_terminal_peer'] and
             r['physically_clean_output']==base['physically_clean_output'] and
             r['native_rewrites']==base['native_rewrites'] and not r['terminal_active_pairs']):
      robustness['failed']+=1
      robustness['samples'][f'{mode}-{b}-{sched}-{s}']=r
 assert robustness['failed']==0
 return {'objective':'G-054','kernel_sha256':KERNEL_SHA,
         'clean_symbol_specific_witnesses':clean,'same_geometry_binary_identity':identity,
         'robustness':robustness,'counterfactual_initial_wire_deletions':controls,
         'archived_native_rewrites':sum(x['native_rewrites'] for x in [*clean.values(),*identity.values()])+sum(x['native_rewrites'] for family in controls.values() for branches in family.values() for x in branches.values()),
         'same_geometry_both_values_physically_clean':False,
         'full_modular_NAND_normalization_demonstrated':False,
         'host_mutations_after_initialization':0}

if __name__=='__main__':
 d=experiment()
 (ROOT/'g054_results.json').write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'clean':{b:(x['native_rewrites'],x['terminal_peer_aux']) for b,x in d['clean_symbol_specific_witnesses'].items()},'identity':{b:(x['native_rewrites'],x['terminal_peer_aux']) for b,x in d['same_geometry_binary_identity'].items()},'robustness':d['robustness']['checks'],'archive_rewrites':d['archived_native_rewrites']},indent=2))
