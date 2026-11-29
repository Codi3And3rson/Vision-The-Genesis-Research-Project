"""Enumerate schedules of one-sided candidates; bound failures explicitly."""
import json
from pathlib import Path
from genesis_kernel import Universe,digest

def audit(p,bit,receiver):
 k=p['kinds'].copy();k[p['var']-1]=bit;u=Universe(capacity=130,fuel=65)
 for s in k:u.new_agent(s)
 edges=[tuple(tuple(x) for x in e) for e in p['edges']];markers=[]
 if receiver:
  markers=[u.new_agent('gamma'),u.new_agent('delta')]
  edges=[tuple((7,0) if x==(7,1) else x for x in e) for e in edges]
  edges.extend([((7,1),(markers[0],1)),((7,2),(markers[1],1))])
 first=u.next_id
 for a,b in edges:u.connect(a,b)
 assert u.active_pairs()==[(1,2)]
 out=dict(nodes=0,terminal=0,clean_success=0,dirty_delivery=0,bounded=False,example=None)
 def visit(v,log,delivery):
  if out['nodes']>=10000:out['bounded']=True;return
  out['nodes']+=1
  peer=v.wires.get((7,0 if receiver else 1));packet=bool(peer and peer[1]==0 and peer[0]>=first and v.agents[peer[0]]==bit)
  clean=packet and all((peer[0],j) not in v.wires for j in (1,2))
  if packet and delivery is None:delivery=bool(clean)
  pairs=v.active_pairs()
  if not pairs:
   out['terminal']+=1
   ok=bool(delivery and (all((m,1) not in v.wires for m in markers) if bit=='gamma' else all((m,1) in v.wires and v.wires[(m,1)][0]>=first and v.wires[(m,1)][1]==0 for m in markers))) if receiver else bool(delivery and clean)
   out['clean_success']+=ok;out['dirty_delivery']+=delivery is False
   if not ok and out['example'] is None:out['example']={'pairs':log,'terminal_sha256':digest(v.state()),'first_delivery_clean':delivery}
   return
  if not v.fuel:out['bounded']=True;return
  for pair in pairs:
   w=Universe.from_state(v.state())
   try:w.rewrite(*pair)
   except RuntimeError:out['bounded']=True;continue
   visit(w,log+[pair],delivery)
 visit(u,[],None);return out
if __name__=='__main__':
 ps=json.loads(Path('g057_search.json').read_text())['hits'];d=[{b:{str(r):audit(p,b,r) for r in (False,True)} for b in ('gamma','delta')} for p in ps];Path('g057_audit.json').write_text(json.dumps(d,indent=2)+'\n');print('audits',sum(len(x)*2 for x in d),'bounded',sum(v['bounded'] for x in d for y in x.values() for v in y.values()),'terminal',sum(v['terminal'] for x in d for y in x.values() for v in y.values()))
