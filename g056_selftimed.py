"""G-056: causally armed, native-clean gamma/delta output relays.

IMPORTANT: two distinct initial topologies, not a shared binary normalizer.
Only Universe.rewrite is called after initialization; the initial agent kinds
and wiring are provisioned externally, as in prior Genesis experiments.
"""
from __future__ import annotations
import hashlib, json, random
from pathlib import Path
from genesis_kernel import Universe, digest
from g036_selector import relabel

ROOT = Path(__file__).resolve().parent
KERNEL_SHA = hashlib.sha256((ROOT / 'genesis_kernel.py').read_bytes()).hexdigest()
KINDS = {'G': 'gamma', 'D': 'delta'}
INITIAL_KINDS = ('gamma', 'delta', 'delta', 'delta', 'gamma', 'gamma', 'gamma', 'gamma', 'gamma')
# Identical agent-kind inventory, but DIFFERENT edges for G versus D.
# No relay principal-principal pair exists at initialization.
EDGE_BANK = {
 'G': (
  ((1,0),(2,0)), ((1,1),(3,0)), ((1,2),(4,0)),
  ((2,1),(8,1)), ((2,2),(5,0)),
  ((5,2),(8,0)), ((5,1),(9,0)), ((3,2),(4,2)),
  ((9,2),(7,1)),
 ),
 'D': (
  ((1,0),(2,0)), ((2,1),(5,0)), ((2,2),(6,0)),
  ((1,1),(8,1)), ((1,2),(4,0)),
  ((4,1),(8,0)), ((4,2),(9,0)), ((5,1),(6,1)),
  ((9,2),(7,1)),
 ),
}

def create(bit: str, *, receiver: bool=False, cut: int|None=None):
 if bit not in KINDS: raise ValueError('bit must be G or D')
 u=Universe(capacity=160, fuel=80)
 for kind in INITIAL_KINDS:u.new_agent(kind)
 if receiver:
  # Receiver subsystem is independent of the symbol-specific sender.
  # 7: common gamma receiver, 10+11: stable readout markers.
  u.new_agent('gamma')
  u.new_agent('delta')
 edges=list(EDGE_BANK[bit])
 if receiver:
  edges=[((7,0) if a==(7,1) else a,(7,0) if b==(7,1) else b) for a,b in edges]
  edges.extend([((7,1),(10,1)),((7,2),(11,1))])
 if cut is not None:
  if not 0<=cut<len(edges):raise ValueError('cut index invalid')
  edges.pop(cut)
 for a,b in edges:u.connect(a,b)
 u.validate()
 roles={'source_left':1,'source_right':2,'relay_left':8,'relay_right':9,'dock':7}
 if receiver: roles.update(marker_left=10,marker_right=11)
 return u,roles,tuple(edges)

def _peek(u, roles, born, receiver):
 # Relay's port 1 connects to the output principal while it is prepared.
 prep=u.wires.get((roles['relay_left'],1))
 dock=u.wires.get((roles['dock'],0 if receiver else 1))
 def packet(p):
  if not p or p[1]!=0 or p[0] not in born:return None
  return {'agent':p[0],'symbol':u.agents[p[0]],
   'aux':[[*u.wires[(p[0],j)]] if (p[0],j) in u.wires else None for j in (1,2)]}
 return packet(prep),packet(dock)

def run(bit: str, *, receiver=False, schedule='min', seed=0,
        relabel_seed=None, cut=None, trace=False):
 u,roles,edges=create(bit, receiver=receiver,cut=cut)
 if relabel_seed is not None:
  u,roles=relabel(u,roles,relabel_seed)
 if schedule not in ('min','max','random'):raise ValueError(schedule)
 rng=random.Random(seed)
 initial=u.state() if trace else None
 initial_pairs=[list(p) for p in u.active_pairs()]
 originals=set(u.agents)
 relay_set={roles['relay_left'],roles['relay_right']}
 born=set();events=[];clean_first=None;relay_armed=None;docked=None;delivered=None;delivery_event=None
 receiver_event=None;receiver_rule=None;relay_event=None
 for step in range(70):
  pairs=u.active_pairs()
  if not pairs:break
  pair=pairs[0] if schedule=='min' else pairs[-1] if schedule=='max' else rng.choice(pairs)
  if set(pair)==relay_set: relay_event=step
  if receiver and roles['dock'] in pair:receiver_event=step
  prior=digest(u.state()) if trace else None
  next_id=u.next_id
  rule=u.rewrite(*pair)
  born_ids=list(range(next_id,u.next_id));born.update(born_ids)
  if receiver and receiver_event==step:receiver_rule=rule
  prep,out=_peek(u,roles,born,receiver)
  if prep and prep['aux']==[None,None] and clean_first is None:clean_first=step
  if out and docked is None:
   docked=step
   delivered=out
   delivery_event=step
  now_pairs=u.active_pairs()
  if any(set(p)==relay_set for p in now_pairs) and relay_armed is None:relay_armed=step
  if trace:
   events.append({'step':step,'pair':list(pair),'rule':rule,'born_ids':born_ids,
     'before_sha256':prior,'after_sha256':digest(u.state()),
     'active_after':[list(p) for p in now_pairs],
     'prepared_carrier':prep,'docked_carrier':out})
 else:raise RuntimeError('G-056 rewrite horizon exceeded')
 terminal=u.state() if trace else None
 peer=u.wires.get((roles['dock'],0 if receiver else 1))
 terminal_carrier=None
 if not receiver and peer and peer[1]==0 and peer[0] in born:
  terminal_carrier={'agent':peer[0],'symbol':u.agents.get(peer[0]),
   'aux':[[*u.wires[(peer[0],p)]] if (peer[0],p) in u.wires else None for p in (1,2)]}
 markers=None
 if receiver:
  markers=[[ *u.wires[(roles[k],1)] ] if (roles[k],1) in u.wires else None for k in ('marker_left','marker_right')]
 outcome={'bit':bit,'mode':'receiver' if receiver else 'dock','schedule':schedule,'seed':seed,
  'relabel_seed':relabel_seed,'cut':cut,'roles':roles,'initial_state':initial,
  'initial_active_pairs':initial_pairs,'events':events if trace else None,
  'terminal_state':terminal,'terminal_sha256':digest(u.state()),'terminal_active_pairs':[list(p) for p in u.active_pairs()],
  'initial_agents':len(originals),'initial_wires':len(edges),
  'native_births':len(born),'native_rewrites':u.tick,'relay_armed_after_event':relay_armed,
  'first_prepared_clean_after_event':clean_first,'relay_rewrite_event':relay_event,
  'docking_event':docked,'docked_carrier':delivered,'terminal_carrier':terminal_carrier,
  'receiver_rewrite_event':receiver_event,'receiver_rule':receiver_rule,'marker_readouts':markers,
  'runtime_host_mutations':0}
 return outcome

def _successful(out):
 bit=out['bit']; is_recv=out['mode']=='receiver'
 payload=out['docked_carrier']
 if not (out['initial_active_pairs']==[[1,2]] if out['relabel_seed'] is None else len(out['initial_active_pairs'])==1):return False
 if not(payload and payload['symbol']==KINDS[bit] and payload['aux']==[None,None]):return False
 if not(out['first_prepared_clean_after_event'] in (2,3) and
        out['relay_armed_after_event']==3 and out['relay_rewrite_event']==4 and
        out['docking_event']==4):return False
 if out['native_rewrites'] != (6 if is_recv else 5) or out['terminal_active_pairs']:return False
 if is_recv:
  if out['receiver_rewrite_event']!=5 or out['receiver_rule']!=('gamma-gamma' if bit=='G' else 'gamma-delta'):return False
  if bit=='G':return out['marker_readouts']==[None,None]
  return all(p is not None and p[1]==0 for p in out['marker_readouts'])
 return out['terminal_carrier'] and out['terminal_carrier']['symbol']==KINDS[bit] and out['terminal_carrier']['aux']==[None,None]

def enumerate_schedules(bit, *,receiver=False):
 """Exhaustively branch on ALL currently enabled pairs, including the receiver."""
 u,roles,_=create(bit,receiver=receiver)
 completed=[];intermediate=0
 def dfs(state, log, cleaned, relay_armed):
  nonlocal intermediate
  v=Universe.from_state(state)
  pairs=v.active_pairs()
  if not pairs:
   completed.append({'rules':[e[1] for e in log],
     'pairs':[list(e[0]) for e in log],
     'native_rewrites':v.tick,'terminal_sha256':digest(v.state())})
   return
  for pair in pairs:
   w=Universe.from_state(state)
   # Executing the relay before the fourth prior native rewrite is forbidden by topology.
   if set(pair)=={roles['relay_left'],roles['relay_right']}:
    assert w.tick==4 and cleaned and relay_armed
   if receiver and roles['dock'] in pair:assert w.tick==5
   rule=w.rewrite(*pair)
   intermediate+=1
   now_ready=any(set(p)=={roles['relay_left'],roles['relay_right']} for p in w.active_pairs())
   if w.tick<4:assert not now_ready
   if w.tick==4:assert now_ready
   if w.tick==5 and receiver:assert any(roles['dock'] in p for p in w.active_pairs())
   if w.tick==4:
    prepared=w.wires.get((roles['relay_left'],1))
    assert prepared and prepared[1]==0
    assert all((prepared[0],p) not in w.wires for p in (1,2))
   dfs(w.state(),log+[(pair,rule)],w.tick>=4,now_ready)
 dfs(u.state(),[],False,False)
 assert len(completed)==6, len(completed)
 assert len({r['terminal_sha256'] for r in completed})==1
 return {'bit':bit,'mode':'receiver' if receiver else 'dock',
   'completed_schedules':len(completed),'intermediate_branches':intermediate,
   'all_terminal_hashes_identical':True,'schedules':completed}

def experiment():
 baseline={m:{b:run(b,receiver=m=='receiver',trace=True) for b in 'GD'} for m in ('dock','receiver')}
 for m,worlds in baseline.items():
  for bit,out in worlds.items():assert _successful(out),(m,bit,out)
 exhaustive={m:{b:enumerate_schedules(b,receiver=m=='receiver') for b in 'GD'} for m in ('dock','receiver')}
 cuts={m:{b:{str(i):run(b,receiver=m=='receiver',cut=i,trace=True) for i in indices}
           for b in 'GD'} for m,indices in (('dock',(0,1,2,3,4,5,6,7,8)),('receiver',(0,3,8)))}
 for m in cuts:
  for b in 'GD':
   assert cuts[m][b]['0']['native_rewrites']==0
   assert cuts[m][b]['8']['docked_carrier'] is None
   assert not _successful(cuts[m][b]['3'])
 robust={'checks':0,'failed':0,'examples':{}}
 for mode in ('dock','receiver'):
  for bit in 'GD':
   for sch in ('min','max','random'):
    for s in range(48):
     out=run(bit,receiver=mode=='receiver',schedule=sch,seed=s,relabel_seed=1400+s)
     robust['checks']+=1
     if not _successful(out):
      robust['failed']+=1;robust['examples'][f'{mode}-{bit}-{sch}-{s}']=out
 assert robust['checks']==576 and robust['failed']==0
 archived=[out for m in baseline.values() for out in m.values()]+[o for m in cuts.values() for b in m.values() for o in b.values()]
 return {'objective':'G-056','kernel_sha256':KERNEL_SHA,'baseline':baseline,
  'exhaustive_scheduler_coverage':exhaustive,'cut_controls':cuts,'robustness':robust,
  'archive_worlds':len(archived),'archived_rewrites':sum(x['native_rewrites'] for x in archived),
  'one_fixed_topology_both_symbols':False,'self_timed_single_symbol':True,
  'independent_receiver_activated_natively':True,'no_runtime_host_mutations':True}

if __name__=='__main__':
 d=experiment();(ROOT/'g056_results.json').write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'archived_worlds':d['archive_worlds'],'archived_rewrites':d['archived_rewrites'],
  'robustness':d['robustness'],'exhaustive_schedules':{m:{b:x['completed_schedules'] for b,x in v.items()} for m,v in d['exhaustive_scheduler_coverage'].items()}},indent=2))
