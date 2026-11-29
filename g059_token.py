"""Native completion stages; all graph provisioning at initialization."""
import itertools,json
from pathlib import Path
from genesis_kernel import Universe,digest
from g056_selftimed import EDGE_BANK,INITIAL_KINDS

def build(kinds,edges,stages,receiver=False,cut=None):
 u=Universe(capacity=160,fuel=80)
 for s in kinds:u.new_agent(s)
 edges=[tuple(map(tuple,e)) for e in edges]; tokens=[]; markers=[]
 # Replace the two original relay principal endpoints with a cascade of dormant pairs.
 for typ in stages:
  a,b=u.new_agent(typ),u.new_agent(typ); m,n=u.new_agent('gamma'),u.new_agent('delta')
  tokens.append((a,b));markers.append((m,n))
  # First stage gets the original control edges; later stages take the previous stage's output.
  if len(tokens)==1:
   mapping={(8,0):(a,0),(9,0):(b,0)}
   edges=[tuple(mapping.get(x,x) for x in e) for e in edges]
  else:
   pa,pb=tokens[-2]; prev=stages[len(tokens)-2]
   edges.extend([((pa,1),(a,0)),((pb,2 if prev=='gamma' else 1),(b,0))])
  edges.extend([((a,2),(m,1)),((b,1 if typ=='gamma' else 2),(n,1))])
 a,b=tokens[-1];edges.extend([((a,1),(8,0)),((b,2 if stages[-1]=='gamma' else 1),(9,0))])
 read=[]
 if receiver:
  edges=[tuple((7,0) if x==(7,1) else x for x in e) for e in edges]
  read=[u.new_agent('gamma'),u.new_agent('delta')];edges.extend([((7,1),(read[0],1)),((7,2),(read[1],1))])
 if cut is not None: edges.pop(cut)
 for a,b in edges:u.connect(a,b)
 return u,tokens,markers,read,edges

def audit(kinds,edges,bit,stages,receiver=False,cut=None,exhaustive=True,limit=20000):
 u,tokens,markers,read,edges=build(kinds,edges,stages,receiver,cut);first=u.next_id
 out=dict(nodes=0,success=0,failed=0,bounded=0,reasons={},example=None,accepted_example=None)
 boundary=(7,0 if receiver else 1);relay=(8,9)
 def clean(v,p):return bool(p and p[1]==0 and p[0]>=first and v.agents.get(p[0])==bit and all((p[0],j) not in v.wires for j in (1,2)))
 def fail(reason,v,log):
  out['failed']+=1;out['reasons'][reason]=out['reasons'].get(reason,0)+1
  if out['example'] is None:out['example']=dict(reason=reason,log=log,state=v.state())
 def visit(v,log,done=0,opened=False,reacted=False):
  if out['nodes']>=limit:out['bounded']+=1;return
  out['nodes']+=1;ps=v.active_pairs();peer=v.wires.get(boundary)
  for i,(pair,(m,n)) in enumerate(zip(tokens,markers)):
   if i<done:
    if v.wires.get((m,1))!=(n,1):return fail('completion_record_lost',v,log)
   else:
    if any(x not in v.agents for x in pair):return fail('token_consumed_early',v,log)
    if v.wires.get((m,1))!=(pair[0],2) or v.wires.get((n,1))!=(pair[1],1 if stages[i]=='gamma' else 2):return fail('premature_record_change',v,log)
    if pair in ps and (i!=done or not clean(v,v.wires.get((8,1)))):return fail('premature_token_activation',v,log)
  if relay in ps and (done!=len(tokens) or not clean(v,v.wires.get((8,1)))):return fail('premature_relay',v,log)
  if not opened and peer!=(9,2):return fail('premature_boundary_change',v,log)
  if opened and not reacted and not clean(v,peer):return fail('dirty_or_wrong_delivery',v,log)
  if not ps:
   ok=done==len(tokens) and opened and (reacted if receiver else clean(v,peer))
   if receiver:ok=ok and all((m,1) not in v.wires if bit=='gamma' else (v.wires.get((m,1)) is not None and v.wires[(m,1)][0]>=first and v.wires[(m,1)][1]==0) for m in read)
   if not ok:return fail('terminal_rejection',v,log)
   out['success']+=1
   if out['accepted_example'] is None:out['accepted_example']=dict(log=log,terminal=v.state())
   return
  if not v.fuel:out['bounded']+=1;return
  for pair in ps if exhaustive else ps[:1]:
   w=Universe.from_state(v.state());r=reacted
   if receiver and 7 in pair:
    if not opened or not clean(v,peer):fail('unexpected_receiver',v,log);continue
    r=True
   try:rule=w.rewrite(*pair)
   except RuntimeError:out['bounded']+=1;continue
   if receiver and 7 in pair and rule!=('gamma-gamma' if bit=='gamma' else 'gamma-delta'):fail('wrong_receiver_rule',w,log);continue
   visit(w,log+[dict(pair=pair,rule=rule,hash=digest(w.state()))],done+int(pair in tokens),opened or pair==relay,r)
 visit(u,[])
 return out

def experiment():
 rows=[]; controls=[]; shared=[]
 for tag,bit in [('G','gamma'),('D','delta')]:
  for depth in (1,2,3,4):
   for stages in itertools.product(('gamma','delta'),repeat=depth):
    for receiver in (False,True):
     rows.append(dict(tag=tag,stages=stages,receiver=receiver,result=audit(INITIAL_KINDS,EDGE_BANK[tag],bit,stages,receiver)))
  # Remove each original edge independently, from a two-stage witness.
  for cut in range(9):
   controls.append(dict(tag=tag,cut=cut,result=audit(INITIAL_KINDS,EDGE_BANK[tag],bit,('gamma','delta'),cut=cut)))
 for i,p in enumerate(json.loads(Path('g057_search.json').read_text())['hits']):
  for stages in [('gamma',),('delta',),('gamma','delta'),('delta','gamma')]:
   for bit in ('gamma','delta'):
    k=p['kinds'].copy();k[p['var']-1]=bit
    shared.append(dict(parent=i,stages=stages,bit=bit,result=audit(k,p['edges'],bit,stages,exhaustive=False)))
 return dict(objective='G-059',witnesses=rows,cut_controls=controls,shared_screen=shared)
if __name__=='__main__':
 d=experiment();Path('g059_results.json').write_text(json.dumps(d,indent=2)+'\n')
 for k in ('witnesses','cut_controls','shared_screen'):
  rows=d[k];print(k,len(rows),{m:sum(r['result'][m] for r in rows) for m in ('success','failed','bounded','nodes')})
