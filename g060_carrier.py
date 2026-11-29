"""Native-born loop-coded completion token, using unchanged G056 motifs."""
import json
from pathlib import Path
from genesis_kernel import Universe,digest
from g056_selftimed import EDGE_BANK,INITIAL_KINDS

def build(tag,cut=None,receiver=False,parent=None):
 u=Universe(capacity=160,fuel=80)
 kinds=list(INITIAL_KINDS if parent is None else parent['kinds'])
 if parent is not None:kinds[parent['var']-1]={'G':'gamma','D':'delta'}[tag]
 original=EDGE_BANK[tag] if parent is None else parent['edges']
 original=[tuple(map(tuple,e)) for e in original]
 offset=len(kinds)
 def port(n,p):return (offset+n,p)
 inner=list(INITIAL_KINDS);inner[6]='delta'
 for k in kinds+inner:u.new_agent(k)
 edges=[tuple(port(1,0) if p==(8,0) else port(2,0) if p==(9,0) else p for p in e) for e in original]
 edges += [tuple(port(a,b) for a,b in e) for e in EDGE_BANK['D'][1:]]
 edges=[tuple(port(7,0) if p==port(7,1) else p for p in e) for e in edges]
 edges += [(port(5,2),port(6,2)),(port(7,1),(8,0)),(port(7,2),(9,0))]
 markers=[]
 if receiver:
  edges=[tuple((7,0) if p==(7,1) else p for p in e) for e in edges]
  markers=[u.new_agent('gamma'),u.new_agent('delta')]
  edges += [((7,1),(markers[0],1)),((7,2),(markers[1],1))]
 if cut is not None:edges.pop(cut)
 for a,b in edges:u.connect(a,b)
 u.validate();return u,edges,markers,offset

def audit(tag,cut=None,receiver=False,limit=50000,parent=None):
 u,edges,markers,offset=build(tag,cut,receiver,parent);first=u.next_id;bit={'G':'gamma','D':'delta'}[tag]
 out=dict(success=0,failed=0,bounded=0,nodes=0,reasons={},example=None,rejection=None)
 boundary=(7,0 if receiver else 1)
 # Parent motifs may reverse the output relay orientation.
 original=EDGE_BANK[tag] if parent is None else parent['edges']
 oldpeer=next((tuple(b) if tuple(a)==(7,1) else tuple(a) for a,b in original if (7,1) in (tuple(a),tuple(b))),None)
 data_in=(9,2) if oldpeer==(8,1) else (8,1)
 source_pair=(offset+1,offset+2);token_dock=offset+7;token_relay=(offset+8,offset+9)
 token_boundary=(token_dock,0);token_original_peer=(offset+9,2)
 def clean(v,p):return bool(p and p[1]==0 and p[0]>=first and v.agents.get(p[0])==bit and all((p[0],j) not in v.wires for j in (1,2)))
 def fail(v,log,reason):
  out['failed']+=1;out['reasons'][reason]=out['reasons'].get(reason,0)+1
  if out['rejection'] is None:out['rejection']=dict(reason=reason,log=log,state=v.state())
 def visit(v,log,token=None,authorized=False,opened=False,reacted=False):
  if out['nodes']>=limit:out['bounded']+=1;return
  out['nodes']+=1;ps=v.active_pairs();peer=v.wires.get(boundary)
  if source_pair in ps and not clean(v,v.wires.get(data_in)):return fail(v,log,'source_armed_before_data_clean')
  if not opened and peer!=oldpeer:return fail(v,log,'premature_data_boundary')
  if token_relay in ps and not (token is not None and v.agents.get(token)=='delta' and v.wires.get((token,1))==(token,2) and v.wires.get((offset+8,1))==(token,0)):return fail(v,log,'token_relay_armed_before_loop_ready')
  if (8,9) in ps and not authorized:return fail(v,log,'unauthorized_release')
  if opened and not reacted and not clean(v,peer):return fail(v,log,'wrong_data_delivery')
  if not authorized:
   q=v.wires.get(token_boundary)
   if q!=token_original_peer:
    if not (q and q==(token,0) and v.agents.get(token)=='delta' and v.wires.get((token,1))==(token,2)):return fail(v,log,'invalid_completion_arrival')
  if not ps:
   ok=authorized and opened and (reacted if receiver else clean(v,peer))
   if receiver:ok=ok and all((m,1) not in v.wires if bit=='gamma' else v.wires.get((m,1),(0,1))[0]>=first and v.wires[(m,1)][1]==0 for m in markers)
   if not ok:return fail(v,log,'terminal_rejection')
   out['success']+=1
   if out['example'] is None:out['example']=dict(log=log,terminal=v.state())
   return
  if not v.fuel:out['bounded']+=1;return
  for pair in ps:
   w=Universe.from_state(v.state());t=token;a=authorized;o=opened;r=reacted
   if pair==source_pair:t=w.next_id
   if token_dock in pair:
    if authorized or pair!=tuple(sorted((token_dock,token))) or not clean(v,v.wires.get(data_in)):fail(v,log,'invalid_authorization');continue
    a=True
   if pair==(8,9):o=True
   if receiver and 7 in pair:
    if not opened or not clean(v,peer):fail(v,log,'invalid_data_receiver');continue
    r=True
   try:rule=w.rewrite(*pair)
   except RuntimeError:out['bounded']+=1;continue
   visit(w,log+[dict(pair=pair,rule=rule,hash=digest(w.state()),born=list(range(v.next_id,w.next_id)))],t,a,o,r)
 if oldpeer not in ((9,2),(8,1)):
  fail(u,[],'incompatible_relay_interface');return out
 if cut is None and u.active_pairs()!=[(1,2)]:
  fail(u,[],'invalid_initial_activity');return out
 visit(u,[]);return out

def experiment():
 rows=[dict(tag=t,receiver=r,result=audit(t,receiver=r)) for t in ('G','D') for r in (False,True)]
 cuts=[dict(tag=t,cut=c,result=audit(t,cut=c)) for t in ('G','D') for c in range(len(build(t)[1]))]
 shared=[]
 for i,p in enumerate(json.loads(Path('g057_search.json').read_text())['hits']):
  for tag in ('G','D'):
   shared.append(dict(parent=i,tag=tag,result=audit(tag,parent=p)))
 return dict(objective='G-060',witnesses=rows,cuts=cuts,shared=shared)
if __name__=='__main__':
 d=experiment();Path('g060_results.json').write_text(json.dumps(d,indent=2)+'\n')
 for k in ('witnesses','cuts','shared'):
  print(k,len(d[k]),{m:sum(r['result'][m] for r in d[k]) for m in ('success','failed','bounded','nodes')})
  print([r['result']['reasons'] for r in d[k]][:4])
