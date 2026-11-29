from g066_exchange import cores,induced,loop
from g064_recurrence import rooted,mapping,canon
from g065_open_recurrence import free
from genesis_kernel import Universe,ARITY
from collections import Counter
import json

def search(n):
 c=Counter();seen=set();wins=[]
 for core in cores(n):
  code,_=rooted(core,1)
  if code in seen:continue
  seen.add(code)
  # token continuation or fixed core output
  forms=[('continuation',None)]+[(fmt,p) for p in free(core) if p!=(1,0) for fmt in ('clean','loop')]
  for fmt,p in forms:
   u=Universe.from_state(core.state());t=u.new_agent('delta');m=u.new_agent('gamma');u.connect((1,0),(t,0));u.connect((t,1) if p is None else p,(m,1))
   if fmt=='loop':u.connect((t,1),(t,2))
   initial=u.state();c['designs']+=1;trace=[]
   for _ in range(20):
    ps=u.active_pairs()
    if not ps:
     c['quiescent']+=1
     out=u.wires.get((m,1))
     if out and out[1]==0 and out[0]>m and len(u.agents)==n+2:
      o=out[0];v=induced(u,set(u.agents)-{m,o});mp=mapping(core,v)
      if mp and u.agents[o] in ('gamma','delta') and (u.wires.get((o,1))==(o,2) or all((o,i) not in u.wires for i in (1,2))) and (mp[1],0) not in u.wires:
       c['restored']+=1; c['all_replaced']+=not(set(core.agents)&set(v.agents)); c['support_replaced']+=any(a!=1 and a not in v.agents for a in core.agents)
       wins.append(dict(fmt=fmt,core=core.state(),initial=initial,terminal=u.state(),mapping=mp,output=o,trace=trace))
     break
    if len(u.agents)>20: c['size_bound']+=1;break
    pair=ps[0];u.rewrite(*pair);trace.append(pair)
   else:c['depth_bound']+=1
 print(n,len(seen),dict(c),flush=True)
 return dict(n=n,cores=len(seen),counts=dict(c),wins=wins)
if __name__=='__main__':
 import sys
 d=[search(n) for n in range(1,int(sys.argv[1])+1)];open('g068_screen.json','w').write(json.dumps(d,indent=2))
