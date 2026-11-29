"""Finite native receiver succession, not recurrent regeneration."""
import json
from pathlib import Path
from functools import lru_cache
from genesis_kernel import Universe, digest
from g056_selftimed import INITIAL_KINDS, EDGE_BANK

def build(mode='successor',cut=None):
 u=Universe(capacity=100,fuel=40)
 for k in INITIAL_KINDS*2+('gamma',):u.new_agent(k)
 if mode=='single_use':u.agents[7]='delta'
 edges=[]
 for off,dest in [(0,(7,0)),(9,(7,1))]:
  for a,b in EDGE_BANK['D']:
   if b==(7,1):edges.append(((a[0]+off,a[1]),dest))
   else:edges.append(((a[0]+off,a[1]),(b[0]+off,b[1])))
  edges.append(((5+off,2),(6+off,2)))
 edges.append(((7,2),(19,1)))
 if mode=='no_second':edges.remove(((10,0),(11,0)))
 if cut is not None:edges.pop(cut)
 for a,b in edges:u.connect(a,b)
 return u,edges

def audit(mode='successor',cut=None):
 u,edges=build(mode,cut); initial=u.state();first=u.next_id
 seen={}; examples={}; nodes=0
 def visit(v,t1=0,t2=0,p=0,q=0,received=0,log=()):
  nonlocal nodes
  key=(digest(v.state()),t1,t2,p,q,received)
  if key in seen:return seen[key]
  nodes+=1; pairs=v.active_pairs(); result=[0,0,0,0] # success, rejection, bounded, early second
  def loop(n):return n and v.agents.get(n)=='delta' and v.wires.get((n,1))==(n,2)
  def finish(reason,idx):
   result[idx]+=1
   if reason not in examples:examples[reason]={'log':list(log),'state':v.state()}
  if not pairs:
   if received==2 and loop(q) and v.wires.get((19,1))==(q,0) and q>=first and 7 not in v.agents and p not in v.agents and t1 not in v.agents and t2 not in v.agents:
    finish('success',0)
   else:finish('terminal_rejection',1)
  elif not v.fuel:finish('bounded',2)
  else:
   for pair in pairs:
    a,b,c,d,r=t1,t2,p,q,received; early=False
    if pair==(1,2):a=v.next_id
    if pair==(10,11):b=v.next_id
    if 7 in pair:
     if r!=0 or pair!=tuple(sorted((7,a))) or not loop(a):
      result[1]+=1;continue
     if v.agents[7]=='gamma':c=v.next_id;d=c+1
     r=1
    if c and c in pair:
     if r!=1 or pair!=tuple(sorted((c,b))) or not loop(b):result[1]+=1;continue
     early=not (v.wires.get((c,1))==(d,2) and v.wires.get((c,2))==(d,1));r=2
    w=Universe.from_state(v.state());start=w.next_id
    rule=w.rewrite(*pair)
    sub=visit(w,a,b,c,d,r,log+({'pair':pair,'rule':rule,'born':list(range(start,w.next_id)),'hash':digest(w.state())},))
    for i,x in enumerate(sub):result[i]+=x
    if early:result[3]+=sub[0]
  seen[key]=tuple(result);return seen[key]
 counts=visit(u)
 return dict(mode=mode,cut=cut,initial=initial,nodes=nodes,success=counts[0],rejected=counts[1],bounded=counts[2],early_second=counts[3],examples=examples)

def experiment():
 return {'objective':'G-061','baseline':audit(),'single_use':audit('single_use'),'no_second':audit('no_second'),'cuts':[audit(cut=i) for i in range(len(build()[1]))]}
if __name__=='__main__':
 d=experiment();Path('g061_results.json').write_text(json.dumps(d,indent=2)+'\n')
 for k in ('baseline','single_use','no_second','cuts'):
  rows=d[k] if isinstance(d[k],list) else [d[k]]
  print(k,{m:sum(r[m] for r in rows) for m in ('nodes','success','rejected','bounded','early_second')})
