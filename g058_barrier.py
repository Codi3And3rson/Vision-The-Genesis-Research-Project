"""G-058: insert a dormant native gate on the dock boundary, armed via free ports.
All wiring is provisioned at tick zero. No runtime mutation except rewrite.
"""
import itertools,json,hashlib
from pathlib import Path
from genesis_kernel import Universe,digest,ARITY

def build(p,bit,receiver=False):
 k=p['kinds'].copy();k[p['var']-1]=bit
 u=Universe(capacity=130,fuel=65)
 for s in k:u.new_agent(s)
 edges=[tuple(tuple(x) for x in e) for e in p['edges']];markers=[]
 if receiver:
  markers=[u.new_agent('gamma'),u.new_agent('delta')]
  edges=[tuple((7,0) if x==(7,1) else x for x in e) for e in edges]
  edges.extend([((7,1),(markers[0],1)),((7,2),(markers[1],1))])
 for a,b in edges:u.connect(a,b)
 assert u.active_pairs()==[(1,2)]
 return u,markers

def variants(p):
 k=p['kinds'];es=[tuple(tuple(x) for x in e) for e in p['edges']];used={x for e in es for x in e}
 dock=next(e for e in es if (7,1) in e);src=next(x for x in dock if x!=(7,1));base=[e for e in es if e!=dock]
 free=[(i,j) for i,s in enumerate(k,1) if i!=7 for j in range(1,ARITY[s]+1) if (i,j) not in used]
 a,b=len(k)+1,len(k)+2
 for typ in ('gamma','delta'):
  for x,y in itertools.combinations(free,2):
   yield dict(kinds=k+[typ,typ],var=p['var'],edges=base+[(src,(a,1)),((7,1),(b,2 if typ=='gamma' else 1)),(x,(a,0)),(y,(b,0))],gate=[a,b],control=[x,y])

def run(p,bit,receiver=False,exhaustive=False,limit=20000):
 u,markers=build(p,bit,receiver);first=u.next_id;gate=tuple(p['gate']);boundary=(7,0 if receiver else 1)
 out=dict(nodes=0,terminal=0,success=0,failed=0,bounded=False,reasons={},example=None)
 def fail(reason,log,v):
  out['failed']+=1;out['reasons'][reason]=out['reasons'].get(reason,0)+1
  if out['example'] is None:out['example']=dict(reason=reason,pairs=log,state=v.state())
 def visit(v,log,armed=False,opened=False,arrived=False,reacted=False):
  if out['nodes']>=limit:out['bounded']=True;return
  out['nodes']+=1;ps=v.active_pairs();peer=v.wires.get(boundary)
  # Original gate auxiliary is allowed before opening. Any other boundary change is an arrival.
  if not arrived and 7 in v.agents and peer!=(gate[1],2 if p['kinds'][-1]=='gamma' else 1):
   if not opened:fail('boundary_changed_before_gate',log,v);return
   if not peer or peer[1]!=0 or peer[0]<first or v.agents[peer[0]]!=bit:fail('missing_or_wrong_first_carrier',log,v);return
   if any((peer[0],j) in v.wires for j in (1,2)):fail('dirty_first_carrier',log,v);return
   arrived=True
  if gate in ps and not armed:
   pre=v.wires.get((gate[0],1))
   if not pre or pre[1]!=0 or pre[0]<first or v.agents[pre[0]]!=bit or any((pre[0],j) in v.wires for j in (1,2)):
    fail('gate_armed_before_clean_carrier',log,v);return
   armed=True
  if not ps:
   out['terminal']+=1
   ok=armed and opened and arrived
   if receiver:ok=ok and reacted and all(((m,1) not in v.wires) if bit=='gamma' else ((m,1) in v.wires and v.wires[(m,1)][0]>=first and v.wires[(m,1)][1]==0) for m in markers)
   else:ok=ok and peer is not None and peer[1]==0 and peer[0]>=first and v.agents[peer[0]]==bit and all((peer[0],j) not in v.wires for j in (1,2))
   if ok:out['success']+=1
   else:fail('terminal_acceptance',log,v)
   return
  if not v.fuel:out['bounded']=True;return
  for pair in ps if exhaustive else ps[:1]:
   w=Universe.from_state(v.state());r=reacted
   if receiver and 7 in pair:
    if not arrived or not peer or set(pair)!={7,peer[0]}:fail('unexpected_receiver_reaction',log,w);continue
    r=True
   try:rule=w.rewrite(*pair)
   except RuntimeError:out['bounded']=True;continue
   if receiver and 7 in pair and rule!=('gamma-gamma' if bit=='gamma' else 'gamma-delta'):fail('wrong_receiver_rule',log+[pair],w);continue
   visit(w,log+[pair],armed,opened or pair==gate,arrived,r)
 visit(u,[]);return out

def search():
 parents=json.loads(Path('g057_search.json').read_text())['hits'];rows=[];hits=[]
 for i,p in enumerate(parents):
  for q in variants(p):
   g=run(q,'gamma');d=run(q,'delta');row=dict(parent=i,circuit=q,G=g,D=d);rows.append(row)
   if g['success'] and d['success']:
    row['audit']={f'{b}_{r}':run(q,b,r,True) for b in ('gamma','delta') for r in (False,True)};hits.append(row)
 return dict(objective='G-058',designs=len(rows),one_symbol=sum(bool(r['G']['success'] or r['D']['success']) for r in rows),both_symbols=len(hits),rows=rows,hits=hits)
if __name__=='__main__':
 d=search();Path('g058_results.json').write_text(json.dumps(d,indent=2)+'\n');print({k:v for k,v in d.items() if k not in ('rows','hits')})

def edge_intercept_variants(p):
 k=p['kinds'];es=[tuple(tuple(x) for x in e) for e in p['edges']]
 dock=next(e for e in es if (7,1) in e);src=next(x for x in dock if x!=(7,1));a,b=len(k)+1,len(k)+2
 for e in es:
  if e==dock or any(x[1]==0 for x in e):continue
  for typ in ('gamma','delta'):
   for x,y in (e,e[::-1]):
    yield dict(kinds=k+[typ,typ],var=p['var'],edges=[z for z in es if z not in (e,dock)]+[(src,(a,1)),((7,1),(b,2 if typ=='gamma' else 1)),(x,(a,0)),(y,(b,0))],gate=[a,b],control=[x,y])

def intercept_search():
 parents=json.loads(Path('g057_search.json').read_text())['hits'];rows=[]
 for i,p in enumerate(parents):
  for q in edge_intercept_variants(p):
   g=run(q,'gamma');d=run(q,'delta');row=dict(parent=i,circuit=q,G=g,D=d);rows.append(row)
   if g['success'] and d['success']:row['audit']={f'{b}_{r}':run(q,b,r,True) for b in ('gamma','delta') for r in (False,True)}
 return dict(designs=len(rows),one_symbol=sum(bool(r['G']['success'] or r['D']['success']) for r in rows),both_symbols=sum(bool(r['G']['success'] and r['D']['success']) for r in rows),rows=rows)

def controls():
 from g056_selftimed import EDGE_BANK,INITIAL_KINDS
 out={}
 for tag,bit,var in [('G','gamma',6),('D','delta',3)]:
  p=dict(kinds=list(INITIAL_KINDS),var=var,edges=EDGE_BANK[tag],gate=[8,9]);out[tag]={str(r):run(p,bit,r,True) for r in (False,True)}
 return out
